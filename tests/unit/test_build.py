import numpy as np
import pandas as pd
import pytest

from ailabor.build import crosswalks as cw
from ailabor.build import exposure as ex
from ailabor.build import panels as pn

# --- crosswalks ----------------------------------------------------------------------------------

def test_soc_pattern_specificity():
    assert cw.soc_pattern("11-1011")[1] == 6
    rx, fixed = cw.soc_pattern("13-1020")          # broad group: trailing 0 is free
    assert fixed == 5 and rx.fullmatch("13-1022") and not rx.fullmatch("13-1031")
    rx, fixed = cw.soc_pattern("13-20XX")
    assert fixed == 4 and rx.fullmatch("13-2099")
    assert cw.soc_pattern("none") is None


def test_match_soc_prefers_most_specific_and_rejects_ties():
    pats = pd.DataFrame({"census": ["0800", "0960", "0850"],
                         "soc": ["13-2011", "13-20XX", "13-2050"]})
    m = cw.match_soc(["13-2011", "13-2099", "13-2051", "99-9999"], pats).set_index("soc")
    assert m.loc["13-2011", "census"] == "0800"        # exact beats the residual X group
    assert m.loc["13-2051", "census"] == "0850"        # broad group beats 13-20XX
    assert m.loc["13-2099", "census"] == "0960"
    assert "99-9999" not in m.index
    with pytest.raises(ValueError):
        cw.match_soc(["13-2011"], pd.DataFrame({"census": ["1", "2"], "soc": ["13-201X", "13-2010"]}))


def test_parse_collapse():
    raw = pd.DataFrame({0: ["title", "2012 Code", None, "0010", None, None],
                        1: [None] * 6,
                        2: [None, None, "2010 Code", None, "0010", "0030"],
                        3: [None] * 6})
    out = cw.parse_collapse(raw)
    assert out.values.tolist() == [["0010", "0010"], ["0030", "0010"]]


def test_cps_occ_map_must_be_a_function():
    ok = pd.DataFrame({"YEAR": [2020, 2020], "OCC": [10, 10], "OCC2010": [10, 10]})
    assert len(cw.cps_occ_to_occ2010(ok)) == 1
    bad = pd.DataFrame({"YEAR": [2020, 2020], "OCC": [10, 10], "OCC2010": [10, 20]})
    with pytest.raises(ValueError):
        cw.cps_occ_to_occ2010(bad)


# --- exposure ------------------------------------------------------------------------------------

def test_aggregate_weights_and_imputed_share():
    scores = pd.DataFrame({"soc": ["11-1011", "11-1021", "11-1031"], "x": [1.0, 3.0, 5.0]})
    s2c = pd.DataFrame({"soc": ["11-1011", "11-1021", "11-1031"], "census": ["A", "A", "B"]})
    c2o = pd.DataFrame({"census": ["A", "B"], "occ2010": [10, 20]})
    w = pd.Series({"11-1011": 1.0, "11-1021": 3.0})          # 11-1031 has no OEWS count
    out = ex.aggregate(scores, s2c, c2o, w, "m").set_index("occ2010")
    assert out.loc[10, "x"] == pytest.approx((1 * 1 + 3 * 3) / 4)
    assert out.loc[10, "m_n_soc"] == 2 and out.loc[10, "m_wt_imputed"] == 0
    assert out.loc[20, "x"] == 5.0 and out.loc[20, "m_wt_imputed"] == 1.0


def test_group_fill_uses_broad_group_of_residual_code():
    scores = pd.DataFrame({"soc": ["21-2011", "21-2021", "21-1011"], "x": [2.0, 4.0, 100.0]})
    pats = pd.DataFrame({"census": ["2060"], "soc": ["21-2099"]})
    c2o = pd.DataFrame({"census": ["2060"], "occ2010": [2060]})
    out = ex.group_fill(scores, pats, c2o, pd.Series(dtype=float), {2060}, "m")
    assert out.loc[0, "x"] == pytest.approx(3.0)          # 21-20xx only, not 21-1011
    assert out.loc[0, "m_group_width"] == 5


def test_eloundou_soc_and_rti():
    occ = pd.DataFrame({"O*NET-SOC Code": ["11-1011.00", "11-1011.03"],
                        **{f"{p}_rating_{k}": [0.2, 0.4] for p in ("dv", "human")
                           for k in ("alpha", "beta", "gamma")}})
    out = ex.eloundou_soc(occ)
    assert out.soc.tolist() == ["11-1011"] and out.eloundou_human_beta[0] == pytest.approx(0.3)
    r = ex.rti([np.e, 1.0], [np.e ** 2, 1.0], [1.0, 0.0])
    assert r[0] == pytest.approx(1.0) and np.isnan(r[1])


