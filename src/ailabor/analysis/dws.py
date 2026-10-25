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
    rho[d.DWWEEKL.isna() | ((d.employed == 1) & d.DWWEEKC.isna())] = np.nan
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


def tidy(model, term: str = "EP") -> dict:
    """beta, CR SE, 90/95% CIs with t(G-1) critical values, p, N, clusters."""
    b, se = float(model.coef()[term]), float(model.se()[term])
    G = int(model._data["lost_occ2010"].nunique())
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
    for y, m in zip(CONFIRMATORY, ms, strict=True):
        rows.append({"outcome": y, "hypothesis": CONFIRMATORY[y], **tidy(m)})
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
    G = int(d.lost_occ2010.nunique())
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
    G = int(d.lost_occ2010.nunique())
    return {"kappa": tidy(m, "EP_trend"), "lambda": tidy(m, "Epre_trend"),
            "kappa_minus_lambda": {"beta": diff, "se": se_diff,
                                   "p": float(2 * stats.t.sf(abs(diff / se_diff), G - 1))}}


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


def robustness(df: pd.DataFrame, d: pd.DataFrame, y: str, c: dict) -> pd.DataFrame:
    """Section 10, items 1-10."""
    out = {}
    cv = add_terciles(prepare(df, c, "covid"), c)
    cv["EC"] = cv.E * cv.loss_year.isin(c["sample"]["covid_years"])
    out["1 covid years in"] = tidy(fit(cv, [y], extra="EC"))
    out["2 2022 in pre"] = tidy(fit(prepare(df, c, "y2022_pre"), [y]))
    out["3 no tech"] = tidy(fit(d[d.tech == 0], [y]))
    out["4 detailed industry x post"] = tidy(fit(d.assign(ind=d.DWIND1990.astype(int)), [y],
                                                 fe=FE.replace("sector^loss_year",
                                                               "ind^post + loss_year")))
    e = d.copy()
    e["E_ys2"], e["E_ys3"] = e.E * (e.years_since == 2), e.E * (e.years_since == 3)
    out["5 E x years since"] = tidy(fit(e, [y], extra="E_ys2 + E_ys3"))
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
        b = d.assign(rho_lo=d.rho.fillna(0.0), rho_hi=d.rho.fillna(d.employed))
        out["11 missing wage, lower bound"] = tidy(fit(b, ["rho_lo"]))
        out["11 missing wage, upper bound"] = tidy(fit(b, ["rho_hi"]))
    return pd.DataFrame([{"check": k, **v} for k, v in out.items()])


def add_terciles(d: pd.DataFrame, c: dict) -> pd.DataFrame:
    """Exposure terciles from the employment-weighted cell distribution (fixed outside the sample)."""
    e = pd.read_parquet(io.paths()["interim"] / "p3" / "exposure_occ2010.parquet")
    col, w = c["exposure"]["primary"].removeprefix("exp_"), c["exposure"]["weight"].removeprefix("exp_")
    ok = e[col].notna() & e[w].notna()
    order = np.argsort(e.loc[ok, col].values)
    cum = np.cumsum(e.loc[ok, w].values[order]) / e.loc[ok, w].sum()
    vals = e.loc[ok, col].values[order]
    cuts = [vals[np.searchsorted(cum, q)] for q in (1 / 3, 2 / 3)]
    d = d.copy()
    raw = d[c["exposure"]["primary"]]
    d["E_tercile"] = 1 + (raw > cuts[0]).astype(int) + (raw > cuts[1]).astype(int)
    return d


# --- secondary analyses (sections 5, 8, 11) ------------------------------------------------------

BALANCE = {"age": "AGE", "female": "SEX", "college": "EDUC", "married": "MARST",
           "tenure": "DWYEARS", "fulltime_lost": "DWFULLTIME", "lost_wage_missing": "DWWEEKL"}


def balance(d: pd.DataFrame) -> pd.DataFrame:
    """Section 5: pre-determined covariates regressed on E x Post with the design's FE (without the
    covariate FE). A non-zero coefficient means the composition of displaced workers by exposure
    changed after 2022."""
    b = d.assign(age=d.AGE.astype(float), female=(d.SEX == 2).astype(float),
                 college=(d.EDUC >= 111).astype(float), married=d.married.astype(float),
                 tenure=d.DWYEARS.astype(float), fulltime_lost=(d.DWFULLTIME == 2).astype(float),
                 lost_wage_missing=d.DWWEEKL.isna().astype(float))
    fe = "lost_occ2010 + sector^loss_year + years_since + STATEFIP"
    rows = []
    for name in BALANCE:
        s = b[b[name].notna()]
        rows.append({"covariate": name, **tidy(fit(s, [name], fe=fe))})
    return pd.DataFrame(rows)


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
    r = np.corrcoef(s.XA, s.XB)[0, 1]
    ols_a = tidy(fit(s.assign(EP=s.XA), [y]))
    ols_b = tidy(fit(s.assign(EP=s.XB), [y]))
    return {"outcome": y, "oriv_beta": float(iv.params["X"]), "oriv_se": float(iv.std_errors["X"]),
            "liml_beta": float(liml.params["X"]), "liml_se": float(liml.std_errors["X"]),
            "first_stage_F": float(iv.first_stage.diagnostics["f.stat"].iloc[0]),
            "corr_measures": float(r), "ols_a": ols_a["beta"], "ols_b": ols_b["beta"],
            "reliability_a_implied": float(ols_a["beta"] / iv.params["X"]) if iv.params["X"] else None}


