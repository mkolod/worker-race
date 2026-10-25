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
OUTCOMES = ["EMPSTAT", "DWWEEKC", "DWWKSUN", "DWHRSWKC", "OCC2010"]

COVARIATE_FE = ["age_bin", "sex", "eth", "educ_g", "married", "tenure_bin", "ft_lost"]
FE = "lost_occ2010 + sector^loss_year + years_since + STATEFIP + " + " + ".join(COVARIATE_FE)
CONFIRMATORY = {"employed": "H1", "rho": "H2", "weeks": "H3"}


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
    d = d.copy()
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
    d = d.copy()
    d["EP_trend"] = d.EP * (d.loss_year - 2024)
    d["Epre_trend"] = d.E * (1 - d.post) * (d.loss_year - 2017)
    d["E_ys2"], d["E_ys3"] = d.E * (d.years_since == 2), d.E * (d.years_since == 3)
    m = fit(d, [y], extra="EP_trend + Epre_trend + E_ys2 + E_ys3")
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
