"""Paper 3, DWS strand: the pre-registered analysis (preregistration/p3_worker_race.md).

Until the pre-registration is frozen (git tag prereg-p3-v1), only pre-determined columns can be
read: `load()` reads a whitelist and refuses real outcome columns unless the tag exists. The dry
run (ailabor.analysis.p3_dryrun) attaches simulated outcomes instead.

Equation (1), section 5:
    Y = beta * (E_o x Post) + occ FE + sector x loss-year FE + years-since-loss FE + state FE
        + covariate FE, weighted by DWSUPPWT, CR3 clustered by lost OCC2010.
"""
from __future__ import annotations

import subprocess

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pyfixest as pf
import yaml
from scipy import stats

from ailabor.utils import io

PANEL = "data/processed/p3/dws_person.parquet"
TAG = "prereg-p3-v1"

# Pre-determined at the time of job loss, or design variables: readable before the freeze.
# DWWEEKL (lost-job earnings) is the pre-shock wage in rho, not an outcome.
PREDETERMINED = ["YEAR", "DWSTAT", "DWREAS", "AGE", "SEX", "RACE", "HISPAN", "EDUC", "MARST",
                 "STATEFIP", "DWCLASS", "DWIND1990", "DWYEARS", "DWFULLTIME", "DWWEEKL",
                 "DWWEEKL_topcoded", "DWSUPPWT", "WTFINL", "loss_year", "lost_occ2010"]
# Outcomes: never read before the freeze.
OUTCOMES = ["EMPSTAT", "DWWEEKC", "DWWEEKC_topcoded", "DWWKSUN", "DWWKSUN_special", "DWHRSWKC",
            "OCC2010"]

COVARIATE_FE = ["age_bin", "sex", "eth", "educ_g", "married", "tenure_bin", "ft_lost"]
FE = "lost_occ2010 + sector^loss_year + years_since + STATEFIP + " + " + ".join(COVARIATE_FE)
CONFIRMATORY = {"employed": "H1", "rho": "H2", "long_spell": "H3"}
SECONDARY_OUTCOMES = ("log_repl", "fulltime", "same_occ", "weeks_reemp")
OCC2010_NIU = [0, 9920, 9999]  # no occupation recorded (never worked / last worked 5+ years ago)


def cfg() -> dict:
    return yaml.safe_load((io.ROOT / "config" / "p3_prereg.yaml").read_text())


def frozen() -> bool:
    out = subprocess.run(["git", "tag", "--list", TAG], cwd=io.ROOT, capture_output=True,
                         text=True, check=True).stdout
    return TAG in out.split()


def load(real_outcomes: bool = False) -> pd.DataFrame:
    """Person-level DWS panel: pre-determined columns and exposure; outcomes only after the freeze."""
    names = pq.read_schema(io.ROOT / PANEL).names
    want = PREDETERMINED + [c for c in names if c.startswith("exp_")]
    if real_outcomes:
        if not frozen():
            raise PermissionError(f"real outcomes are read only after the {TAG} tag exists")
        want += OUTCOMES
    return pd.read_parquet(io.ROOT / PANEL, columns=want)


# --- sample and variables (sections 3, 4) ---------------------------------------------------------

def cpi() -> pd.Series:
    """CPI-U NSA (FRED CPIAUCNS), monthly, indexed by Timestamp."""
    f = io.latest_pull("fred_cpi") / "CPIAUCNS.csv"
    c = pd.read_csv(f, parse_dates=["observation_date"])
    return c.set_index("observation_date").CPIAUCNS.astype(float)


def outcomes(d: pd.DataFrame, cpi_m: pd.Series, c: dict) -> pd.DataFrame:
    """Section 4.2 outcomes from the real outcome columns (used only after the freeze).

    employed: EMPSTAT 10/12. rho: employed and real current weekly earnings >= real lost-job weekly
    earnings, 0 if not employed, missing without lost-job earnings (or an employed person's current
    earnings). Both earnings are capped at the nominal cap before deflating (lost: loss-year annual
    CPI; current: January of the survey year); pair_topcoded flags either side at the cap.
    long_spell (H3): 1 if not employed and never asked the weeks question (has not worked since the
    loss), or re-employed after more than 26 weeks; 0 if re-employed within 26 weeks; missing if the
    weeks answer is don't know / refused / no response, or the loss is under two calendar years
    before the survey. Secondary: log_repl, fulltime, same_occ, weeks_reemp.
    """
    o = c["outcomes"]
    d = d.copy()
    d["employed"] = d.EMPSTAT.isin(o["employed_empstat"]).astype(float)
    annual = cpi_m.groupby(cpi_m.index.year).mean()
    january = cpi_m[cpi_m.index.month == 1]
    january.index = january.index.year
    cap = o["earnings_cap_nominal"]
    lost = d.DWWEEKL.clip(upper=cap) / d.loss_year.map(annual)
    cur = d.DWWEEKC.clip(upper=cap) / d.YEAR.map(january)
    d["pair_topcoded"] = ((d.DWWEEKL >= cap) | (d.DWWEEKC >= cap)).fillna(False).astype(bool)
    rho = pd.Series(np.where(d.employed == 1, (cur >= lost).astype(float), 0.0), index=d.index)
    # Section 4.2: missing only if DWWEEKL is missing (post-run correction 2026-10-28; the frozen
    # code also set it missing for an employed person without DWWEEKC: no such row in any sample).
    rho[d.DWWEEKL.isna()] = np.nan
    d["rho"] = rho
    weeks = d.DWWKSUN
    never = (d.employed == 0) & (d.DWWKSUN_special == o["dwwksun_niu"])
    spell = pd.Series(np.nan, index=d.index)
    spell[weeks.notna()] = (weeks[weeks.notna()] > o["long_spell_weeks"]).astype(float)
    spell[never] = 1.0
    spell[d.years_since < o["long_spell_min_years_since"]] = np.nan
    d["long_spell"] = spell
    ok = (d.employed == 1) & (cur > 0) & (lost > 0)
    d["log_repl"] = np.log(cur.where(ok)) - np.log(lost.where(ok))
    d["fulltime"] = ((d.employed == 1) & (d.DWHRSWKC >= c["outcomes"]["fulltime_hours"])).astype(float)
    d["same_occ"] = ((d.employed == 1) & (d.OCC2010 == d.lost_occ2010)).astype(float)
    d["weeks_reemp"] = weeks.clip(upper=o["weeks_cap"])
    d["never_reemp"] = never.astype(float)
    # Competing risks (section 11, Fine-Gray): the occupation of the job held since the loss, from
    # OCC2010 (current job, or last job if not employed now): 1 same as the lost occupation,
    # 2 different, 3 not recorded (NIU); missing if not re-employed or the weeks are unknown.
    occ = d.OCC2010.astype(float)
    occ = occ.where(~occ.isin(OCC2010_NIU)).to_numpy()
    lost_occ = d.lost_occ2010.astype(float).to_numpy()
    cause = pd.Series(np.where(np.isnan(occ), 3.0, np.where(occ == lost_occ, 1.0, 2.0)),
                      index=d.index)
    d["occ_cause"] = cause.where(weeks.notna())
    return d


def sector(dwind1990: pd.Series, groups: dict) -> pd.Series:
    out = pd.Series("unknown_or_other", index=dwind1990.index, dtype=object)
    for name, (lo, hi) in groups.items():
        out[dwind1990.between(lo, hi)] = name
    return out


