"""Paper 3: the pre-registered analysis on the REAL outcomes (preregistration/p3_worker_race.md).

Refuses to run until the pre-registration is frozen (git tag prereg-p3-v1) and the working tree's
analysis code matches the tagged commit. Writes papers/p3_worker_race/analysis/findings.yaml (every
pre-specified estimate, whatever its sign; section 14) and findings_meta.json (tag, commits, time).

Run (in tmux, logs in logs/): python -m ailabor.analysis.p3_run
The post-run corrections of 2026-10-28 have their own entry point, ailabor.analysis.p3_corrections,
which leaves findings.yaml as it was.
Logged deviations run on their own and write findings_deviation<k>.yaml, leaving the frozen run's
findings.yaml as it was: python -m ailabor.analysis.p3_run --deviation 1
"""
from __future__ import annotations

import json
import subprocess
import sys
import time

import pandas as pd
import yaml

from ailabor.analysis import p3_dws as a
from ailabor.utils import io

OUT = io.ROOT / "papers" / "p3_worker_race" / "analysis"
# Guarded paths: the frozen list plus the build side (post-run correction 2026-10-28, METHODS.md
# section 17 item 16): the panel builder, the ingest code and the DWS coding config.
FROZEN_PATHS = ["src/ailabor/analysis", "R/p3_reference.R", "R/p3_leebounds.R",
                "R/p3_corrections.R", "config/p3_prereg.yaml", "preregistration/p3_worker_race.md",
                "src/ailabor/build", "src/ailabor/ingest", "config/dws_coding.yaml"]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=io.ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def real_sample() -> tuple[pd.DataFrame, dict]:
    c = a.cfg()
    df = a.load(real_outcomes=True)
    wide = a.outcomes(a.prepare(df, c, "all"), a.cpi(), c)
    cols = [*a.CONFIRMATORY, "pair_topcoded", "never_reemp", "weeks_reemp", "log_repl",
            "fulltime", "same_occ", "occ_cause"]
    return df.drop(columns=[x for x in cols if x in df]).join(wide[cols]), c


def meta() -> dict:
    return {"tag": a.TAG, "tag_commit": git("rev-list", "-n", "1", a.TAG),
            "head": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain", "--",
                                                                *FROZEN_PATHS)),
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def deviation1() -> None:
    """Deviation 1 (docs/decisions.md, 2026-10-25): robustness check 11 on the whole sample."""
    full, c = real_sample()
    s = a.add_terciles(a.prepare(full, c, "primary"), c)
    r = a.robustness(full, s[s.rho.notna()], "rho", c, s)
    r = r[r.check.str.startswith("11")]
    out = {"deviation": 1, "robustness_rho_item11": r.to_dict("records"), "meta": meta()}
    plain = json.loads(json.dumps(out, default=str))
    (OUT / "findings_deviation1.yaml").write_text(yaml.safe_dump(plain, sort_keys=False, width=100))
    print(yaml.safe_dump(plain, sort_keys=False, width=100))


def main() -> None:
    if not a.frozen():
        raise SystemExit(f"not frozen: create the {a.TAG} tag first (preregistration section 0)")
    if sys.argv[1:] == ["--deviation", "1"]:
        return deviation1()
    changed = git("diff", "--name-only", a.TAG, "--", *FROZEN_PATHS)
    if changed:
        raise SystemExit(f"analysis code differs from {a.TAG}; log a deviation first:\n{changed}")
    full, c = real_sample()
    t0 = time.time()
    res = a.run_all(full, c, io.paths()["interim"] / "p3" / "real" / "r")
    res["seconds"] = round(time.time() - t0, 1)
    plain = json.loads(json.dumps(res, default=str))  # numpy scalars -> plain types
    (OUT / "findings.yaml").write_text(yaml.safe_dump(plain, sort_keys=False, width=100))
    (OUT / "findings_meta.json").write_text(json.dumps(meta(), indent=1) + "\n")
    print(f"wrote {OUT / 'findings.yaml'} in {res['seconds']} s")


if __name__ == "__main__":
    main()