def manski_rho(d: pd.DataFrame) -> dict:
    """Worst/best-case bounds on the share keeping pace where rho is missing, by tercile x period."""
    g = d.groupby(["E_tercile", "post"])
    lo = g.apply(lambda x: x.rho.fillna(0).mean(), include_groups=False)
    hi = g.apply(lambda x: x.rho.fillna(1).mean(), include_groups=False)
    return pd.DataFrame({"lower": lo, "upper": hi}).reset_index().to_dict("records")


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
    """Run R/p3_reference.R (fixest cross-check, HonestDiD, DRDID) on the analysis sample."""
    import json
    workdir.mkdir(parents=True, exist_ok=True)
    cols = ["lost_occ2010", "sector", "loss_year", "years_since", "STATEFIP", *COVARIATE_FE,
            "EP", "E_tercile", "post", "DWSUPPWT", "AGE", "SEX", "EDUC", *CONFIRMATORY]
    d[cols].to_parquet(workdir / "sample.parquet")
    pp = person_period(d)
    pp[["exit", "interval", "EP", "E", "sector", "loss_year", "years_since", "lost_occ2010",
        "DWSUPPWT"]].to_parquet(workdir / "person_period.parquet")
    es = {"outcomes": list(CONFIRMATORY),
          "event_study": {y: event_study_vcov(d, y) for y in CONFIRMATORY}}
    (workdir / "event_study.json").write_text(json.dumps(es, default=int))
    r = subprocess.run(["Rscript", "R/p3_reference.R", str(workdir / "sample.parquet"),
                        str(workdir / "event_study.json"), str(workdir / "r_out.json")],
                       check=False, cwd=io.ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"R reference failed:\n{r.stderr[-3000:]}")
    return json.loads((workdir / "r_out.json").read_text())


def person_period(d: pd.DataFrame, width: int = 4, horizon: int = 52) -> pd.DataFrame:
    """Section 11 duration data: one row per person and 4-week interval until re-employment or
    censoring. Re-employed after w weeks: event in interval floor(w / width) (w >= horizon is
    censored at the horizon). Not re-employed since the loss: censored at the lower bound of the time
    since the loss (loss in December of the loss year, survey in January: (years_since - 1) * 52 + 2
    weeks), capped at the horizon. Needs columns weeks_reemp, never_reemp."""
    k_max = horizon // width
    rows = []
    for i, r in d[["weeks_reemp", "never_reemp", "years_since"]].iterrows():
        if r.never_reemp == 1:
            last, event = min(((r.years_since - 1) * 52 + 2) // width, k_max), 0
        elif pd.notna(r.weeks_reemp):
            w = r.weeks_reemp
            last, event = (min(int(w // width), k_max - 1), 1) if w < horizon else (k_max, 0)
        else:
            continue
        for k in range(int(last) + (1 if event else 0)):
            rows.append((i, k, int(event and k == last)))
    pp = pd.DataFrame(rows, columns=["row", "interval", "exit"]).set_index("row")
    return pp.join(d, how="left")


def duration_cloglog(d: pd.DataFrame) -> dict:
    """Grouped-duration hazard of re-employment: cloglog GLM with interval dummies, E x Post, E,
    and sector, loss-year and years-since dummies; SEs clustered by lost occupation. Occupation
    dummies and sector x loss-year cells are not used: cells with no exit in the window send their
    coefficients to infinity (separation; 2 of 120 sector x loss-year cells in the dry run). The occupation enters as a frailty (random effect) in the R lme4
    reference (R/p3_reference.R)."""
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    pp = person_period(d)
    m = smf.glm("exit ~ EP + E + C(interval) + C(sector) + C(loss_year) + C(years_since)",
                data=pp, family=sm.families.Binomial(sm.families.links.CLogLog()),
                freq_weights=pp.DWSUPPWT / pp.DWSUPPWT.mean())
    r = m.fit(cov_type="cluster", cov_kwds={"groups": pp.lost_occ2010.to_numpy()})
    return {"coef_EP": float(r.params["EP"]), "se": float(r.bse["EP"]),
            "hazard_ratio": float(np.exp(r.params["EP"])), "person_periods": len(pp),
            "people": int(pp.index.nunique())}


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


def lee_bounds(d: pd.DataFrame, workdir, draws: int = 999) -> dict:
    """Section 11: Lee-type bounds on log replacement for top vs bottom exposure tercile, by period,
    with selection = employed and cells age (20-34/35-54/55-64) x college (R/p3_leebounds.R)."""
    import json
    workdir.mkdir(parents=True, exist_ok=True)
    t = d[d.E_tercile.isin([1, 3])]
    age3 = pd.cut(t.AGE, [20, 35, 55, 65], right=False).astype(str)
    lee = pd.DataFrame({"post": t.post, "treat": (t.E_tercile == 3).astype(int),
                        "selection": t.employed.astype(int), "outcome": t.log_repl.fillna(0.0),
                        "weights": t.DWSUPPWT.astype(float),
                        "cell": age3 + "_" + (t.EDUC >= 111).astype(int).astype(str),
                        "occ": t.lost_occ2010.astype(int)})
    lee = lee[~((lee.selection == 1) & t.log_repl.isna())]  # employed without earnings: dropped
    lee.to_parquet(workdir / "lee.parquet")
    r = subprocess.run(["Rscript", "R/p3_leebounds.R", str(workdir / "lee.parquet"),
                        str(workdir / "lee_out.json"), str(draws)],
                       check=False, cwd=io.ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"Lee bounds failed:\n{r.stderr[-3000:]}")
    return json.loads((workdir / "lee_out.json").read_text())
