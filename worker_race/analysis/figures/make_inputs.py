"""Paper 3: tidy inputs for the figures, read from the stored record only.

Presentation only (docs/figure_style.md): no estimation, no data read. Since the post-run
corrections to the preregistration (2026-10-28, author-approved; docs/decisions.md) every number
comes from the corrections run, `findings_corrected.yaml`, as stored; the frozen run
(`findings.yaml`, `findings_deviation1.yaml`, tag prereg-p3-v1) is shown beside it in RESULTS.md.
The only computed values are the 50% intervals:

- 50% interval: β ± t(G − 1; 0.75) · SE, the method of the stored 90% and 95% intervals
  (CR3 SE, t with G − 1 df, G = the stored cluster count after singleton removal). The script
  checks that this method reproduces every stored 90% and 95% endpoint and p-value before writing
  anything (κ − λ included: the corrected run stores its intervals and G).

Usage (repo root): python papers/p3_worker_race/analysis/figures/make_inputs.py [out_dir]
Writes CSVs (pp per sd of exposure) to papers/p3_worker_race/figures/data/ by default.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
PAPER = ROOT / "papers" / "p3_worker_race"
FINDINGS = PAPER / "analysis" / "findings_corrected.yaml"
SOURCE = FINDINGS.name
LEVELS = (0.5, 0.9, 0.95)
OUTCOMES = {"employed": "H1 employed at survey", "rho": "H2 ρ, kept pace with lost wage",
            "long_spell": "H3 long jobless spell"}
MEASURES = {
    "exp_eloundou_human_beta": ("Eloundou human β (primary)", "Same rubric"),
    "exp_eloundou_gpt4_beta": ("Eloundou GPT-4 β", "Same rubric"),
    "exp_eloundou_human_alpha": ("Eloundou human α", "Same rubric"),
    "exp_eloundou_gpt4_alpha": ("Eloundou GPT-4 α", "Same rubric"),
    "exp_eloundou_human_gamma": ("Eloundou human γ", "Same rubric"),
    "exp_eloundou_gpt4_gamma": ("Eloundou GPT-4 γ", "Same rubric"),
    "exp_elotask_pre2022_human_beta": ("Pre-2022 tasks, human β", "Same rubric"),
    "exp_aioe": ("Felten AIOE", "Other O*NET-based"),
    "exp_sml": ("Brynjolfsson et al. SML", "Independent sources"),
    "exp_webb_pct_ai": ("Webb AI, v0.2 percentiles", "Independent sources"),
    "exp_webb_ai": ("Webb AI, v0.1", "Independent sources"),
    "exp_webb_pct_robot": ("Webb robots", "Placebo treatments"),
    "exp_ad_rti": ("Autor–Dorn routine intensity", "Placebo treatments"),
}


def intervals(beta: float, se: float, df: int) -> dict[str, float]:
    out = {"estimate": 100 * beta}
    for lv in LEVELS:
        t = stats.t.ppf(1 - (1 - lv) / 2, df)
        out[f"lower_{lv}"] = 100 * (beta - t * se)
        out[f"upper_{lv}"] = 100 * (beta + t * se)
    return out


def row(r: dict, **extra) -> dict:
    """Stored estimate as a tidy row in pp, after checking the interval method reproduces it."""
    df = r["clusters"] - 1
    iv = intervals(r["beta"], r["se"], df)
    for lv, key in ((0.9, "ci90"), (0.95, "ci95")):
        stored = [100 * v for v in r[key]]
        got = [iv[f"lower_{lv}"], iv[f"upper_{lv}"]]
        if max(abs(a - b) for a, b in zip(stored, got)) > 1e-9:
            raise ValueError(f"t(G-1) does not reproduce the stored {key}: {extra}")
    p = 2 * stats.t.sf(abs(r["beta"] / r["se"]), df)
    if abs(p - r["p"]) > 1e-9:
        raise ValueError(f"t(G-1) does not reproduce the stored p: {extra}")
    return {**extra, **iv, "se": 100 * r["se"], "p": r["p"], "n": r["n"], "clusters": r["clusters"]}


def build(out: Path) -> dict[str, pd.DataFrame]:
    d = yaml.safe_load(FINDINGS.read_text())
    tables: dict[str, pd.DataFrame] = {}

    # Confirmatory H1-H3. Romano-Wolf p and label from the corrected bootstrap (v3, C11); the
    # defective v1-v2.1 values stay in findings_corrected.yaml as provenance.
    rw = {r["outcome"]: r for r in yaml.safe_load(
        (PAPER / "analysis" / "postfreeze_v3.yaml").read_text())["C11_rw"]["rows"]}
    tables["confirmatory"] = pd.DataFrame([
        row(r, outcome=r["outcome"], label=OUTCOMES[r["outcome"]], hypothesis=r["hypothesis"],
            p_rw=rw[r["outcome"]]["p_rw_corrected"], decision=rw[r["outcome"]]["label_corrected"],
            family="Confirmatory (Romano–Wolf, corrected)")
        for r in d["confirmatory"]])

    # Acceleration κ − λ (secondary, BH family over the three outcomes).
    tables["acceleration"] = pd.DataFrame([
        row(d["acceleration"][o]["kappa_minus_lambda"], outcome=o, label=OUTCOMES[o],
            q_bh=d["acceleration"][o]["kappa_minus_lambda"]["q_bh"],
            family="Acceleration κ − λ (secondary, per loss year)") for o in OUTCOMES])

    # Event study, with the 2019 reference year at 0.
    es = []
    for o, v in d["event_study"].items():
        for c in v["coefs"]:
            es.append(row(c, outcome=o, label=OUTCOMES[o], loss_year=c["loss_year"],
                          reference=False, pretest_F=v["pretest"]["F"],
                          pretest_df1=v["pretest"]["df"][0], pretest_df2=v["pretest"]["df"][1],
                          pretest_p=v["pretest"]["p"]))
        es.append({"outcome": o, "label": OUTCOMES[o], "loss_year": 2019, "reference": True,
                   "estimate": 0.0, **{f"{s}_{lv}": 0.0 for lv in LEVELS for s in ("lower", "upper")},
                   "pretest_F": v["pretest"]["F"], "pretest_df1": v["pretest"]["df"][0],
                   "pretest_df2": v["pretest"]["df"][1], "pretest_p": v["pretest"]["p"]})
    tables["event_study"] = pd.DataFrame(es)

    # Rambachan-Roth (HonestDiD, 95%, average of the post-period event-study coefficients).
    hd = []
    for o, v in d["secondary"]["r_reference"]["honestdid"].items():
        orig = v["original"][0]
        hd.append({"outcome": o, "label": OUTCOMES[o], "set": "Original (exact parallel trends)",
                   "Mbar": 0.0, "lower": 100 * orig["lb"][0], "upper": 100 * orig["ub"][0]})
        for r in v["robust"]:
            hd.append({"outcome": o, "label": OUTCOMES[o], "set": f"M̄ = {r['Mbar']:g}",
                       "Mbar": r["Mbar"], "lower": 100 * r["lb"], "upper": 100 * r["ub"]})
    tables["honestdid"] = pd.DataFrame(hd)

    # Exposure measures (section 8) and placebo treatments (section 9), one figure (prereg §8).
    ms = []
    for r in d["confirmatory"]:
        ms.append(row(r, outcome=r["outcome"], label=OUTCOMES[r["outcome"]],
                      measure="exp_eloundou_human_beta"))
    for o, v in d["by_measure"].items():   # BH family: 10 measures x 3 outcomes (section 7)
        ms += [row(r, outcome=o, label=OUTCOMES[o], measure=r["measure"], q_bh=r["q_bh"])
               for r in v]
    for o, v in d["placebo_treatments"].items():
        ms += [row(r, outcome=o, label=OUTCOMES[o], measure=r["measure"]) for r in v
               if r["measure"] != "exp_aioe"]  # AIOE is already in by_measure (same estimate)
    ms = pd.DataFrame(ms)
    ms["measure_label"] = ms["measure"].map(lambda m: MEASURES[m][0])
    ms["group"] = ms["measure"].map(lambda m: MEASURES[m][1])
    tables["measures"] = ms

    # Robustness items 1-11 (item 11 on the whole sample, as deviation 1) and the placebo date.
    rb = []
    for r in d["confirmatory"]:
        rb.append(row(r, outcome=r["outcome"], label=OUTCOMES[r["outcome"]],
                      check="Main estimate", source=SOURCE))
    for o, v in d["robustness"].items():
        for r in v:
            rb.append(row(r, outcome=o, label=OUTCOMES[o], check=r["check"], source=SOURCE))
    for o, r in d["placebo_date"].items():
        rb.append(row(r, outcome=o, label=OUTCOMES[o], check="Placebo date (break at 2018)",
                      source=SOURCE))
    tables["robustness"] = pd.DataFrame(rb)

    # Plain-language version: the three outcomes, 95% only, recoded so that left = worse recovery
    # (H3 shown as "back at work within six months" = 1 - long spell, so its sign flips).
    plain = []
    lab = {"employed": "Working at the survey",
           "rho": "Working and back at old weekly pay, among those with old pay recorded",
           "long_spell": "Back at work within six months"}
    for r in d["confirmatory"]:
        x = row(r, outcome=r["outcome"])
        sgn = -1.0 if r["outcome"] == "long_spell" else 1.0
        lo, hi = sorted((sgn * x["lower_0.95"], sgn * x["upper_0.95"]))
        plain.append({"outcome": r["outcome"], "label": lab[r["outcome"]], "estimate": sgn * x["estimate"],
                      "lower_0.95": lo, "upper_0.95": hi})
    tables["popsci_headline"] = pd.DataFrame(plain)
    pw = yaml.safe_load((PAPER / "analysis" / "power" / "rule10_achieved_power.yaml").read_text())
    rows = []
    for r in pw["confirmatory"]:
        g = {x["theta_in_delta"]: x["power"] for x in r["power_grid"]}
        for th, size in ((1.0, "3 in 100"), (2.0, "6 in 100")):
            rows.append({"outcome": r["outcome"], "label": lab[r["outcome"]], "size": size,
                         "power": 100 * g[th]})
    tables["popsci_power"] = pd.DataFrame(rows)

    out.mkdir(parents=True, exist_ok=True)
    for name, t in tables.items():
        t.to_csv(out / f"{name}.csv", index=False, float_format="%.10g")
    return tables


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PAPER / "figures" / "data"
    for name, t in build(out).items():
        print(f"{name}: {len(t)} rows")
