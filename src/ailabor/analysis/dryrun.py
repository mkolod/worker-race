"""Paper 3 dry run on simulated outcomes (preregistration/p3_worker_race.md, sections 12-13).

Outcomes are simulated on the real sample's covariates and exposure with a known beta; no real
outcome column is read (p3_dws.load refuses them before the freeze). The simulation's base rates
and variances are assumptions, not estimates: they only set the scale of the noise.

Commands:
  report                 run every pre-specified estimate once on simulated data (beta = 0)
  mc --scenario S        Monte Carlo replications for one scenario (null, plus, minus, plus2, perm)
  summarize              recovery, coverage and rejection rates over the MC runs; MDEs

Run the MC in tmux (logs in logs/): about 12 s per replication.
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd
from scipy import stats

from ailabor.analysis import p3_dws as a
from ailabor.utils import io

OUT = io.paths()["interim"] / "p3" / "dryrun"
REPORT = io.ROOT / "papers" / "p3_worker_race" / "analysis" / "dryrun"
# Assumed outcome scales for the simulation only (not estimated from any data).
BASE = {"employed": 0.65, "rho": 0.35, "long_spell": 0.30}
NOISE = {"occ": {"employed": 0.05, "rho": 0.05, "long_spell": 0.05},
         "cell": {"employed": 0.03, "rho": 0.03, "long_spell": 0.03}}
# Upper bound on a binary outcome's sd, for conservative MDEs.
SD_MAX = {"employed": 0.5, "rho": 0.5, "long_spell": 0.5}
SCENARIOS = {"null": 0.0, "plus": 1.0, "minus": -1.0, "plus2": 2.0, "perm": 0.0,
             "stress": 0.0, "stress_plus": 1.0}
# Stress scenarios add shocks the fixed effects do not absorb: occupation x post (sd 0.05) and
# occupation x loss year (sd 0.03), i.e. dependence within clusters across periods.
STRESS = {"occ_post": 0.05, "occ_year": 0.03}


def simulate(d: pd.DataFrame, mult: float, delta: dict, rng: np.random.Generator,
             permute: bool = False, stress: bool = False) -> pd.DataFrame:
    """Outcomes with beta = mult * delta[y] on E x Post, occupation and sector-year effects.

    permute: exposure is shuffled across occupations before estimation (the truth uses the real
    exposure with beta = 0), so tests should reject at about the nominal rate.
    """
    d = d.copy()
    occs = d.lost_occ2010.unique()
    cells = (d.sector + "_" + d.loss_year.astype(str)).unique()
    cell = d.sector + "_" + d.loss_year.astype(str)
    for y in a.CONFIRMATORY:
        u = pd.Series(rng.normal(0, NOISE["occ"][y], len(occs)), index=occs)
        v = pd.Series(rng.normal(0, NOISE["cell"][y], len(cells)), index=cells)
        mu = BASE[y] + mult * delta[y] * d.EP + d.lost_occ2010.map(u) + cell.map(v)
        if stress:
            op = d.lost_occ2010.astype(str) + "_" + d.post.astype(str)
            oy = d.lost_occ2010.astype(str) + "_" + d.loss_year.astype(str)
            mu = mu + op.map(pd.Series(rng.normal(0, STRESS["occ_post"], op.nunique()),
                                       index=op.unique()))
            mu = mu + oy.map(pd.Series(rng.normal(0, STRESS["occ_year"], oy.nunique()),
                                       index=oy.unique()))
        d[y] = (rng.uniform(size=len(d)) < mu.clip(0.01, 0.99)).astype(float)
    if permute:
        z = d.groupby("lost_occ2010").E.first()
        z = pd.Series(rng.permutation(z.values), index=z.index)
        d["E"] = d.lost_occ2010.map(z)
        d["EP"] = d.E * d.post
    d.loc[d.DWWEEKL.isna(), "rho"] = np.nan  # rho needs the pre-shock wage (section 4.2)
    d.loc[d.years_since < 2, "long_spell"] = np.nan  # H3 uses losses >= 2 years before survey
    # Secondary outcomes (assumed scales): spells, log replacement, full time, same occupation.
    reemp = (d.employed == 1) | (rng.uniform(size=len(d)) < 0.3)
    d["never_reemp"] = (~reemp).astype(float)
    d["weeks_reemp"] = np.where(reemp, np.minimum(rng.exponential(18, len(d)), 60), np.nan)
    d["log_repl"] = np.where(d.employed == 1, rng.normal(-0.05, 0.4, len(d)), np.nan)
    d["fulltime"] = ((d.employed == 1) & (rng.uniform(size=len(d)) < 0.8)).astype(float)
    d["same_occ"] = ((d.employed == 1) & (rng.uniform(size=len(d)) < 0.4)).astype(float)
    # Earnings pairs at the cap (robustness 7): only the lost side is known before the freeze.
    d["pair_topcoded"] = (d.DWWEEKL >= 2884.61).fillna(False).astype(bool)
    return d


def report(seed: int = 1) -> None:
    c = a.cfg()
    df = a.load()
    rng = np.random.default_rng(seed)
    # Simulate once on every row any specification uses (beta = 0), then build samples from it.
    wide = simulate(a.prepare(df, c, "all"), 0.0, c["outcomes"]["delta"], rng)
    sim = df.join(wide[[*a.CONFIRMATORY, "pair_topcoded", "never_reemp", "weeks_reemp", "log_repl",
                        "fulltime", "same_occ"]])
    s = a.add_terciles(a.prepare(sim, c), c)
    t0 = time.time()
    res = {"seed": seed, "n": len(s), "clusters": int(s.lost_occ2010.nunique()),
           "pre": int((s.post == 0).sum()), "post": int(s.post.sum())}
    res["confirmatory"] = a.confirmatory(s, c).to_dict("records")
    es, pre = a.event_study(s, "employed")
    res["event_study_employed"] = {"coefs": es.to_dict("records"), "pretest": pre}
    res["acceleration"] = {y: a.acceleration(s, y) for y in a.CONFIRMATORY}
    res["placebo_date_employed"] = a.placebo_date(s, "employed", c)
    ex = c["exposure"]
    cols = ex["same_rubric"] + ex["other_onet"] + ex["independent"]
    res["by_measure_employed"] = a.by_measure(s, "employed", cols).to_dict("records")
    res["placebo_treatments_employed"] = a.by_measure(s, "employed", ex["placebo"]).to_dict("records")
    res["robustness_rho"] = a.robustness(sim, s, "rho", c).to_dict("records")
    sec = {}
    sec["balance"] = a.balance(s).to_dict("records")
    sec["level_effects"] = pd.concat([a.level_effects(s, y) for y in a.CONFIRMATORY]).to_dict("records")
    sec["heterogeneity_employed"] = a.heterogeneity(s, "employed").to_dict("records")
    sec["oriv"] = [a.oriv(s, y, c) for y in a.CONFIRMATORY]
    sec["manski_rho"] = a.manski_rho(s)
    sec["duration"] = a.duration_cloglog(s)
    sec["rif_log_repl"] = a.rif_quantiles(s).to_dict("records")
    sec["secondary_outcomes"] = [{"outcome": y, **a.tidy(a.fit(s[s[y].notna()], [y]))}
                                 for y in ("log_repl", "fulltime", "same_occ", "weeks_reemp")]
    sec["lee_bounds"] = a.lee_bounds(s, io.paths()["interim"] / "p3" / "dryrun" / "r", draws=199)
    sec["r_reference"] = a.r_reference(s, io.paths()["interim"] / "p3" / "dryrun" / "r")
    res["secondary"] = sec
    res["seconds"] = round(time.time() - t0, 1)
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "report_simulated.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(json.dumps({k: res[k] for k in ("n", "clusters", "pre", "post", "seconds")}))
    print(pd.DataFrame(res["confirmatory"])[["outcome", "beta", "se", "p", "p_rw", "decision"]])
    print("pretest", pre)
    for y, r in res["acceleration"].items():
        print(f"acceleration {y}: kappa {r['kappa']['beta']:.4f} (se {r['kappa']['se']:.4f}), "
              f"kappa-lambda {r['kappa_minus_lambda']['beta']:.4f} (se {r['kappa_minus_lambda']['se']:.4f})")
    print(pd.DataFrame(res["robustness_rho"])[["check", "beta", "se", "n"]].to_string())


def mc(scenario: str, reps: int, seed: int, outcomes: list[str] | None = None) -> None:
    c = a.cfg()
    d = a.prepare(a.load(), c)
    delta = c["outcomes"]["delta"]
    rng = np.random.default_rng(seed)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    tag = "" if outcomes is None else "_" + "_".join(outcomes)
    for r in range(reps):
        s = simulate(d, SCENARIOS[scenario], delta, rng, permute=scenario == "perm",
                     stress=scenario.startswith("stress"))
        ys = outcomes or list(a.CONFIRMATORY)
        for y, m in zip(ys, a.models_list(a.fit(s, ys)), strict=True):
            t = a.tidy(m)
            rows.append({"scenario": scenario, "rep": r, "outcome": y,
                         "true": SCENARIOS[scenario] * delta[y], "beta": t["beta"], "se": t["se"],
                         "lo95": t["ci95"][0], "hi95": t["ci95"][1], "lo90": t["ci90"][0],
                         "hi90": t["ci90"][1], "p": t["p"],
                         "decision": a.decide(t, delta[y])})
        if (r + 1) % 25 == 0:
            pd.DataFrame(rows).to_parquet(OUT / f"mc_{scenario}_{seed}{tag}.parquet")
            print(f"{scenario} seed {seed}: {r + 1}/{reps}", flush=True)
    pd.DataFrame(rows).to_parquet(OUT / f"mc_{scenario}_{seed}{tag}.parquet")


def summarize() -> None:
    m = pd.concat([pd.read_parquet(f) for f in sorted(OUT.glob("mc_*.parquet"))])
    m = m[m.outcome.isin(list(a.CONFIRMATORY))]  # drop outcomes no longer pre-registered
    g = m.groupby(["scenario", "outcome"])
    s = pd.DataFrame({
        "reps": g.size(), "true": g.true.first(), "mean_beta": g.beta.mean(),
        "bias_over_mcse": g.apply(lambda x: (x.beta.mean() - x.true.iloc[0])
                                  / (x.beta.std() / np.sqrt(len(x))), include_groups=False),
        "sd_beta": g.beta.std(), "mean_se": g.se.mean(),
        "cover95": g.apply(lambda x: ((x.lo95 <= x.true) & (x.true <= x.hi95)).mean(),
                           include_groups=False),
        "reject05": g.apply(lambda x: (x.p < 0.05).mean(), include_groups=False),
        "share_no_change": g.apply(lambda x: (x.decision == "no change of practical size").mean(),
                                   include_groups=False)})
    null = m[m.scenario == "null"].groupby("outcome")
    G = 398  # clusters in the primary sample
    k = stats.t.ppf(0.975, G - 1) + stats.t.ppf(0.80, G - 1)
    sim_sd = {y: np.sqrt(BASE[y] * (1 - BASE[y])) for y in BASE}
    mde = pd.DataFrame({"mean_se_sim": null.se.mean(), "mde_sim": k * null.se.mean()})
    mde["sd_sim"] = pd.Series(sim_sd)
    mde["sd_max"] = pd.Series(SD_MAX)
    mde["mde_at_sd_max"] = mde.mde_sim * mde.sd_max / mde.sd_sim
    REPORT.mkdir(parents=True, exist_ok=True)
    s.round(4).to_csv(REPORT / "mc_summary.csv")
    mde.round(4).to_csv(REPORT / "mde.csv")
    print(s.round(3).to_string())
    print(mde.round(3).to_string())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["report", "mc", "summarize"])
    ap.add_argument("--scenario", choices=list(SCENARIOS), default="null")
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--outcomes", nargs="*", help="subset of the confirmatory outcomes")
    args = ap.parse_args()
    if args.cmd == "report":
        report(args.seed)
    elif args.cmd == "mc":
        mc(args.scenario, args.reps, args.seed, args.outcomes or None)
    else:
        summarize()


if __name__ == "__main__":
    main()
