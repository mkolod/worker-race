"""Lee-type bounds wrapper (R/p3_leebounds.R) on simulated data with a known effect.

With selection independent of treatment, Lee bounds collapse to the true effect on the selected;
with treatment raising selection, they widen around it. Needs R and the downloaded Semenova code.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(
    os.environ.get("CI") == "true" or shutil.which("Rscript") is None
    or not list((ROOT / "data/interim/p3/leebounds").glob("leebounds-*")),
    reason="needs R and the downloaded leebounds code (make data-p3)")


def _run(df, tmp_path):
    df.to_parquet(tmp_path / "lee.parquet")
    subprocess.run(["Rscript", "R/p3_leebounds.R", str(tmp_path / "lee.parquet"),
                    str(tmp_path / "out.json"), "49"], cwd=ROOT, check=True, capture_output=True)
    return json.loads((tmp_path / "out.json").read_text())


def _data(rng, n, s1):
    treat = rng.integers(0, 2, n)
    sel = (rng.uniform(size=n) < np.where(treat == 1, s1, 0.6)).astype(int)
    out = 0.2 * treat + rng.normal(0, 0.3, n)
    return pd.DataFrame({"post": rng.integers(0, 2, n), "treat": treat, "selection": sel,
                         "outcome": out, "weights": rng.uniform(1, 3, n),
                         "cell": rng.choice(["a", "b"], n), "occ": rng.integers(0, 200, n)})


def test_bounds_collapse_without_differential_selection(tmp_path):
    r = _run(_data(np.random.default_rng(1), 8000, 0.6), tmp_path)["estimate"]
    for p in ("pre", "post"):
        assert r[f"{p}_l"] == pytest.approx(0.2, abs=0.06)
        assert r[f"{p}_u"] == pytest.approx(0.2, abs=0.06)


def test_bounds_bracket_truth_with_differential_selection(tmp_path):
    r = _run(_data(np.random.default_rng(2), 8000, 0.8), tmp_path)["estimate"]
    for p in ("pre", "post"):
        assert r[f"{p}_l"] < 0.2 < r[f"{p}_u"]
        assert r[f"{p}_u"] - r[f"{p}_l"] > 0.1
