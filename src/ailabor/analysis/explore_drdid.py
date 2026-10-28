"""Paper 3, EXPLORATORY: why do the DRDID and fixed-effects tercile contrasts differ in sign?

Author decision 2026-10-28 (docs/decisions.md, "Paper 3, author decisions on PR #67"): report the
preregistered DRDID contrasts and the equation (1) level effects as they are, and run one disclosed
exploratory check of whether the difference comes from the lost-occupation and industry-by-loss-year
adjustment that only the fixed-effects version has. Not preregistered; labelled exploratory
everywhere; it never replaces either preregistered estimate.

Design, fixed before this code was run on real outcomes:

- Sample: exactly DRDID's (R/p3_reference.R): the corrections run's R exchange file
  `data/interim/p3/corrected/r/sample.parquet`; for k in {2, 3}, terciles 1 and k; rows with the
  outcome observed; treat = 1[tercile = k]; post = 1[loss year >= 2023].
- One weighted (DWSUPPWT) regression DiD per specification, coefficient on treat x post, CR3
  clustered by lost occupation, intervals and p from t(G - 1) with G after pyfixest's singleton drop
  (as every Paper 3 estimate). Specifications, adding adjustment step by step:

  S0  no covariates            y ~ TP + treat + post
  S1  DRDID covariates         S0 + age + female + college + married (linear, as DRDID's xformla)
  S2  + lost-occupation FE     S1 with occupation FE (treat absorbed)
  S3  + industry x loss year   S1 with sector x loss-year FE (post absorbed)
  S4  + both                   S1 with occupation and sector x loss-year FE
  S5  equation (1) FE          TP with the full fixed effects of equation (1) (covariates as FE)

- Reading (descriptive, no test of the difference, no verdict): compare S1 with the stored DRDID ATT
  (the regression analogue of DRDID's adjustment) and the step from S1 to S4 with the step from S4
  to S5. The shifts are described in pp against the preregistered Δ = 3 pp as a yardstick only.

Output: papers/p3_worker_race/analysis/exploratory_drdid_fe.yaml and _meta.json (code commit,
sha256 of the input sample, package versions, run time, thread count).

Run (in tmux, logs in logs/), single-threaded on the cores you are given, e.g.:
    taskset -c 13 python -m ailabor.analysis.p3_explore_drdid
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import time
from importlib.metadata import version

import pandas as pd
import pyfixest as pf
import yaml

from ailabor.analysis import p3_dws as a
from ailabor.utils import io

OUTCOMES = ("employed", "rho", "long_spell")
CONTRASTS = (2, 3)  # tercile k vs tercile 1
COVARIATES = "AGE + female + college + married"
SPECS = {
    "S0 no covariates": ("TP + treat + post", None),
    "S1 DRDID covariates": (f"TP + treat + post + {COVARIATES}", None),
    "S2 + occupation FE": (f"TP + post + {COVARIATES}", "lost_occ2010"),
    "S3 + industry x loss-year FE": (f"TP + treat + {COVARIATES}", "sector^loss_year"),
    "S4 + both": (f"TP + {COVARIATES}", "lost_occ2010 + sector^loss_year"),
    "S5 equation (1) FE": ("TP", a.FE),
}
SAMPLE = "p3/corrected/r/sample.parquet"
OUT = io.ROOT / "papers" / "p3_worker_race" / "analysis"
FINDINGS = OUT / "exploratory_drdid_fe.yaml"
META = OUT / "exploratory_drdid_fe_meta.json"


def design(d: pd.DataFrame, k: int, y: str) -> pd.DataFrame:
    """DRDID's sample for contrast k vs 1 and outcome y, with the regression columns."""
    s = d[d.E_tercile.isin([1, k]) & d[y].notna()].copy()
    s["treat"] = (s.E_tercile == k).astype(float)
    s["post"] = s.post.astype(float)
    s["TP"] = s.treat * s.post
    s["female"] = (s.SEX == 2).astype(float)
    s["college"] = (s.EDUC >= 111).astype(float)
    s["married"] = s.married.astype(float)
    s["AGE"] = s.AGE.astype(float)
    return s


def fit_spec(s: pd.DataFrame, y: str, rhs: str, fe: str | None) -> dict:
    fml = f"{y} ~ {rhs}" + (f" | {fe}" if fe else "")
    m = pf.feols(fml, s, vcov={"CRV3": "lost_occ2010"}, weights="DWSUPPWT")
    return a.tidy(m, "TP")


def run(d: pd.DataFrame, outcomes=OUTCOMES, contrasts=CONTRASTS, specs=SPECS) -> list[dict]:
    rows = []
    for k in contrasts:
        for y in outcomes:
            s = design(d, k, y)
            for name, (rhs, fe) in specs.items():
                rows.append({"contrast": f"T{k}_vs_T1", "outcome": y, "spec": name,
                             **fit_spec(s, y, rhs, fe)})
    return rows


def stored_drdid() -> dict:
    f = yaml.safe_load((OUT / "findings_corrected.yaml").read_text())
    return f["secondary"]["r_reference"]["drdid"]


def main() -> None:
    from ailabor.analysis import p3_run as runner
    dirty = runner.git("status", "--porcelain", "--", "src/ailabor/analysis/p3_explore_drdid.py")
    if dirty:
        raise SystemExit("commit p3_explore_drdid.py first so the run records the code it ran")
    if not a.frozen():
        raise SystemExit(f"not frozen: the {a.TAG} tag is missing")
    path = io.paths()["interim"] / SAMPLE
    t0 = time.time()
    rows = run(pd.read_parquet(path))
    plain = json.loads(json.dumps({"label": "exploratory (author decision 2026-10-28); not "
                                            "preregistered", "rows": rows,
                                   "drdid_stored": stored_drdid()}, default=float))
    FINDINGS.write_text(yaml.safe_dump(plain, sort_keys=False, width=100))
    META.write_text(json.dumps({
        "code_commit": runner.git("rev-parse", "HEAD"), "sample": str(path),
        "sample_sha256": io.sha256_file(path), "threads": os.environ.get("OMP_NUM_THREADS"),
        "packages": {p: version(p) for p in ("pyfixest", "pandas", "numpy")},
        "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
        "seconds": round(time.time() - t0, 1)}, indent=1) + "\n")
    print(f"wrote {FINDINGS} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
