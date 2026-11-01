"""Paper 3 power report (post-freeze, supplementary): the closed forms of
`ailabor.analysis.p3_power` checked against simulation with known parameters. Simulated data only."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from ailabor.analysis import p3_power as P


def test_power_at_zero_is_alpha_and_mde_near_2_8_se():
    se, nu = 0.02, 300
    assert abs(P.power(0.0, se, nu, 0.05)[0] - 0.05) < 1e-9
    assert abs(P.power(0.0, se, nu, 0.05 / 3)[0] - 0.05 / 3) < 1e-9
    m = P.mde(se, nu, 0.05)
    assert abs(P.power(m, se, nu, 0.05)[0] - 0.80) < 1e-8
    assert abs(m / se - 2.80) < 0.02                       # (1.960 + 0.842) at large nu
    assert abs(P.mde(se, 100_000, 0.05) - P.mde_normal(se, 0.05)) < 1e-5
    assert P.mde(se, nu, 0.05 / 3) > m > P.mde(se, nu, 0.10)
    assert P.mde(se, 10, 0.05) > m                         # fewer df, larger MDE
    th = np.linspace(0, 0.1, 21)
    assert np.all(np.diff(P.power(th, se, nu, 0.05)) > 0)
    assert np.allclose(P.power(th, se, nu, 0.05), P.power(-th, se, nu, 0.05))
    assert np.all(np.isfinite(P.power(np.array([0.5, 1.0]), 0.01, 50, 0.05)))   # far tail


def test_mde_against_simulated_t_statistics():
    """beta_hat ~ N(theta, se^2) and se_hat^2 ~ se^2 chi2_nu / nu: the t-statistic is noncentral
    t, so at theta = MDE80 the two-sided test rejects in 80% of draws."""
    rng = np.random.default_rng([20261031, 3])
    se, nu, n = 0.021, 317, 400_000
    for alpha in (0.05, 0.05 / 3, 0.10):
        theta = P.mde(se, nu, alpha)
        b = rng.normal(theta, se, n)
        s = se * np.sqrt(rng.chisquare(nu, n) / nu)
        rej = np.abs(b / s) > stats.t.ppf(1 - alpha / 2, nu)
        assert abs(rej.mean() - 0.80) < 4 * np.sqrt(0.16 / n)
        b0 = rng.normal(0.5 * theta, se, n)
        rej0 = np.abs(b0 / s) > stats.t.ppf(1 - alpha / 2, nu)
        assert abs(rej0.mean() - P.power(0.5 * theta, se, nu, alpha)[0]) < 0.004


def test_mde_against_simulated_cluster_regression():
    """A linear probability model with occupation clusters and a cluster-level exposure x post
    regressor: with the SE taken from the simulations under the null (as the design MDE), the
    rejection rate at theta = MDE80 is 0.80 within Monte Carlo error."""
    rng = np.random.default_rng([20261031, 7])
    G, per, reps = 200, 12, 600
    occ = np.repeat(np.arange(G), per)
    e = rng.normal(size=G)[occ]
    post = rng.integers(0, 2, G * per)
    X = sm.add_constant(np.column_stack([e, post, e * post]))

    def fit(theta):
        u = rng.normal(0, 0.05, G)[occ]
        p = np.clip(0.6 + theta * e * post + u, 0.01, 0.99)
        y = (rng.random(G * per) < p).astype(float)
        r = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": occ, "df_correction": True})
        return r.params[3], r.bse[3]

    se0 = np.mean([fit(0.0)[1] for _ in range(reps)])
    theta = P.mde(se0, G - 1, 0.05)
    c = stats.t.ppf(0.975, G - 1)
    rej = np.mean([abs(b / s) > c for b, s in (fit(theta) for _ in range(reps))])
    assert abs(rej - 0.80) < 4 * np.sqrt(0.16 / reps)


def test_equivalence_probability_against_simulation():
    rng = np.random.default_rng([20261031, 11])
    nu, n = 339, 400_000
    for se in (0.0176, 0.010, 0.008):
        c90 = stats.t.ppf(0.95, nu)
        for theta in (0.0, 0.015):
            b = rng.normal(theta, se, n)
            sim = np.mean((b - c90 * se > -P.DELTA) & (b + c90 * se < P.DELTA))
            assert abs(sim - P.p_no_change(theta, se, nu)[0]) < 0.003
    assert P.p_no_change(0.0, 0.0209, 317)[0] == 0.0       # c90 se > Delta: impossible
    s80 = P.se_for_equivalence(339)
    assert abs(P.p_no_change(0.0, s80, 339)[0] - 0.80) < 1e-9


def test_retrodesign_against_simulation():
    rng = np.random.default_rng([20261031, 13])
    se, theta, n = 0.0236, 0.03, 2_000_000
    r = P.retrodesign(theta, se, 0.05)
    b = rng.normal(theta, se, n)
    sig = np.abs(b / se) > stats.norm.ppf(0.975)
    assert abs(sig.mean() - r["power"]) < 0.002
    assert abs((b[sig] < 0).mean() - r["type_s"]) < 0.002
    assert abs(np.abs(b[sig]).mean() / theta - r["type_m"]) < 0.01


def test_achieved_uses_se_and_clusters_only():
    a = P.achieved(0.0176, 340, 0.05, 3, P.DELTA)
    b = P.achieved(0.0176, 340, 0.05, 3, P.DELTA)
    assert a == b and a["df"] == 339 and a["mde80_strictest"] > a["mde80"]
    assert abs(a["mde80_in_delta"] - a["mde80"] / P.DELTA) < 1e-12
    assert [g["theta_in_delta"] for g in a["power_grid"]] == P.GRID_MULT
    assert "delta" not in P.achieved(0.02, 300, 0.10, 4, None)


def test_rule9_on_stored_replication_layout(tmp_path):
    """rule9 reads files laid out as p3_dryrun.mc writes them; check rates, labels, type S/M and
    widths on a synthetic set with known answers."""
    rng = np.random.default_rng([20261031, 17])
    dry, late = tmp_path / "dry", tmp_path / "late"
    dry.mkdir(), late.mkdir()
    se = 0.02
    for sc, mult in (("null", 0), ("plus", 1), ("minus", -1), ("plus2", 2)):
        rows = []
        for y in (*P.CONFIRMATORY, "weeks"):
            true = mult * P.DELTA
            b = rng.normal(true, se, 400)
            for i, bi in enumerate(b):
                p = 2 * stats.norm.sf(abs(bi / se))
                lo90, hi90 = bi - 1.645 * se, bi + 1.645 * se
                dec = ("change detected" if p < 0.05 else "no change of practical size"
                       if (-P.DELTA < lo90 and hi90 < P.DELTA) else "inconclusive")
                rows.append({"scenario": sc, "rep": i, "outcome": y, "true": true, "beta": bi,
                             "se": se, "lo95": bi - 1.96 * se, "hi95": bi + 1.96 * se,
                             "lo90": lo90, "hi90": hi90, "p": p, "decision": dec})
        pd.DataFrame(rows).to_parquet(dry / f"mc_{sc}_1.parquet")
    pd.DataFrame(rows).assign(scenario="probe").to_parquet(late / "mc_minus2_40.parquet")
    m = P.load_replications(dry, late)
    assert set(m.outcome) == set(P.CONFIRMATORY) and "probe" not in set(m.scenario)
    r = P.rule9(m)["employed"]
    e = r["empirical"]
    assert abs(e["null"]["detect"]["rate"] - 0.05) < 4 * np.sqrt(0.05 * 0.95 / 400)
    want = P.retrodesign(P.DELTA, se, 0.05)["power"]
    assert abs(e["plus"]["detect"]["rate"] - want) < 4 * np.sqrt(want * (1 - want) / 400)
    assert abs(e["plus"]["median_width90_in_delta"] - 2 * 1.645 * se / P.DELTA) < 1e-9
    assert sum(v["rate"] for v in e["plus"]["labels"].values()) == 1.0
    assert e["plus"]["type_m_empirical_median"] > 1.0
    assert len(r["analytic_at_stored_se"]["alpha_0.05"]["power_curve"]) == 5
