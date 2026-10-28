"""Paper 3 estimators on simulated data with known parameters (CLAUDE.md: new estimators need a
simulated-data test). Covers the estimators of the frozen run that had none (ORIV, misclassification
bounds, RIF, cloglog duration) and those added by the post-run corrections of 2026-10-28
(Anderson-Rubin sets, Manski bounds, heterogeneity differences, competing-risks data, upper-end
censoring, post-singleton cluster counts). The Fine-Gray model and the clustered DRDID SE are in R:
test_p3_corrections_r.py.
"""
import numpy as np
import pandas as pd
import pyfixest as pf
import pytest
from scipy import stats

from ailabor.analysis import p3_dws as a

C = {"exposure": {"oriv_pair": ["exp_eloundou_human_beta", "exp_sml"]}}


# --- ORIV and Anderson-Rubin ------------------------------------------------------------------

def _two_measures(design, rng, beta=0.2, noise=1.0, G=400, n=10000):
    d = design(rng, n, G)
    latent = rng.normal(size=G)
    d["z_eloundou_human_beta"] = (latent + rng.normal(0, noise, G))[d.lost_occ2010]
    d["z_sml"] = (latent + rng.normal(0, noise, G))[d.lost_occ2010]
    occ_eff = rng.normal(0, 0.3, G)[d.lost_occ2010]
    d["y"] = beta * latent[d.lost_occ2010] * d.post + occ_eff + rng.normal(0, 0.3, n)
    return d


def test_oriv_undoes_attenuation_and_ar_set_covers(design):
    d = _two_measures(design, np.random.default_rng(11))
    r = a.oriv(d, "y", C)
    # Reliability of each measure is 1 / (1 + 1) = 0.5: OLS halves beta, ORIV recovers it.
    assert r["ols_a"] == pytest.approx(0.1, abs=0.04)
    assert r["oriv_beta"] == pytest.approx(0.2, abs=3 * r["oriv_se"])
    assert r["reliability_a_implied"] == pytest.approx(0.5, abs=0.2)
    assert r["corr_measures"] == pytest.approx(0.5, abs=0.1)  # corr of the measures, not x Post
    for k in ("ar90", "ar95"):
        assert r[k]["type"] == "interval"
        assert r[k]["lower"] < r["oriv_beta"] < r[k]["upper"]
    assert r["ar95"]["lower"] < 0.2 < r["ar95"]["upper"]
    assert r["ar95"]["upper"] - r["ar95"]["lower"] > r["ar90"]["upper"] - r["ar90"]["lower"]


def _iv_data(rng, pi, G=200, m=10, beta=0.5):
    g = np.repeat(np.arange(G), m)
    z = rng.normal(size=G * m) + rng.normal(size=G)[g]
    v = rng.normal(size=G * m)
    x = pi * z + v
    y = beta * x + 0.6 * v + rng.normal(size=G * m) + rng.normal(size=G)[g]
    return y, x, z, g


def test_anderson_rubin_matches_pyfixest_grid_inversion():
    """At the closed-form endpoints the pyfixest CRV1 t statistic of z in the regression of
    y - x b0 on z equals the t(G - 1) critical value (the verified grid-inversion recipe)."""
    y, x, z, g = _iv_data(np.random.default_rng(3), pi=0.5)
    r = a.anderson_rubin(y, x, z, g, 0.95)
    assert r["type"] == "interval"
    crit = stats.t.ppf(0.975, len(np.unique(g)) - 1)
    for b0 in (r["lower"], r["upper"]):
        m = pf.feols("yb ~ z - 1", pd.DataFrame({"yb": y - b0 * x, "z": z, "g": g}),
                     vcov={"CRV1": "g"})
        assert abs(float(m.tstat()["z"])) == pytest.approx(crit, rel=1e-6)
    mid = 0.5 * (r["lower"] + r["upper"])
    m = pf.feols("yb ~ z - 1", pd.DataFrame({"yb": y - mid * x, "z": z, "g": g}),
                 vcov={"CRV1": "g"})
    assert abs(float(m.tstat()["z"])) < crit