def exposure_constants(c: dict) -> dict[str, tuple[float, float]]:
    """Employment-weighted mean and sd of each measure across OCC2010 cells (OEWS May 2021)."""
    e = pd.read_parquet(io.paths()["interim"] / "p3" / "exposure_occ2010.parquet")
    w = e[c["exposure"]["weight"].removeprefix("exp_")]
    out = {}
    for col in [x for x in e.columns if x != "occ2010"]:
        if not pd.api.types.is_numeric_dtype(e[col]):
            continue
        ok = e[col].notna() & w.notna()
        if ok.sum() > 10:
            m = np.average(e.loc[ok, col], weights=w[ok])
            sd = np.sqrt(np.average((e.loc[ok, col] - m) ** 2, weights=w[ok]))
            out[f"exp_{col}"] = (m, sd)
    return out


def prepare(df: pd.DataFrame, c: dict, period: str = "primary") -> pd.DataFrame:
    """Section 3 sample and section 4 variables. period: primary, covid (adds 2020-21 losses),
    y2022_pre (2022 losses in the pre-period)."""
    s = c["sample"]
    years = s["pre_years"] + s["post_years"]
    if period == "covid":
        years = years + s["covid_years"]
    elif period == "y2022_pre":
        years = years + s["ambiguous_years"]
    elif period == "all":  # union of the above, for simulating outcomes once (dry run)
        years = years + s["covid_years"] + s["ambiguous_years"]
    d = df[(df.DWSTAT == s["dwstat"]) & df.AGE.between(*s["age"]) & df.DWCLASS.isin(s["dwclass"])
           & df.loss_year.isin(years) & df.lost_occ2010.notna()
           & df[c["exposure"]["primary"]].notna()].copy()
    d["loss_year"] = d.loss_year.astype(int)
    d["post"] = (d.loss_year >= s["post_from"]).astype(int)
    d["years_since"] = (d.YEAR - d.loss_year).astype(int)
    d["sector"] = sector(d.DWIND1990, c["industry_groups"])
    b = c["covariate_bins"]
    d["age_bin"] = pd.cut(d.AGE, b["age"], right=False).astype(str)
    d["sex"] = d.SEX.astype(int)
    hisp = d.HISPAN.between(1, 900)
    d["eth"] = np.select([hisp, d.RACE == 100, d.RACE == 200, d.RACE == 651],
                         ["hispanic", "nh_white", "nh_black", "nh_asian"], "nh_other")
    d["educ_g"] = np.select([d.EDUC <= 72, d.EDUC == 73, d.EDUC.between(74, 110)],
                            ["lt_hs", "hs", "some_college"], "ba_plus")
    d["married"] = d.MARST.isin([1, 2]).astype(int)
    d["tenure_bin"] = pd.cut(d.DWYEARS, b["tenure"], right=False).astype(str)  # NaN -> "nan"
    d["ft_lost"] = d.DWFULLTIME.where(d.DWFULLTIME.isin([1, 2, 3]), 0).astype(int)
    d["tech"] = d.DWIND1990.isin(c["tech_industries_dwind1990"]).astype(int)
    consts = exposure_constants(c)
    for col in [x for x in d.columns if x.startswith("exp_") and x in consts]:
        m, sd = consts[col]
        d[f"z_{col.removeprefix('exp_')}"] = (d[col] - m) / sd
    d["E"] = d[f"z_{c['exposure']['primary'].removeprefix('exp_')}"]
    d["EP"] = d.E * d.post
    d["lost_occ2010"] = d.lost_occ2010.astype(int)
    return d


# --- estimation (sections 5-7) -------------------------------------------------------------------

def fit(d: pd.DataFrame, ys: list[str], treat: str = "EP", fe: str = FE, vcov: str = "CRV3",
        weights: str | None = "DWSUPPWT", extra: str = ""):
    rhs = treat + (f" + {extra}" if extra else "")
    lhs = f"sw({', '.join(ys)})" if len(ys) > 1 else ys[0]
    fml = f"{lhs} ~ {rhs} | {fe}"
    return pf.feols(fml, d, vcov={vcov: "lost_occ2010"}, weights=weights)


def clusters(model) -> int:
    """Lost occupations in the estimation sample after pyfixest's singleton removal (section 6)."""
    return int(model._data["lost_occ2010"].nunique())


def tidy(model, term: str = "EP") -> dict:
    """beta, CR SE, 90/95% CIs with t(G-1) critical values, p, N, clusters (G after singletons)."""
    b, se = float(model.coef()[term]), float(model.se()[term])
    G = clusters(model)
    t90, t95 = stats.t.ppf(0.95, G - 1), stats.t.ppf(0.975, G - 1)
    p = 2 * stats.t.sf(abs(b / se), G - 1)
    return {"beta": b, "se": se, "ci90": (b - t90 * se, b + t90 * se),
            "ci95": (b - t95 * se, b + t95 * se), "p": p, "n": int(model._N), "clusters": G}


def decide(r: dict, delta: float, p_adj: float | None = None) -> str:
    """Section 2 decision rule."""
    p = r["p"] if p_adj is None else p_adj
    if p < 0.05:
        return "change detected"
    if -delta < r["ci90"][0] and r["ci90"][1] < delta:
        return "no change of practical size"
    return "inconclusive"


def models_list(m) -> list:
    return list(m.all_fitted_models.values()) if hasattr(m, "all_fitted_models") else [m]


def fwl_weighted(d: pd.DataFrame, cols: list[str], fe: str = FE,
                 weights: str = "DWSUPPWT") -> pd.DataFrame:
    """Weighted Frisch-Waugh-Lovell: each column demeaned by the fixed effects with the weights,
    then multiplied by sqrt(weight). OLS without FE on the result reproduces the WLS coefficient
    (tests/estimators), so OLS-only tools such as pyfixest's wild-bootstrap rwolf can be applied."""
    from pyfixest.estimation import demean
    fl = []
    for f in [x.strip() for x in fe.split("+")]:
        key = d[f.split("^")].astype(str).agg("|".join, axis=1) if "^" in f else d[f].astype(str)
        fl.append(pd.factorize(key)[0])
    w = d[weights].to_numpy(float)
    x = d[cols].to_numpy(float)
    res, ok = demean(x, np.column_stack(fl).astype(np.uint64), w, tol=1e-10, maxiter=100_000)
    if not ok:
        raise RuntimeError("weighted demeaning did not converge")
    out = pd.DataFrame(res * np.sqrt(w)[:, None], columns=cols, index=d.index)
    out["lost_occ2010"] = d.lost_occ2010.values
    return out


def confirmatory(d: pd.DataFrame, c: dict, rw_reps: int = 999, seed: int = 20261024) -> pd.DataFrame:
    """H1-H3 with Romano-Wolf adjusted p-values (section 7)."""
    ms = models_list(fit(d, list(CONFIRMATORY)))
    rows = []
    cr1 = models_list(fit(d, list(CONFIRMATORY), vcov="CRV1"))
    for y, m, m1 in zip(CONFIRMATORY, ms, cr1, strict=True):
        rows.append({"outcome": y, "hypothesis": CONFIRMATORY[y], **tidy(m),
                     "se_cr1": float(m1.se()["EP"])})
    out = pd.DataFrame(rows)
    # Romano-Wolf by wild cluster bootstrap on the weighted FWL transform (rwolf rejects WLS).
    tm = [pf.feols(f"{y} ~ EP - 1", fwl_weighted(d[d[y].notna()], [y, "EP"]),
                   vcov={"CRV1": "lost_occ2010"}) for y in CONFIRMATORY]
    rw = pf.rwolf(tm, param="EP", reps=rw_reps, seed=seed)
    out["p_rw"] = rw.loc["RW Pr(>|t|)"].astype(float).values
    delta = c["outcomes"]["delta"]
    out["decision"] = [decide(r, delta[r["outcome"]], r["p_rw"]) for r in out.to_dict("records")]
    return out


