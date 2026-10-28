"""Simulated-data tests for the exploratory DRDID-vs-FE check (ailabor.analysis.p3_explore_drdid).

Known parameters: a true treat x post effect tau, with post-period composition that shifts toward
low-effect occupations in the treated tercile and a sector x post shock concentrated in the treated
tercile's sectors. Then the covariates-only DiD (S1) is biased, and adding occupation and
sector x loss-year fixed effects (S4) recovers tau. Without confounding, both recover tau.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ailabor.analysis import p3_explore_drdid as x

TAU = 0.05


def simulate(confound: bool, seed: int = 0, n: int = 3000, n_occ: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    occ = np.arange(n_occ)
    tercile = np.where(occ < n_occ // 2, 1, 3)
    a_occ = rng.normal(0, 0.15, n_occ)
    sector = np.where(tercile == 3, rng.integers(0, 3, n_occ), rng.integers(2, 5, n_occ))
    post = rng.integers(0, 2, n)
    # composition: after 2022, treated-tercile losses come more often from low-a occupations
    p = np.ones(n_occ)
    o = np.empty(n, dtype=int)
    for i in range(n):
        if confound and post[i] == 1:
            w = np.where(tercile == 3, np.exp(-8 * a_occ), 1.0)
        else:
            w = p
        o[i] = rng.choice(occ, p=w / w.sum())
    loss_year = np.where(post == 1, rng.choice([2023, 2024, 2025], n),
                         rng.choice([2015, 2016, 2017, 2018, 2019], n))
    s = sector[o]
    shock = np.where(confound & (post == 1) & (s <= 1), -0.08, 0.0)
    age = rng.integers(20, 65, n)
    female = rng.integers(0, 2, n)
    treat = (tercile[o] == 3).astype(float)
    prob = 0.6 + a_occ[o] + shock + TAU * treat * post - 0.002 * (age - 40) + rng.normal(0, 0.02, n)
    y = (rng.random(n) < np.clip(prob, 0.01, 0.99)).astype(float)
    return pd.DataFrame({
        "lost_occ2010": o, "sector": s, "loss_year": loss_year, "post": post,
        "E_tercile": tercile[o], "AGE": age, "SEX": np.where(female == 1, 2, 1),
        "EDUC": rng.choice([73, 111], n), "married": rng.integers(0, 2, n),
        "DWSUPPWT": rng.uniform(500, 3000, n), "employed": y})


SPECS = {k: v for k, v in x.SPECS.items() if not k.startswith("S5")}  # S5 needs eq. (1) columns


def by_spec(d: pd.DataFrame) -> dict:
    rows = x.run(d, outcomes=("employed",), contrasts=(3,), specs=SPECS)
    return {r["spec"][:2]: r for r in rows}


def test_design_matches_drdid_sample():
    d = simulate(False)
    d.loc[::10, "employed"] = np.nan
    s = x.design(d, 3, "employed")
    assert set(s.E_tercile) == {1, 3}
    assert s.employed.notna().all() and len(s) == d.employed.notna().sum()
    assert (s.TP == s.treat * s.post).all()


@pytest.mark.parametrize("seed", [1, 2])
def test_fixed_effects_remove_composition_and_sector_shocks(seed):
    r = by_spec(simulate(True, seed))
    assert abs(r["S4"]["beta"] - TAU) < 3 * r["S4"]["se"]
    assert r["S4"]["ci95"][0] < TAU < r["S4"]["ci95"][1]
    # the covariates-only DiD is pulled away from tau by both confounders
    assert r["S1"]["beta"] < TAU - 0.04


def test_all_specs_recover_tau_without_confounding():
    r = by_spec(simulate(False, 3))
    for k in ("S0", "S1", "S2", "S3", "S4"):
        assert abs(r[k]["beta"] - TAU) < 3.5 * r[k]["se"], k
        assert r[k]["clusters"] <= 120 and r[k]["n"] <= 3000
