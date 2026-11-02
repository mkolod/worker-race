import pandas as pd
import pytest

from ailabor.analysis import p3_dws as a


def test_decide_rule():
    r = {"p": 0.2, "ci90": (-0.01, 0.02)}
    assert a.decide(r, 0.03) == "no change of practical size"
    assert a.decide({**r, "ci90": (-0.04, 0.02)}, 0.03) == "inconclusive"
    assert a.decide({**r, "p": 0.01}, 0.03) == "change detected"
    assert a.decide(r, 0.03, p_adj=0.04) == "change detected"   # adjusted p takes precedence


def test_sector_groups_and_unknown():
    g = {"construction": [60, 60], "retail": [580, 691]}
    s = a.sector(pd.Series([60, 600, 999, 952]), g)
    assert s.tolist() == ["construction", "retail", "unknown_or_other", "unknown_or_other"]


def test_load_refuses_outcomes_before_freeze(monkeypatch, tmp_path):
    # load() reads the panel's schema before the freeze check; a schema-only stand-in for the
    # gitignored data/processed/p3/dws_person.parquet lets the guard run without the real data
    panel = tmp_path / "dws_person.parquet"
    pd.DataFrame({c: pd.Series(dtype=float) for c in a.PREDETERMINED + a.OUTCOMES}).to_parquet(panel)
    monkeypatch.setattr(a, "PANEL", panel)
    monkeypatch.setattr(a, "frozen", lambda: False)
    with pytest.raises(PermissionError):
        a.load(real_outcomes=True)
    assert not set(a.OUTCOMES) & set(a.PREDETERMINED)


def test_outcomes_definitions():
    c = a.cfg()
    cpi = pd.Series([100.0, 100.0, 110.0, 110.0],
                    index=pd.to_datetime(["2023-01-01", "2023-07-01", "2026-01-01", "2026-07-01"]))
    d = pd.DataFrame({
        "EMPSTAT":   [10, 10, 21, 21, 10, 10, 10],
        "DWWEEKL":   [1000.0, 1000.0, 1000.0, None, 3000.0, 1000.0, 1000.0],
        "DWWEEKC":   [1100.0, 1050.0, None, None, 3000.0, 1200.0, 1200.0],
        "DWWKSUN":   [10.0, 30.0, None, None, 5.0, None, 3.0],
        "DWWKSUN_special": [None, None, 999.0, 997.0, None, 997.0, None],
        "DWHRSWKC":  [40.0, 20.0, None, None, 40.0, 40.0, 40.0],
        "OCC2010":   [10, 20, None, None, 10, 10, 10],
        "lost_occ2010": [10, 10, 10, 10, 10, 10, 10],
        "loss_year": [2023] * 6 + [2025], "YEAR": [2026] * 7, "years_since": [3] * 6 + [1]})
    o = a.outcomes(d, cpi, c)
    # real: lost 1000/100 = 10; current 1100/110 = 10 -> keeps pace; 1050/110 < 10 -> not
    assert o.rho.tolist()[:3] == [1.0, 0.0, 0.0]
    assert pd.isna(o.rho[3])                                  # no lost-job earnings
    assert o.pair_topcoded[4] and o.rho[4] == 0.0             # both capped at 2884.61, CPI rose
    assert o.long_spell.tolist()[:3] == [0.0, 1.0, 1.0]       # 10 wks; 30 wks; never worked since
    assert pd.isna(o.long_spell[3]) and pd.isna(o.long_spell[5])  # don't know
    assert pd.isna(o.long_spell[6])                           # loss under two years before survey
    assert o.fulltime.tolist()[:2] == [1.0, 0.0] and o.same_occ.tolist()[:2] == [1.0, 0.0]


def test_robustness_item11_fills_missing_rho(monkeypatch):
    """Deviation 1: the Manski fills must use the rows where rho is missing."""
    seen = {}
    monkeypatch.setattr(a, "prepare", lambda df, c, period: df)
    monkeypatch.setattr(a, "add_terciles", lambda d, c, *k, **kw: d)
    monkeypatch.setattr(a, "fit", lambda d, ys, **kw: (ys[0], d))
    monkeypatch.setattr(a, "tidy", lambda m, term="EP": seen.setdefault(m[0], m[1]) is None or {})
    s = pd.DataFrame({"rho": [1.0, 0.0, None, None], "employed": [1, 0, 1, 0],
                      "E": 0.0, "loss_year": 2023, "tech": 0, "DWIND1990": 1, "years_since": 1,
                      "E_tercile": 1, "post": 1, "pair_topcoded": False, "DWYEARS": 5,
                      "YEAR": 2024})
    c = {"sample": {"covid_years": [2020, 2021]}}
    a.robustness(s, s[s.rho.notna()], "rho", c, s)
    assert seen["rho_lo"].rho_lo.tolist() == [1.0, 0.0, 0.0, 0.0]
    assert seen["rho_hi"].rho_hi.tolist() == [1.0, 0.0, 1.0, 0.0]


def test_rho_missing_only_without_lost_wage():
    """Section 4.2 (post-run correction 2026-10-28): rho is missing only if DWWEEKL is missing; an
    employed person without current earnings does not satisfy w_now >= w_lost (0)."""
    c = a.cfg()
    cpi = pd.Series([100.0, 110.0], index=pd.to_datetime(["2023-01-01", "2026-01-01"]))
    d = pd.DataFrame({"EMPSTAT": [10, 10], "DWWEEKL": [1000.0, None], "DWWEEKC": [None, 900.0],
                      "DWWKSUN": [3.0, 3.0], "DWWKSUN_special": [None, None],
                      "DWHRSWKC": [40.0, 40.0], "OCC2010": [10, 9999], "lost_occ2010": [10, 10],
                      "loss_year": [2023, 2023], "YEAR": [2026, 2026], "years_since": [3, 3]})
    o = a.outcomes(d, cpi, c)
    assert o.rho[0] == 0.0 and pd.isna(o.rho[1])
    assert o.occ_cause.tolist() == [1.0, 3.0]   # same occupation; occupation not recorded


def test_runner_guard_covers_build_side():
    from ailabor.analysis import p3_corrections, p3_run
    for p in ("src/ailabor/build", "src/ailabor/ingest", "config/dws_coding.yaml",
              "src/ailabor/analysis", "R/p3_corrections.R"):
        assert p in p3_run.FROZEN_PATHS and p in p3_corrections.GUARDED


def test_validation_reads_the_page_export():
    from ailabor.analysis import p3_validation as v
    labels, unsure = v.read_ratings({"t001": {"label": "E0", "unsure": False, "at": "x"},
                                     "t002": {"label": "E3", "unsure": True, "at": "y"},
                                     "t003": "E1"})
    assert labels == {"t001": "E0", "t002": "E3", "t003": "E1"} and unsure == {"t002"}