def event_study(d: pd.DataFrame, y: str, ref: int = 2019) -> tuple[pd.DataFrame, dict]:
    """Section 9: E x loss-year terms (reference 2019) and the joint pre-period test."""
    d = d[d[y].notna()].copy()  # H3 has no 2025 cohort: use the loss years the outcome covers
    years = sorted(set(d.loss_year) - {ref})
    terms = []
    for j in years:
        d[f"E_{j}"] = d.E * (d.loss_year == j)
        terms.append(f"E_{j}")
    m = fit(d, [y], treat=" + ".join(terms))
    coefs = pd.DataFrame([{"loss_year": j, **tidy(m, f"E_{j}")} for j in years])
    pre = [f"E_{j}" for j in years if j < ref]
    b = m.coef()[pre].values
    V = m._vcov[np.ix_([list(m.coef().index).index(t) for t in pre],
                       [list(m.coef().index).index(t) for t in pre])]
    G = clusters(m)  # after singleton removal, as in tidy() (post-run correction 2026-10-28)
    F = float(b @ np.linalg.solve(V, b)) / len(pre)
    return coefs, {"F": F, "df": (len(pre), G - 1), "p": float(stats.f.sf(F, len(pre), G - 1))}


def acceleration(d: pd.DataFrame, y: str) -> dict:
    """Section 11 (A11): kappa, the change in the exposure gap per post-2022 loss year, with lambda,
    the same slope within 2015-2019, and kappa - lambda. Exposure x years-since-loss terms included."""
    d = d[d[y].notna()].copy()
    d["EP_trend"] = d.EP * (d.loss_year - 2024)
    d["Epre_trend"] = d.E * (1 - d.post) * (d.loss_year - 2017)
    ys_terms = []
    for k in sorted(d.years_since.unique())[1:]:  # lowest years-since level is the reference
        d[f"E_ys{k}"] = d.E * (d.years_since == k)
        ys_terms.append(f"E_ys{k}")
    m = fit(d, [y], extra=" + ".join(["EP_trend", "Epre_trend", *ys_terms]))
    names = list(m.coef().index)
    i, j = names.index("EP_trend"), names.index("Epre_trend")
    diff = float(m.coef()["EP_trend"] - m.coef()["Epre_trend"])
    se_diff = float(np.sqrt(m._vcov[i, i] + m._vcov[j, j] - 2 * m._vcov[i, j]))
    G = clusters(m)  # after singleton removal, as in tidy() (post-run correction 2026-10-28)
    t90, t95 = stats.t.ppf(0.95, G - 1), stats.t.ppf(0.975, G - 1)
    return {"kappa": tidy(m, "EP_trend"), "lambda": tidy(m, "Epre_trend"),
            "kappa_minus_lambda": {"beta": diff, "se": se_diff,
                                   "ci90": (diff - t90 * se_diff, diff + t90 * se_diff),
                                   "ci95": (diff - t95 * se_diff, diff + t95 * se_diff),
                                   "p": float(2 * stats.t.sf(abs(diff / se_diff), G - 1)),
                                   "n": int(m._N), "clusters": G}}


def placebo_date(d: pd.DataFrame, y: str, c: dict, fake: int = 2018) -> dict:
    p = d[d.loss_year.isin(c["sample"]["pre_years"])].copy()
    p["EPf"] = p.E * (p.loss_year >= fake)
    return tidy(fit(p, [y], treat="EPf"), "EPf")


def by_measure(d: pd.DataFrame, y: str, cols: list[str]) -> pd.DataFrame:
    """Section 8: the confirmatory regression with each exposure measure in turn."""
    rows = []
    for col in cols:
        z = f"z_{col.removeprefix('exp_')}"
        s = d[d[z].notna()].copy()
        s["EPm"] = s[z] * s.post
        rows.append({"measure": col, **tidy(fit(s, [y], treat="EPm"), "EPm")})
    return pd.DataFrame(rows)


def robustness(df: pd.DataFrame, d: pd.DataFrame, y: str, c: dict,
               s: pd.DataFrame | None = None) -> pd.DataFrame:
    """Section 10, items 1-11. d: rows with y observed; s: the whole sample (item 11 fills y)."""
    out = {}
    cv = add_terciles(prepare(df, c, "covid"), c)
    # Section 10, item 1: the COVID years "with their own E x year terms", one per year
    # (post-run correction 2026-10-28; the frozen code pooled 2020-21 in one term).
    ec = []
    for yr in c["sample"]["covid_years"]:
        cv[f"EC{yr}"] = cv.E * (cv.loss_year == yr)
        ec.append(f"EC{yr}")
    out["1 covid years in"] = tidy(fit(cv, [y], extra=" + ".join(ec)))
    out["2 2022 in pre"] = tidy(fit(prepare(df, c, "y2022_pre"), [y]))
    out["3 no tech"] = tidy(fit(d[d.tech == 0], [y]))
    out["4 detailed industry x post"] = tidy(fit(d.assign(ind=d.DWIND1990.astype(int)), [y],
                                                 fe=FE.replace("sector^loss_year",
                                                               "ind^post + loss_year")))
    e = d.copy()
    ys_terms = []
    for k in sorted(e.years_since.unique())[1:]:  # lowest level is the reference (H3 starts at 2)
        e[f"E_ys{k}"] = e.E * (e.years_since == k)
        ys_terms.append(f"E_ys{k}")
    out["5 E x years since"] = tidy(fit(e, [y], extra=" + ".join(ys_terms)))
    out["6 unweighted"] = tidy(fit(d, [y], weights=None))
    if y in ("rho",):
        out["7 drop top-coded pairs"] = tidy(fit(d[~d.pair_topcoded.astype(bool)], [y]))
    out["8 long tenure"] = tidy(fit(d[d.DWYEARS >= 3], [y]))
    t = d.copy()
    t["T2P"] = (t.E_tercile == 2) * t.post
    t["T3P"] = (t.E_tercile == 3) * t.post
    m = fit(t, [y], treat="T2P + T3P")
    out["9 terciles (top vs bottom)"] = tidy(m, "T3P")
    out["10 no 2022 wave"] = tidy(fit(d[d.YEAR != 2022], [y]))
    if y == "rho":  # D2: missing pre-shock wage -> not keeping pace / keeping pace if employed
        s = d if s is None else s  # deviation 1: missing rho rows must be in the sample
        b = s.assign(rho_lo=s.rho.fillna(0.0), rho_hi=s.rho.fillna(s.employed))
        out["11 missing wage, lower bound"] = tidy(fit(b, ["rho_lo"]))
        out["11 missing wage, upper bound"] = tidy(fit(b, ["rho_hi"]))
    return pd.DataFrame([{"check": k, **v} for k, v in out.items()])


def add_terciles(d: pd.DataFrame, c: dict, measure: str | None = None,
                 name: str = "E_tercile") -> pd.DataFrame:
    """Exposure terciles from the employment-weighted cell distribution (fixed outside the sample)."""
    e = pd.read_parquet(io.paths()["interim"] / "p3" / "exposure_occ2010.parquet")
    measure = measure or c["exposure"]["primary"]
    col, w = measure.removeprefix("exp_"), c["exposure"]["weight"].removeprefix("exp_")
    ok = e[col].notna() & e[w].notna()
    order = np.argsort(e.loc[ok, col].values)
    cum = np.cumsum(e.loc[ok, w].values[order]) / e.loc[ok, w].sum()
    vals = e.loc[ok, col].values[order]
    cuts = [vals[np.searchsorted(cum, q)] for q in (1 / 3, 2 / 3)]
    d = d.copy()
    raw = d[measure]
    d[name] = (1 + (raw > cuts[0]).astype(int) + (raw > cuts[1]).astype(int)).where(raw.notna())
    return d