def test_anderson_rubin_coverage_and_weak_instrument():
    rng = np.random.default_rng(5)
    hits = 0
    for _ in range(200):
        y, x, z, g = _iv_data(rng, pi=0.3, G=100, m=5)
        r = a.anderson_rubin(y, x, z, g, 0.90)
        if r["type"] == "interval":
            hits += r["lower"] <= 0.5 <= r["upper"]
        elif r["type"] == "two rays":
            hits += not (r["lower"] < 0.5 < r["upper"])
        else:
            hits += r["type"] == "real line"
    assert 0.84 <= hits / 200 <= 0.96
    y, x, z, g = _iv_data(np.random.default_rng(6), pi=0.0, G=100, m=5)
    assert a.anderson_rubin(y, x, z, g, 0.95)["type"] in ("real line", "two rays")


# --- tercile misclassification bounds ---------------------------------------------------------

def test_misclassification_bounds_bracket_the_effect(design, monkeypatch):
    rng = np.random.default_rng(21)
    G, n, beta = 400, 12000, 0.2
    d = design(rng, n, G)
    top = rng.integers(0, 2, G).astype(bool)

    def report(err):
        flip = rng.uniform(size=G) < err
        return np.where(top ^ flip, 3, 1)[d.lost_occ2010]

    d["E_tercile"], d["T_other"] = report(0.15), report(0.15)
    d["y"] = beta * top[d.lost_occ2010] * d.post + rng.normal(0, 0.3, G)[d.lost_occ2010] \
        + rng.normal(0, 0.3, n)
    monkeypatch.setattr(a, "add_terciles", lambda d, c, measure=None, name="E_tercile": d)
    r = a.misclassification_bounds(d, "y", {"exposure": {"oriv_pair": ["exp_x", "exp_sml"]}})
    assert r["ols_one_report"] < beta < r["iv_second_report"]       # toward zero / away from it
    assert r["ols_one_report"] <= r["ols_agreeing_reports"] + 0.01   # agreeing reports: less bias
    # The agreeing-reports OLS is less biased but not unbiased: allow sampling error at the near end.
    assert r["bounds"][0] < beta + 2 * r["ols_se"] and beta < r["bounds"][1]
    assert r["share_reports_agree"] == pytest.approx(0.85 ** 2 + 0.15 ** 2, abs=0.05)


# --- RIF quantile regression ------------------------------------------------------------------

def test_rif_recovers_a_location_shift(design):
    rng = np.random.default_rng(31)
    d = design(rng, 6000, 200)
    d["log_repl"] = 0.3 * d.EP + rng.normal(0, 0.2, 200)[d.lost_occ2010] + rng.normal(0, 1, len(d))
    r = a.rif_quantiles(d)
    for _, row in r.iterrows():
        assert row.beta == pytest.approx(0.3, abs=3 * row.se)
    assert r["quantile"].is_monotonic_increasing


# --- grouped duration (cloglog) and the censoring ends ---------------------------------------

def _durations(design, rng, beta=0.3, gamma=-0.2, G=300, n=8000):
    d = design(rng, n, G)
    d["years_since"] = 3
    eta = -2.0 + beta * d.EP + gamma * d.E
    h = 1 - np.exp(-np.exp(eta))
    exit_k = np.full(n, -1)
    for k in range(13):
        new = (exit_k < 0) & (rng.uniform(size=n) < h)
        exit_k[new] = k
    d["never_reemp"] = (exit_k < 0).astype(float)
    d["weeks_reemp"] = np.where(exit_k >= 0, 4 * exit_k + 1.0, np.nan)
    return d


def test_cloglog_recovers_the_hazard_coefficient(design):
    d = _durations(design, np.random.default_rng(41))
    r = a.duration_cloglog(d)
    assert r["coef_EP"] == pytest.approx(0.3, abs=3 * r["se"])
    assert r["ci95"][0] < 0.3 < r["ci95"][1]


