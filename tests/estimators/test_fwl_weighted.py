"""Weighted FWL transform reproduces the WLS coefficient with fixed effects (Paper 3 Romano-Wolf)."""
import numpy as np
import pandas as pd
import pyfixest as pf
import pytest

from ailabor.analysis import p3_dws as a


def test_fwl_weighted_matches_wls_with_fe():
    rng = np.random.default_rng(7)
    n, G = 3000, 120
    d = pd.DataFrame({"lost_occ2010": rng.integers(0, G, n), "sector": rng.choice(list("abcd"), n),
                      "loss_year": rng.choice([2015, 2016, 2023, 2024], n),
                      "STATEFIP": rng.integers(0, 10, n), "DWSUPPWT": rng.uniform(100, 5000, n)})
    E = rng.normal(size=G)
    d["EP"] = E[d.lost_occ2010] * (d.loss_year >= 2023)
    d["y"] = 0.3 * d.EP + rng.normal(size=G)[d.lost_occ2010] + rng.normal(size=n)
    fe = "lost_occ2010 + sector^loss_year + STATEFIP"
    wls = pf.feols(f"y ~ EP | {fe}", d, weights="DWSUPPWT", vcov={"CRV1": "lost_occ2010"})
    t = a.fwl_weighted(d, ["y", "EP"], fe=fe)
    ols = pf.feols("y ~ EP - 1", t, vcov={"CRV1": "lost_occ2010"})
    assert ols.coef()["EP"] == pytest.approx(wls.coef()["EP"], rel=1e-6)
    # Same cluster-robust SE up to the small-sample factor for the absorbed FE.
    assert ols.se()["EP"] == pytest.approx(wls.se()["EP"], rel=0.05)
    assert abs(wls.coef()["EP"] - 0.3) < 0.15
