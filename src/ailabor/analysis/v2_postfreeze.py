"""Paper 3, POST-FREEZE analyses C1-C9 for manuscript v2 (author approval 2026-11-16).

Logged in docs/decisions.md (2026-11-16, "Paper 3 v2: code check ... and post-freeze analyses
C1-C9") before any of them ran. None is preregistered, none replaces a preregistered estimate and
none carries a verdict. The frozen record (findings.yaml, findings_deviation1.yaml) and the
corrections run (findings_corrected.yaml) are read, never written.

- C1 valid coefficient bounds for the missing lost wage (rho), sign of the regression weights,
  with the logical restriction (not employed -> rho = 0) kept; plus the logical-fill estimate.
- C2 cumulative incidence of re-employment (any / same occupation / different occupation) within
  13, 26 and 39 weeks (52 is a top code), losses >= 2 calendar years before the survey: absolute post-2022 change in
  the exposure gradient by equation (1), and weighted levels by tercile x period.
- C3 composition (tercile x period by loss year, wave, reason), loss-year x survey-year counts,
  and the sample flow to every outcome's estimation sample.
- C4 future-wave power projections (design-only information ratio; detection with marginal,
  any- and all-rejection probabilities under a step-down max-|t| on a normal approximation; and
  equivalence at a true zero).
- C5 binomial Monte Carlo SEs of the stored dry-run rates (calculations made 2026-11-16).
- C6 nothing to compute: the between-group estimates are in findings_corrected.yaml.
- C7 exploratory exposure x labor-market tightness (state LAUS unemployment rate).
- C8 one-subsequent-job sensitivity (DWJOBSINCE = 1 among the re-employed) for the same-occupation
  outcomes and the Fine-Gray model (R/p3_v2_postfreeze.R).
- C9 DRDID effective sample sizes and heavy-weight removal with clustered SEs (R).

Data root: the panel, interim and raw directories are read from $P3_DATA_ROOT (default: this
checkout), so a worktree without data can run against the main checkout's data; code and R scripts
always come from this checkout. Pin to two cores:
    P3_DATA_ROOT=~/ai-labor-program taskset -c 5,6 python -m ailabor.analysis.p3_v2_postfreeze
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import subprocess
import time
from importlib.metadata import version
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

from ailabor.analysis import p3_dws as a
from ailabor.utils import io

DATA_ROOT = Path(os.environ.get("P3_DATA_ROOT", str(io.ROOT))).expanduser().resolve()
OUT = io.ROOT / "papers" / "p3_worker_race" / "analysis"
FINDINGS = OUT / "postfreeze_v2.yaml"
META = OUT / "postfreeze_v2_meta.json"
RSCRIPT = "R/p3_v2_postfreeze.R"
HORIZONS = (13, 26, 39)  # 52 is the lowest weeks top code (52 = 52 or more in 2018, 2020)
SEED = 20261116
NSIM = 200_000


def use_data_root() -> None:
    """Point the data paths (not the code) at DATA_ROOT."""
    cfg = yaml.safe_load((io.ROOT / "config" / "paths.yaml").read_text())
    io.paths = lambda: {k: DATA_ROOT / v for k, v in cfg.items()}
    a.PANEL = str(DATA_ROOT / "data" / "processed" / "p3" / "dws_person.parquet")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=io.ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def plain(x):
    return json.loads(json.dumps(x, default=lambda v: v.item() if hasattr(v, "item") else str(v)))


# --- sample -------------------------------------------------------------------------------------

def real_sample() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(full panel with outcomes, primary sample with terciles and DWJOBSINCE, config)."""
    c = a.cfg()
    df = a.load(real_outcomes=True)
    wide = a.outcomes(a.prepare(df, c, "all"), a.cpi(), c)
    cols = [*a.CONFIRMATORY, "pair_topcoded", "never_reemp", "weeks_reemp", "log_repl",
            "fulltime", "same_occ", "occ_cause"]
    full = df.drop(columns=[x for x in cols if x in df]).join(wide[cols])
    s = a.add_terciles(a.prepare(full, c), c)
    extra = pd.read_parquet(a.PANEL, columns=["DWJOBSINCE", "DWJOBSINCE_special"])
    s = s.join(extra)
    s["reemployed"] = 1.0 - s.never_reemp
    return full, s, c


