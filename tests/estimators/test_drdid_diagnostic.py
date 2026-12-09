"""Simulated-data tests for the exploratory DRDID weights diagnostic (R/drdid_diagnostic.R).

Known properties: Kish effective sample size and normalized weights of planted weight vectors;
a planted handful of treated-looking controls that get propensity scores above 0.95, extreme
weights and the bulk of the ATT; a planted occupation whose removal moves the ATT by a known
amount; and, without planted problems, every DRDID component recovering a known effect tau.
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
SCRIPT = "R/drdid_diagnostic.R"
def _r_packages_ok() -> bool:
    """True when Rscript, run from the repository (so renv activates), can load every package used here."""
    if shutil.which("Rscript") is None:
        return False
    r = subprocess.run(["Rscript", "-e", 'quit(status = as.integer(!all(sapply(c("arrow", "jsonlite", "DRDID"), requireNamespace, quietly = TRUE))))'],
                       cwd=ROOT, capture_output=True)
    return r.returncode == 0


needs_r = pytest.mark.skipif(
    os.environ.get("CI") == "true" or not _r_packages_ok(),
    reason="needs R with arrow, jsonlite and DRDID (run renv::restore() first; it downloads from CRAN)")
TAU = 0.05
COMPONENTS = ("reg_did_rc", "std_ipw_did_rc", "ipw_did_rc", "drdid_rc", "drdid_rc1",
              "drdid_imp_rc", "drdid_imp_rc1")


def _run(df, tmp_path, loo="0"):
    df.to_parquet(tmp_path / "in.parquet")
    subprocess.run(["Rscript", SCRIPT, str(tmp_path / "in.parquet"), str(tmp_path / "out.json"),
                    "3", "employed", loo], cwd=ROOT, check=True, capture_output=True)
    return json.loads((tmp_path / "out.json").read_text())["diagnostic"]["T3_vs_T1"]["employed"]


def _r(expr, tmp_path):
    """Evaluate R code after sourcing the diagnostic; the code writes JSON to `out`."""
    out = tmp_path / "r.json"
    code = (f'suppressPackageStartupMessages(library(jsonlite)); source("{SCRIPT}"); '
            f'out <- "{out}"; {expr}')
    subprocess.run(["Rscript", "-e", code], cwd=ROOT, check=True, capture_output=True)
    return json.loads(out.read_text())


def simulate(seed, n=4000, n_occ=200, planted=0, tau=TAU, planted_age=99.0):
    """Terciles 1 (control) and 3 (treated) with treatment a logit in the covariates, an
    age-dependent trend, and optionally `planted` control rows in the post period with a covariate
    pattern (college, married, male, an age of 90 or 99) that only treated people otherwise have."""
    rng = np.random.default_rng(seed)
    age = rng.integers(20, 64, n).astype(float)
    female = rng.integers(0, 2, n)
    college = rng.integers(0, 2, n)
    married = rng.integers(0, 2, n)
    lin = -0.3 + 0.02 * (age - 40) + 0.4 * college - 0.2 * female
    treat = (rng.random(n) < 1 / (1 + np.exp(-lin))).astype(int)
    post = rng.integers(0, 2, n)
    occ = np.where(treat == 1, rng.integers(0, n_occ // 2, n), rng.integers(n_occ // 2, n_occ, n))
    # the planted pattern: 600 treated at the planted age (everyone else is 20-63) and `planted` controls
    rows = np.flatnonzero((treat == 0) & (post == 1))[:planted]
    if planted:
        for r in (np.flatnonzero(treat == 1)[:600], rows):
            age[r], college[r], married[r], female[r] = planted_age, 1, 1, 0
    prob = 0.6 + 0.006 * (age - 40) * post + tau * treat * post + rng.normal(0, 0.02, n)
    y = (rng.random(n) < np.clip(prob, 0.01, 0.99)).astype(float)
    y[rows] = 0.0  # the planted controls all lost out, which lifts the ATT
    return pd.DataFrame({
        "lost_occ2010": occ, "E_tercile": np.where(treat == 1, 3, 1), "post": post,
        "AGE": age, "SEX": np.where(female == 1, 2, 1), "EDUC": np.where(college == 1, 111, 73),
        "married": married, "DWSUPPWT": rng.uniform(500, 3000, n), "employed": y})


@needs_r
def test_weight_summary_on_known_weights(tmp_path):
    r = _r('w <- c(rep(1, 99), 100); s <- weight_summary(w, rep(1, 100), list(a = 1:100))$a; '
           'write_json(s, out, auto_unbox = TRUE, digits = NA)', tmp_path)
    assert r["kish_ess"] == pytest.approx(199 ** 2 / (99 + 100 ** 2), rel=1e-12)
    assert r["kish_ess_survey_only"] == pytest.approx(100)
    assert r["max_normalized"] == pytest.approx(100 / 199, rel=1e-12)
    assert r["max_over_uniform"] == pytest.approx(100 * 100 / 199, rel=1e-12)
    assert r["share_top1pct_weight"] == pytest.approx(100 / 199, rel=1e-12)


@needs_r
def test_top_share_on_known_contributions(tmp_path):
    r = _r('c <- c(10, rep(0.1, 99)); rel <- c(5, rep(1, 99)); '
           'write_json(list(a = top_share(c, rel, 0.01), b = top_share(c, rel, 0.05), '
           'z = top_share(c, rel, 0.01, c(FALSE, rep(TRUE, 99)))), out, auto_unbox = TRUE, '
           'digits = NA)', tmp_path)
    assert r["a"]["n"] == 1 and r["a"]["share_of_att"] == pytest.approx(10 / 19.9, rel=1e-12)
    assert r["b"]["n"] == 5 and r["b"]["share_of_att"] == pytest.approx(10.4 / 19.9, rel=1e-12)
    assert r["z"]["share_of_att"] == pytest.approx(0.1 / 19.9, rel=1e-12)


@needs_r
def test_reproduces_drdid_and_its_parts(tmp_path):
    r = _run(simulate(1), tmp_path)
    assert r["att_reimplemented"] == pytest.approx(r["att"], abs=1e-12)
    assert r["components"]["drdid_imp_rc"]["att"] == pytest.approx(r["att"], abs=1e-12)
    assert r["imp_part1_residual_did"] + r["imp_part2_local_efficiency"] == pytest.approx(r["att"])
    w = r["weights"]
    assert sum(w[c]["n"] for c in w) == r["n"] == 4000
    # without planted rows the scores are moderate and the weights spread out
    for c in ("cont_pre", "cont_post"):
        assert r["pscore_ipt"][c]["share_above_0.95"] == 0
        assert w[c]["ess_share"] > 0.5


@needs_r
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_components_recover_tau_without_planted_problems(tmp_path, seed):
    r = _run(simulate(seed, n=8000), tmp_path)
    for f in COMPONENTS:
        c = r["components"][f]
        assert abs(c["att"] - TAU) < 4 * c["se"], f
    # the age-specific trend (0.006 per year of age, post vs pre; SE of the difference ~0.0012)
    for k in ("control_survey_weights", "control_ps_weights", "treated"):
        assert r["or_coefficients"][k]["post_minus_pre"]["AGE"] == pytest.approx(0.006, abs=0.004)


@needs_r
def test_planted_extreme_weights_are_found(tmp_path):
    clean = _run(simulate(4), tmp_path)
    r = _run(simulate(4, planted=5, planted_age=90.0), tmp_path)
    ps = r["pscore_ipt"]["cont_post"]
    # the five planted controls share the age of 600 treated: scores above 0.95, below the trim
    assert round(ps["share_above_0.95"] * ps["n"]) == 5 and ps["n_above_0.995"] == 0
    assert r["pscore_ipt"]["cont_pre"]["share_above_0.95"] == 0
    w = r["weights"]["cont_post"]
    assert w["max_over_uniform"] > 20 and w["n_zero_weight"] == 0
    assert w["kish_ess"] < 0.2 * clean["weights"]["cont_post"]["kish_ess"]
    assert sum(w["top5_normalized"]) > 0.15
    # the planted rows (all not employed) move the ATT up; without the top 5% of control weights
    # (the planted rows and the next-oldest controls that would take over their role) the rerun is
    # back near the clean ATT, and without the top 1% part of the way
    assert r["att"] > clean["att"] + 0.1
    drop = r["att_share"]["drop_rerun"]
    assert abs(drop["top5pct_controls"]["att"] - clean["att"]) < 0.3 * (r["att"] - clean["att"])
    assert drop["top1pct_controls"]["dropped_covariate_means"]["AGE"] > 50  # planted rows dropped
    assert clean["att"] < drop["top1pct_controls"]["att"] < r["att"]
    assert r["att_share"]["top1pct_controls"]["share_of_att"] > 0


@needs_r
def test_planted_scores_above_trim_get_zero_weight(tmp_path):
    """DRDID drops controls with a score at or above trim.level = 0.995: one planted control
    beside 600 treated with its covariates."""
    r = _run(simulate(4, planted=1, planted_age=99.0), tmp_path)
    assert r["pscore_ipt"]["cont_post"]["n_above_0.995"] == 1
    assert r["weights"]["cont_post"]["n_zero_weight"] == 1
    assert r["pscore_ipt"]["cont_post"]["quantiles"]["q100"] >= 0.995


@needs_r
def test_leave_one_occupation_out_finds_planted_occupation(tmp_path):
    d = simulate(5, n=3000, n_occ=60)
    planted = 7  # a treated occupation; all its post-period rows employed
    d.loc[(d.lost_occ2010 == planted) & (d.post == 1), "employed"] = 1.0
    d.loc[(d.lost_occ2010 == planted) & (d.post == 0), "employed"] = 0.0
    r = _run(d, tmp_path, loo="1")
    loo = r["loo"]
    assert loo["n_occupations"] == 60 and loo["n_failed"] == 0
    assert loo["occ_min"] == planted
    assert planted in r["att_share"]["top5_occupations"]["occupations"]
    assert loo["top5_occupations"][str(planted)] == pytest.approx(loo["min"])
    assert loo["min"] < r["att"] < loo["max"]


def test_runner_stops_when_the_stored_att_is_not_reproduced():
    from ailabor.analysis import drdid_diag as R
    stored = {"T3_vs_T1": {"employed": {"att": 0.07, "n": 10, "clusters": 3}}}
    same = {"T3_vs_T1": {"employed": {"att": 0.07 + 1e-13, "n": 10, "clusters": 3}}}
    assert R.reproduction(same, stored)["T3_vs_T1"]["employed"]["reproduced"]
    for bad in ({"att": 0.0700001, "n": 10, "clusters": 3}, {"att": 0.07, "n": 11, "clusters": 3}):
        with pytest.raises(SystemExit):
            R.reproduction({"T3_vs_T1": {"employed": bad}}, stored)