def test_oews_weights_keeps_detailed_national_rows():
    o = pd.DataFrame({"AREA_TYPE": ["1", "1", "1"], "O_GROUP": ["total", "detailed", "detailed"],
                      "OCC_CODE": ["00-0000", "11-1011", "11-1021"],
                      "TOT_EMP": ["140,886,310", "1,000", "**"]})
    w = ex.oews_weights(o)
    assert w["11-1011"] == 1000 and np.isnan(w["11-1021"]) and "00-0000" not in w


# --- DWS panel -----------------------------------------------------------------------------------

CFG = {"special_from": {"DWWKSUN": 996, "DWWEEKL": 9999.96},
       "unavailable": {"DWWEEKL": [2024]},
       "topcodes": {"DWWKSUN": {2018: 52, 2024: 54}},
       "loss_year_codes": [1, 2, 3]}


def test_clean_dws_codes_loss_year_and_topcodes():
    df = pd.DataFrame({"YEAR": [2018, 2018, 2024, 2024],
                       "DWLASTWRK": [1, 95, 1, 3],
                       "DWWKSUN": [52, 997, 10, 54],
                       "DWWEEKL": [500.0, 9999.99, 700.0, 0.0]})
    out = pn.clean_dws(df, CFG)
    assert out.loss_year.tolist()[0] == 2017 and pd.isna(out.loss_year[1])
    assert out.loss_year[2] == 2023 and out.loss_year[3] == 2021
    assert pd.isna(out.DWWKSUN[1]) and pd.isna(out.DWWKSUN_topcoded[1])
    assert out.DWWKSUN_topcoded[0] and not out.DWWKSUN_topcoded[2] and out.DWWKSUN_topcoded[3]
    assert pd.isna(out.DWWEEKL[1]) and out.DWWEEKL[2:].isna().all()   # 2024 unavailable


def test_lost_occ2010_same_wave_identity_and_unknown():
    # 8420 is not a current OCC in 2018 but is a valid OCC2010 code (assigned to OCC 99 in 2020).
    occ_map = pd.DataFrame({"year": [2018, 2020, 2020], "occ": [10, 15, 99],
                            "occ2010": [10, 20, 8420]})
    df = pd.DataFrame({"YEAR": [2020, 2018, 2018, 2020], "DWOCC": [15, 8420, 9990, 9990]})
    out = pn.lost_occ2010(df, occ_map)
    assert out.lost_occ2010.tolist()[:2] == [20, 8420]
    assert out.lost_occ2010_source.tolist()[:2] == ["same_wave_occ", "identity_2010_scheme"]
    assert out.lost_occ2010[2:].isna().all()


def test_patch_dwweekl_fills_one_wave_from_census():
    df = pd.DataFrame({"YEAR": [2024, 2024, 2024, 2018], "HRHHID": [1, 2, 3, 1],
                       "HRHHID2": [10, 10, 10, 10], "LINENO": [1, 1, 1, 1],
                       "DWWEEKL": [np.nan, np.nan, np.nan, 500.0],
                       "DWWEEKL_topcoded": pd.array([pd.NA, pd.NA, pd.NA, False], dtype="boolean")})
    census = pd.DataFrame({"HRHHID": [1, 2], "HRHHID2": [10, 10], "PULINENO": [1, 1],
                           "PTSD25": [4, -1], "PRSLWKLY": [123456, -9], "PTSLWKLY": [1, -1],
                           "PRSCWKLY": [-1, -1]})
    out = pn.patch_dwweekl(df, census)
    assert out.DWWEEKL.tolist()[0] == pytest.approx(1234.56)
    assert out.DWWEEKL[1:3].isna().all() and out.DWWEEKL[3] == 500.0      # -9 and unlinked
    assert out.DWWEEKL_source.tolist()[0] == "census_pub" and out.DWWEEKL_source[3] == "ipums"
    assert out.DWWEEKL_topcoded[0] and not out.DWWEEKL_topcoded[3]


def test_unchanged_since_and_task_scores():
    labels = pd.DataFrame({"O*NET-SOC Code": ["11-1011.00"] * 3 + ["11-1011.03"],
                           "Task ID": [1, 2, 3, 4],
                           "Task": ["Do A.", "Do  b.", "New task.", "Do D."],
                           "gpt4_exposure": ["E1", "E2", "E0", "E1"],
                           "human_exposure_agg": ["E0", "E2", "E2", "E1"]})
    old = pd.DataFrame({"Task ID": [1, 2, 3, 4], "Task": ["do a.", "Do b.", "Old task.", "Do D."]})
    same = ex.unchanged_since(labels, old)
    assert same.tolist() == [True, True, False, True]
    sc = ex.task_scores(labels, same, "t").set_index("soc")
    # 11-1011.00 keeps tasks 1, 2: gpt4 beta = (1 + 0.5) / 2; 11-1011.03: 1. SOC mean = 0.875.
    assert sc.loc["11-1011", "t_gpt4_beta"] == pytest.approx(0.875)
    assert sc.loc["11-1011", "t_human_gamma"] == pytest.approx((0.5 + 1.0) / 2)


