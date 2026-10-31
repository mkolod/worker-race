"""Paper 3 planted effects (rule 10.1; post-freeze, supplementary): the planting procedure of
`ailabor.analysis.p3_planted` on simulated data with known parameters."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from ailabor.analysis import p3_planted as PL

DELTA = {"employed": 0.03, "rho": 0.03, "long_spell": 0.03}


def _decide(t, delta):
    if t["p"] < 0.05:
        return "change detected"
    if -delta < t["ci90"][0] and t["ci90"][1] < delta:
        return "no change of practical size"
    return "inconclusive"


def _data(seed=1, G=160, per=18):
    rng = np.random.default_rng(seed)
    occ = np.repeat(np.arange(G), per)
    e = rng.normal(size=G)[occ]
    post = rng.integers(0, 2, G * per)
    u = rng.normal(0, 0.05, G)[occ]
    d = pd.DataFrame({"lost_occ2010": occ, "E": e, "post": post, "EP": e * post,
                      "DWSUPPWT": rng.uniform(0.5, 2.0, G * per)})
    for y, base in (("employed", 0.65), ("rho", 0.35), ("long_spell", 0.30)):
        d[y] = (rng.uniform(size=len(d)) < np.clip(base + u, 0.01, 0.99)).astype(float)
    d.loc[rng.uniform(size=len(d)) < 0.2, "rho"] = np.nan        # missing like the real rho
    return d


def _fit(df, ys):
    """Weighted LPM with occupation fixed effects (dummies) and CR1 by occupation; t(G - 1)."""
    out = []
    for y in ys:
        s = df[df[y].notna()]
        X = pd.get_dummies(s.lost_occ2010, prefix="o", drop_first=True, dtype=float)
        X.insert(0, "post", s.post.astype(float))
        X.insert(0, "EP", s.EP)
        X = sm.add_constant(X)
        r = sm.WLS(s[y], X, weights=s.DWSUPPWT).fit(
            cov_type="cluster", cov_kwds={"groups": s.lost_occ2010, "df_correction": True})
        b, se, G = float(r.params["EP"]), float(r.bse["EP"]), s.lost_occ2010.nunique()
        t90, t95 = stats.t.ppf(0.95, G - 1), stats.t.ppf(0.975, G - 1)
        out.append({"beta": b, "se": se, "ci90": (b - t90 * se, b + t90 * se),
                    "ci95": (b - t95 * se, b + t95 * se),
                    "p": 2 * stats.t.sf(abs(b / se), G - 1), "n": len(s), "clusters": G})
    return out


def test_flip_calibration_and_cap():
    rng = np.random.default_rng([20261031, 1])
    n = 2_000_000
    y = (rng.uniform(size=n) < 0.6).astype(float)
    y[:1000] = np.nan
    ybar = float(np.nanmean(y))
    for tau0 in (0.06, -0.06, 0.15, -0.2):
        tau = np.full(n, tau0)
        yp, cap = PL.plant(y, tau, rng.uniform(size=n), ybar)
        ok = ~np.isnan(y)
        assert abs(np.mean(yp[ok] - y[ok]) - tau0) < 0.002
        assert cap == 0.0 and np.isnan(yp[:1000]).all()
        assert set(np.unique(yp[ok])) <= {0.0, 1.0}
    yp, cap = PL.plant(y, np.full(n, 0.9), rng.uniform(size=n), ybar)  # q = 0.9 / 0.4 > 1
    assert cap > 0.99 and np.nanmean(yp) == 1.0
    yp, cap = PL.plant(y, np.zeros(n), rng.uniform(size=n), ybar)
    assert np.array_equal(yp, y, equal_nan=True) and cap == 0.0


def test_flip_shift_tracks_tau_by_exposure():
    """With exposure independent of y, the expected change at each E is tau = theta E."""
    rng = np.random.default_rng([20261031, 2])
    n = 1_500_000
    y = (rng.uniform(size=n) < 0.35).astype(float)
    e = rng.choice([-2.0, -1.0, 1.0, 2.0], n)
    theta = 0.03
    yp, _ = PL.plant(y, theta * e, rng.uniform(size=n), float(y.mean()))
    for v in (-2.0, -1.0, 1.0, 2.0):
        assert abs((yp - y)[e == v].mean() - theta * v) < 0.003
    assert abs(PL.realized_slope(yp - y, e, np.ones(n)) - theta) < 0.002


def test_permutation_is_by_occupation():
    d = _data()
    p = PL.permute_exposure(d, np.random.default_rng(3))
    assert (p.groupby("lost_occ2010").E.nunique() == 1).all()
    assert np.allclose(np.sort(p.groupby("lost_occ2010").E.first()),
                       np.sort(d.groupby("lost_occ2010").E.first()))
    assert np.allclose(p.EP, p.E * p.post)
    assert not np.allclose(p.E, d.E)


def test_draw_reproducible_shared_sign_and_zero_point():
    d = _data()
    a = PL.draw(d, 7, DELTA, _fit, _decide)
    b = PL.draw(d, 7, DELTA, _fit, _decide)
    ka = pd.DataFrame(a).drop(columns="seconds")
    kb = pd.DataFrame(b).drop(columns="seconds")
    pd.testing.assert_frame_equal(ka, kb)
    assert ka.sign.nunique() == 1 and len(ka) == 15
    z = ka[ka.theta_mult == 0]
    assert (z.planted == 0).all() and (z.realized_slope == 0).all()


def test_recovery_and_false_alarm_on_simulated_data():
    """Planted theta is recovered on average and the theta = 0 points reject near 5%."""
    d = _data(seed=11)
    rows = []
    for b in range(240):
        rows += PL.draw(d, b, DELTA, _fit, _decide, outcomes=("employed", "rho"),
                        grid=(0.0, 1.0, 2.0))
    m = pd.DataFrame(rows)
    s = PL.summarize_rows(m)
    for y in ("employed", "rho"):
        fa = s[y]["0"]["detect"]
        assert abs(fa["rate"] - 0.05) < 4 * np.sqrt(0.05 * 0.95 / fa["n"])
        for k, th in (("1", 0.03), ("2", 0.06)):
            r = s[y][k]
            assert abs(r["mean_signed_estimate"] - th) < 4 * r["mean_signed_estimate_mc_se"] + 0.002
            assert abs(r["realized_slope_mean_signed"] - th) < 0.004
            assert r["detect"]["rate"] > fa["rate"]
        assert s[y]["2"]["detect"]["rate"] > s[y]["1"]["detect"]["rate"]
        assert s[y]["2"]["cover95_planted"]["rate"] > 0.88