# --- secondary analyses (sections 5, 8, 11) ------------------------------------------------------

BALANCE = {"age": "AGE", "female": "SEX", "college": "EDUC", "married": "MARST",
           "tenure": "DWYEARS", "fulltime_lost": "DWFULLTIME", "lost_wage_missing": "DWWEEKL"}


def balance_covariates(d: pd.DataFrame) -> pd.DataFrame:
    return d.assign(age=d.AGE.astype(float), female=(d.SEX == 2).astype(float),
                    college=(d.EDUC >= 111).astype(float), married=d.married.astype(float),
                    tenure=d.DWYEARS.astype(float),
                    fulltime_lost=(d.DWFULLTIME == 2).astype(float),
                    lost_wage_missing=d.DWWEEKL.isna().astype(float))


def balance(d: pd.DataFrame) -> dict:
    """Section 5: "balance of pre-determined covariates by exposure tercile x period" (post-run
    correction 2026-10-28; the frozen code regressed each covariate on the continuous E x Post).

    The text does not say whether balance is a table or a test, so both are reported and neither is
    chosen (question for the author): `means`, the DWSUPPWT-weighted mean of each covariate in each
    tercile x period cell; `contrasts`, each covariate regressed on tercile x post (T2P, T3P: middle
    and top vs bottom tercile) with the design's fixed effects (without the covariate FE), weights
    and CR3, as the level effects of section 11 are estimated."""
    b = balance_covariates(d)
    means = []
    for name in BALANCE:
        s = b[b[name].notna()]
        for (t, p), g in s.groupby(["E_tercile", "post"]):
            means.append({"covariate": name, "tercile": int(t), "post": int(p), "n": len(g),
                          "mean": float(np.average(g[name], weights=g.DWSUPPWT))})
    b = b.assign(T2P=(b.E_tercile == 2) * b.post, T3P=(b.E_tercile == 3) * b.post)
    fe = "lost_occ2010 + sector^loss_year + years_since + STATEFIP"
    contrasts = []
    for name in BALANCE:
        m = fit(b[b[name].notna()], [name], treat="T2P + T3P", fe=fe)
        contrasts += [{"covariate": name, "contrast": k, **tidy(m, k)} for k in ("T2P", "T3P")]
    return {"means": means, "contrasts": contrasts}


def level_effects(d: pd.DataFrame, y: str) -> pd.DataFrame:
    """Section 11: tercile x post contrasts (middle and top vs bottom tercile)."""
    t = d.assign(T2P=(d.E_tercile == 2) * d.post, T3P=(d.E_tercile == 3) * d.post)
    m = fit(t[t[y].notna()], [y], treat="T2P + T3P")
    return pd.DataFrame([{"outcome": y, "contrast": k, **tidy(m, k)} for k in ("T2P", "T3P")])


HETEROGENEITY = {
    "age_20_34": lambda d: d.AGE < 35, "age_35_54": lambda d: d.AGE.between(35, 54),
    "age_55_64": lambda d: d.AGE >= 55, "college": lambda d: d.EDUC >= 111,
    "no_college": lambda d: d.EDUC < 111, "female": lambda d: d.SEX == 2,
    "male": lambda d: d.SEX == 1, "tenure_3plus": lambda d: d.DWYEARS >= 3,
    "tenure_under3": lambda d: d.DWYEARS < 3}


def heterogeneity(d: pd.DataFrame, y: str) -> pd.DataFrame:
    """Section 11: equation (1) within each pre-specified group; BH q-values across the family."""
    rows = []
    for name, f in HETEROGENEITY.items():
        s = d[f(d).fillna(False) & d[y].notna()]
        rows.append({"outcome": y, "group": name, **tidy(fit(s, [y]))})
    out = pd.DataFrame(rows)
    out["q_bh"] = bh(out.p.to_numpy())
    return out


HETEROGENEITY_SPLITS = {  # reference group first
    "age": ["age_20_34", "age_35_54", "age_55_64"], "college": ["no_college", "college"],
    "sex": ["male", "female"], "tenure": ["tenure_under3", "tenure_3plus"]}


def heterogeneity_differences(d: pd.DataFrame, y: str) -> pd.DataFrame:
    """Section 11: differences in beta between the groups of each pre-specified split, from one
    regression per split with E x Post interacted with the group (reference: first group), the
    group as an extra fixed effect, weights and CR3. Reported beside the within-group estimates
    because the text does not say which the heterogeneity family holds (question for the author)."""
    rows = []
    for split, groups in HETEROGENEITY_SPLITS.items():
        g = pd.Series(np.nan, index=d.index)
        for k, name in enumerate(groups):
            g[HETEROGENEITY[name](d).fillna(False).astype(bool)] = k
        s = d[g.notna() & d[y].notna()].assign(grp=g)
        terms = []
        for k, name in enumerate(groups[1:], start=1):
            s[f"EPx{k}"] = s.EP * (s.grp == k)
            terms.append(f"EPx{k}")
        m = fit(s, [y], extra=" + ".join(terms), fe=FE + " + grp")
        for k, name in enumerate(groups[1:], start=1):
            rows.append({"outcome": y, "split": split, "difference": f"{name} - {groups[0]}",
                         **tidy(m, f"EPx{k}")})
        if len(terms) > 1:  # joint test that all groups share beta (F with t(G-1)-style df)
            names = list(m.coef().index)
            ix = [names.index(t) for t in terms]
            b = m.coef()[terms].to_numpy()
            F = float(b @ np.linalg.solve(m._vcov[np.ix_(ix, ix)], b)) / len(terms)
            G = clusters(m)
            rows.append({"outcome": y, "split": split, "difference": "joint (all groups equal)",
                         "F": F, "df": (len(terms), G - 1),
                         "p": float(stats.f.sf(F, len(terms), G - 1)), "n": int(m._N),
                         "clusters": G})
    return pd.DataFrame(rows)


def bh(p: np.ndarray) -> np.ndarray:
    """Benjamini-Hochberg adjusted p-values (q-values)."""
    n = len(p)
    order = np.argsort(p)
    q = p[order] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(q, 1.0)
    return out