def test_sml_dwa_filters_and_reverses():
    q = {f"q{i}": [3.0, 4.0, 2.0, 5.0] for i in range(1, 22)}
    r = pd.DataFrame({"dwa_id": ["A", "A", "A", "A"], "understand": [5, 5, 2, 4], **q})
    r.loc[0, "q1"] = 1.0                                  # rows 0, 1 vary; row 2 misunderstands
    r.loc[1, "q15"] = 5.0
    ph = pd.DataFrame({"dwa_id": ["A", "A"], "understand": [3, 1], "q22": [1, 5], "q23": [2, 5]})
    d = ex.sml_dwa(r, ph).set_index("dwa_id")
    # row 3 (all 5s) has zero variance and is dropped: medians of rows 0 and 1
    assert d.loc["A", "q1"] == pytest.approx(2.5) and d.loc["A", "q3"] == pytest.approx(3.5)
    assert d.loc["A", "qD"] == pytest.approx(4.0)        # max of medians q15 (4.0) .. q18 (3.5)
    assert d.loc["A", "q22"] == 5.0 and d.loc["A", "q23"] == 4.0


def test_sml_onet_weights_and_soc():
    dwa = pd.DataFrame({"dwa_id": ["A", "B"], **{c: [2.0, 4.0] for c in ex.SML_ITEMS}})
    t2d = pd.DataFrame({"Task ID": [1, 1, 2, 3], "DWA ID": ["A", "B", "B", "Z"]})
    tr = pd.DataFrame({"O*NET-SOC Code": ["11-1011.00"] * 3 + ["11-1011.03"],
                       "Task ID": [1, 2, 3, 2], "Scale ID": ["IM"] * 4,
                       "Data Value": [3.0, 1.0, 5.0, 4.0]})
    o = ex.sml_onet(dwa, t2d, tr).set_index("O*NET-SOC Code")
    # task 1 = 3, task 2 = 4, task 3 unrated (dropped): weights 3/4 and 1/4
    assert o.loc["11-1011.00", "sml"] == pytest.approx(3.25)
    assert o.loc["11-1011.00", "sml_vm"] == pytest.approx(0.75 * 0.25 ** 2 + 0.25 * 0.75 ** 2)
    assert o.loc["11-1011.00", "sml_n_tasks"] == 2 and o.loc["11-1011.03", "sml_vm"] == 0
    s = ex.sml_soc(o.reset_index())
    assert s.sml[0] == pytest.approx(3.625) and s.sml_sd[0] == pytest.approx(np.sqrt(0.1875 / 2))


def test_webb_occ1990dd_to_occ2010_and_soc():
    v2 = pd.DataFrame({"occ1990dd": [4, 7, 8], "lswt2010": [1.0, 3.0, 5.0],
                       "pct_ai": [10.0, 50.0, np.nan], "pct_software": [1.0, 2.0, 3.0],
                       "pct_robot": [5.0, 5.0, 5.0]})
    xw = pd.DataFrame({"occ": ["10", "20", "30", "40"], "occ1990dd": [4, 4, 7, 8]})
    c2o = pd.DataFrame({"census": ["0010", "0020", "0030", "0040"], "occ2010": [10, 10, 10, 20]})
    o = ex.webb_occ1990dd_to_occ2010(v2, xw, c2o).set_index("occ2010")
    # cell 10: occ1990dd 4 once (not twice) and 7, weights 1 and 3
    assert o.loc[10, "webb_pct_ai"] == pytest.approx(40.0) and o.loc[10, "webb_n_occ1990dd"] == 2
    assert np.isnan(o.loc[20, "webb_pct_ai"]) and o.loc[20, "webb_pct_software"] == 3.0
    v1 = pd.DataFrame({"onetsoccode": ["11-1011.00", "11-1011.03"], "ai_score": [0.2, 0.4],
                       "software_score": [0.1, 0.1], "robot_score": [0.0, 0.2]})
    s = ex.webb_soc(v1)
    assert s.soc.tolist() == ["11-1011"] and s.webb_ai[0] == pytest.approx(0.3)