def test_censoring_ends():
    assert a.censor_weeks(1, "lower") == 2 and a.censor_weeks(1, "upper") == 54
    d = pd.DataFrame({"weeks_reemp": [np.nan, np.nan, 9.0, 60.0], "never_reemp": [1, 1, 0, 0],
                      "years_since": [1, 2, 2, 3]})
    lo = a.person_period(d).groupby(level=0).size()
    up = a.person_period(d, censor="upper").groupby(level=0).size()
    assert lo.get(0, 0) == 0 and lo[1] == 13 and lo[2] == 3 and lo[3] == 13   # 54 // 4 = 13
    assert up[0] == 13 and up[1] == 13 and up[2] == 3
    pp = a.person_period(d)
    assert pp.loc[2, "exit"].tolist() == [0, 0, 1] and pp.loc[3, "exit"].sum() == 0


def test_competing_risks_data():
    d = pd.DataFrame({"weeks_reemp": [np.nan, np.nan, 9.0, 60.0, 3.0, np.nan],
                      "never_reemp": [1.0, 1.0, 0.0, 0.0, np.nan, 0.0],
                      "years_since": [1, 2, 2, 3, 2, 2], "occ_cause": [np.nan, np.nan, 1, 2, 3,
                                                                       np.nan],
                      "EP": 0.0, "E": 0.0, "sector": "a", "loss_year": 2016, "lost_occ2010": 1,
                      "DWSUPPWT": 1.0})
    for censor, t1 in (("lower", 13), ("upper", 13)):
        cr = a.competing_risks_data(d, censor=censor)
        # row 0 (never, s = 1) is censored at 0 intervals at the lower end: left out
        assert (0 in cr.index) == (censor == "upper")
        assert cr.loc[1, "time"] == t1 and cr.loc[1, "status"] == 0
        assert cr.loc[2, "time"] == 3 and cr.loc[2, "status"] == 1     # exit in interval 2
        assert cr.loc[3, "time"] == 13 and cr.loc[3, "status"] == 0    # beyond the horizon
        assert cr.loc[4, "time"] == 1 and cr.loc[4, "status"] == 3     # not employed now, no occ
        assert 5 not in cr.index                                       # weeks unknown


# --- Manski bounds ---------------------------------------------------------------------------

def _manski_data(rng, n=4000, p_sel=0.7):
    d = pd.DataFrame({"E_tercile": rng.choice([1, 3], n), "post": rng.integers(0, 2, n),
                      "DWSUPPWT": rng.uniform(1, 3, n), "lost_occ2010": rng.integers(0, 100, n)})
    d["y_full"] = 0.1 * (d.E_tercile == 3) * d.post + rng.uniform(-1, 1, n)
    d["employed"] = (rng.uniform(size=n) < p_sel).astype(float)
    d["log_repl"] = d.y_full.where(d.employed == 1)
    return d


def _did(d, y):
    m = {(t, p): np.average(g[y], weights=g.DWSUPPWT) for (t, p), g in d.groupby(["E_tercile",
                                                                                    "post"])}
    return (m[3, 1] - m[1, 1]) - (m[3, 0] - m[1, 0])


def test_manski_collapses_without_missing_and_contains_truth(monkeypatch):
    rng = np.random.default_rng(51)
    d = _manski_data(rng, p_sel=1.0)
    r = a.manski_bounds(d, draws=19)
    assert r["estimate"]["change_l"] == pytest.approx(_did(d, "log_repl"), abs=1e-12)
    assert r["estimate"]["change_u"] == pytest.approx(_did(d, "log_repl"), abs=1e-12)
    d = _manski_data(rng, p_sel=0.7)
    r = a.manski_bounds(d, draws=49)
    e = r["estimate"]
    assert e["change_l"] <= _did(d, "y_full") <= e["change_u"]   # any fill inside the support
    lo, hi = r["support"]
    assert lo == pytest.approx(d.log_repl.min()) and hi == pytest.approx(d.log_repl.max())
    assert r["change_ci95"][0] < e["change_l"] and r["change_ci95"][1] > e["change_u"]
    assert r["change_ci90"][0] > r["change_ci95"][0]


def test_imbens_manski_critical_value():
    assert a.imbens_manski_c(0.0, 1.0, 0.95) == pytest.approx(stats.norm.ppf(0.975), rel=1e-6)
    assert a.imbens_manski_c(100.0, 1.0, 0.95) == pytest.approx(stats.norm.ppf(0.95), rel=1e-6)


# --- heterogeneity differences, balance, post-singleton cluster counts -----------------------