def oriv(d: pd.DataFrame, y: str, c: dict) -> dict:
    """Section 8 (A7): obviously related IV (Gillen-Snowberg-Yariv 2019) for two exposure measures.

    Stacked data: each person appears twice; in copy 1 measure A x Post is instrumented by B x Post,
    in copy 2 the reverse; the coefficient is constrained equal and FE are interacted with the copy.
    The weighted FWL transform absorbs the FE (per copy), then linearmodels IV2SLS / IVLIML with
    clustering by lost occupation. Reports the stacked IV estimate, LIML, first-stage F, the
    correlation of the two measures across people and the implied reliability ratios.
    """
    from linearmodels.iv import IV2SLS, IVLIML
    za, zb = (f"z_{x.removeprefix('exp_')}" for x in c["exposure"]["oriv_pair"])
    s = d[d[y].notna() & d[za].notna() & d[zb].notna()].copy()
    s["XA"], s["XB"] = s[za] * s.post, s[zb] * s.post
    parts = []
    for k, (x, z) in enumerate((("XA", "XB"), ("XB", "XA"))):
        t = fwl_weighted(s, [y, x, z])
        t = t.rename(columns={x: "X", z: "Z"})
        t["copy"] = k
        parts.append(t)
    st = pd.concat(parts, ignore_index=True)
    clusters = st.lost_occ2010.to_numpy()
    iv = IV2SLS(st[y], None, st[["X"]], st[["Z"]]).fit(cov_type="clustered", clusters=clusters)
    liml = IVLIML(st[y], None, st[["X"]], st[["Z"]]).fit(cov_type="clustered", clusters=clusters)
    # Diagnostics (section 8): the correlation of the two measures across the people in the ORIV
    # sample (post-run correction 2026-10-28: the frozen code correlated the two measures x Post,
    # which are zero in the pre-period). Unweighted as run; the weighted value is stored beside it
    # because the text does not say which (question for the author).
    r = np.corrcoef(s[za], s[zb])[0, 1]
    rw = np.cov(s[za], s[zb], aweights=s.DWSUPPWT)
    ols_a = tidy(fit(s.assign(EP=s.XA), [y]))
    ols_b = tidy(fit(s.assign(EP=s.XB), [y]))
    ar = {f"ar{int(100 * lv)}": anderson_rubin(st[y].to_numpy(), st.X.to_numpy(), st.Z.to_numpy(),
                                               clusters, lv) for lv in (0.90, 0.95)}
    return {"outcome": y, "oriv_beta": float(iv.params["X"]), "oriv_se": float(iv.std_errors["X"]),
            "liml_beta": float(liml.params["X"]), "liml_se": float(liml.std_errors["X"]),
            "first_stage_F": float(iv.first_stage.diagnostics["f.stat"].iloc[0]), **ar,
            "corr_measures": float(r),
            "corr_measures_weighted": float(rw[0, 1] / np.sqrt(rw[0, 0] * rw[1, 1])),
            "ols_a": ols_a["beta"], "ols_b": ols_b["beta"],
            "reliability_a_implied": float(ols_a["beta"] / iv.params["X"]) if iv.params["X"] else None}


def anderson_rubin(y: np.ndarray, x: np.ndarray, z: np.ndarray, groups: np.ndarray,
                   level: float = 0.95) -> dict:
    """Cluster-robust Anderson-Rubin confidence set for beta in y = x beta + u, one instrument z,
    on data with the controls already partialled out (the weighted FWL transform).

    The AR test of beta0 is the cluster-robust t test of z in the OLS of y - x beta0 on z (CRV1:
    small-sample factor G/(G-1), as (N-1)/(N-k) = 1 with k = 1; critical value t(G-1)), the grid
    inversion that
    docs/econometrics_standards.md verifies with pyfixest. With g_y, g_x the OLS coefficients of y
    and x on z and V their joint cluster-robust covariance, beta0 is in the set when
    (g_y - beta0 g_x)^2 <= c (V_yy - 2 beta0 V_yx + beta0^2 V_xx), a quadratic inequality solved in
    closed form: a bounded interval, the real line minus an open interval (two rays), or the whole
    line. G counts the clusters with any non-zero row (FWL zeroes singleton rows).
    """
    zz = float(z @ z)
    gy, gx = float(z @ y) / zz, float(z @ x) / zz
    ey, ex = y - z * gy, x - z * gx
    # Rows the FWL transform zeroes (singletons, up to the demeaning tolerance) carry no cluster.
    keep = np.zeros(len(z), dtype=bool)
    for v in (z, y, x):
        keep |= np.abs(v) > 1e-8 * max(np.abs(v).max(), 1e-300)
    sc = pd.DataFrame({"g": groups, "sy": z * ey, "sx": z * ex})[keep].groupby("g").sum()
    G = len(sc)
    S = sc[["sy", "sx"]].to_numpy()
    V = G / (G - 1) * (S.T @ S) / zz ** 2
    q = stats.t.ppf(1 - (1 - level) / 2, G - 1) ** 2
    a, b, c0 = gx ** 2 - q * V[1, 1], -2 * (gy * gx - q * V[0, 1]), gy ** 2 - q * V[0, 0]
    disc = b * b - 4 * a * c0
    out = {"level": level, "clusters": G, "first_stage_t2": gx ** 2 / V[1, 1]}
    if a > 0 and disc >= 0:
        r = sorted([(-b - np.sqrt(disc)) / (2 * a), (-b + np.sqrt(disc)) / (2 * a)])
        return {**out, "type": "interval", "lower": float(r[0]), "upper": float(r[1])}
    if a < 0 and disc > 0:
        r = sorted([(-b - np.sqrt(disc)) / (2 * a), (-b + np.sqrt(disc)) / (2 * a)])
        return {**out, "type": "two rays", "lower": float(r[0]), "upper": float(r[1]),
                "set": f"(-inf, {r[0]:.6g}] U [{r[1]:.6g}, inf)"}
    if a == 0 and b != 0:
        return {**out, "type": "ray", "bound": float(-c0 / b),
                "side": "upper" if b > 0 else "lower"}
    return {**out, "type": "real line" if c0 <= 0 or a < 0 else "empty"}


def manski_cell_means(y: np.ndarray, sel: np.ndarray, w: np.ndarray, lo: float,
                      hi: float) -> tuple[float, float]:
    """Worst-case (Manski) bounds on a weighted mean when y is observed only where sel == 1."""
    W = w.sum()
    obs = float((w * sel * np.nan_to_num(y)).sum())
    miss = float((w * (1 - sel)).sum())
    return (obs + miss * lo) / W, (obs + miss * hi) / W


def manski_bounds(d: pd.DataFrame, outcome: str = "log_repl", selected: str = "employed",
                  draws: int = 999, seed: int = 20261024) -> dict:
    """Section 11: Manski worst-case bounds for log replacement, paired with the Lee-type bounds
    (post-run correction 2026-10-28; the frozen code bounded rho instead, unweighted).

    Same sample and contrast as lee_bounds(): terciles 1 (bottom) and 3 (top) of the primary
    measure, people with the selection indicator observed, selected people without the outcome
    dropped; weights DWSUPPWT (section 6). The outcome of the non-selected is set to the bottom and
    the top of its observed support [y_min, y_max] in that sample. Per period: the top-minus-bottom
    contrast lies in [L3 - U1, U3 - L1]; the change post vs pre in [L_post - U_pre, U_post - L_pre],
    as for the Lee bounds. Intervals: Imbens-Manski (2004) at 90% and 95%, with the SE of each
    bound from `draws` cluster-bootstrap draws over lost occupations (support held fixed)."""
    t = d[d.E_tercile.isin([1, 3]) & d[selected].notna()]
    t = t[~((t[selected] == 1) & t[outcome].isna())]
    sel = t[selected].to_numpy(float)
    y = t[outcome].to_numpy(float)
    lo, hi = float(np.nanmin(y[sel == 1])), float(np.nanmax(y[sel == 1]))
    w, top, post = t.DWSUPPWT.to_numpy(float), (t.E_tercile == 3).to_numpy(), t.post.to_numpy()
    occ = t.lost_occ2010.to_numpy()

    def bounds(ix: np.ndarray) -> dict:
        out = {}
        for p, name in ((0, "pre"), (1, "post")):
            m = {}
            for arm in (False, True):
                k = ix[(post[ix] == p) & (top[ix] == arm)]
                m[arm] = manski_cell_means(y[k], sel[k], w[k], lo, hi)
            out[f"{name}_l"], out[f"{name}_u"] = m[True][0] - m[False][1], m[True][1] - m[False][0]
        out["change_l"] = out["post_l"] - out["pre_u"]
        out["change_u"] = out["post_u"] - out["pre_l"]
        return out

    est = bounds(np.arange(len(t)))
    rng = np.random.default_rng(seed)
    uocc = np.unique(occ)
    rows_of = {o: np.flatnonzero(occ == o) for o in uocc}
    boot = []
    for _ in range(draws):
        ix = np.concatenate([rows_of[o] for o in rng.choice(uocc, len(uocc), replace=True)])
        boot.append(bounds(ix))
    boot = pd.DataFrame(boot)
    res = {"support": [lo, hi], "n": len(t), "clusters": len(uocc), "draws": draws,
           "estimate": est}
    for k in ("pre", "post", "change"):
        L, U = est[f"{k}_l"], est[f"{k}_u"]
        sl, su = float(boot[f"{k}_l"].std()), float(boot[f"{k}_u"].std())
        res[f"{k}_se"] = [sl, su]
        for lv in (0.90, 0.95):
            c = imbens_manski_c(U - L, max(sl, su), lv)
            res[f"{k}_ci{int(100 * lv)}"] = [L - c * sl, U + c * su]
    return res