# --- C1 -----------------------------------------------------------------------------------------

def reg_weights(d: pd.DataFrame, fe: str = a.FE) -> np.ndarray:
    """a_i with beta_hat = sum a_i y_i for equation (1) on the rows of d (weights DWSUPPWT)."""
    t = a.fwl_weighted(d, ["EP"], fe=fe)
    x = t.EP.to_numpy() / np.sqrt(d.DWSUPPWT.to_numpy(float))  # residualized E x Post
    w = d.DWSUPPWT.to_numpy(float)
    return w * x / np.sum(w * x * x)


def coef_bound_fills(y_known: np.ndarray, unknown: np.ndarray, ai: np.ndarray
                     ) -> tuple[np.ndarray, np.ndarray]:
    """Fills of a binary outcome that minimize and maximize sum a_i y_i over y_i in {0, 1} where
    `unknown`, keeping y_known elsewhere: the sharp bounds on a fixed-design linear coefficient."""
    lo, hi = y_known.astype(float).copy(), y_known.astype(float).copy()
    lo[unknown] = (ai[unknown] < 0).astype(float)
    hi[unknown] = (ai[unknown] > 0).astype(float)
    return lo, hi


def c1_bounds(s: pd.DataFrame) -> dict:
    d = s.copy()
    ai = reg_weights(d)
    miss_emp = (d.rho.isna() & (d.employed == 1)).to_numpy()
    miss_non = (d.rho.isna() & (d.employed == 0)).to_numpy()
    base = d.rho.fillna(0.0).to_numpy()  # observed rho; not employed -> 0 (logical)
    lo, hi = coef_bound_fills(base, miss_emp, ai)
    out = {"n_missing": int(d.rho.isna().sum()), "n_missing_employed": int(miss_emp.sum()),
           "n_missing_not_employed": int(miss_non.sum()),
           "n_missing_employed_weight_positive": int((miss_emp & (ai > 0)).sum()),
           "n_missing_employed_weight_negative": int((miss_emp & (ai < 0)).sum()),
           "n_missing_employed_weight_zero": int((miss_emp & (ai == 0)).sum())}
    for name, y in (("lower", lo), ("upper", hi)):
        r = a.tidy(a.fit(d.assign(rho_b=y), ["rho_b"]))
        check = float(np.sum(ai * y))
        if abs(check - r["beta"]) > 1e-8:
            raise RuntimeError(f"C1 {name}: sum a_i y_i {check} != fit {r['beta']}")
        out[name] = {**r, "sum_a_y": check}
    out["conservative_95_region"] = (out["lower"]["ci95"][0], out["upper"]["ci95"][1])
    # the uniform fills of item 11 (deviation 1), recomputed for the record
    for name, y in (("uniform_all_low", d.rho.fillna(0.0)),
                    ("uniform_all_high", d.rho.fillna(d.employed))):
        out[name] = a.tidy(a.fit(d.assign(rho_b=y), ["rho_b"]))
    lf = d.rho.copy()
    lf[miss_non] = 0.0
    out["logical_fill"] = a.tidy(a.fit(d.assign(rho_b=lf)[lf.notna()], ["rho_b"]))
    return out


# --- C2 / C8 ------------------------------------------------------------------------------------

def incidence_outcomes(d: pd.DataFrame) -> pd.DataFrame:
    """Cumulative-incidence indicators within h weeks; losses >= 2 years before the survey."""
    t = d[d.years_since >= 2].copy()
    never = t.never_reemp == 1
    w = t.weeks_reemp
    known = never | w.notna()
    for h in HORIZONS:
        within = (~never) & (w <= h)
        for name, cond in (("any", within), ("same", within & (t.occ_cause == 1)),
                           ("different", within & (t.occ_cause == 2))):
            t[f"ci_{name}_{h}"] = cond.astype(float).where(known)
    return t