def _people(design, rng, n=12000, G=300):
    d = design(rng, n, G)
    d["AGE"] = rng.integers(20, 65, n)
    d["EDUC"] = rng.choice([73, 111], n)
    d["SEX"] = d.sex
    d["DWYEARS"] = rng.integers(0, 10, n).astype(float)
    return d


def test_heterogeneity_difference_recovers_known_gap(design):
    rng = np.random.default_rng(61)
    d = _people(design, rng, n=6000, G=200)
    d["y"] = 0.3 * d.EP * (d.SEX == 2) + rng.normal(0, 0.2, 200)[d.lost_occ2010] \
        + rng.normal(0, 0.5, len(d))
    r = a.heterogeneity_differences(d, "y").set_index("difference")
    sex = r.loc["female - male"]
    assert sex.beta == pytest.approx(0.3, abs=3 * sex.se)
    assert abs(r.loc["college - no_college"].beta) < 3 * r.loc["college - no_college"].se
    joint = r.loc["joint (all groups equal)"]
    assert joint.df[0] == 2 and 0 <= joint.p <= 1


def test_balance_means_are_weighted_cell_means(design):
    rng = np.random.default_rng(71)
    d = _people(design, rng, n=3000, G=120)
    d["E_tercile"] = rng.integers(1, 4, len(d))
    d["MARST"] = rng.integers(1, 7, len(d))
    d["DWFULLTIME"] = rng.integers(1, 3, len(d))
    d["DWWEEKL"] = np.where(rng.uniform(size=len(d)) < 0.2, np.nan, 800.0)
    r = a.balance(d)
    m = pd.DataFrame(r["means"]).set_index(["covariate", "tercile", "post"])
    g = d[(d.E_tercile == 2) & (d.post == 1)]
    assert m.loc[("age", 2, 1), "mean"] == pytest.approx(np.average(g.AGE, weights=g.DWSUPPWT))
    assert m.loc[("lost_wage_missing", 2, 1), "mean"] == pytest.approx(
        np.average(g.DWWEEKL.isna(), weights=g.DWSUPPWT))
    c = pd.DataFrame(r["contrasts"])
    assert set(c.contrast) == {"T2P", "T3P"} and len(c) == 2 * len(a.BALANCE)


def test_event_study_and_acceleration_use_post_singleton_clusters(design):
    rng = np.random.default_rng(81)
    d = design(rng, 3000, 100)
    single = pd.DataFrame(design(rng, 20, 20).assign(lost_occ2010=np.arange(1000, 1020)))
    d = pd.concat([d, single], ignore_index=True)
    d["y"] = rng.normal(size=len(d))
    _, pre = a.event_study(d, "y")
    assert d.lost_occ2010.nunique() == 120
    assert pre["df"][1] == 99                     # singleton occupations dropped: G = 100
    acc = a.acceleration(d, "y")["kappa_minus_lambda"]
    assert acc["clusters"] == 100
    t = stats.t.ppf(0.95, 99)
    assert acc["ci90"][1] - acc["beta"] == pytest.approx(t * acc["se"])
    assert acc["p"] == pytest.approx(2 * stats.t.sf(abs(acc["beta"] / acc["se"]), 99))


def test_bh_families():
    rows = [{"p": p} for p in (0.01, 0.04, 0.03, 0.5)]
    q = [r["q_bh"] for r in a.with_bh(rows)]
    assert q == pytest.approx([0.04, 0.16 / 3, 0.16 / 3, 0.5])   # step-up, ties at 0.04 * 4 / 3


def test_anderson_rubin_ignores_rows_the_transform_zeroes():
    y, x, z, g = _iv_data(np.random.default_rng(9), pi=0.5)
    pad = 1e-13 * np.ones(30)
    r0 = a.anderson_rubin(y, x, z, g, 0.95)
    r1 = a.anderson_rubin(np.r_[y, pad], np.r_[x, pad], np.r_[z, pad], np.r_[g, 1000 + np.arange(30)],
                          0.95)
    assert r1["clusters"] == r0["clusters"] == 200
    assert r1["lower"] == pytest.approx(r0["lower"]) and r1["upper"] == pytest.approx(r0["upper"])
