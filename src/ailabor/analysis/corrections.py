"""Paper 3: the corrections run (post-run corrections to the preregistration, 2026-10-28).

The frozen run (`p3_run`, tag prereg-p3-v1, 2026-10-25) departed from the frozen preregistration in
the ways listed in papers/p3_worker_race/analysis/METHODS.md, section 17. The author decided on
2026-10-28 to correct the analysis to the preregistration's text (docs/decisions.md). The corrected
code is p3_dws.run_all on this commit; this entry point runs it on the real outcomes and writes

- papers/p3_worker_race/analysis/findings_corrected.yaml, every estimate of the corrected run;
- papers/p3_worker_race/analysis/findings_corrected_meta.json, the code commit it ran on (it refuses
  to run with uncommitted changes in the guarded paths, so the commit identifies the code), the tag,
  the sha256 of the panel and the exposure file, package versions and the run time.

The frozen record (findings.yaml, findings_meta.json, findings_deviation1.yaml) is never written
here, and the tag is not moved. The frozen runner still refuses on this code, by design.

Run (in tmux, logs in logs/): python -m ailabor.analysis.p3_corrections
"""
from __future__ import annotations

import json
import time
from importlib.metadata import version

import yaml

from ailabor.analysis import p3_dws as a
from ailabor.analysis import p3_run as run
from ailabor.utils import io

OUT = run.OUT
FINDINGS = OUT / "findings_corrected.yaml"
META = OUT / "findings_corrected_meta.json"
GUARDED = [*run.FROZEN_PATHS, "config/samples.yaml", "config/exposure.yaml"]


def meta(t0: float) -> dict:
    exp = io.paths()["interim"] / "p3" / "exposure_occ2010.parquet"
    return {"run": "post-run corrections to the preregistration, 2026-10-28, author-approved",
            "tag": a.TAG, "tag_commit": run.git("rev-list", "-n", "1", a.TAG),
            "code_commit": run.git("rev-parse", "HEAD"),
            "branch": run.git("rev-parse", "--abbrev-ref", "HEAD"),
            "changed_since_tag": run.git("diff", "--name-only", a.TAG, "--", *GUARDED).split("\n"),
            "panel_sha256": io.sha256_file(io.ROOT / a.PANEL),
            "exposure_sha256": io.sha256_file(exp),
            "packages": {p: version(p) for p in ("pyfixest", "linearmodels", "statsmodels",
                                                 "pandas", "numpy", "scipy")},
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0))}


def main() -> None:
    if not a.frozen():
        raise SystemExit(f"not frozen: the {a.TAG} tag is missing")
    dirty = run.git("status", "--porcelain", "--", *GUARDED, "src/ailabor/analysis/p3_corrections.py")
    if dirty:
        raise SystemExit(f"uncommitted changes in guarded paths; commit first so the run records "
                         f"the code it ran:\n{dirty}")
    t0 = time.time()
    m = meta(t0)
    full, c = run.real_sample()
    res = a.run_all(full, c, io.paths()["interim"] / "p3" / "corrected" / "r")
    res["seconds"] = round(time.time() - t0, 1)
    plain = json.loads(json.dumps(res, default=str))  # numpy scalars -> plain types
    FINDINGS.write_text(yaml.safe_dump(plain, sort_keys=False, width=100))
    META.write_text(json.dumps({**m, "seconds": res["seconds"]}, indent=1) + "\n")
    print(f"wrote {FINDINGS} in {res['seconds']} s (code {m['code_commit']})")


if __name__ == "__main__":
    main()
