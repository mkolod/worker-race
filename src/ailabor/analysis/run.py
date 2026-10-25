"""Paper 3: the pre-registered analysis on the REAL outcomes (preregistration/p3_worker_race.md).

Refuses to run until the pre-registration is frozen (git tag prereg-p3-v1) and the working tree's
analysis code matches the tagged commit. Writes papers/p3_worker_race/analysis/findings.yaml (every
pre-specified estimate, whatever its sign; section 14) and findings_meta.json (tag, commits, time).

Run (in tmux, logs in logs/): python -m ailabor.analysis.p3_run
"""
from __future__ import annotations

import json
import subprocess
import time

import yaml

from ailabor.analysis import p3_dws as a
from ailabor.utils import io

OUT = io.ROOT / "papers" / "p3_worker_race" / "analysis"
FROZEN_PATHS = ["src/ailabor/analysis", "R/p3_reference.R", "R/p3_leebounds.R",
                "config/p3_prereg.yaml", "preregistration/p3_worker_race.md"]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=io.ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def main() -> None:
    if not a.frozen():
        raise SystemExit(f"not frozen: create the {a.TAG} tag first (preregistration section 0)")
    changed = git("diff", "--name-only", a.TAG, "--", *FROZEN_PATHS)
    if changed:
        raise SystemExit(f"analysis code differs from {a.TAG}; log a deviation first:\n{changed}")
    c = a.cfg()
    df = a.load(real_outcomes=True)
    wide = a.outcomes(a.prepare(df, c, "all"), a.cpi(), c)
    cols = [*a.CONFIRMATORY, "pair_topcoded", "never_reemp", "weeks_reemp", "log_repl",
            "fulltime", "same_occ"]
    full = df.drop(columns=[x for x in cols if x in df]).join(wide[cols])
    t0 = time.time()
    res = a.run_all(full, c, io.paths()["interim"] / "p3" / "real" / "r")
    res["seconds"] = round(time.time() - t0, 1)
    plain = json.loads(json.dumps(res, default=str))  # numpy scalars -> plain types
    (OUT / "findings.yaml").write_text(yaml.safe_dump(plain, sort_keys=False, width=100))
    meta = {"tag": a.TAG, "tag_commit": git("rev-list", "-n", "1", a.TAG),
            "head": git("rev-parse", "HEAD"), "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                                         time.gmtime())}
    (OUT / "findings_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(f"wrote {OUT / 'findings.yaml'} in {res['seconds']} s")


if __name__ == "__main__":
    main()
