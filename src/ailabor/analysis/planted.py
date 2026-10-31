"""Paper 3: planted effects in the real data (rule 10.1 of docs/econometrics_standards.md).

POST-FREEZE AND SUPPLEMENTARY. Author decisions D1-D5 of 2026-10-31 (docs/decisions.md); design
fixed before any run in METHODS.md section 21 and papers/p3_worker_race/analysis/rule10_proposal.md.
Nothing here changes a frozen estimate, interval or label (rule 8.6). The frozen estimation code
(p3_dws.prepare, fit, tidy, decide; p3_run.real_sample) is called, never changed.

In draw b (rng = default_rng([20261031, 101, b])): exposure is permuted across lost occupations
(true change 0 by construction), one sign s is drawn, then one uniform per row for each outcome.
For each theta in {0, 1/2, 1, 3/2, 2} x Delta the target shift tau_i = s theta E_i Post_i is planted
into each binary outcome by Bernoulli flips calibrated to the outcome's weighted post-period mean,
and equation (1) is fitted to the three outcomes together (CR3, t(G - 1), raw p, frozen labels).

    python -m ailabor.analysis.p3_planted probe                     # draws 9000, 9001; discarded
    python -m ailabor.analysis.p3_planted run --worker K --workers N   # draws b = K mod N
    python -m ailabor.analysis.p3_planted summarize
"""
from __future__ import annotations

import argparse
import json
import os
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pandas as pd

from ailabor.utils import io

SEED = (20261031, 101)
DRAWS = 500
GRID_MULT = (0.0, 0.5, 1.0, 1.5, 2.0)
ORDER = ("employed", "rho", "long_spell")       # also the order of the uniforms in each draw
PROBE = (9000, 9001)
MIN_MEM_GB = 40
OUT = Path(os.environ.get("P3_PLANTED_DIR", io.paths()["interim"] / "p3" / "planted"))
ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "papers" / "p3_worker_race" / "analysis" / "power"

FitFn = Callable[[pd.DataFrame, list[str]], list[dict]]


# ---------------------------------------------------------------- the planting steps

