"""Paper 3, EXPLORATORY: describe-and-measure diagnostic of the DRDID tercile contrasts.

Author approval 2026-10-28 (docs/decisions.md): DRDID gives the opposite sign from a regression DiD
with DRDID's own covariates on the same sample (exploratory_drdid_fe.yaml). This step measures
DRDID's propensity scores, weights and components; it adds no effect estimate beyond DRDID's own
estimators and the leave-out reruns listed below, and reaches no verdict. Not preregistered.

The computation is R/p3_drdid_diagnostic.R on the exact DRDID input of the corrections run,
`data/interim/p3/corrected/r/sample.parquet`, with DRDID's covariates, weights and specification as
run in R/p3_reference.R. Before writing anything this runner checks that the diagnostic reproduces
every stored DRDID ATT, N and cluster count in findings_corrected.yaml; if one differs it stops.

Output: papers/p3_worker_race/analysis/exploratory_drdid_diagnostic.yaml and _meta.json (code
commit, sample sha256, R and DRDID versions, run time, cores); the propensity-score histograms as a
tidy CSV for the figure, papers/p3_worker_race/figures/data/exploratory_drdid_pscore.csv.

Run from the repo root on one core, single-threaded, e.g.:
    taskset -c 13 python -m ailabor.analysis.p3_drdid_diag > logs/p3_drdid_diag.log 2>&1
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import subprocess
import tempfile
import time
from pathlib import Path

import pandas as pd
import yaml

from ailabor.utils import io

SAMPLE = "p3/corrected/r/sample.parquet"
SCRIPT = "R/p3_drdid_diagnostic.R"
OUT = io.ROOT / "papers" / "p3_worker_race" / "analysis"
FINDINGS = OUT / "exploratory_drdid_diagnostic.yaml"
META = OUT / "exploratory_drdid_diagnostic_meta.json"
PSCORE_CSV = io.ROOT / "papers" / "p3_worker_race" / "figures" / "data" / "exploratory_drdid_pscore.csv"
TOL = 1e-10


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=io.ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def stored_drdid() -> dict:
    f = yaml.safe_load((OUT / "findings_corrected.yaml").read_text())
    return f["secondary"]["r_reference"]["drdid"]


def reproduction(diag: dict, stored: dict) -> dict:
    """Stored vs recomputed ATT, N and clusters per contrast and outcome; raises on a mismatch."""
    rows, bad = {}, []
    for c, by_y in stored.items():
        for y, s in by_y.items():
            d = diag[c][y]
            ok = (abs(d["att"] - s["att"]) <= TOL and d["n"] == s["n"]
                  and d["clusters"] == s["clusters"])
            rows.setdefault(c, {})[y] = {"att_stored": s["att"], "att_recomputed": d["att"],
                                         "abs_diff": abs(d["att"] - s["att"]), "reproduced": ok}
            if not ok:
                bad.append(f"{c}/{y}")
    if bad:
        raise SystemExit(f"stored DRDID ATT not reproduced for {bad}; nothing written: {rows}")
    return rows


def pscore_table(diag: dict) -> pd.DataFrame:
    out = []
    for c, by_y in diag.items():
        for y, d in by_y.items():
            for cell, h in d.pop("ps_hist").items():
                total = sum(h["weighted"])
                for lo, n, w in zip(h["lower"], h["count"], h["weighted"]):
                    out.append({"contrast": c, "outcome": y, "cell": cell, "bin_lower": lo,
                                "bin_upper": round(lo + 0.02, 10), "count": n,
                                "weighted_share": w / total})
    return pd.DataFrame(out)


def main() -> None:
    if git("status", "--porcelain"):
        raise SystemExit("uncommitted changes: commit first so the run records the code it ran")
    path = io.paths()["interim"] / SAMPLE
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "diag.json"
        subprocess.run(["Rscript", SCRIPT, str(path), str(out)], cwd=io.ROOT, check=True)
        raw = json.loads(out.read_text())
    diag = raw["diagnostic"]
    check = reproduction(diag, stored_drdid())
    ps = pscore_table(diag)
    plain = json.loads(json.dumps({
        "label": "exploratory (author decision 2026-10-28); not preregistered; describe and "
                 "measure only, no verdicts",
        "input": {"sample": SAMPLE, "covariates": "~ AGE + I(SEX == 2) + I(EDUC >= 111) + married",
                  "weights": "DWSUPPWT", "estimator_as_run": "DRDID::drdid(panel = FALSE, "
                  "estMethod = 'imp', trim.level = 0.995)"},
        "reproduction": check, "diagnostic": diag}, default=float))
    FINDINGS.write_text(yaml.safe_dump(plain, sort_keys=False, width=100))
    PSCORE_CSV.parent.mkdir(parents=True, exist_ok=True)
    ps.to_csv(PSCORE_CSV, index=False)
    META.write_text(json.dumps({
        "code_commit": git("rev-parse", "HEAD"), "sample": str(path.relative_to(io.ROOT)),
        "sample_sha256": io.sha256_file(path), "versions": raw["versions"],
        "threads": os.environ.get("OMP_NUM_THREADS"), "cpus": sorted(os.sched_getaffinity(0)),
        "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
        "seconds": round(time.time() - t0, 1)}, indent=1) + "\n")
    print(f"wrote {FINDINGS} and {PSCORE_CSV} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