def c2_incidence(s: pd.DataFrame, label: str) -> dict:
    t = incidence_outcomes(s)
    cols = [f"ci_{k}_{h}" for h in HORIZONS for k in ("any", "same", "different")]
    est = {y: a.tidy(a.fit(t[t[y].notna()], [y])) for y in cols}
    lev = []
    for (per, ter), g in t.groupby(["post", "E_tercile"]):
        row = {"post": int(per), "tercile": int(ter), "n": len(g)}
        for y in cols:
            ok = g[y].notna()
            row[y] = float(np.average(g.loc[ok, y], weights=g.loc[ok, "DWSUPPWT"]))
        lev.append(row)
    return {"sample": label, "n": int(t[cols[0]].notna().sum()), "estimates": est, "levels": lev}


def one_job_subsample(s: pd.DataFrame) -> pd.DataFrame:
    """C8: everyone never re-employed, plus the re-employed with exactly one job since the loss."""
    one = (s.never_reemp == 0) & (s.DWJOBSINCE.astype(float) == 1)
    return s[(s.never_reemp == 1) | one].copy()


# --- C3 -----------------------------------------------------------------------------------------

def c3_composition(full: pd.DataFrame, s: pd.DataFrame, c: dict) -> dict:
    sm = c["sample"]
    years = sm["pre_years"] + sm["post_years"]
    steps = [("DWS person file", pd.Series(True, index=full.index)),
             ("displaced (DWSTAT = 1)", full.DWSTAT == sm["dwstat"]),
             ("aged 20-64", full.AGE.between(*sm["age"])),
             ("lost a wage or salary job", full.DWCLASS.isin(sm["dwclass"])),
             ("loss year 2015-2019 or 2023-2025", full.loss_year.isin(years)),
             ("lost occupation maps to OCC2010", full.lost_occ2010.notna()),
             ("primary exposure score", full[c["exposure"]["primary"]].notna())]
    keep = pd.Series(True, index=full.index)
    flow = []
    for name, cond in steps:
        keep = keep & cond.fillna(False)
        flow.append({"step": name, "n": int(keep.sum())})
    pre4 = (full.DWSTAT == sm["dwstat"]) & full.AGE.between(*sm["age"]) & full.DWCLASS.isin(sm["dwclass"])
    excl = {"loss_years_2020_2022": int((pre4 & full.loss_year.isin([2020, 2021, 2022])).sum()),
            "loss_year_unknown_or_out_of_range": int((pre4 & ~full.loss_year.isin(
                years + [2020, 2021, 2022])).sum())}
    per_outcome = {}
    for y in [*a.CONFIRMATORY, *a.SECONDARY_OUTCOMES]:
        m = a.fit(s[s[y].notna()], [y])
        per_outcome[y] = {"observed": int(s[y].notna().sum()), "n_after_singletons": int(m._N),
                          "clusters": a.clusters(m)}
    why = {"rho_missing_lost_wage": int(s.rho.isna().sum()),
           "rho_missing_lost_wage_employed": int((s.rho.isna() & (s.employed == 1)).sum()),
           "long_spell_loss_under_2_years": int((s.years_since < 2).sum()),
           "long_spell_weeks_nonresponse": int(((s.years_since >= 2) & s.long_spell.isna()).sum()),
           "log_repl_not_employed": int((s.employed == 0).sum()),
           "log_repl_employed_missing_wage": int(((s.employed == 1) & s.log_repl.isna()).sum()),
           "fulltime_employed_hours_missing": int(((s.employed == 1) & s.fulltime.isna()).sum()),
           "weeks_never_reemployed": int((s.never_reemp == 1).sum()),
           "weeks_nonresponse": int(((s.never_reemp == 0) & s.weeks_reemp.isna()).sum())}

    def shares(var: str) -> list[dict]:
        rows = []
        for (per, ter), g in s.groupby(["post", "E_tercile"]):
            wt = g.DWSUPPWT / g.DWSUPPWT.sum()
            for v, gg in g.groupby(var):
                rows.append({"post": int(per), "tercile": int(ter), var: int(v), "n": len(gg),
                             "weighted_share": float(wt[gg.index].sum())})
        return rows

    xt = pd.crosstab(s.loss_year, s.YEAR)
    return {"flow": flow, "excluded_at_loss_year_step": excl, "outcomes": per_outcome, "missing": why,
            "by_loss_year": shares("loss_year"), "by_wave": shares("YEAR"),
            "by_reason": shares("DWREAS"),
            "loss_year_by_wave": {int(k): {int(c_): int(v) for c_, v in r.items()}
                                  for k, r in xt.iterrows()},
            "jobs_since_among_reemployed": {
                str(k): int(v) for k, v in
                s[s.never_reemp == 0].DWJOBSINCE.astype(float).clip(upper=3).fillna(-1)
                .value_counts().sort_index().items()}}