def permute_exposure(d: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Shuffle the occupation-level exposure E across lost occupations; recompute EP."""
    z = d.groupby("lost_occ2010", sort=True).E.first()
    z = pd.Series(rng.permutation(z.to_numpy()), index=z.index)
    out = d.copy()
    out["E"] = out.lost_occ2010.map(z).to_numpy()
    out["EP"] = out.E * out.post
    return out


def post_mean(y: np.ndarray, w: np.ndarray, post: np.ndarray) -> float:
    """Weighted mean of a 0/1 outcome over post-period rows where it is not missing."""
    ok = (post == 1) & ~np.isnan(y)
    return float(np.average(y[ok], weights=w[ok]))


def plant(y: np.ndarray, tau: np.ndarray, u: np.ndarray, ybar: float) -> tuple[np.ndarray, float]:
    """Bernoulli flips with expected shift tau_i: a 0 becomes 1 with probability
    min(1, tau_i / (1 - ybar)) when tau_i > 0; a 1 becomes 0 with probability min(1, |tau_i| / ybar)
    when tau_i < 0. Missing values stay missing. Returns the planted outcome and the share of
    non-missing rows whose flip probability hit the cap of 1."""
    y = np.asarray(y, dtype=float)
    ok = ~np.isnan(y)
    q = np.where(tau > 0, tau / (1 - ybar), np.where(tau < 0, -tau / ybar, 0.0))
    capped = float(np.mean(q[ok] > 1)) if ok.any() else 0.0
    q = np.minimum(q, 1.0)
    up = ok & (tau > 0) & (y == 0) & (u < q)
    down = ok & (tau < 0) & (y == 1) & (u < q)
    out = y.copy()
    out[up] = 1.0
    out[down] = 0.0
    return out, capped


def realized_slope(dy: np.ndarray, ep: np.ndarray, w: np.ndarray) -> float:
    """Weighted least-squares slope of the planted change on E x Post (intercept, no FE)."""
    ok = ~np.isnan(dy)
    x = np.column_stack([np.ones(ok.sum()), ep[ok]])
    sw = np.sqrt(w[ok])
    return float(np.linalg.lstsq(x * sw[:, None], dy[ok] * sw, rcond=None)[0][1])


def draw(d: pd.DataFrame, b: int, delta: dict, fit_fn: FitFn, decide: Callable,
         outcomes=ORDER, grid=GRID_MULT, seed=SEED, weights: str = "DWSUPPWT") -> list[dict]:
    """One draw: permutation, sign, uniforms (in that order), then every grid point."""
    rng = np.random.default_rng([*seed, b])
    dp = permute_exposure(d, rng)
    s = int(rng.choice([-1, 1]))
    u = {y: rng.uniform(size=len(dp)) for y in outcomes}
    w = dp[weights].to_numpy(float)
    post = dp.post.to_numpy()
    ep = dp.EP.to_numpy(float)
    rows = []
    for m in grid:
        t0 = time.time()
        dd = dp.copy()
        meta = {}
        for y in outcomes:
            yr = dp[y].to_numpy(float)
            tau = s * m * delta[y] * ep
            yp, cap = plant(yr, tau, u[y], post_mean(yr, w, post))
            dd[y] = yp
            meta[y] = {"capped_share": cap, "realized_slope": realized_slope(yp - yr, ep, w)}
        fits = fit_fn(dd, list(outcomes))
        secs = time.time() - t0
        for y, t in zip(outcomes, fits, strict=True):
            rows.append({"draw": b, "seed": f"{seed[0]},{seed[1]},{b}", "sign": s,
                         "theta_mult": m, "outcome": y, "theta": m * delta[y],
                         "planted": s * m * delta[y], "beta": t["beta"], "se": t["se"],
                         "lo90": t["ci90"][0], "hi90": t["ci90"][1], "lo95": t["ci95"][0],
                         "hi95": t["ci95"][1], "p": t["p"], "decision": decide(t, delta[y]),
                         "n": t["n"], "clusters": t["clusters"], **meta[y], "seconds": secs})
    return rows


# ---------------------------------------------------------------- the real-data run

def frozen_fit(df: pd.DataFrame, ys: list[str]) -> list[dict]:
    from ailabor.analysis import p3_dws as a
    return [a.tidy(m) for m in a.models_list(a.fit(df, ys))]


def real_primary() -> tuple[pd.DataFrame, dict]:
    from ailabor.analysis import p3_dws as a
    from ailabor.analysis import p3_run as run
    full, c = run.real_sample()
    return a.prepare(full, c, "primary"), c


def mem_available_gb() -> float:
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) / 1024 ** 2
    return float("nan")


def run_draws(draws: list[int], out: Path = OUT, keep: bool = True) -> None:
    from ailabor.analysis import p3_dws as a
    d, c = real_primary()
    delta = c["outcomes"]["delta"]
    out.mkdir(parents=True, exist_ok=True)
    for b in draws:
        f = out / f"draw_{b:04d}.parquet"
        if keep and f.exists():
            continue
        if mem_available_gb() < MIN_MEM_GB:
            raise SystemExit(f"MemAvailable below {MIN_MEM_GB} GB; stopping before draw {b}")
        t0 = time.time()
        rows = draw(d, b, delta, frozen_fit, a.decide)
        tmp = f.with_suffix(".tmp")
        pd.DataFrame(rows).to_parquet(tmp)
        tmp.rename(f)
        print(f"draw {b}: {time.time() - t0:.1f} s, MemAvailable {mem_available_gb():.1f} GB",
              flush=True)


# ---------------------------------------------------------------- summary

def _rate(x) -> dict:
    x = np.asarray(x, dtype=bool)
    p, n = float(x.mean()), len(x)
    return {"rate": p, "mc_se": float(np.sqrt(p * (1 - p) / n)), "n": n}


def summarize_rows(m: pd.DataFrame) -> dict:
    out = {}
    for (y, mult), g in m.groupby(["outcome", "theta_mult"]):
        det = g.p < 0.05
        r = {"theta": float(g.theta.iloc[0]), "draws": len(g), "detect": _rate(det),
             "labels": {lab: _rate(g.decision == lab) for lab in
                        ("change detected", "no change of practical size", "inconclusive")},
             "median_se": float(g.se.median()),
             "capped_share_max": float(g.capped_share.max()),
             "realized_slope_mean_signed": float((g.realized_slope * g.sign).mean())}
        sb = g.beta * g.sign       # at theta = 0 this is the common-random-numbers baseline
        r["mean_signed_estimate"] = float(sb.mean())
        r["mean_signed_estimate_mc_se"] = float(sb.std(ddof=1) / np.sqrt(len(g)))
        r["median_abs_estimate"] = float(g.beta.abs().median())
        r["mean_estimate_unsigned"] = float(g.beta.mean())
        r["mean_estimate_unsigned_mc_se"] = float(g.beta.std(ddof=1) / np.sqrt(len(g)))
        if mult > 0:
            th = g.theta.iloc[0]
            r["cover95_planted"] = _rate((g.lo95 <= g.planted) & (g.planted <= g.hi95))
            dg = g[det]
            if len(dg):
                r["wrong_sign"] = _rate(np.sign(dg.beta) != dg.sign)
                r["exaggeration_median"] = float(np.median(np.abs(dg.beta) / th))
                r["exaggeration_mean"] = float(np.mean(np.abs(dg.beta) / th))
        else:
            r["cover95_zero"] = _rate((g.lo95 <= 0) & (0 <= g.hi95))
        out.setdefault(y, {})[f"{mult:g}"] = r
    return out


def summarize(out: Path = OUT) -> dict:
    files = sorted(out.glob("draw_[0-9][0-9][0-9][0-9].parquet"))
    m = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    m = m[m.draw < DRAWS]
    res = {"draws": int(m.draw.nunique()), "seed": list(SEED), "grid_mult": list(GRID_MULT),
           "detection": "raw p < 0.05 (no Romano-Wolf per draw, decision D1d)",
           "by_outcome": summarize_rows(m)}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "rule10_planted.json").write_text(json.dumps(res, indent=1) + "\n")
    rows = [{"outcome": y, "theta_pp": 100 * v["theta"], "detect": v["detect"]["rate"],
             "mc_se": v["detect"]["mc_se"], "draws": v["draws"]}
            for y, by in res["by_outcome"].items() for v in by.values()]
    pd.DataFrame(rows).round(6).to_csv(ROOT / "papers" / "p3_worker_race" / "figures" / "data"
                                       / "power_planted.csv", index=False)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["probe", "run", "summarize"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    if args.cmd == "probe":
        t0 = time.time()
        run_draws(list(PROBE), OUT / "probe", keep=False)
        print(json.dumps({"probe_draws": list(PROBE), "seconds": round(time.time() - t0, 1)}))
    elif args.cmd == "run":
        run_draws([b for b in range(DRAWS) if b % args.workers == args.worker])
    else:
        res = summarize()
        print(json.dumps({y: {k: round(v["detect"]["rate"], 3) for k, v in by.items()}
                          for y, by in res["by_outcome"].items()}))


if __name__ == "__main__":
    main()
