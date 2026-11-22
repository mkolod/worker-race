"""Paper 3 v3.4: eligible and usable counts per Table S28 cell (no estimation).

Run from the repo root: P3_DATA_ROOT=<checkout with data/> python papers/p3_worker_race/analysis/v34_counts.py
Writes papers/p3_worker_race/analysis/v34_counts.yaml.
"""
from pathlib import Path

import yaml

from ailabor.analysis import p3_v2_postfreeze as v

v.use_data_root()
_, s, _ = v.real_sample()
t = v.incidence_outcomes(s)
cells = []
for (per, ter), g in t.groupby(["post", "E_tercile"]):
    cells.append({"post": int(per), "tercile": int(ter), "eligible": len(g),
                  "usable": int(g["ci_any_26"].notna().sum())})
out = {"eligible_total": len(t), "usable_total": int(t["ci_any_26"].notna().sum()), "cells": cells}
Path(__file__).with_name("v34_counts.yaml").write_text(yaml.safe_dump(out, sort_keys=False))
print(out)
