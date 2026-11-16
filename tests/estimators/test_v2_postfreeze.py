"""Paper 3 v2 post-freeze analyses (C1, C4; docs/decisions.md 2026-11-16) on simulated data.

- C1: the sign-of-weight fills bound the equation (1) coefficient over every fill of the unknown
  binary outcomes, uniform fills do not in general, and pyfixest on a filled outcome equals
  sum a_i y_i.
- C4: the step-down max-|t| rule reproduces pyfixest's Romano-Wolf p-values on the same draws.
"""
import numpy as np
import pyfixest as pf
import pytest

from ailabor.analysis import p3_dws as a
from ailabor.analysis import p3_v2_postfreeze as v2


def _binary_with_missing(design, seed):
    rng = np.random.default_rng(seed)
    d = design(rng, n=1500, G=80)
    d["y"] = (rng.uniform(size=len(d)) < 0.4 + 0.05 * d.EP).astype(float)
    unknown = rng.uniform(size=len(d)) < 0.25
    return d, unknown


def test_weights_reproduce_the_fit(design):
    d, _ = _binary_with_missing(design, 1)
    ai = v2.reg_weights(d)
    b = pf.feols(f"y ~ EP | {a.FE}", d, weights="DWSUPPWT").coef()["EP"]
    assert np.sum(ai * d.y.to_numpy()) == pytest.approx(b, abs=1e-8)


def test_sign_fills_bound_every_fill(design):
    d, unknown = _binary_with_missing(design, 2)
    ai = v2.reg_weights(d)
    lo, hi = v2.coef_bound_fills(d.y.to_numpy(), unknown, ai)
    b_lo, b_hi = np.sum(ai * lo), np.sum(ai * hi)
    rng = np.random.default_rng(3)
    y = d.y.to_numpy().copy()
    for _ in range(300):
        y[unknown] = (rng.uniform(size=unknown.sum()) < rng.uniform()).astype(float)
        b = np.sum(ai * y)
        assert b_lo - 1e-12 <= b <= b_hi + 1e-12
    # the uniform fills lie strictly inside, so they are not the bounds
    for fill in (0.0, 1.0):
        y[unknown] = fill
        b = np.sum(ai * y)
        assert b_lo < b < b_hi
    # filled outcome through pyfixest equals the closed form
    fit = pf.feols(f"yb ~ EP | {a.FE}", d.assign(yb=lo), weights="DWSUPPWT").coef()["EP"]
    assert fit == pytest.approx(b_lo, abs=1e-8)


def test_stepdown_matches_pyfixest_romano_wolf():
    from itertools import combinations

    from pyfixest.estimation.post_estimation.multcomp import _get_rwolf_pval
    rng = np.random.default_rng(4)
    R = np.array([[1, 0.4, 0.2], [0.4, 1, 0.3], [0.2, 0.3, 1]])
    z0 = rng.standard_normal((20000, 3)) @ np.linalg.cholesky(R).T
    null_max = {c: np.sort(np.abs(z0[:, c]).max(axis=1)) for r in (1, 2, 3)
                for c in combinations(range(3), r)}
    for t in (np.array([2.5, 1.0, 0.3]), np.array([0.2, 3.1, 2.0]), np.array([1.9, 2.1, 2.2])):
        mine = v2.stepdown_rw(np.abs(t)[None, :], null_max)[0]
        ref = _get_rwolf_pval(t, z0)
        assert mine == pytest.approx(ref, abs=2e-4)
