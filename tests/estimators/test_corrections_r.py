"""The paper R estimators added by the post-run corrections (R/corrections.R) on simulated data
with known parameters: the Fine-Gray subdistribution hazard and the SE clustered by lost occupation
that DRDID's influence function feeds."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
def _r_packages_ok() -> bool:
    """True when Rscript, run from the repository (so renv activates), can load every package used here."""
    if shutil.which("Rscript") is None:
        return False
    r = subprocess.run(["Rscript", "-e", 'quit(status = as.integer(!all(sapply(c("arrow", "jsonlite", "survival"), requireNamespace, quietly = TRUE))))'],
                       cwd=ROOT, capture_output=True)
    return r.returncode == 0


pytestmark = pytest.mark.skipif(
    os.environ.get("CI") == "true" or not _r_packages_ok(),
    reason="needs R with arrow, jsonlite and survival (run renv::restore() first; it downloads from CRAN)")


def _run(cmd, df, tmp_path):
    df.to_parquet(tmp_path / "in.parquet")
    subprocess.run(["Rscript", "R/corrections.R", cmd, str(tmp_path / "in.parquet"),
                    str(tmp_path / "out.json")], cwd=ROOT, check=True, capture_output=True)
    return json.loads((tmp_path / "out.json").read_text())


def _fine_gray_data(rng, n=6000, p=0.6, b1=0.5, b2=-0.3):
    """Fine and Gray (1999, section 5) design: cause 1 ("same") has subdistribution
    F1(t | x) = 1 - [1 - p (1 - exp(-t))]^exp(x b1), so its subdistribution hazard ratio is exp(b1);
    cause 2 ("different") times are exponential with rate exp(x b2); independent censoring."""
    x = rng.normal(size=n)
    e = np.exp(x * b1)
    f1_inf = 1 - (1 - p) ** e
    cause1 = rng.uniform(size=n) < f1_inf
    u = rng.uniform(size=n)
    t1 = -np.log(1 - (1 - (1 - u * f1_inf) ** (1 / e)) / p)
    t2 = rng.exponential(1 / np.exp(x * b2))
    t = np.where(cause1, t1, t2)
    c = rng.exponential(3.0, n)
    status = np.where(t <= c, np.where(cause1, 1, 2), 0)
    return pd.DataFrame({"time": np.minimum(t, c), "status": status, "EP": x,
                         "DWSUPPWT": rng.uniform(1, 3, n), "lost_occ2010": rng.integers(0, 300, n)})


def test_fine_gray_recovers_the_subdistribution_hazard_ratio(tmp_path):
    r = _run("finegray", _fine_gray_data(np.random.default_rng(1)), tmp_path)["same"]
    assert r["coef_EP"] == pytest.approx(0.5, abs=3 * r["se"])
    assert r["ci95"][0] < 0.5 < r["ci95"][1]
    assert r["clusters"] == 300 and r["shr"] == pytest.approx(np.exp(r["coef_EP"]))


def test_fine_gray_with_grouped_times_stays_close(tmp_path):
    """The analysis uses 4-week intervals: grouping time attenuates only slightly (Efron ties)."""
    d = _fine_gray_data(np.random.default_rng(2))
    d["time"] = np.floor(d.time * 4) + 1.0
    r = _run("finegray", d, tmp_path)["same"]
    assert r["coef_EP"] == pytest.approx(0.5, abs=0.1)


def test_cluster_se_from_influence_function(tmp_path):
    rng = np.random.default_rng(3)
    g = np.repeat(np.arange(200), 10)
    common = rng.normal(size=200)[g]
    psi = common + rng.normal(size=len(g))
    r = _run("clusterse", pd.DataFrame({"psi": psi, "g": g}), tmp_path)
    expected = np.sqrt(200 / 199 * pd.Series(psi).groupby(g).sum().pow(2).sum()) / len(psi)
    assert r["cluster"]["se"] == pytest.approx(expected, rel=1e-10)
    assert r["cluster"]["clusters"] == 200
    assert r["cluster"]["se"] > 2 * r["iid"]   # within-cluster correlation inflates the SE
    one = _run("clusterse", pd.DataFrame({"psi": psi, "g": np.arange(len(psi))}), tmp_path)
    assert one["cluster"]["se"] == pytest.approx(one["iid"] * np.sqrt(2000 / 1999), rel=1e-10)
