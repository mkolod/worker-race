"""Paper 3: power report after the freeze (rules 9 and 10.2 of docs/econometrics_standards.md).

POST-FREEZE AND SUPPLEMENTARY. Paper 3 was frozen (tag prereg-p3-v1, 2026-10-25) before rules 9
and 10 existed (2026-10-29). Nothing here changes a frozen estimate, label or design; it is a
reporting addition logged in docs/decisions.md ("Paper 3 power discussion"). No outcome is read and
no regression is fitted. Two inputs only:

- Rule 9, from the EXISTING dry-run replications (no new simulation): the per-replication files
  written by `p3_dryrun.mc` before the freeze (data/interim/p3/dryrun/mc_*.parquet; scenarios
  null, plus, minus, plus2, stress, stress_plus) and by the late -2 Delta run of 2026-10-29
  (data/interim/p3/dryrun_late/mc_minus2_4[1-5].parquet; seed 40 was the discarded probe).
- Rule 10.2, from the standard errors stored in findings_corrected.yaml (CR3 by lost occupation,
  t(G - 1)), never from the estimates: observed (post hoc) power at the point estimate is banned
  (rule 8.1) and is not computed anywhere in this module.

Closed forms (two-sided t-test of beta = 0 with standard error se and nu = G - 1 degrees of
freedom; the estimate's noncentrality is theta / se):

    power(theta) = P(T > c) + P(T < -c),  T ~ noncentral t(nu, theta / se),  c = t_{1 - alpha/2, nu}
    MDE80 = the theta at which power(theta) = 0.80 (root-finding; about (c + z_0.80) se, i.e.
            about 2.80 se at alpha = 0.05)
    P(no change of practical size | theta) = P(-Delta + c90 se < beta_hat < Delta - c90 se),
            beta_hat ~ N(theta, se^2), c90 = t_{0.95, nu}; zero when c90 se >= Delta
    type S / type M at theta (Gelman and Carlin 2014; normal, se fixed)

    python -m ailabor.analysis.p3_power     # writes papers/p3_worker_race/analysis/power/
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import optimize, stats

from ailabor.utils import io

ROOT = Path(__file__).resolve().parents[3]
ANALYSIS = ROOT / "papers" / "p3_worker_race" / "analysis"
OUT = ANALYSIS / "power"
DRY = Path(os.environ.get("P3_DRYRUN_DIR", io.paths()["interim"] / "p3" / "dryrun"))
DRY_LATE = Path(os.environ.get("P3_DRYRUN_LATE_DIR", io.paths()["interim"] / "p3" / "dryrun_late"))

DELTA = 0.03                      # preregistration section 2 (A2, kept by D1); kappa: per loss year
GRID_MULT = [0.0, 0.5, 1.0, 1.5, 2.0]
CONFIRMATORY = ("employed", "rho", "long_spell")
ALPHA_H = 0.05                    # section 2: Romano-Wolf adjusted p < 0.05, two-sided
ALPHA_BH = 0.10                   # section 7: each secondary family Benjamini-Hochberg at 10%
DF_DRY = 397                      # the dry run's t(G - 1), G = 398 (p3_dryrun.summarize)


# ---------------------------------------------------------------- closed forms (rule 10.2)

def power(theta, se: float, nu: int, alpha: float) -> np.ndarray:
    """Power of the two-sided t-test at level alpha against true effect(s) theta."""
    theta = np.atleast_1d(np.asarray(theta, dtype=float))
    c = stats.t.ppf(1 - alpha / 2, nu)
    lam = theta / se
    normal = stats.norm.sf(c - lam) + stats.norm.cdf(-c - lam)
    if nu > 1000:                                    # normal limit; nct is unstable there
        return normal
    with np.errstate(all="ignore"):
        v = stats.nct.sf(c, nu, lam) + stats.nct.cdf(-c, nu, lam)
    # scipy's nct returns NaN far in the tail (noncentrality above about 8, power > 0.9999)
    return np.where(np.isfinite(v), v, normal)


def mde(se: float, nu: int, alpha: float, target: float = 0.80) -> float:
    """Smallest |theta| detected with probability `target` (the MDE), by root-finding."""
    c = stats.t.ppf(1 - alpha / 2, nu)
    return float(optimize.brentq(lambda t: power(t, se, nu, alpha)[0] - target, 0.0,
                                 se * (c + 6)))


def mde_normal(se: float, alpha: float, target: float = 0.80) -> float:
    """The textbook approximation (z_{1-alpha/2} + z_target) se, e.g. 2.80 se at 5%."""
    return float((stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(target)) * se)


def p_no_change(theta, se: float, nu: int, delta: float = DELTA) -> np.ndarray:
    """Probability of the label 'no change of practical size' (90% interval inside (-delta,
    delta)) at true effect theta, treating se as fixed; at theta = 0 this is the equivalence
    power."""
    theta = np.atleast_1d(np.asarray(theta, dtype=float))
    half = delta - stats.t.ppf(0.95, nu) * se
    if half <= 0:
        return np.zeros_like(theta)
    return stats.norm.cdf((half - theta) / se) - stats.norm.cdf((-half - theta) / se)


def se_for_equivalence(nu: int, delta: float = DELTA, target: float = 0.80) -> float:
    """The standard error at which the equivalence label would be reached with probability
    `target` when the true effect is 0."""
    c90 = stats.t.ppf(0.95, nu)
    return float(delta / (c90 + stats.norm.ppf(0.5 + target / 2)))


def retrodesign(theta: float, se: float, alpha: float) -> dict:
    """Gelman and Carlin (2014), normal, theta > 0: power, P(wrong sign | detected) and the
    exaggeration ratio E(|estimate| | detected) / theta."""
    z = stats.norm.ppf(1 - alpha / 2)
    lam = theta / se
    p_hi, p_lo = stats.norm.sf(z - lam), stats.norm.cdf(-z - lam)
    pw = p_hi + p_lo
    e_hi = se * (lam * p_hi + stats.norm.pdf(z - lam))
    e_lo = se * (-lam * p_lo + stats.norm.pdf(-z - lam))
    return {"power": float(pw), "type_s": float(p_lo / pw), "type_m": float((e_hi + e_lo) / pw / theta)}


def achieved(se: float, clusters: int, alpha: float, m: int, delta: float | None) -> dict:
    """Rule 10.2 for one estimate: power curve over 0..2 delta and MDE80 at the frozen alpha and
    at the strictest step of its family (alpha / m; Bonferroni bounds the step-down critical
    value of Romano-Wolf and of BH from above), from se and G alone."""
    nu = int(clusters) - 1
    d = delta if delta is not None else DELTA
    out = {"se": float(se), "df": nu, "alpha": alpha, "alpha_strictest": alpha / m,
           "mde80": mde(se, nu, alpha), "mde80_strictest": mde(se, nu, alpha / m),
           "mde80_normal_approx": mde_normal(se, alpha)}
    if delta is not None:
        grid = [g * delta for g in GRID_MULT]
        out["delta"] = delta
        out["mde80_in_delta"] = out["mde80"] / delta
        out["mde80_strictest_in_delta"] = out["mde80_strictest"] / delta
        out["power_grid"] = [{"theta_in_delta": g, "power": float(power(g * d, se, nu, alpha)[0]),
                              "power_strictest": float(power(g * d, se, nu, alpha / m)[0])}
                             for g in GRID_MULT]
        out["p_no_change_grid"] = [{"theta_in_delta": g, "p": float(p_no_change(t, se, nu, d)[0])}
                                   for g, t in zip(GRID_MULT, grid, strict=True)]
        out["type_s_m"] = {f"{g}x": retrodesign(g * d, se, alpha) for g in (0.5, 1.0)}
        out["interval90_width_in_delta"] = 2 * stats.t.ppf(0.95, nu) * se / d
        out["interval95_width_in_delta"] = 2 * stats.t.ppf(0.975, nu) * se / d
    return out


# ---------------------------------------------------------------- rule 10.2 on the real SEs

def rule10(findings: Path = ANALYSIS / "findings_corrected.yaml") -> dict:
    """Achieved-precision power for H1-H3 and the four Benjamini-Hochberg secondary families,
    from each stored SE and G. Delta only where the frozen text fixes one (H1-H3: section 2;
    kappa: section 11, 'Delta per year'); no margin is added."""
    f = yaml.safe_load(findings.read_text())
    res = {"confirmatory": [], "acceleration_kappa": [], "acceleration_kappa_minus_lambda": [],
           "secondary_outcomes": [], "heterogeneity": [], "exposure_measures": []}
    for r in f["confirmatory"]:
        res["confirmatory"].append({"outcome": r["outcome"], "hypothesis": r["hypothesis"],
                                    "n": r["n"], "clusters": r["clusters"],
                                    **achieved(r["se"], r["clusters"], ALPHA_H, 3, DELTA)})
    for y in CONFIRMATORY:
        a = f["acceleration"][y]
        for key, k in (("acceleration_kappa", "kappa"),
                       ("acceleration_kappa_minus_lambda", "kappa_minus_lambda")):
            res[key].append({"outcome": y, "clusters": a[k]["clusters"],
                             **achieved(a[k]["se"], a[k]["clusters"], ALPHA_BH, 3, DELTA)})
    so = f["secondary"]["secondary_outcomes"]
    for r in so:   # no frozen margin for these outcomes
        res["secondary_outcomes"].append({"outcome": r["outcome"], "clusters": r["clusters"],
                                          **achieved(r["se"], r["clusters"], ALPHA_BH, len(so),
                                                     None)})
    for y in CONFIRMATORY:
        rows = f["secondary"]["heterogeneity"][y]
        for r in rows:   # BH per outcome over the nine groups (author decision Q2, 2026-10-28)
            res["heterogeneity"].append({"outcome": y, "group": r["group"],
                                         "clusters": r["clusters"],
                                         **achieved(r["se"], r["clusters"], ALPHA_BH, len(rows),
                                                    None)})
    m = sum(len(f["by_measure"][y]) for y in CONFIRMATORY)
    for y in CONFIRMATORY:
        for r in f["by_measure"][y]:
            res["exposure_measures"].append({"outcome": y, "measure": r["measure"],
                                             "clusters": r["clusters"],
                                             **achieved(r["se"], r["clusters"], ALPHA_BH, m,
                                                        None)})
    res["equivalence_se_needed"] = {r["outcome"]: se_for_equivalence(r["clusters"] - 1)
                                    for r in f["confirmatory"]}
    return res


# ---------------------------------------------------------------- rule 9 from stored replications

def load_replications(dry: Path = DRY, late: Path = DRY_LATE) -> pd.DataFrame:
    """The stored replications behind mc_summary.csv and minus2_late_summary.csv: employed and
    rho from the seed-11..13 and stress files, long spell (D3) from the *_long_spell files (the
    weeks outcome of the first run is dropped, as in p3_dryrun.summarize), and -2 Delta from the
    late run without the seed-40 probe."""
    parts = [pd.read_parquet(p) for p in sorted(dry.glob("mc_*.parquet"))]
    parts += [pd.read_parquet(p) for p in sorted(late.glob("mc_minus2_*.parquet"))
              if not p.stem.endswith("_40")]
    m = pd.concat(parts, ignore_index=True)
    return m[m.outcome.isin(CONFIRMATORY)].reset_index(drop=True)


def _rate(x: pd.Series) -> dict:
    p, n = float(x.mean()), len(x)
    return {"rate": p, "mc_se": float(np.sqrt(p * (1 - p) / n)), "reps": n}


def rule9(m: pd.DataFrame) -> dict:
    """Rule 9 items that the stored replications contain. Detection is raw p < 0.05, as stored
    (the dry run did not run Romano-Wolf per replication)."""
    out = {}
    for y in CONFIRMATORY:
        d = m[m.outcome == y]
        r = {"empirical": {}, "analytic_at_stored_se": {}}
        for sc, g in d.groupby("scenario"):
            true = float(g.true.iloc[0])
            det = g.p < 0.05
            row = {"true_in_delta": true / DELTA, "detect": _rate(det),
                   "labels": {lab: _rate(g.decision == lab) for lab in
                              ("change detected", "no change of practical size", "inconclusive")},
                   "cover95": _rate((g.lo95 <= true) & (true <= g.hi95)),
                   "cover90": _rate((g.lo90 <= true) & (true <= g.hi90)),
                   "median_width90_in_delta": float(np.median(g.hi90 - g.lo90) / DELTA),
                   "median_width95_in_delta": float(np.median(g.hi95 - g.lo95) / DELTA),
                   "median_se": float(g.se.median())}
            if true != 0:
                s = g[det]
                row["type_s_empirical"] = _rate(np.sign(s.beta) != np.sign(true)) if len(s) else None
                row["type_m_empirical_median"] = float(np.median(s.beta / true)) if len(s) else None
                row["type_m_empirical_mean_abs"] = (float(np.mean(np.abs(s.beta) / abs(true)))
                                                    if len(s) else None)
            r["empirical"][sc] = row
        se = d[d.scenario == "null"].se.to_numpy()
        for lab, a in (("alpha_0.05", 0.05), ("strictest_0.0167", 0.05 / 3)):
            pw = np.array([power([g * DELTA for g in GRID_MULT], s, DF_DRY, a) for s in se])
            r["analytic_at_stored_se"][lab] = {
                "power_curve": [{"theta_in_delta": g, "power": float(pw[:, j].mean()),
                                 "mc_se": float(pw[:, j].std(ddof=1) / np.sqrt(len(se)))}
                                for j, g in enumerate(GRID_MULT)],
                "mde80_median": float(np.median([mde(s, DF_DRY, a) for s in se])),
                "type_s_m": {f"{g}x": {k: float(np.mean([retrodesign(g * DELTA, s, a)[k]
                                                         for s in se]))
                                       for k in ("power", "type_s", "type_m")}
                             for g in (0.5, 1.0)}}
        r["analytic_at_stored_se"]["p_no_change_at_0"] = float(np.mean(
            [p_no_change(0.0, s, DF_DRY)[0] for s in se]))
        out[y] = r
    out["not_computable_from_stored_outputs"] = {
        "empirical power at 1/2 Delta and 3/2 Delta": "no scenario was run there; the analytic "
        "curve at the stored SEs is given instead",
        "Romano-Wolf detection per replication": "not run in the dry run; raw p < 0.05 is stored",
        "family power (rule 9.6)": "H3 (long spell) was simulated in separate replications "
        "(seeds 21-23) from H1 and H2 (seeds 11-13), so no replication holds all three; and "
        "Romano-Wolf was not run per replication",
        "stress power on the real layout (rule 9.5, second part)": "the dry run used the real "
        "layout already; rule 10.2 below gives the power at the real SEs",
        "acceleration (kappa)": "one simulated replication only (report_simulated.json)",
        "forecasts (rule 9.7)": "not applicable"}
    return out


def curves(r10: dict) -> pd.DataFrame:
    """Tidy power curves (0 to 3 Delta) for the figure: H1-H3 at the frozen per-test alpha and
    at the strictest Romano-Wolf step, from the real SEs."""
    rows = []
    th = np.linspace(0, 3 * DELTA, 121)
    for r in r10["confirmatory"]:
        for lab, a in (("per-test 5%", ALPHA_H), ("strictest step, 5%/3", ALPHA_H / 3)):
            p = power(th, r["se"], r["df"], a)
            rows += [{"outcome": r["outcome"], "level": lab, "theta_pp": 100 * t, "power": float(v)}
                     for t, v in zip(th, p, strict=True)]
    return pd.DataFrame(rows)


def figure_inputs(r10: dict, m: pd.DataFrame, out: Path) -> None:
    """Tidy CSVs for papers/p3_worker_race/analysis/figures/make_power_figure.R (presentation)."""
    out.mkdir(parents=True, exist_ok=True)
    curves(r10).round(6).to_csv(out / "power_curves.csv", index=False)
    pd.DataFrame([{"outcome": r["outcome"], "se_pp": 100 * r["se"], "df": r["df"],
                   "mde80_pp": 100 * r["mde80"], "mde80_strictest_pp": 100 * r["mde80_strictest"],
                   "mde80_in_delta": r["mde80_in_delta"]} for r in r10["confirmatory"]]
                 ).round(4).to_csv(out / "power_mde.csv", index=False)
    rows = []
    for y in CONFIRMATORY:     # the standard scenarios; +- pooled at each |true|
        d = m[(m.outcome == y) & m.scenario.isin(["null", "plus", "minus", "plus2", "minus2"])]
        for t, g in d.groupby(d.true.abs().round(6)):
            r = _rate(g.p < 0.05)
            rows.append({"outcome": y, "theta_pp": 100 * t, "detect": r["rate"],
                         "mc_se": r["mc_se"], "reps": r["reps"]})
    pd.DataFrame(rows).round(6).to_csv(out / "power_dryrun.csv", index=False)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    r10 = rule10()
    (OUT / "rule10_achieved_power.yaml").write_text(yaml.safe_dump(json.loads(json.dumps(r10, default=float)), sort_keys=False))
    m = load_replications()
    r9 = rule9(m)
    (OUT / "rule9_from_dryrun.json").write_text(json.dumps(r9, indent=1, default=float) + "\n")
    figure_inputs(r10, m, ROOT / "papers" / "p3_worker_race" / "figures" / "data")
    for r in r10["confirmatory"]:
        print(f"{r['hypothesis']} {r['outcome']}: se {100*r['se']:.2f} pp, MDE80 "
              f"{100*r['mde80']:.2f} pp ({r['mde80_in_delta']:.2f} Delta); strictest "
              f"{100*r['mde80_strictest']:.2f} pp")


if __name__ == "__main__":
    main()
