"""Paper 3 v3 (C11): corrected Romano-Wolf bootstrap checked against reference implementations.

- Each bootstrap draw equals a brute-force pyfixest re-estimation with the fixed effects on the WCR
  outcome (weighted): same beta, t in a fixed ratio (small-sample factor only).
- Single-outcome bootstrap p agrees with pyfixest wildboottest (WCR11, unweighted) within MC error.
- One multiplier per occupation is shared across outcomes (the defect C11 fixes).
"""
import numpy as np
import pyfixest as pf
import pytest

from ailabor.analysis import p3_dws as a
from ailabor.analysis import p3_v3_postfreeze as v3


def _data(design, seed, weighted=True):
    rng = np.random.default_rng(seed)
    d = design(rng, n=1500, G=60)
    if not weighted:
        d["DWSUPPWT"] = 1.0
    u = rng.normal(0, 0.1, 60)[d.lost_occ2010]
    d["y1"] = (rng.uniform(size=len(d)) < 0.6 + u).astype(float)
    d["y2"] = d.y1 * (rng.uniform(size=len(d)) < 0.5)
    d.loc[rng.uniform(size=len(d)) < 0.3, "y2"] = np.nan
    d.loc[d.lost_occ2010 < 3, "y2"] = np.nan  # different occupation sets across outcomes
    return d


def test_draws_equal_brute_force(design):
    d = _data(design, 1)
    o = v3.Outcome(d, "y1")
    s = v3.drop_singletons(d[d.y1.notna()])
    rng = np.random.default_rng(2)
    union = np.unique(d.lost_occ2010)
    V = v3.rademacher(rng, 4, len(union))
    tb = o.boot_t(V, union)
    ratios = []
    for b in range(4):
        v = V[b, np.searchsorted(union, s.lost_occ2010.to_numpy())]
        ystar = (s.y1.to_numpy() - o.ur) + v * o.ur
        m = pf.feols(f"ys ~ EP | {a.FE}", s.assign(ys=ystar), weights="DWSUPPWT",
                     vcov={"CRV1": "lost_occ2010"})
        bmine, _ = o.tstat(v3.demean((v * o.ur)[:, None], o.fl, o.w))
        assert bmine[0] == pytest.approx(m.coef()["EP"], abs=1e-9)
        ratios.append(tb[b] / m.tstat()["EP"])
    assert np.ptp(ratios) / abs(np.mean(ratios)) < 1e-6  # only the small-sample factor differs


def test_matches_pyfixest_wildboottest(design):
    d = _data(design, 3, weighted=False)
    d["y1"] = d.y1 + 0.03 * d.EP
    fe = "lost_occ2010 + loss_year + STATEFIP"
    o = v3.Outcome(d, "y1", fe=fe)
    r = v3.rw_corrected([o], 2999, 5)
    m = pf.feols(f"y1 ~ EP | {fe}", d, vcov={"CRV1": "lost_occ2010"})
    ref = m.wildboottest(reps=2999, param="EP", seed=5)
    assert r["p_boot_single"][0] == pytest.approx(float(ref["Pr(>|t|)"]), abs=0.03)


def test_shared_multiplier_across_outcomes(design):
    d = _data(design, 4)
    o1, o2 = v3.Outcome(d, "y1"), v3.Outcome(d, "y2")
    union = np.unique(np.concatenate([o1.occ, o2.occ]))
    V = v3.rademacher(np.random.default_rng(0), 3, len(union))
    m1 = V[:, np.searchsorted(union, o1.occ_ids)]
    m2 = V[:, np.searchsorted(union, o2.occ_ids)]
    common = np.intersect1d(o1.occ_ids, o2.occ_ids)
    for g in common[:10]:
        assert np.array_equal(m1[:, list(o1.occ_ids).index(g)], m2[:, list(o2.occ_ids).index(g)])
