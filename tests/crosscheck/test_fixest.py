"""Cross-check: The paper equation (1) in pyfixest (dws.fit) against R fixest (R/reference.R's
specification), on simulated data with the design's fixed effects, weights and clusters; and the
stored corrected run, where the R reference re-estimated H1-H3 on the real sample."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from ailabor.analysis import dws as a

ROOT = Path(__file__).resolve().parents[2]
FINDINGS = ROOT / "worker_race" / "analysis" / "findings_corrected.yaml"
def _r_packages_ok() -> bool:
    """True when Rscript, run from the repository (so renv activates), can load every package used here."""
    if shutil.which("Rscript") is None:
        return False
    r = subprocess.run(["Rscript", "-e", 'quit(status = as.integer(!all(sapply(c("arrow", "fixest", "jsonlite"), requireNamespace, quietly = TRUE))))'],
                       cwd=ROOT, capture_output=True)
    return r.returncode == 0


needs_r = pytest.mark.skipif(os.environ.get("CI") == "true" or not _r_packages_ok(),
                             reason="needs R with arrow, fixest and jsonlite (run renv::restore() first; it downloads from CRAN)")

R_FIT = """
suppressPackageStartupMessages({library(arrow); library(fixest); library(jsonlite)})
a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
fe <- "lost_occ2010 + sector^loss_year + years_since + STATEFIP + age_bin + sex + eth + educ_g + married + tenure_bin + ft_lost"
m <- feols(as.formula(paste("y ~ EP |", fe)), data = d, weights = ~DWSUPPWT, cluster = ~lost_occ2010)
write_json(list(beta = unname(coef(m)["EP"]), se = unname(se(m)["EP"]), n = nobs(m)), a[2],
           auto_unbox = TRUE, digits = NA)
"""


def _design(rng, n=5000, G=200):
    occ = rng.integers(0, G, n)
    d = pd.DataFrame({
        "lost_occ2010": occ, "sector": rng.choice(list("abcde"), n),
        "loss_year": rng.choice([2015, 2016, 2017, 2018, 2019, 2023, 2024, 2025], n),
        "years_since": rng.integers(1, 4, n), "STATEFIP": rng.integers(0, 20, n),
        "age_bin": rng.choice(["a", "b", "c"], n), "sex": rng.integers(1, 3, n),
        "eth": rng.choice(["w", "b", "h"], n), "educ_g": rng.choice(["hs", "ba"], n),
        "married": rng.integers(0, 2, n), "tenure_bin": rng.choice(["t0", "t1"], n),
        "ft_lost": rng.integers(1, 3, n), "DWSUPPWT": rng.uniform(500, 3000, n)})
    d["EP"] = rng.normal(size=G)[occ] * (d.loss_year >= 2023)
    d["y"] = (rng.uniform(size=n) < 0.6 + 0.03 * d.EP + rng.normal(0, 0.05, G)[occ]).astype(float)
    return d


@needs_r
def test_pyfixest_matches_fixest_on_equation_1(tmp_path):
    d = _design(np.random.default_rng(20261028))
    d = pd.concat([d, _design(np.random.default_rng(1), 15, 15).assign(
        lost_occ2010=np.arange(900, 915))], ignore_index=True)   # singleton occupations
    d.to_parquet(tmp_path / "d.parquet")
    (tmp_path / "fit.R").write_text(R_FIT)
    subprocess.run(["Rscript", str(tmp_path / "fit.R"), str(tmp_path / "d.parquet"),
                    str(tmp_path / "out.json")], cwd=ROOT, check=True, capture_output=True)
    r = json.loads((tmp_path / "out.json").read_text())
    m = a.fit(d, ["y"], vcov="CRV1")
    assert float(m.coef()["EP"]) == pytest.approx(r["beta"], rel=1e-8)
    assert float(m.se()["EP"]) == pytest.approx(r["se"], rel=1e-6)
    assert int(m._N) == r["n"]   # both drop the singleton observations


@pytest.mark.skipif(not FINDINGS.exists(), reason="corrected run not stored")
def test_stored_reference_reproduces_main_beta():
    f = yaml.safe_load(FINDINGS.read_text())
    ref = f["secondary"]["r_reference"]["fixest"]
    for r in f["confirmatory"]:
        assert ref[r["outcome"]]["beta"] == pytest.approx(r["beta"], rel=1e-8)
        assert ref[r["outcome"]]["n"] == r["n"]
        assert ref[r["outcome"]]["se_cr1"] == pytest.approx(r["se_cr1"], rel=1e-6)
