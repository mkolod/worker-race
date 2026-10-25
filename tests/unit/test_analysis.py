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


def test_load_refuses_outcomes_before_freeze(monkeypatch):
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