def imbens_manski_c(width: float, sigma: float, level: float) -> float:
    """Imbens-Manski (2004) critical value: Phi(c + width / sigma) - Phi(-c) = level."""
    from scipy.optimize import brentq
    if sigma <= 0:
        return 0.0
    return float(brentq(lambda c: stats.norm.cdf(c + width / sigma) - stats.norm.cdf(-c) - level,
                        0.0, 10.0))


def event_study_vcov(d: pd.DataFrame, y: str, ref: int = 2019) -> dict:
    """Event-study coefficients and their CR3 covariance, ordered by loss year, for HonestDiD."""
    d = d[d[y].notna()].copy()  # H3 has no 2025 cohort: use the loss years the outcome covers
    years = sorted(set(d.loss_year) - {ref})
    terms = []
    for j in years:
        d[f"E_{j}"] = d.E * (d.loss_year == j)
        terms.append(f"E_{j}")
    m = fit(d, [y], treat=" + ".join(terms))
    idx = [list(m.coef().index).index(t) for t in terms]
    return {"years": years, "beta": [float(m.coef()[t]) for t in terms],
            "vcov": m._vcov[np.ix_(idx, idx)].tolist(),
            "n_pre": sum(j < ref for j in years), "n_post": sum(j > ref for j in years)}


def r_reference(d: pd.DataFrame, workdir) -> dict:
    """Run R/p3_reference.R (fixest cross-check, HonestDiD, DRDID, frailty and Fine-Gray duration
    models) on the analysis sample."""
    import json
    workdir.mkdir(parents=True, exist_ok=True)
    cols = ["lost_occ2010", "sector", "loss_year", "years_since", "STATEFIP", *COVARIATE_FE,
            "EP", "E_tercile", "post", "DWSUPPWT", "AGE", "SEX", "EDUC", *CONFIRMATORY]
    d[cols].to_parquet(workdir / "sample.parquet")
    pp = person_period(d)
    pp[["exit", "interval", "EP", "E", "sector", "loss_year", "years_since", "lost_occ2010",
        "DWSUPPWT"]].to_parquet(workdir / "person_period.parquet")
    for censor in ("lower", "upper"):
        competing_risks_data(d, censor=censor).to_parquet(workdir / f"competing_{censor}.parquet")
    es = {"outcomes": list(CONFIRMATORY),
          "event_study": {y: event_study_vcov(d, y) for y in CONFIRMATORY}}
    (workdir / "event_study.json").write_text(json.dumps(es, default=int))
    r = subprocess.run(["Rscript", "R/p3_reference.R", str(workdir / "sample.parquet"),
                        str(workdir / "event_study.json"), str(workdir / "r_out.json")],
                       check=False, cwd=io.ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"R reference failed:\n{r.stderr[-3000:]}")
    return json.loads((workdir / "r_out.json").read_text())


def censor_weeks(years_since: float, censor: str = "lower") -> float:
    """Weeks from the loss to the January survey for a person not re-employed, known only to the
    calendar year (section 11): lower end, a loss in December of the loss year ((s - 1) * 52 + 2);
    upper end, a loss in January of the loss year (s * 52 + 2; the sensitivity check)."""
    return (years_since - (1 if censor == "lower" else 0)) * 52 + 2


