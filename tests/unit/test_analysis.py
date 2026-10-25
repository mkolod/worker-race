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