# --- C4 -----------------------------------------------------------------------------------------

def fwl_xy(d: pd.DataFrame, y: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    t = a.fwl_weighted(d, [y, "EP"])
    return t.EP.to_numpy(), t[y].to_numpy(), d.lost_occ2010.to_numpy()


def info(d: pd.DataFrame) -> float:
    return float(np.sum(a.fwl_weighted(d, ["EP"]).EP.to_numpy() ** 2))


def augment(s: pd.DataFrame, k: int) -> pd.DataFrame:
    """Add k future waves, each a copy of the January 2026 wave, loss years shifted by 2 per wave."""
    base = s[s.YEAR == 2026]
    parts = [s]
    for j in range(1, k + 1):
        t = base.copy()
        t["YEAR"] = t.YEAR + 2 * j
        t["loss_year"] = t.loss_year + 2 * j
        t["post"] = 1
        t["EP"] = t.E
        t.index = [f"w{j}_{i}" for i in t.index]
        parts.append(t)
    return pd.concat(parts)


def stepdown_rw(tabs: np.ndarray, null_max: dict) -> np.ndarray:
    """Step-down max-|t| adjusted p for each draw (rows) and outcome (columns). null_max maps each
    subset of outcomes (tuple) to the sorted null distribution of max |Z| over that subset."""
    n, m = tabs.shape
    order = np.argsort(-tabs, axis=1)
    rows = np.arange(n)
    padj = np.zeros_like(tabs)
    run = np.zeros(n)
    by_mask = {sum(1 << j for j in key): arr for key, arr in null_max.items()}
    for step in range(m):
        idx = order[:, step]
        val = tabs[rows, idx]
        mask = np.zeros(n, dtype=int)
        for j in range(step, m):
            mask |= 1 << order[:, j]
        p = np.empty(n)
        for mk, arr in by_mask.items():
            sel = mask == mk
            if sel.any():
                p[sel] = 1.0 - np.searchsorted(arr, val[sel], side="left") / len(arr)
        run = np.maximum(run, p)
        padj[rows, idx] = run
    return padj


def c4_power(s: pd.DataFrame, c: dict, stored: dict) -> dict:
    ys = list(a.CONFIRMATORY)
    delta = c["outcomes"]["delta"]
    harm = {"employed": -1.0, "rho": -1.0, "long_spell": 1.0}
    se_now = {r["outcome"]: r["se"] for r in stored["confirmatory"]}
    G = {r["outcome"]: r["clusters"] for r in stored["confirmatory"]}
    # correlation of the three beta-hats from cluster-summed scores of the current fits
    psi = {}
    for y in ys:
        d = s[s[y].notna()]
        x, yy, g = fwl_xy(d, y)
        b = np.sum(x * yy) / np.sum(x * x)
        if abs(b - next(r for r in stored["confirmatory"] if r["outcome"] == y)["beta"]) > 1e-8:
            raise RuntimeError(f"C4: FWL beta for {y} does not reproduce the stored estimate")
        psi[y] = pd.Series(x * (yy - b * x) / np.sum(x * x), index=d.index).groupby(g).sum()
    P = pd.concat(psi, axis=1).fillna(0.0)
    V = P.T @ P
    R = (V / np.sqrt(np.outer(np.diag(V), np.diag(V)))).to_numpy()
    rng = np.random.default_rng(SEED)
    L = np.linalg.cholesky(R)
    z0 = rng.standard_normal((NSIM, 3)) @ L.T
    null_max = {}
    for r_ in range(1, 4):
        for comb in combinations(range(3), r_):
            null_max[comb] = np.sort(np.abs(z0[:, comb]).max(axis=1))
    z = rng.standard_normal((NSIM, 3)) @ L.T
    scen = {}
    for k, name in ((0, "now (waves through January 2026)"), (1, "+ January 2028"),
                    (2, "+ January 2028 and 2030")):
        se = {}
        for y in ys:
            d = s[s[y].notna()]
            if k:
                aug = augment(s, k)
                ratio = info(d) / info(aug[aug[y].notna()])
            else:
                ratio = 1.0
            se[y] = se_now[y] * np.sqrt(ratio)
        out = {"se": se, "info_ratio": {y: (se[y] / se_now[y]) ** 2 for y in ys}}
        crit = np.array([stats.t.ppf(0.975, G[y] - 1) for y in ys])
        t90 = np.array([stats.t.ppf(0.95, G[y] - 1) for y in ys])
        sev = np.array([se[y] for y in ys])
        dv = np.array([delta[y] for y in ys])
        for mult in (1.0, 2.0):
            mu = np.array([harm[y] * mult * delta[y] for y in ys]) / sev
            t = z + mu
            marg = (np.abs(t) > crit).mean(axis=0)
            padj = stepdown_rw(np.abs(t), null_max)
            rej = padj < 0.05
            out[f"detect_{mult:g}delta"] = {
                "marginal": dict(zip(ys, marg.tolist())),
                "marginal_rw": dict(zip(ys, rej.mean(axis=0).tolist())),
                "any_rw": float(rej.any(axis=1).mean()), "all_rw": float(rej.all(axis=1).mean()),
                "any_marginal": float((np.abs(t) > crit).any(axis=1).mean()),
                "all_marginal": float((np.abs(t) > crit).all(axis=1).mean())}
        b = z * sev  # true zero
        inside = (b - t90 * sev > -dv) & (b + t90 * sev < dv)
        out["equivalence_at_0"] = {"marginal": dict(zip(ys, inside.mean(axis=0).tolist())),
                                   "all_three": float(inside.all(axis=1).mean()),
                                   "se_needed": {y: float(delta[y] / (t90[i] + stats.norm.ppf(0.9)))
                                                 for i, y in enumerate(ys)}}
        scen[name] = out
    return {"correlation": R.tolist(), "outcomes": ys, "nsim": NSIM, "seed": SEED,
            "scenarios": scen}


# --- C5 -----------------------------------------------------------------------------------------

def c5_mcse() -> list[dict]:
    m = pd.read_csv(OUT / "dryrun" / "mc_summary.csv")
    rows = []
    for r in m.to_dict("records"):
        R = r["reps"]
        rows.append({"scenario": r["scenario"], "outcome": r["outcome"], "reps": R,
                     "cover95": r["cover95"], "mcse_cover95": float(np.sqrt(r["cover95"] * (1 - r["cover95"]) / R)),
                     "reject05": r["reject05"], "mcse_reject05": float(np.sqrt(r["reject05"] * (1 - r["reject05"]) / R)),
                     "share_no_change": r["share_no_change"],
                     "mcse_share_no_change": float(np.sqrt(r["share_no_change"] * (1 - r["share_no_change"]) / R)),
                     "bias": r["mean_beta"] - r["true"],
                     "bias_from_ratio": float(r["bias_over_mcse"] * r["sd_beta"] / np.sqrt(R)),
                     "mcse_mean": float(r["sd_beta"] / np.sqrt(R))})
    return rows


# --- C7 -----------------------------------------------------------------------------------------

def laus_state() -> pd.DataFrame:
    base = io.latest_pull("bls_p9_laus")
    rows = []
    for f in sorted(base.glob("b*_20*.json")):
        for ser in json.loads(f.read_text())["Results"]["series"]:
            sid = ser["seriesID"]
            if not (sid.startswith("LASST") and sid.endswith("03")):
                continue
            for o in ser["data"]:
                if o["period"].startswith("M") and o["period"] != "M13" and o["value"] != "-":
                    rows.append({"fips": int(sid[5:7]), "year": int(o["year"]),
                                 "month": int(o["period"][1:]), "ur": float(o["value"])})
    return pd.DataFrame(rows).drop_duplicates(["fips", "year", "month"])


def c7_tightness(s: pd.DataFrame) -> dict:
    u = laus_state()
    annual = u.groupby(["fips", "year"]).ur.mean()
    dec = u[u.month == 12].set_index(["fips", "year"]).ur
    d = s.copy()
    st = d.STATEFIP.astype(int)
    d["ur_loss"] = [annual.get((f, y), np.nan) for f, y in zip(st, d.loss_year, strict=True)]
    d["ur_survey"] = [dec.get((f, y - 1), np.nan) for f, y in zip(st, d.YEAR, strict=True)]
    out = {"n_states_matched": int(st[d.ur_loss.notna()].nunique()),
           "missing_ur_loss": int(d.ur_loss.isna().sum()),
           "missing_ur_survey": int(d.ur_survey.isna().sum())}
    for var in ("ur_loss", "ur_survey"):
        t = d[d[var].notna()].copy()
        mu = float(np.average(t[var], weights=t.DWSUPPWT))
        t["EU"] = t.E * (t[var] - mu)
        res = {"centered_at": mu, "ur_mean_pre": float(np.average(t[t.post == 0][var], weights=t[t.post == 0].DWSUPPWT)),
               "ur_mean_post": float(np.average(t[t.post == 1][var], weights=t[t.post == 1].DWSUPPWT))}
        for y in a.CONFIRMATORY:
            tt = t[t[y].notna()]
            m = a.fit(tt, [y], extra="EU")
            res[y] = {"beta": a.tidy(m, "EP"), "interaction": a.tidy(m, "EU"),
                      "beta_same_sample_without": a.tidy(a.fit(tt, [y]), "EP")}
        out[var] = res
    return out


# --- R: C8 Fine-Gray, C9 DRDID ------------------------------------------------------------------

def run_r(workdir: Path, s: pd.DataFrame) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    a.competing_risks_data(s).to_parquet(workdir / "competing_all.parquet")
    a.competing_risks_data(one_job_subsample(s)).to_parquet(workdir / "competing_onejob.parquet")
    sample = DATA_ROOT / "data" / "interim" / "p3" / "corrected" / "r" / "sample.parquet"
    r = subprocess.run(["Rscript", RSCRIPT, str(workdir / "competing_all.parquet"),
                        str(workdir / "competing_onejob.parquet"), str(sample),
                        str(workdir / "r_out.json")],
                       check=False, cwd=io.ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"R failed:\n{r.stderr[-3000:]}")
    return json.loads((workdir / "r_out.json").read_text())


def main() -> None:
    if not a.frozen():
        raise SystemExit(f"not frozen: the {a.TAG} tag is missing")
    dirty = git("status", "--porcelain", "--", "src/ailabor/analysis", RSCRIPT)
    if dirty:
        raise SystemExit(f"uncommitted changes; commit first so the run records its code:\n{dirty}")
    use_data_root()
    t0 = time.time()
    stored = yaml.safe_load((OUT / "findings_corrected.yaml").read_text())
    full, s, c = real_sample()
    if len(s) != stored["n"]:
        raise RuntimeError(f"primary sample {len(s)} != stored {stored['n']}")
    res = {"label": "post-freeze (author approval 2026-11-16; docs/decisions.md); not "
                    "preregistered; no verdicts"}
    res["C1_missing_wage_bounds"] = c1_bounds(s)
    res["C2_cumulative_incidence"] = c2_incidence(s, "primary, losses >= 2 years before survey")
    res["C3_composition"] = c3_composition(full, s, c)
    res["C4_future_power"] = c4_power(s, c, stored)
    res["C5_mc_se"] = c5_mcse()
    res["C7_tightness"] = c7_tightness(s)
    one = one_job_subsample(s)
    res["C8_one_job"] = {"n": len(one), "n_reemployed_kept": int((one.never_reemp == 0).sum()),
                         "same_occ": a.tidy(a.fit(one, ["same_occ"])),
                         "same_occ_full_sample": a.tidy(a.fit(s, ["same_occ"])),
                         "incidence": c2_incidence(one, "one job since the loss, or none")}
    rr = run_r(DATA_ROOT / "data" / "interim" / "p3" / "postfreeze_v2", s)
    res["C8_one_job"]["fine_gray"] = rr["fine_gray"]
    res["C9_drdid"] = rr["drdid"]
    res["seconds"] = round(time.time() - t0, 1)
    FINDINGS.write_text(yaml.safe_dump(plain(res), sort_keys=False, width=100))
    meta = {"run": "post-freeze C1-C9, author approval 2026-11-16", "tag": a.TAG,
            "code_commit": git("rev-parse", "HEAD"), "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
            "data_root": str(DATA_ROOT), "panel_sha256": io.sha256_file(Path(a.PANEL)),
            "packages": {p: version(p) for p in ("pyfixest", "pandas", "numpy", "scipy")},
            "cores": sorted(os.sched_getaffinity(0)),
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
            "seconds": res["seconds"]}
    META.write_text(json.dumps(meta, indent=1) + "\n")
    print(f"wrote {FINDINGS} in {res['seconds']} s")




# --- C10 (v2.1, author decision 2026-11-16): full-time re-employment with unknown hours ----------

FULLTIME_OUT = OUT / "postfreeze_v21_fulltime.yaml"


def c10_fulltime(s: pd.DataFrame) -> dict:
    d = s.copy()
    unknown = ((d.employed == 1) & d.fulltime.isna()).to_numpy()
    base = d.fulltime.fillna(0.0).to_numpy()
    ai = reg_weights(d)
    lo, hi = coef_bound_fills(base, unknown, ai)
    out = {"n_unknown_hours_employed": int(unknown.sum()), "n_employed": int((d.employed == 1).sum())}
    fills = {"all_unknown_not_full_time": np.where(unknown, 0.0, base),
             "all_unknown_full_time": np.where(unknown, 1.0, base),
             "coef_lower_bound": lo, "coef_upper_bound": hi}
    for name, y in fills.items():
        r = a.tidy(a.fit(d.assign(ft_b=y), ["ft_b"]))
        if name.startswith("coef") and abs(float(np.sum(ai * y)) - r["beta"]) > 1e-8:
            raise RuntimeError(f"C10 {name}: closed form != fit")
        out[name] = r
    out["coef_conservative_95_region"] = (out["coef_lower_bound"]["ci95"][0],
                                          out["coef_upper_bound"]["ci95"][1])
    out["frozen_as_run"] = a.tidy(a.fit(d[d.fulltime.notna()], ["fulltime"]))
    return out


def fulltime_main() -> None:
    dirty = git("status", "--porcelain", "--", "src/ailabor/analysis")
    if dirty:
        raise SystemExit(f"uncommitted changes; commit first:\n{dirty}")
    use_data_root()
    t0 = time.time()
    _, s, _ = real_sample()
    res = {"label": "post-freeze C10 (author decision 2026-11-16; docs/decisions.md); no verdict",
           "C10_fulltime": c10_fulltime(s), "code_commit": git("rev-parse", "HEAD"),
           "cores": sorted(os.sched_getaffinity(0)), "seconds": round(time.time() - t0, 1)}
    FULLTIME_OUT.write_text(yaml.safe_dump(plain(res), sort_keys=False, width=100))
    print(f"wrote {FULLTIME_OUT}")


if __name__ == "__main__":
    import sys
    fulltime_main() if sys.argv[1:] == ["fulltime"] else main()