def person_period(d: pd.DataFrame, width: int = 4, horizon: int = 52,
                  censor: str = "lower") -> pd.DataFrame:
    """Section 11 duration data: one row per person and 4-week interval until re-employment or
    censoring. Re-employed after w weeks: event in interval floor(w / width) (w >= horizon is
    censored at the horizon). Not re-employed since the loss: censored at the lower end of the time
    since the loss (censor_weeks; "upper" for the sensitivity check), capped at the horizon. Needs
    columns weeks_reemp, never_reemp."""
    k_max = horizon // width
    rows = []
    for i, r in d[["weeks_reemp", "never_reemp", "years_since"]].iterrows():
        if r.never_reemp == 1:
            last, event = min(censor_weeks(r.years_since, censor) // width, k_max), 0
        elif pd.notna(r.weeks_reemp):
            w = r.weeks_reemp
            last, event = (min(int(w // width), k_max - 1), 1) if w < horizon else (k_max, 0)
        else:
            continue
        for k in range(int(last) + (1 if event else 0)):
            rows.append((i, k, int(event and k == last)))
    pp = pd.DataFrame(rows, columns=["row", "interval", "exit"]).set_index("row")
    return pp.join(d, how="left")


def duration_cloglog(d: pd.DataFrame, censor: str = "lower") -> dict:
    """Grouped-duration hazard of re-employment: cloglog GLM with interval dummies, E x Post, E,
    and sector, loss-year and years-since dummies; SEs clustered by lost occupation. Occupation
    dummies and sector x loss-year cells are not used: cells with no exit in the window send their
    coefficients to infinity (separation; 2 of 120 sector x loss-year cells in the dry run). The occupation enters as a frailty (random effect) in the R lme4
    reference (R/p3_reference.R)."""
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    pp = person_period(d, censor=censor)
    m = smf.glm("exit ~ EP + E + C(interval) + C(sector) + C(loss_year) + C(years_since)",
                data=pp, family=sm.families.Binomial(sm.families.links.CLogLog()),
                freq_weights=pp.DWSUPPWT / pp.DWSUPPWT.mean())
    r = m.fit(cov_type="cluster", cov_kwds={"groups": pp.lost_occ2010.to_numpy()})
    b, se = float(r.params["EP"]), float(r.bse["EP"])
    G = int(pp.lost_occ2010.nunique())
    t90, t95 = stats.t.ppf(0.95, G - 1), stats.t.ppf(0.975, G - 1)
    return {"censor": censor, "coef_EP": b, "se": se, "hazard_ratio": float(np.exp(b)),
            "ci90": (b - t90 * se, b + t90 * se), "ci95": (b - t95 * se, b + t95 * se),
            "p": float(2 * stats.t.sf(abs(b / se), G - 1)), "clusters": G,
            "person_periods": len(pp), "people": int(pp.index.nunique())}


def competing_risks_data(d: pd.DataFrame, width: int = 4, horizon: int = 52,
                         censor: str = "lower") -> pd.DataFrame:
    """Person-level data for the Fine-Gray model (section 11), on the grouped time scale of
    person_period(): re-employed after w < horizon weeks exits at the end of interval floor(w / 4)
    (time floor(w / 4) + 1) with cause occ_cause (1 same occupation, 2 different, 3 occupation not
    recorded, a third competing event); w >= horizon and the not re-employed are censored (status
    0) after the intervals person_period() gives them. People censored at time 0 contribute nothing
    and are left out, as in person_period()."""
    k_max = horizon // width
    out = d[["weeks_reemp", "never_reemp", "years_since", "occ_cause", "EP", "E", "sector",
             "loss_year", "lost_occ2010", "DWSUPPWT"]].copy()
    never = out.never_reemp == 1
    w = out.weeks_reemp
    ev = ~never & w.notna() & (w < horizon)
    out["time"] = np.where(never, np.minimum(censor_weeks(out.years_since, censor) // width, k_max),
                           np.where(ev, np.minimum(w // width, k_max - 1) + 1, k_max))
    out["status"] = np.where(ev, out.occ_cause, 0).astype(int)
    out = out[(never | w.notna()) & (out.time > 0) & ~(ev & out.occ_cause.isna())]
    return out.drop(columns=["weeks_reemp", "never_reemp", "occ_cause"])


def rif_quantiles(d: pd.DataFrame, y: str = "log_repl", taus=(0.25, 0.5, 0.75)) -> pd.DataFrame:
    """Section 11: recentered influence function (unconditional quantile) regressions of y on
    E x Post with the design's FE, among people with y observed (the re-employed)."""
    s = d[d[y].notna()].copy()
    w = s.DWSUPPWT.to_numpy(float)
    v = s[y].to_numpy(float)
    order = np.argsort(v)
    cw = np.cumsum(w[order]) / w.sum()
    sd = np.sqrt(np.average((v - np.average(v, weights=w)) ** 2, weights=w))
    bw = 1.06 * sd * len(v) ** (-0.2)
    rows = []
    for tau in taus:
        q = v[order][np.searchsorted(cw, tau)]
        f = np.average(stats.norm.pdf((v - q) / bw), weights=w) / bw
        s["rif"] = q + (tau - (v <= q)) / f
        rows.append({"tau": tau, "quantile": float(q), **tidy(fit(s, ["rif"]))})
    return pd.DataFrame(rows)


def lee_bounds(d: pd.DataFrame, workdir, draws: int = 999, outcome: str = "log_repl",
               selected: str = "employed") -> dict:
    """Section 11: Lee-type bounds on an outcome observed only for the selected (log replacement
    for the employed; weeks without work for the re-employed), top vs bottom exposure tercile, by
    period, cells age (20-34/35-54/55-64) x college (R/p3_leebounds.R)."""
    import json
    workdir = workdir / outcome
    workdir.mkdir(parents=True, exist_ok=True)
    t = d[d.E_tercile.isin([1, 3]) & d[selected].notna()]
    age3 = pd.cut(t.AGE, [20, 35, 55, 65], right=False).astype(str)
    lee = pd.DataFrame({"post": t.post, "treat": (t.E_tercile == 3).astype(int),
                        "selection": t[selected].astype(int), "outcome": t[outcome].fillna(0.0),
                        "weights": t.DWSUPPWT.astype(float),
                        "cell": age3 + "_" + (t.EDUC >= 111).astype(int).astype(str),
                        "occ": t.lost_occ2010.astype(int)})
    lee = lee[~((lee.selection == 1) & t[outcome].isna())]  # selected without the outcome: dropped
    lee.to_parquet(workdir / "lee.parquet")
    r = subprocess.run(["Rscript", "R/p3_leebounds.R", str(workdir / "lee.parquet"),
                        str(workdir / "lee_out.json"), str(draws)],
                       check=False, cwd=io.ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"Lee bounds failed:\n{r.stderr[-3000:]}")
    return json.loads((workdir / "lee_out.json").read_text())


def misclassification_bounds(d: pd.DataFrame, y: str, c: dict) -> dict:
    """Section 8: bounds for the top-vs-bottom tercile x post contrast when tercile membership is
    misclassified (Kane-Rouse-Staiger 1999; Black-Berger-Scott 2000). With a binary regressor,
    OLS on one report is biased toward zero and IV using a second, independently mismeasured report
    is biased away from zero, so (if the two reports' errors are independent of each other and of the
    outcome, and the misclassification rates sum to less than one) the effect lies between them.
    OLS on the subsample where both reports agree tightens the side nearer zero.
    Reports: the primary measure's terciles and SML's (A7 pair), both employment-weighted."""
    from linearmodels.iv import IV2SLS
    other = c["exposure"]["oriv_pair"][1]
    t = add_terciles(d, c, other, "T_other")
    t = t[t.E_tercile.isin([1, 3]) & t[y].notna() & t.T_other.notna()].copy()
    t["T3P"] = (t.E_tercile == 3) * t.post
    t["Z3P"] = (t.T_other == 3) * t.post
    ols = tidy(fit(t, [y], treat="T3P"), "T3P")
    agree = t[((t.E_tercile == 3) & (t.T_other == 3)) | ((t.E_tercile == 1) & (t.T_other == 1))]
    ols_agree = tidy(fit(agree, [y], treat="T3P"), "T3P")
    f = fwl_weighted(t, [y, "T3P", "Z3P"])
    iv = IV2SLS(f[y], None, f[["T3P"]], f[["Z3P"]]).fit(cov_type="clustered",
                                                       clusters=f.lost_occ2010.to_numpy())
    b_iv = float(iv.params["T3P"])
    near = ols_agree["beta"] if abs(ols_agree["beta"]) > abs(ols["beta"]) else ols["beta"]
    return {"outcome": y, "ols_one_report": ols["beta"], "ols_se": ols["se"],
            "ols_agreeing_reports": ols_agree["beta"], "ols_agree_n": ols_agree["n"],
            "iv_second_report": b_iv, "iv_se": float(iv.std_errors["T3P"]),
            "first_stage_F": float(iv.first_stage.diagnostics["f.stat"].iloc[0]),
            "share_reports_agree": float(len(agree) / len(t)),
            "bounds": sorted([near, b_iv]) if np.sign(near) == np.sign(b_iv) or b_iv == 0
            else None}


# --- exploratory (A9) ------------------------------------------------------------------------------

AUTOMATION = {"T0": 0.0, "T1": 1.0, "T2": 2.0, "T3": 3.0, "T4": 4.0}


def automation_occ2010() -> pd.DataFrame:
    """Eloundou et al.'s GPT-4 automation rubric (T0-T4, rated 2023; full_labelset.tsv column
    gpt4_automation) on OCC2010: task ratings T0-T4 as 0-4, averaged within O*NET-SOC codes, then
    6-digit SOC, then OCC2010 cells by OEWS May 2021 employment through the crosswalks the exposure
    measures use (ailabor.build.exposure.to_occ2010). Cached in data/interim/p3/."""
    from ailabor.build import exposure as ex
    interim = io.paths()["interim"] / "p3"
    f = interim / "automation_occ2010.parquet"
    if f.exists():
        return pd.read_parquet(f)
    labels = pd.read_csv(io.latest_pull("eloundou_gpts") / "full_labelset.tsv", sep="\t",
                         index_col=0)
    t = labels.assign(auto=labels.gpt4_automation.map(AUTOMATION)).dropna(subset=["auto"])
    t = t.groupby("O*NET-SOC Code").auto.mean().rename("eloundou_gpt4_automation").reset_index()
    t["soc"] = t["O*NET-SOC Code"].str[:7]
    soc = t.groupby("soc", as_index=False).eloundou_gpt4_automation.mean()
    p18 = pd.read_parquet(interim / "census2018_soc_patterns.parquet")
    p10 = pd.read_parquet(interim / "census2010_soc_patterns.parquet")
    c18 = pd.read_parquet(interim / "census2018_to_occ2010.parquet").rename(
        columns={"census2018": "census"})
    c10 = pd.read_parquet(interim / "census2010_to_occ2010.parquet").rename(
        columns={"census2010": "census"})
    cells = set(pd.read_parquet(interim / "cps_occ_to_occ2010.parquet").occ2010) - {9920, 9999}
    w = ex.oews_weights(pd.read_csv(io.latest_pull("oews_2021_national")
                                    / "national_May2021_dl.csv", dtype=str, encoding="utf-8-sig"))
    out = ex.to_occ2010(soc, [(p18, c18), (p10, c10)], w, cells, "eloauto")
    out = out[["occ2010", "eloundou_gpt4_automation"]].astype({"occ2010": int})
    out.to_parquet(f)
    return out


def automation_split(d: pd.DataFrame, y: str, auto: pd.DataFrame, c: dict) -> dict:
    """A9, EXPLORATORY (not pre-specified beyond "a split by the automation rubric"): lost
    occupations above vs at or below the OEWS-employment-weighted median of the automation score
    across OCC2010 cells (fixed outside the sample, like the terciles); equation (1) with E x Post
    and E x Post x High, weights, CR3. beta_low, beta_high and their difference."""
    e = pd.read_parquet(io.paths()["interim"] / "p3" / "exposure_occ2010.parquet")
    wcol = c["exposure"]["weight"].removeprefix("exp_")
    a = auto.merge(e[["occ2010", wcol]], on="occ2010").dropna()
    a = a.sort_values("eloundou_gpt4_automation")
    cum = a[wcol].cumsum() / a[wcol].sum()
    cut = float(a.eloundou_gpt4_automation.iloc[int(np.searchsorted(cum.to_numpy(), 0.5))])
    high = d.lost_occ2010.map(a.set_index("occ2010").eloundou_gpt4_automation) > cut
    s = d[d[y].notna() & d.lost_occ2010.isin(a.occ2010)].assign(high=high.astype(int))
    s["EPxHigh"] = s.EP * s.high
    m = fit(s, [y], extra="EPxHigh")
    lo, diff = tidy(m, "EP"), tidy(m, "EPxHigh")
    L = np.zeros(len(m.coef()))
    names = list(m.coef().index)
    L[names.index("EP")] = L[names.index("EPxHigh")] = 1.0
    bh_, seh = float(L @ m.coef().to_numpy()), float(np.sqrt(L @ m._vcov @ L))
    G = clusters(m)
    t90, t95 = stats.t.ppf(0.95, G - 1), stats.t.ppf(0.975, G - 1)
    high_r = {"beta": bh_, "se": seh, "ci90": (bh_ - t90 * seh, bh_ + t90 * seh),
              "ci95": (bh_ - t95 * seh, bh_ + t95 * seh),
              "p": float(2 * stats.t.sf(abs(bh_ / seh), G - 1)), "n": int(m._N), "clusters": G}
    return {"outcome": y, "label": "exploratory (A9)", "cut_weighted_median": cut,
            "n_high": int(s.high.sum()), "n_low": int((1 - s.high).sum()),
            "beta_low": lo, "beta_high": high_r, "difference_high_minus_low": diff}


def with_bh(rows: list[dict], key: str = "p", out: str = "q_bh") -> list[dict]:
    """Benjamini-Hochberg q-values over one family (section 7), added to each row."""
    q = bh(np.array([r[key] for r in rows], dtype=float))
    return [{**r, out: float(v)} for r, v in zip(rows, q, strict=True)]


def run_all(full: pd.DataFrame, c: dict, workdir, lee_draws: int = 999) -> dict:
    """Every pre-specified estimate (sections 2-11) on a panel that carries outcome columns: the
    simulated ones in the dry run, the real ones (outcomes()) only after the freeze.

    Post-run corrections to the preregistration (2026-10-28, author-approved; docs/decisions.md):
    the three Benjamini-Hochberg families of section 7 that the frozen code did not compute
    (secondary outcomes; the 10 measures x 3 outcomes; acceleration), the Fine-Gray model and the
    upper-end censoring check, Anderson-Rubin sets for ORIV, Manski bounds for log replacement,
    DRDID on both tercile contrasts with clustered SEs, the exploratory automation split (A9),
    post-singleton cluster counts throughout, and the smaller items of METHODS.md section 17."""
    s = add_terciles(prepare(full, c), c)
    s["reemployed"] = 1.0 - s.never_reemp
    ys = list(CONFIRMATORY)
    ex = c["exposure"]
    res = {"n": len(s), "clusters": int(s.lost_occ2010.nunique()),
           "pre": int((s.post == 0).sum()), "post": int(s.post.sum())}
    res["confirmatory"] = confirmatory(s, c).to_dict("records")
    res["event_study"] = {}
    for y in ys:
        es, pre = event_study(s, y)
        res["event_study"][y] = {"coefs": es.to_dict("records"), "pretest": pre}
    res["acceleration"] = {y: acceleration(s, y) for y in ys}
    # Section 7: acceleration is one BH family over the three outcomes. Section 11 tests kappa and
    # reads it relative to lambda; q-values are given for both (question for the author).
    for term, name in (("kappa_minus_lambda", "q_bh"), ("kappa", "q_bh")):
        q = bh(np.array([res["acceleration"][y][term]["p"] for y in ys]))
        for y, v in zip(ys, q, strict=True):
            res["acceleration"][y][term][name] = float(v)
    res["placebo_date"] = {y: placebo_date(s[s[y].notna()], y, c) for y in ys}
    cols = ex["same_rubric"] + ex["other_onet"] + ex["independent"]
    bm = {y: by_measure(s[s[y].notna()], y, cols).to_dict("records") for y in ys}
    # Section 7: the exposure-measure comparison is one BH family, 10 measures x 3 outcomes.
    flat = with_bh([r for y in ys for r in bm[y]])
    res["by_measure"] = {y: flat[k * len(cols):(k + 1) * len(cols)] for k, y in enumerate(ys)}
    res["placebo_treatments"] = {y: by_measure(s[s[y].notna()], y, ex["placebo"]).to_dict("records")
                                 for y in ys}
    res["robustness"] = {y: robustness(full, s[s[y].notna()], y, c, s).to_dict("records") for y in ys}
    het = {y: heterogeneity(s, y).to_dict("records") for y in ys}
    het_all = with_bh([r for y in ys for r in het[y]], out="q_bh_across_outcomes")
    het = {y: [r for r in het_all if r["outcome"] == y] for y in ys}
    hd = []
    for y in ys:
        t = heterogeneity_differences(s, y)
        pair = t[t.difference != "joint (all groups equal)"].to_dict("records")
        hd += with_bh(pair) + t[t.difference == "joint (all groups equal)"].to_dict("records")
    hd_pairs = [r for r in hd if "q_bh" in r]
    q_all = bh(np.array([r["p"] for r in hd_pairs]))
    for r, v in zip(hd_pairs, q_all, strict=True):
        r["q_bh_across_outcomes"] = float(v)
    secondary = with_bh([{"outcome": y, **tidy(fit(s[s[y].notna()], [y]))}
                         for y in SECONDARY_OUTCOMES])
    auto = automation_occ2010()
    sec = {"balance": balance(s),
           "level_effects": pd.concat([level_effects(s, y) for y in ys]).to_dict("records"),
           "heterogeneity": het,
           "heterogeneity_differences": hd,
           "oriv": [oriv(s, y, c) for y in ys],
           "manski_log_repl": manski_bounds(s, draws=lee_draws),
           "misclassification": [misclassification_bounds(s, y, c) for y in ys],
           "duration": duration_cloglog(s),
           "duration_upper_censoring": duration_cloglog(s, censor="upper"),
           "rif_log_repl": rif_quantiles(s).to_dict("records"),
           "secondary_outcomes": secondary,
           "lee_bounds": {"log_repl": lee_bounds(s, workdir, lee_draws),
                          "weeks_reemp": lee_bounds(s, workdir, lee_draws, "weeks_reemp",
                                                    "reemployed")},
           "r_reference": r_reference(s, workdir)}
    res["secondary"] = sec
    res["exploratory"] = {"automation_split_a9": [automation_split(s, y, auto, c) for y in ys]}
    return res
