"""Paper 3: LaTeX table rows and number macros for the manuscript, supplement and plain-language version.

Presentation only. Every number is read from the stored outputs of the frozen run and its logged
successors, never re-estimated:

- ../analysis/findings.yaml               frozen run (tag prereg-p3-v1, 2026-10-25)
- ../analysis/findings_deviation1.yaml    deviation 1 (robustness item 11)
- ../analysis/findings_corrected.yaml     corrections run (2026-10-28, author-approved)
- ../analysis/exploratory_drdid_fe.yaml   exploratory S0-S5 check (2026-10-28)
- ../analysis/power/*.yaml|json           post-freeze power report and planted effects (2026-10-31)
- ../analysis/dryrun/*.csv                dry run on simulated outcomes (before the freeze; -2 Delta late)
- ../analysis/postfreeze_v2.yaml          post-freeze analyses C1-C9 for manuscript v2 (2026-11-16)
- ../analysis/v32_counts.yaml             v3.2 descriptive counts for the S2/S3 reconciliation (2026-11-22)
- ../analysis/v34_counts.yaml             v3.4 descriptive counts, eligible and usable N per Table S28 cell (2026-11-22)

The only arithmetic is unit scaling (x100 for percentage points), rounding, exp() of stored
hazard-ratio interval ends, t(G - 1) intervals of stored estimates and SEs where only the SE is
stored (C9 trims, between-group differences carry stored intervals), and the largest absolute frozen-vs-corrected difference of the three
confirmatory estimates (a check that the two records agree). Writes tables/*.tex (rows only; table
environments and headers are in paper.tex and supplement.tex) and tables/macros.tex.

Usage (any cwd): python papers/p3_worker_race/paper/make_tables.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
AN = HERE.parent / "analysis"
OUT = HERE / "tables"

F = yaml.safe_load((AN / "findings_corrected.yaml").read_text())
FROZEN = yaml.safe_load((AN / "findings.yaml").read_text())
DEV1 = yaml.safe_load((AN / "findings_deviation1.yaml").read_text())
EXPL = yaml.safe_load((AN / "exploratory_drdid_fe.yaml").read_text())
POW = yaml.safe_load((AN / "power" / "rule10_achieved_power.yaml").read_text())
PLANT = json.loads((AN / "power" / "rule10_planted.json").read_text())
RULE9 = json.loads((AN / "power" / "rule9_from_dryrun.json").read_text())
PF = yaml.safe_load((AN / "postfreeze_v2.yaml").read_text())
V32 = yaml.safe_load((AN / "v32_counts.yaml").read_text())  # v3.2 descriptive counts (S2/S3)
V3RW = {r["outcome"]: r for r in yaml.safe_load((AN / "postfreeze_v3.yaml").read_text())["C11_rw"]["rows"]}

OUTS = ["employed", "rho", "long_spell"]
TAG = {"employed": "Emp", "rho": "Rho", "long_spell": "Ls"}
NAME = {"employed": "Re-employed at survey", "rho": "Kept pace ($\\rho$)", "long_spell": "Long jobless spell"}
SHORT = {"employed": "re-employed", "rho": "kept pace", "long_spell": "long spell"}
WEBB = "\\textsuperscript{W}"

MACROS: list[str] = []


def num(x: float, d: int = 1, sign: bool = False) -> str:
    """Format a number for LaTeX text mode, with a typographic minus."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "---"
    if abs(x) < 0.5 * 10 ** (-d):
        x = 0.0
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    if s.startswith("+0.") and float(s) == 0:
        s = s[1:]
    return s.replace("-", "$-$")


def pp(x: float, d: int = 1, sign: bool = False) -> str:
    return num(100 * x, d, sign)


def pv(p: float) -> str:
    if p < 0.001:
        return "$<$0.001"
    if p < 0.01:
        return f"{p:.3f}"
    return f"{p:.2f}"


def ci(lohi, scale=100.0, d=1) -> str:
    return f"[{num(scale * lohi[0], d)}, {num(scale * lohi[1], d)}]"


def cito(lohi, scale=100.0, d=1) -> str:
    return f"{num(scale * lohi[0], d)} to {num(scale * lohi[1], d)}"


def intc(n: int) -> str:
    return f"{int(n):,}"


def mac(name: str, val) -> None:
    assert name.isalpha(), name
    assert not any(m.startswith(f"\\newcommand{{\\{name}}}") for m in MACROS), f"duplicate macro {name}"
    MACROS.append(f"\\newcommand{{\\{name}}}{{{val}}}")


def write(name: str, rows: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text("\n".join(rows) + "\n")


# ------------------------------------------------------------------ sample
mac("Nall", intc(F["n"]))
mac("Gall", intc(F["clusters"]))
mac("Npre", intc(F["pre"]))
mac("Npost", intc(F["post"]))

# ------------------------------------------------------------------ confirmatory (Table 1)
rows = []
maxdiff = 0.0
for r in F["confirmatory"]:
    o, t = r["outcome"], TAG[r["outcome"]]
    fr = next(x for x in FROZEN["confirmatory"] if x["outcome"] == o)
    maxdiff = max(maxdiff, abs(fr["beta"] - r["beta"]), abs(fr["se"] - r["se"]))
    mac(f"c{t}b", pp(r["beta"], sign=True))
    mac(f"c{t}se", pp(r["se"], 2))
    mac(f"c{t}cin", cito(r["ci90"]))
    mac(f"c{t}cif", cito(r["ci95"]))
    mac(f"c{t}lof", pp(r["ci95"][0]))
    mac(f"c{t}hif", pp(r["ci95"][1]))
    mac(f"c{t}lon", pp(r["ci90"][0]))
    mac(f"c{t}hin", pp(r["ci90"][1]))
    mac(f"c{t}p", pv(r["p"]))
    mac(f"c{t}rw", f"{V3RW[o]['p_rw_corrected']:.2f}")  # corrected in v3 (C11)
    mac(f"c{t}n", intc(r["n"]))
    mac(f"c{t}g", intc(r["clusters"]))
    mac(f"c{t}cro", f"{100 * (1 - r['se_cr1'] / r['se']):.0f}")
    pos = []
    lo, hi = r["ci90"]
    pos.append("contains 0" if lo < 0 < hi else "excludes 0")
    if lo > -0.03 and hi < 0.03:
        pos.append("inside $\\pm\\Delta$")
    else:
        pos.append("reaches past " + ("$-\\Delta$" if lo <= -0.03 else "") + (" and " if lo <= -0.03 and hi >= 0.03 else "") + ("$+\\Delta$" if hi >= 0.03 else ""))
    rows.append(
        f"{r['hypothesis']} {NAME[o]} & {pp(r['beta'], sign=True)} & {pp(r['se'], 2)} & {ci(r['ci90'])} & {ci(r['ci95'])} & "
        f"{pv(r['p'])} & {V3RW[o]['p_rw_corrected']:.2f} & {intc(r['n'])} & {r['clusters']} & {'; '.join(pos)} & \\emph{{{V3RW[o]['label_corrected']}}} \\\\"
    )
write("confirmatory.tex", rows)
mac("frozenDiff", f"{maxdiff:.0e}".replace("e-", "\\times 10^{-").replace("e+", "\\times 10^{") + "}")

# ------------------------------------------------------------------ pre-trends and event study
rows = []
years = [2015, 2016, 2017, 2018, 2023, 2024, 2025]
es = F["event_study"]
for o in OUTS:
    pt = es[o]["pretest"]
    t = TAG[o]
    mac(f"pt{t}F", f"{pt['F']:.2f}")
    mac(f"pt{t}p", f"{pt['p']:.2f}")
    mac(f"pt{t}df", f"({int(pt['df'][0])}, {int(pt['df'][1])})")
for y in years:
    cells = []
    for o in OUTS:
        c = next((x for x in es[o]["coefs"] if int(x["loss_year"]) == y), None)
        cells.append("(no cohort)" if c is None else f"{pp(c['beta'], sign=True)} {ci(c['ci95'])}, {pv(c['p'])}")
    rows.append(f"{y} & " + " & ".join(cells) + " \\\\")
rows.append("\\midrule")
rows.append("Pre-trend $F$ (df), $p$ & " + " & ".join(
    f"{es[o]['pretest']['F']:.2f} ({int(es[o]['pretest']['df'][0])}, {int(es[o]['pretest']['df'][1])}), {es[o]['pretest']['p']:.2f}" for o in OUTS) + " \\\\")
write("event_study.tex", rows)
for o in OUTS:
    for y in (2023, 2024, 2025):
        c = next((x for x in es[o]["coefs"] if int(x["loss_year"]) == y), None)
        if c is not None:
            w = {2023: "A", 2024: "B", 2025: "C"}[y]
            mac(f"es{TAG[o]}{w}", pp(c["beta"], sign=True))
            mac(f"es{TAG[o]}{w}ci", cito(c["ci90"]))
            mac(f"es{TAG[o]}{w}p", pv(c["p"]))

# ------------------------------------------------------------------ HonestDiD
hd = F["secondary"]["r_reference"]["honestdid"]
rows = []
orig = " & ".join(ci([hd[o]["original"][0]["lb"][0], hd[o]["original"][0]["ub"][0]]) for o in OUTS)
rows.append(f"Exact parallel trends & {orig} \\\\")
for m in (0.5, 1, 2):
    cells = []
    for o in OUTS:
        rr = next(x for x in hd[o]["robust"] if float(x["Mbar"]) == float(m))
        cells.append(ci([rr["lb"], rr["ub"]]))
        if m == 1:
            mac(f"hd{TAG[o]}", cito([rr["lb"], rr["ub"]]))
    lab = f"$\\bar M = {m:g}$" + (" (preregistered primary)" if m == 1 else "")
    rows.append(f"{lab} & " + " & ".join(cells) + " \\\\")
write("honestdid.tex", rows)

# ------------------------------------------------------------------ placebos
rows = []
pd_ = F["placebo_date"]
rows.append("Placebo date (break at 2018, within 2015--2019) & " + " & ".join(
    f"{pp(pd_[o]['beta'], sign=True)} {ci(pd_[o]['ci95'])}, {pv(pd_[o]['p'])}" for o in OUTS) + " \\\\")
PNAME = {"exp_webb_pct_robot": "Webb robot exposure" + WEBB, "exp_ad_rti": "Autor--Dorn routine task intensity", "exp_aioe": "Felten--Raj--Seamans AIOE"}
for m in ("exp_ad_rti", "exp_aioe", "exp_webb_pct_robot"):
    cells = []
    for o in OUTS:
        r = next(x for x in F["placebo_treatments"][o] if x["measure"] == m)
        cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}")
    rows.append(f"Placebo treatment: {PNAME[m]} & " + " & ".join(cells) + " \\\\")
write("placebos.tex", rows)
for o in OUTS:
    mac(f"pd{TAG[o]}", pp(pd_[o]["beta"], sign=True))
    mac(f"pd{TAG[o]}ci", cito(pd_[o]["ci95"]))

# ------------------------------------------------------------------ acceleration
rows = []
for o in OUTS:
    a = F["acceleration"][o]
    k, l, d = a["kappa"], a["lambda"], a["kappa_minus_lambda"]
    t = TAG[o]
    mac(f"k{t}", pp(k["beta"], sign=True))
    mac(f"k{t}cin", cito(k["ci90"], d=2 if o == "employed" else 1))
    mac(f"k{t}q", f"{k['q_bh']:.2f}")
    mac(f"kl{t}", pp(d["beta"], sign=True))
    mac(f"kl{t}cin", cito(d["ci90"]))
    mac(f"kl{t}cif", cito(d["ci95"]))
    rows.append(
        f"{NAME[o]} & {pp(k['beta'], sign=True)} & {ci(k['ci90'])} & {ci(k['ci95'])} & {pv(k['p'])} & {k['q_bh']:.2f} & "
        f"{pp(l['beta'], sign=True)} & {pp(d['beta'], sign=True)} & {ci(d['ci90'])} & {ci(d['ci95'])} & {pv(d['p'])} & {d['q_bh']:.2f} \\\\"
    )
write("acceleration.tex", rows)

# ------------------------------------------------------------------ exposure measures (family of 30)
MNAME = {
    "exp_eloundou_gpt4_beta": "Eloundou GPT-4 $\\beta$",
    "exp_eloundou_human_alpha": "Eloundou human $\\alpha$",
    "exp_eloundou_gpt4_alpha": "Eloundou GPT-4 $\\alpha$",
    "exp_eloundou_human_gamma": "Eloundou human $\\gamma$",
    "exp_eloundou_gpt4_gamma": "Eloundou GPT-4 $\\gamma$",
    "exp_elotask_pre2022_human_beta": "Eloundou human $\\beta$, pre-2022 task text",
    "exp_aioe": "Felten--Raj--Seamans AIOE",
    "exp_sml": "Brynjolfsson--Mitchell--Rock SML",
    "exp_webb_pct_ai": "Webb AI, v0.2 percentiles" + WEBB,
    "exp_webb_ai": "Webb AI, v0.1" + WEBB,
}
rows = ["Eloundou human $\\beta$ (primary; not in the family) & " + " & ".join(
    f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}" for r in F["confirmatory"]) + " \\\\", "\\midrule"]
webbrows = []
elo_range = {o: [] for o in OUTS}
qmin_nonwebb = 1.0
for m in MNAME:
    cells = []
    for o in OUTS:
        r = next(x for x in F["by_measure"][o] if x["measure"] == m)
        cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}, $q$ {r['q_bh']:.2f}")
        if "webb" in m:
            webbrows.append(
                f"{MNAME[m] if o == 'employed' else ''} & {NAME[o]} & {pp(r['beta'], sign=True)} & {ci(r['ci90'])} & {ci(r['ci95'])} & {pv(r['p'])} & {r['q_bh']:.2f} \\\\"
            )
        else:
            elo_range[o].append(r["beta"])
            qmin_nonwebb = min(qmin_nonwebb, r["q_bh"])
    rows.append(f"{MNAME[m]} & " + " & ".join(cells) + " \\\\")
write("measures.tex", rows)
write("webb.tex", webbrows)
for o in OUTS:
    mac(f"mr{TAG[o]}", f"{pp(min(elo_range[o]), sign=True)} to {pp(max(elo_range[o]), sign=True)}")
mac("mqmin", f"{qmin_nonwebb:.2f}")

# ------------------------------------------------------------------ secondary outcomes
SNAME = {
    "log_repl": ("Log replacement ($\\times$100, $\\approx$\\%)", 100),
    "fulltime": ("Re-employed full time (pp)", 100),
    "same_occ": ("Same occupation as the lost job (pp)", 100),
    "weeks_reemp": ("Weeks without work, re-employed (weeks)", 1),
}
rows = []
for r in F["secondary"]["secondary_outcomes"]:
    nm, sc = SNAME[r["outcome"]]
    rows.append(f"{nm} & {num(sc * r['beta'], 1, True)} & {ci(r['ci90'], sc)} & {ci(r['ci95'], sc)} & {pv(r['p'])} & {r['q_bh']:.2f} & {intc(r['n'])} & {r['clusters']} \\\\")
    key = {"log_repl": "Lr", "fulltime": "Ft", "same_occ": "So", "weeks_reemp": "Wk"}[r["outcome"]]
    mac(f"s{key}", num(sc * r["beta"], 1, True))
    mac(f"s{key}cif", cito(r["ci95"], sc))
write("secondary.tex", rows)
for r in F["secondary"]["rif_log_repl"]:
    mac("rif" + {0.25: "A", 0.5: "B", 0.75: "C"}[r["tau"]], num(100 * r["beta"], 1, True))

# ------------------------------------------------------------------ level effects and DRDID
dr = F["secondary"]["r_reference"]["drdid"]
rows = []
for c, cname, dk in (("T2P", "Middle vs bottom", "T2_vs_T1"), ("T3P", "Top vs bottom", "T3_vs_T1")):
    for o in OUTS:
        le = next(x for x in F["secondary"]["level_effects"] if x["outcome"] == o and x["contrast"] == c)
        d = dr[dk][o]
        rows.append(
            f"{cname if o == 'employed' else ''} & {NAME[o]} & {pp(le['beta'], sign=True)} {ci(le['ci95'])} & "
            f"{pp(d['att'], sign=True)} {ci(d['ci95'])} & {pv(d['p'])} & {intc(d['n'])} / {d['clusters']} \\\\"
        )
        tt = {"T2P": "M", "T3P": "T"}[c] + TAG[o]
        mac(f"le{tt}", pp(le["beta"], sign=True))
        mac(f"le{tt}cif", cito(le["ci95"]))
        mac(f"dr{tt}", pp(d["att"], sign=True))
        mac(f"dr{tt}cif", cito(d["ci95"]))
        mac(f"dr{tt}p", pv(d["p"]))
write("levels_drdid.tex", rows)

# ------------------------------------------------------------------ balance
BNAME = {"age": ("Age (years)", 1, 2), "female": ("Female (pp)", 100, 1), "college": ("College (pp)", 100, 1),
         "married": ("Married (pp)", 100, 1), "tenure": ("Tenure (years)", 1, 2),
         "fulltime_lost": ("Full time at lost job (pp)", 100, 1), "lost_wage_missing": ("Lost wage missing (pp)", 100, 1)}
rows = []
for cov, (nm, sc, d) in BNAME.items():
    m_ = next(x for x in F["secondary"]["balance"]["contrasts"] if x["covariate"] == cov and x["contrast"] == "T2P")
    t_ = next(x for x in F["secondary"]["balance"]["contrasts"] if x["covariate"] == cov and x["contrast"] == "T3P")
    rows.append(f"{nm} & {num(sc * m_['beta'], d, True)} & {pv(m_['p'])} & {num(sc * t_['beta'], d, True)} & {ci(t_['ci90'], sc, d)} & {pv(t_['p'])} \\\\")
    if cov == "age":
        mac("balAge", num(t_["beta"], 2, True))
        mac("balAgecin", cito(t_["ci90"], 1, 2))
        mac("balAgep", pv(t_["p"]))
write("balance.tex", rows)
means = F["secondary"]["balance"]["means"]
rows = []
for cov, (nm, sc, d) in BNAME.items():
    sc2, d2 = (1, 1) if sc == 1 else (1, 2)
    cells = []
    for tt in (1, 2, 3):
        a = next(x for x in means if x["covariate"] == cov and x["tercile"] == tt and x["post"] == 0)["mean"]
        b = next(x for x in means if x["covariate"] == cov and x["tercile"] == tt and x["post"] == 1)["mean"]
        cells.append(f"{num(a, d2)} $\\to$ {num(b, d2)}")
    rows.append(nm.replace(" (pp)", " (share)") + " & " + " & ".join(cells) + " \\\\")
ncell = []
for tt in (1, 2, 3):
    a = next(x for x in means if x["covariate"] == "age" and x["tercile"] == tt and x["post"] == 0)["n"]
    b = next(x for x in means if x["covariate"] == "age" and x["tercile"] == tt and x["post"] == 1)["n"]
    ncell.append(f"{intc(a)} / {intc(b)}")
rows.append("\\midrule")
rows.append("$N$ (pre / post) & " + " & ".join(ncell) + " \\\\")
write("balance_means.tex", rows)

# ------------------------------------------------------------------ heterogeneity
GNAME = {"age_20_34": "Age 20--34", "age_35_54": "Age 35--54", "age_55_64": "Age 55--64", "college": "College",
         "no_college": "No college", "female": "Female", "male": "Male", "tenure_3plus": "Tenure $\\geq$ 3 years",
         "tenure_under3": "Tenure $<$ 3 years"}
rows = []
for g, nm in GNAME.items():
    cells = []
    for o in OUTS:
        r = next(x for x in F["secondary"]["heterogeneity"][o] if x["group"] == g)
        cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}, $q$ {r['q_bh']:.2f}")
    rows.append(f"{nm} & " + " & ".join(cells) + " \\\\")
write("heterogeneity.tex", rows)
hq = min(r["q_bh"] for o in OUTS for r in F["secondary"]["heterogeneity"][o])
mac("hetqmin", f"{hq:.2f}")
hdiff = [r for r in F["secondary"]["heterogeneity_differences"] if "joint" not in r["difference"]]
mac("hetdpmin", f"{min(r['p'] for r in hdiff):.2f}")
mac("hetdqmin", f"{min(r['q_bh'] for r in hdiff):.2f}")
r = next(x for x in F["secondary"]["heterogeneity"]["rho"] if x["group"] == "age_20_34")
mac("hetYoungRho", pp(r["beta"], sign=True))
mac("hetYoungRhocif", cito(r["ci95"]))

# ------------------------------------------------------------------ ORIV and misclassification
rows = []
for r in F["secondary"]["oriv"]:
    o = r["outcome"]
    rows.append(
        f"{NAME[o]} & {pp(r['oriv_beta'], sign=True)} ({pp(r['oriv_se'])}) & {r['first_stage_F']:.0f} & "
        f"{ci([r['ar90']['lower'], r['ar90']['upper']])} & {ci([r['ar95']['lower'], r['ar95']['upper']])} & {r['corr_measures']:.2f} \\\\"
    )
    mac(f"or{TAG[o]}", pp(r["oriv_beta"], sign=True))
    mac(f"or{TAG[o]}ar", cito([r["ar95"]["lower"], r["ar95"]["upper"]]))
write("oriv.tex", rows)
mac("orRel", f"{F['secondary']['oriv'][0]['reliability_a_implied']:.2f}")

# ------------------------------------------------------------------ bounds
lb = F["secondary"]["lee_bounds"]
mac("leeLr", f"[{num(100 * lb['log_repl']['estimate']['diff_l'], 0)}, {num(100 * lb['log_repl']['estimate']['diff_u'], 0)}]")
mac("leeLrci", f"[{num(100 * lb['log_repl']['ci95_diff'][0], 0)}, {num(100 * lb['log_repl']['ci95_diff'][1], 0)}]")
mac("leeWk", f"[{num(lb['weeks_reemp']['estimate']['diff_l'], 1)}, {num(lb['weeks_reemp']['estimate']['diff_u'], 1)}]")
mac("leeWkci", f"[{num(lb['weeks_reemp']['ci95_diff'][0], 1)}, {num(lb['weeks_reemp']['ci95_diff'][1], 1)}]")
mk = F["secondary"]["manski_log_repl"]
mac("manSupp", f"[{num(mk['support'][0], 1)}, {num(mk['support'][1], 1)}]")
mac("manChange", f"[{num(mk['estimate']['change_l'], 1)}, {num(mk['estimate']['change_u'], 1)}]")
mac("manCi", f"[{num(mk['change_ci95'][0], 1)}, {num(mk['change_ci95'][1], 1)}]")

# ------------------------------------------------------------------ duration and competing risks
du, duu = F["secondary"]["duration"], F["secondary"]["duration_upper_censoring"]
mac("durHR", f"{du['hazard_ratio']:.2f}")
mac("durHRci", f"{math.exp(du['ci95'][0]):.2f}--{math.exp(du['ci95'][1]):.2f}")
mac("durUHR", f"{duu['hazard_ratio']:.2f}")
mac("durUHRci", f"{math.exp(duu['ci95'][0]):.2f}--{math.exp(duu['ci95'][1]):.2f}")
fg = F["secondary"]["r_reference"]["fine_gray"]
rows = []
for cen, cl in (("lower", "Lower end (preregistered)"), ("upper", "Upper end (sensitivity)")):
    for cause, cn in (("same", "same occupation"), ("different", "different occupation")):
        r = fg[cen][cause]
        rows.append(
            f"{cl if cause == 'same' else ''} & {cn} & {num(r['coef_EP'], 3, True)} & {r['shr']:.2f} & "
            f"{math.exp(r['ci90'][0]):.2f}--{math.exp(r['ci90'][1]):.2f} & {math.exp(r['ci95'][0]):.2f}--{math.exp(r['ci95'][1]):.2f} & {pv(r['p'])} & {intc(r['events'])} \\\\"
        )
        if cen == "lower":
            k = "S" if cause == "same" else "D"
            mac(f"fg{k}", f"{r['shr']:.2f}")
            mac(f"fg{k}ci", f"{math.exp(r['ci95'][0]):.2f}--{math.exp(r['ci95'][1]):.2f}")
            mac(f"fg{k}p", pv(r["p"]))
write("finegray.tex", rows)

# ------------------------------------------------------------------ exploratory A9 split
rows = []
for r in F["exploratory"]["automation_split_a9"]:
    o = r["outcome"]
    dd = r["difference_high_minus_low"]
    rows.append(
        f"{NAME[o]} & {pp(r['beta_low']['beta'], sign=True)} {ci(r['beta_low']['ci90'])} & {pp(r['beta_high']['beta'], sign=True)} {ci(r['beta_high']['ci90'])} & "
        f"{pp(dd['beta'], sign=True)} & {ci(dd['ci90'])} & {ci(dd['ci95'])} & {pv(dd['p'])} & {intc(r['n_low'])} / {intc(r['n_high'])} \\\\"
    )
write("a9.tex", rows)
mac("aNineCut", f"{F['exploratory']['automation_split_a9'][0]['cut_weighted_median']:.2f}")

# ------------------------------------------------------------------ exploratory S0-S5
SPECS = ["S0", "S1", "S2", "S3", "S4", "S5"]
rows = []
for dk, cname in (("T2_vs_T1", "Middle vs bottom"), ("T3_vs_T1", "Top vs bottom")):
    for o in OUTS:
        cells = []
        for s in SPECS:
            r = next(x for x in EXPL["rows"] if x["contrast"] == dk and x["outcome"] == o and x["spec"].startswith(s))
            cells.append(f"{pp(r['beta'], sign=True)}")
        d = EXPL["drdid_stored"][dk][o]
        rows.append(f"{cname if o == 'employed' else ''} & {SHORT[o]} & " + " & ".join(cells) + f" & {pp(d['att'], sign=True)} \\\\")
write("s0s5.tex", rows)

# ------------------------------------------------------------------ robustness
RNAME = {
    "1 covid years in": "1. 2020--21 losses in, own exposure $\\times$ year terms",
    "2 2022 in pre": "2. 2022 losses counted as pre",
    "3 no tech": "3. Tech industries dropped",
    "4 detailed industry x post": "4. Detailed industry $\\times$ post",
    "5 E x years since": "5. Exposure $\\times$ years since loss",
    "6 unweighted": "6. Unweighted",
    "7 drop top-coded pairs": "7. Top-coded earnings pairs dropped",
    "8 long tenure": "8. Tenure $\\geq$ 3 years",
    "9 terciles (top vs bottom)": "9. Top vs bottom tercile (not per sd)",
    "10 no 2022 wave": "10. January 2022 wave dropped",
    "11 missing wage, lower bound": "11. Missing lost wage, all-low scenario (deviation 1)",
    "11 missing wage, upper bound": "11. Missing lost wage, all-high scenario (deviation 1)",
}
rows = ["Main estimate & " + " & ".join(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}" for r in F["confirmatory"]) + " \\\\", "\\midrule"]
for chk, nm in RNAME.items():
    cells = []
    for o in OUTS:
        r = next((x for x in F["robustness"][o] if x["check"] == chk), None)
        cells.append("" if r is None else f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}")
    rows.append(f"{nm} & " + " & ".join(cells) + " \\\\")
write("robustness.tex", rows)
# deviation 1 record equals the corrections-run item 11 (check)
for r in DEV1["robustness_rho_item11"]:
    c = next(x for x in F["robustness"]["rho"] if x["check"] == r["check"])
    assert abs(c["beta"] - r["beta"]) < 1e-9
fr11 = [x for x in FROZEN["robustness"]["rho"] if x["check"].startswith("11")]
mac("frozenEleven", pp(fr11[0]["beta"], sign=True))
d1 = DEV1["robustness_rho_item11"]
mac("devLo", pp(d1[0]["beta"], sign=True))
mac("devLoci", cito(d1[0]["ci95"]))
mac("devHi", pp(d1[1]["beta"], sign=True))
mac("devHici", cito(d1[1]["ci95"]))
r9 = next(x for x in F["robustness"]["employed"] if x["check"].startswith("9"))
mac("terEmp", pp(r9["beta"], sign=True))
mac("terEmpci", cito(r9["ci95"]))
r9l = next(x for x in F["robustness"]["long_spell"] if x["check"].startswith("9"))
mac("terLs", pp(r9l["beta"], sign=True))
mac("terLsci", cito(r9l["ci95"]))

# ------------------------------------------------------------------ power (post-freeze, supplementary)
rows = []
for r in POW["confirmatory"]:
    o, t = r["outcome"], TAG[r["outcome"]]
    pg = {g["theta_in_delta"]: g for g in r["power_grid"]}
    pn = {g["theta_in_delta"]: g["p"] for g in r["p_no_change_grid"]}
    pl = PLANT["by_outcome"][o]
    det = {k: v["detect"]["rate"] for k, v in pl.items()}
    mac(f"mde{t}", pp(r["mde80"]))
    mac(f"mdeS{t}", pp(r["mde80_strictest"]))
    mac(f"mdeD{t}", f"{r['mde80_in_delta']:.2f}")
    mac(f"pw{t}", f"{100 * pg[1.0]['power']:.0f}")
    mac(f"pwS{t}", f"{100 * pg[1.0]['power_strictest']:.0f}")
    mac(f"pwTwo{t}", f"{100 * pg[2.0]['power']:.0f}")
    mac(f"pnc{t}", f"{100 * pn[0.0]:.1f}")
    mac(f"wid{t}", f"{r['interval90_width_in_delta']:.2f}")
    mac(f"tm{t}", f"{r['type_s_m']['1.0x']['type_m']:.1f}")
    mac(f"plZ{t}", f"{100 * det['0']:.1f}")
    mac(f"plD{t}", f"{100 * det['1']:.0f}")
    mac(f"plTwo{t}", f"{100 * det['2']:.0f}")
    mac(f"plNc{t}", f"{100 * pl['0']['labels']['no change of practical size']['rate']:.1f}")
    mac(f"plSe{t}", pp(pl["0"]["median_se"], 2))
    mac(f"plEx{t}", f"{pl['1']['exaggeration_median']:.2f}")
    rows.append(
        f"{r['hypothesis']} {NAME[o]} & {pp(r['se'], 2)} & {pp(r['mde80'])} ({r['mde80_in_delta']:.2f}$\\Delta$) & {pp(r['mde80_strictest'])} & "
        f"{100 * pg[1.0]['power']:.0f}\\% & {100 * pg[2.0]['power']:.0f}\\% & {100 * pn[0.0]:.1f}\\% & "
        f"{100 * det['0']:.1f}\\% & {100 * det['0.5']:.0f}\\% & {100 * det['1']:.0f}\\% & {100 * det['1.5']:.0f}\\% & {100 * det['2']:.0f}\\% \\\\"
    )
write("power.tex", rows)
mac("eqSe", pp(POW["equivalence_se_needed"]["employed"], 1))
for r in POW["acceleration_kappa"]:
    mac(f"kmde{TAG[r['outcome']]}", pp(r["mde80"]))

# ------------------------------------------------------------------ dry run (simulated outcomes)
SCN = {"null": "$0$", "perm": "permuted", "plus": "$+\\Delta$", "minus": "$-\\Delta$", "plus2": "$+2\\Delta$",
       "stress": "stress, $0$", "stress_plus": "stress, $+\\Delta$"}
with open(AN / "dryrun" / "mc_summary.csv") as fh:
    mc = list(csv.DictReader(fh))
with open(AN / "dryrun" / "minus2_late_summary.csv") as fh:
    late = list(csv.DictReader(fh))
rows = []
for s, sn in SCN.items():
    for o in OUTS:
        r = next(x for x in mc if x["scenario"] == s and x["outcome"] == o)
        rows.append(
            f"{sn if o == 'employed' else ''} & {SHORT[o]} & {r['reps']} & {pp(float(r['mean_beta']), 2, True)} & {pp(float(r['sd_beta']), 2)} & "
            f"{pp(float(r['mean_se']), 2)} & {100 * float(r['cover95']):.1f} & {100 * float(r['reject05']):.1f} & {100 * float(r['share_no_change']):.1f} \\\\"
        )
lk = list(late[0].keys())
for i, o in enumerate(OUTS):
    r = next(x for x in late if x.get("outcome") == o)
    rows.append(
        f"{'$-2\\Delta$ (late, 29 Oct)' if i == 0 else ''} & {SHORT[o]} & {r['reps']} & {pp(float(r['mean_beta']), 2, True)} & {pp(float(r['sd_beta']), 2)} & "
        f"{pp(float(r['mean_se']), 2)} & {100 * float(r['cover95']):.1f} & {100 * float(r['reject05']):.1f} & {100 * float(r['share_no_change']):.1f} \\\\"
    )
write("dryrun.tex", rows)

# ------------------------------------------------------------------ v2: post-freeze C1-C9 (2026-11-16)

HOR = {13: "A", 26: "B", 39: "C"}
KIND = {"any": "Any", "same": "Same", "different": "Diff"}


# C1: missing lost wage
c1 = PF["C1_missing_wage_bounds"]
mac("cbNmiss", intc(c1["n_missing"]))
mac("cbNmissEmp", intc(c1["n_missing_employed"]))
mac("cbNmissNon", intc(c1["n_missing_not_employed"]))
for k, nm in (("lower", "Lo"), ("upper", "Hi"), ("logical_fill", "Lf"), ("uniform_all_low", "Ulo"),
              ("uniform_all_high", "Uhi")):
    r = c1[k]
    mac(f"cb{nm}", pp(r["beta"], sign=True))
    mac(f"cb{nm}ci", cito(r["ci95"]))
    mac(f"cb{nm}n", intc(r["n"]))
mac("cbRegion", cito(c1["conservative_95_region"]))
rows = []
for k, nm in (("uniform_all_low", "All-low scenario (item 11): every missing $\\rho$ set to 0"),
              ("uniform_all_high", "All-high scenario (item 11): every missing $\\rho$ set to \\emph{employed}"),
              ("lower", "Lower bound on $\\beta$: unknown $\\rho$ set to 0 where $a_i>0$, 1 where $a_i<0$"),
              ("upper", "Upper bound on $\\beta$: the reverse"),
              ("logical_fill", "Logical fill only: not employed $\\to 0$; employed with no lost wage dropped")):
    r = c1[k]
    rows.append(f"{nm} & {pp(r['beta'], sign=True)} & {ci(r['ci95'])} & {intc(r['n'])} & {r['clusters']} \\\\")
rows.append("\\midrule")
rows.append(f"Historical fixed-fill calculation (lower bound's lower end to upper bound's upper end; fills held fixed in each deletion; for inference see Table~\\ref{{tab:c13}}) & \\multicolumn{{4}}{{l}}{{{ci(c1['conservative_95_region'])}}} \\\\")
write("c1_bounds.tex", rows)

# C2 and C8: cumulative incidence
def inc_rows(block, label):
    out = []
    for h, hk in HOR.items():
        cells = []
        for k in ("any", "same", "different"):
            r = block["estimates"][f"ci_{k}_{h}"]
            cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}")
        out.append(f"{label if h == 13 else ''} & {h} weeks & " + " & ".join(cells) + " \\\\")
    return out


c2 = PF["C2_cumulative_incidence"]
c8 = PF["C8_one_job"]
rows = inc_rows(c2, "All displaced, losses $\\geq$2 years before survey") + ["\\midrule"] + inc_rows(c8["incidence"], "One job since loss, or none (C8)")
write("c2_incidence.tex", rows)
for tagp, block in (("", c2), ("o", c8["incidence"])):
    for h, hk in HOR.items():
        for k, kn in KIND.items():
            r = block["estimates"][f"ci_{k}_{h}"]
            mac(f"ci{tagp}{kn}{hk}", pp(r["beta"], sign=True))
            mac(f"ci{tagp}{kn}{hk}ci", cito(r["ci95"]))
            mac(f"ci{tagp}{kn}{hk}p", pv(r["p"]))
mac("ciN", intc(c2["n"]))
mac("ciNo", intc(c8["incidence"]["n"]))
rows = []
V34 = yaml.safe_load((AN / "v34_counts.yaml").read_text())  # descriptive counts, no estimation
for per in (0, 1):
    for ter in (1, 2, 3):
        r = next(x for x in c2["levels"] if x["post"] == per and x["tercile"] == ter)
        u = next(x for x in V34["cells"] if x["post"] == per and x["tercile"] == ter)
        assert u["eligible"] == r["n"]
        rows.append(f"{'Pre (2015--19)' if per == 0 and ter == 1 else ('Post (2023--24)' if ter == 1 else '')} & "
                    f"{['bottom', 'middle', 'top'][ter - 1]} & {intc(r['n'])} & {intc(u['usable'])} & "
                    + " & ".join(f"{pp(r[f'ci_{k}_26'])}" for k in ("any", "same", "different"))
                    + " & " + " & ".join(f"{pp(r[f'ci_{k}_39'])}" for k in ("any", "same", "different")) + " \\\\")
rows.append(f"\\midrule\nAll & & {intc(V34['eligible_total'])} & {intc(V34['usable_total'])} & \\multicolumn{{6}}{{l}}{{}} \\\\")
write("c2_levels.tex", rows)
fgc = c8["fine_gray"]
rows = []
for smp, sl in (("all", "All (reproduces Table~\\ref{tab:fg})"), ("one_job", "One job since loss, or none")):
    for cause, cn in (("same", "same occupation"), ("different", "different occupation")):
        r = fgc[smp][cause]
        rows.append(f"{sl if cause == 'same' else ''} & {cn} & {r['shr']:.2f} & "
                    f"{math.exp(r['ci95'][0]):.2f}--{math.exp(r['ci95'][1]):.2f} & {pv(r['p'])} & {intc(r['people'])} & {intc(r['events'])} \\\\")
        if smp == "one_job":
            mac(f"fgo{'S' if cause == 'same' else 'D'}", f"{r['shr']:.2f}")
            mac(f"fgo{'S' if cause == 'same' else 'D'}ci", f"{math.exp(r['ci95'][0]):.2f}--{math.exp(r['ci95'][1]):.2f}")
write("c8_finegray.tex", rows)
stored_fg = F["secondary"]["r_reference"]["fine_gray"]["lower"]
for cause in ("same", "different"):
    assert abs(fgc["all"][cause]["coef_EP"] - stored_fg[cause]["coef_EP"]) < 1e-8, "C8 Fine-Gray does not reproduce"
mac("soOne", pp(c8["same_occ"]["beta"], sign=True))
mac("soOneci", cito(c8["same_occ"]["ci95"]))
mac("oneN", intc(c8["n"]))
mac("oneNre", intc(c8["n_reemployed_kept"]))

# C3: composition
c3 = PF["C3_composition"]
rows = [f"{r['step']} & {intc(r['n'])} \\\\" for r in c3["flow"]]
write("c3_flow.tex", rows)
ONAME = {"employed": "H1 re-employed at survey", "rho": "H2 kept pace", "long_spell": "H3 long spell",
         "log_repl": "Log replacement", "fulltime": "Re-employed full time", "same_occ": "Same occupation",
         "weeks_reemp": "Weeks without work"}
WHY = {"employed": "---",
       "rho": f"{intc(c3['missing']['rho_missing_lost_wage'])} without a lost wage ({intc(c3['missing']['rho_missing_lost_wage_employed'])} employed)",
       "long_spell": f"{intc(c3['missing']['long_spell_loss_under_2_years'])} lost under 2 years before the survey; {intc(c3['missing']['long_spell_weeks_nonresponse'])} weeks non-response",
       "log_repl": (f"{intc(c3['missing']['log_repl_not_employed'])} not employed; {intc(c3['missing']['log_repl_employed_missing_wage'])} employed without "
                    f"two positive wages ({intc(V32['of_which_lost_wage_missing'])} no lost wage; {V32['of_which_current_wage_zero']} current weekly earnings of zero, "
                    "valid for keeping pace but not for a logarithm)"),
       "fulltime": f"{intc(c3['missing']['fulltime_employed_hours_missing'])} employed with hours out of universe or non-response",
       "same_occ": "---",
       "weeks_reemp": f"{intc(c3['missing']['weeks_never_reemployed'])} never worked again; {intc(c3['missing']['weeks_nonresponse'])} weeks non-response"}
rows = []
for y, nm in ONAME.items():
    r = c3["outcomes"][y]
    rows.append(f"{nm} & {intc(r['observed'])} & {WHY[y]} & {intc(r['n_after_singletons'])} & {r['clusters']} \\\\")
write("c3_outcomes.tex", rows)
mac("ftMissHours", intc(c3["missing"]["fulltime_employed_hours_missing"]))
xt = c3["loss_year_by_wave"]
waves = sorted({int(w) for r in xt.values() for w in r})
rows = []
for ly in sorted(xt, key=int):
    rows.append(f"{ly} & " + " & ".join(intc(xt[ly].get(w, xt[ly].get(str(w), 0))) or "" for w in waves) + " \\\\")
write("c3_crosstab.tex", rows)
mac("xtWaves", " & ".join(str(w) for w in waves))
REASON = {1: "Plant closed or moved", 2: "Insufficient work", 3: "Position or shift abolished"}


def share_rows(key, keys, labels):
    out = []
    for v, lab in zip(keys, labels, strict=True):
        cells = []
        for per in (0, 1):
            for ter in (1, 2, 3):
                r = next((x for x in c3[key] if x["post"] == per and x["tercile"] == ter and int(x[key.removeprefix("by_").replace("loss_year", "loss_year").replace("wave", "YEAR").replace("reason", "DWREAS")]) == v), None)
                cells.append("" if r is None else f"{intc(r['n'])} ({100 * r['weighted_share']:.0f})")
        out.append(f"{lab} & " + " & ".join(cells) + " \\\\")
    return out


rows = (["\\multicolumn{7}{l}{\\emph{Loss year}} \\\\"] + share_rows("by_loss_year", [2015, 2016, 2017, 2018, 2019, 2023, 2024, 2025], [str(x) for x in (2015, 2016, 2017, 2018, 2019, 2023, 2024, 2025)])
        + ["\\multicolumn{7}{l}{\\emph{Survey wave (January)}} \\\\"] + share_rows("by_wave", [2018, 2020, 2022, 2024, 2026], [str(x) for x in (2018, 2020, 2022, 2024, 2026)])
        + ["\\multicolumn{7}{l}{\\emph{Reason for the loss}} \\\\"] + share_rows("by_reason", [1, 2, 3], [REASON[k] for k in (1, 2, 3)]))
write("c3_composition.tex", rows)
js = c3["jobs_since_among_reemployed"]
mac("jsTwoPlus", intc(sum(v for k, v in js.items() if float(k) >= 2)))
mac("jsOne", intc(js.get("1.0", 0)))

# C4: future-wave power
c4 = PF["C4_future_power"]
ys = c4["outcomes"]
rows = []
SCNAME = {"now (waves through January 2026)": "Now (through Jan.\\ 2026)", "+ January 2028": "+ Jan.\\ 2028",
          "+ January 2028 and 2030": "+ Jan.\\ 2028 and 2030"}
for sname, sc in c4["scenarios"].items():
    d1 = sc["detect_1delta"]
    d2 = sc["detect_2delta"]
    eq = sc["equivalence_at_0"]
    for i, y in enumerate(ys):
        rows.append(
            f"{SCNAME[sname] if i == 0 else ''} & {SHORT[y]} & {pp(sc['se'][y], 2)} & {100 * d1['marginal'][y]:.0f} & {100 * d1['marginal_rw'][y]:.0f} & "
            f"{100 * d2['marginal'][y]:.0f} & {100 * eq['marginal'][y]:.0f} & "
            + (f"{100 * d1['any_rw']:.0f} & {100 * d1['all_rw']:.0f} & {100 * d2['any_rw']:.0f} & {100 * d2['all_rw']:.0f} & {100 * eq['all_three']:.1f}" if i == 0 else " & & & ")
            + " \\\\")
    rows.append("\\midrule")
write("c4_power.tex", rows[:-1])
two = c4["scenarios"]["+ January 2028 and 2030"]
one = c4["scenarios"]["+ January 2028"]
now = c4["scenarios"]["now (waves through January 2026)"]
for y in ys:
    t = TAG[y]
    mac(f"fpTwo{t}", f"{100 * two['detect_1delta']['marginal'][y]:.0f}")
    mac(f"fpOne{t}", f"{100 * one['detect_1delta']['marginal'][y]:.0f}")
    mac(f"fpNow{t}", f"{100 * now['detect_1delta']['marginal'][y]:.0f}")
    mac(f"fpSe{t}", pp(two["se"][y], 2))
    mac(f"fpEq{t}", f"{100 * two['equivalence_at_0']['marginal'][y]:.0f}")
    mac(f"fpSeNeed{t}", pp(two["equivalence_at_0"]["se_needed"][y], 2))
mac("fpTwoAny", f"{100 * two['detect_1delta']['any_rw']:.0f}")
mac("fpTwoAll", f"{100 * two['detect_1delta']['all_rw']:.0f}")
mac("fpNowAny", f"{100 * now['detect_1delta']['any_rw']:.0f}")
mac("fpNowAll", f"{100 * now['detect_1delta']['all_rw']:.0f}")
mac("fpTwoAllTwo", f"{100 * two['detect_2delta']['all_rw']:.0f}")
mac("fpTwoEqAll", f"{100 * two['equivalence_at_0']['all_three']:.1f}")
R_ = c4["correlation"]
mac("fpCorr", f"{num(min(R_[0][1], R_[0][2], R_[1][2]), 2)} to {num(max(R_[0][1], R_[0][2], R_[1][2]), 2)}")
# check: the 'now' marginal power reproduces the stored power report at Delta (within MC error)
for r in POW["confirmatory"]:
    pg = {g["theta_in_delta"]: g for g in r["power_grid"]}
    assert abs(now["detect_1delta"]["marginal"][r["outcome"]] - pg[1.0]["power"]) < 0.01, "C4 'now' power off"

# C5: Monte Carlo SEs of the dry-run rates
c5 = {(r["scenario"] if isinstance(r["scenario"], str) else "null", r["outcome"]): r for r in PF["C5_mc_se"]}  # pandas read the scenario "null" as NaN
mcmax = max(r["mcse_cover95"] for r in PF["C5_mc_se"])
mac("mcCovSe", f"{100 * min(r['mcse_cover95'] for r in PF['C5_mc_se']):.1f}--{100 * mcmax:.1f}")
pr = c5[("perm", "rho")]
mac("permRhoBias", pp(pr["bias_from_ratio"], 3, True))
mac("permRhoMcse", pp(pr["mcse_mean"], 3))
mac("maxAbsBias", pp(max(abs(r["bias_from_ratio"]) for r in PF["C5_mc_se"]), 3))
over = [r for r in PF["C5_mc_se"] if r["cover95"] > 0.97]
mac("overCells", "; ".join(f"{100 * r['cover95']:.1f}\\% ($\\pm${100 * r['mcse_cover95']:.1f})" for r in over))
rows = []
for s, sn in SCN.items():
    for o in OUTS:
        r = c5[(s, o)]
        rows.append(f"{sn if o == 'employed' else ''} & {SHORT[o]} & {pp(r['bias_from_ratio'], 3, True)} & {pp(r['mcse_mean'], 3)} & "
                    f"{100 * r['cover95']:.1f} ({100 * r['mcse_cover95']:.1f}) & {100 * r['reject05']:.1f} ({100 * r['mcse_reject05']:.1f}) & "
                    f"{100 * r['share_no_change']:.1f} ({100 * r['mcse_share_no_change']:.1f}) \\\\")
write("c5_mcse.tex", rows)

# C6: between-group differences (stored, corrections run)
HD = F["secondary"]["heterogeneity_differences"]
DNAME = {"age_35_54 - age_20_34": "Age 35--54 minus 20--34", "age_55_64 - age_20_34": "Age 55--64 minus 20--34",
         "college - no_college": "College minus no college", "female - male": "Female minus male",
         "tenure_3plus - tenure_under3": "Tenure $\\geq$3 minus $<$3 years", "joint (all groups equal)": "Age, joint $F$ (three groups equal)"}
rows = []
for dn, lab in DNAME.items():
    cells = []
    for o in OUTS:
        r = next(x for x in HD if x["outcome"] == o and x["difference"] == dn)
        if "joint" in dn:
            cells.append(f"$F$ {r['F']:.2f}, {pv(r['p'])}")
        else:
            cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}, $q$ {r['q_bh']:.2f}")
    rows.append(f"{lab} & " + " & ".join(cells) + " \\\\")
write("c6_hetdiff.tex", rows)

# C7: tightness
c7 = PF["C7_tightness"]
rows = []
for var, lab in (("ur_loss", "Loss year"), ("ur_survey", "Dec.\\ before survey")):
    v = c7[var]
    for i, o in enumerate(OUTS):
        r = v[o]
        rows.append(f"{lab if i == 0 else (f'(pre {v["ur_mean_pre"]:.1f}\\%, post {v["ur_mean_post"]:.1f}\\%)' if i == 1 else '')} & {SHORT[o]} & "
                    f"{pp(r['beta_same_sample_without']['beta'], sign=True)} {ci(r['beta_same_sample_without']['ci95'])} & "
                    f"{pp(r['beta']['beta'], sign=True)} {ci(r['beta']['ci95'])} & "
                    f"{pp(r['interaction']['beta'], 2, True)} {ci(r['interaction']['ci95'], 100, 2)}, {pv(r['interaction']['p'])} & {intc(r['beta']['n'])} \\\\")
        mac(f"ti{'L' if var == 'ur_loss' else 'S'}{TAG[o]}", pp(r["beta"]["beta"], sign=True))
        mac(f"ti{'L' if var == 'ur_loss' else 'S'}{TAG[o]}ci", cito(r["beta"]["ci95"]))
        mac(f"tx{'L' if var == 'ur_loss' else 'S'}{TAG[o]}", pp(r["interaction"]["beta"], 2, True))
        mac(f"tx{'L' if var == 'ur_loss' else 'S'}{TAG[o]}ci", cito(r["interaction"]["ci95"], 100, 2))
    rows.append("\\midrule")
write("c7_tightness.tex", rows[:-1])
mac("tiPre", f"{c7['ur_loss']['ur_mean_pre']:.1f}")
mac("tiPost", f"{c7['ur_loss']['ur_mean_post']:.1f}")

# C9: DRDID ESS and trims
c9 = PF["C9_drdid"]
rows = []
for dk, cname in (("T2_vs_T1", "Middle vs bottom"), ("T3_vs_T1", "Top vs bottom")):
    for o in OUTS:
        r = c9[dk][o]
        e = r["ess"]
        b = r["base"]
        cells = [f"{pp(b['att'], sign=True)} {ci(b['ci95'])}"]
        for tr in r["trim_controls"]:
            cells.append("---" if tr.get("att") is None else f"{pp(tr['att'], sign=True)} {ci(tr['ci95'])}")
        ess = f"{e['cont_pre']['kish_ess']:.0f}/{e['cont_pre']['n']}, {e['cont_post']['kish_ess']:.0f}/{e['cont_post']['n']}"
        rows.append(f"{cname if o == 'employed' else ''} & {SHORT[o]} & {ess} & " + " & ".join(cells) + " \\\\")
        if dk == "T3_vs_T1" and o == "employed":
            for tr, nm in zip(r["trim_controls"], ("One", "TwoHalf", "Five"), strict=True):
                mac(f"trim{nm}", pp(tr["att"], sign=True))
                mac(f"trim{nm}ci", cito(tr["ci95"]))
            mac("essContPost", f"{e['cont_post']['kish_ess']:.0f}")
            mac("nContPost", intc(e["cont_post"]["n"]))
write("c9_drdid.tex", rows)

# Manski bounds: the percent bounds are uninformative (near-total loss to a many-fold gain), so the
# text states that and prints only the support as a raw replacement ratio, new pay / old pay (multiples).
# The misclassification table follows.
mk = F["secondary"]["manski_log_repl"]
def ratio(x):
    """exp(x) as a multiple: 1 significant figure below 1, 2 above."""
    import math
    r = math.exp(x)
    if r < 1:
        return f"{float(f'{r:.1g}'):.10f}".rstrip("0")
    return f"{float(f'{r:.2g}'):,.0f}".replace(",", "{,}")


mac("manRatioLo", ratio(mk["support"][0]))
mac("manRatioHi", ratio(mk["support"][1]))
rows = []
for r in F["secondary"]["misclassification"]:
    o = r["outcome"]
    b = r["bounds"]
    rows.append(f"{NAME[o]} & {pp(r['ols_one_report'], sign=True)} ({pp(r['ols_se'])}) & {pp(r['ols_agreeing_reports'], sign=True)} & "
                f"{pp(r['iv_second_report'], sign=True)} ({pp(r['iv_se'])}) & {r['first_stage_F']:.0f} & {100 * r['share_reports_agree']:.0f}\\% & "
                + ("none (signs differ)" if b is None else f"{pp(b[0], sign=True)}, {pp(b[1], sign=True)}") + " \\\\")
write("misclass.tex", rows)

# misc v2 macros
ex = c3["excluded_at_loss_year_step"]
mac("xcCovid", intc(ex["loss_years_2020_2022"]))
mac("xcOther", intc(ex["loss_year_unknown_or_out_of_range"]))
wq = next(x for x in F["by_measure"]["long_spell"] if x["measure"] == "exp_webb_ai")["q_bh"]
mac("webbLsq", f"{wq:.4f}")
sh = [c9["T3_vs_T1"][o]["ess"][cell] for o in OUTS for cell in ("cont_pre", "cont_post")]
mac("essShareRange", f"{100 * min(x['kish_ess'] / x['n'] for x in sh):.0f}--{100 * max(x['kish_ess'] / x['n'] for x in sh):.0f}\\%")
mac("essSurvRange", f"{100 * min(x['kish_ess_survey_only'] / x['n'] for x in sh):.0f}--{100 * max(x['kish_ess_survey_only'] / x['n'] for x in sh):.0f}\\%")
mac("vTwoCommit", json.loads((AN / "postfreeze_v2_meta.json").read_text())["code_commit"][:7])


# C10 (v2.1): full-time re-employment with unknown hours
FT = yaml.safe_load((AN / "postfreeze_v21_fulltime.yaml").read_text())["C10_fulltime"]
for k, nm in (("all_unknown_not_full_time", "No"), ("all_unknown_full_time", "Yes"),
              ("coef_lower_bound", "Lo"), ("coef_upper_bound", "Hi")):
    mac(f"ft{nm}", pp(FT[k]["beta"], sign=True))
    mac(f"ft{nm}ci", cito(FT[k]["ci95"]))
mac("ftRegion", cito(FT["coef_conservative_95_region"]))
mac("vTwoOneCommit", yaml.safe_load((AN / "postfreeze_v21_fulltime.yaml").read_text())["code_commit"][:7])

# ------------------------------------------------------------------ v3: post-freeze C11-C18 (2026-11-16)
V3 = yaml.safe_load((AN / "postfreeze_v3.yaml").read_text())
RW = {r["outcome"]: r for r in V3["C11_rw"]["rows"]}
for y in OUTS:
    t = TAG[y]
    mac(f"rwc{t}", f"{RW[y]['p_rw_corrected']:.2f}")
    mac(f"holm{t}", f"{RW[y]['p_holm']:.2f}")
    mac(f"rwo{t}", f"{RW[y]['p_rw_old_provenance']:.2f}")
mac("rwcMin", f"{min(r['p_rw_corrected'] for r in RW.values()):.2f}")
mac("rwcMax", f"{max(r['p_rw_corrected'] for r in RW.values()):.2f}")
mac("rwUnion", intc(V3["C11_rw"]["union_occupations"]))
rows = []
for y in OUTS:
    r = RW[y]
    rows.append(f"{NAME[y]} & {r['t_crv1']:.2f} & {pv(r['p_raw_cr3'])} & {r['p_boot_single']:.3f} & {r['p_rw_corrected']:.3f} & "
                f"{r['p_holm']:.2f} & {r['p_rw_old_provenance']:.2f} & \\emph{{{r['label_corrected']}}} \\\\")
write("c11_rw.tex", rows)
RWS = yaml.safe_load((AN / "postfreeze_v3_rwsim.yaml").read_text())
RN = {"rw_corrected": "Romano--Wolf, corrected (one multiplier per occupation)",
      "rw_position_aligned": "Romano--Wolf, position-aligned (emulates the v1--v2.1 defect)",
      "holm_crv1": "Holm on raw CRV1 $t(G-1)$ p-values", "any_raw": "No correction (any raw $p<0.05$)"}
rows = [f"\\multicolumn{{6}}{{l}}{{{RN[k]}}} & \\multicolumn{{2}}{{l}}{{{100 * v['familywise_rejection']:.1f} ({100 * v['mcse']:.1f})}} \\\\"
        for k, v in RWS["rates"].items()]
write("c11_simfull.tex", rows)
for k, nm in (("rw_corrected", "simRwc"), ("rw_position_aligned", "simRwo"), ("holm_crv1", "simHolm"), ("any_raw", "simRaw")):
    mac(nm, f"{100 * RWS['rates'][k]['familywise_rejection']:.1f}")
    mac(nm + "se", f"{100 * RWS['rates'][k]['mcse']:.1f}")
mac("simR", intc(RWS["R"]))
mac("simB", intc(RWS["B"]))

# C12 duration on s >= 2
D = V3["C12_duration"]
for k in ("n", "events", "never", "censored_52plus", "week0_events", "dropped_weeks_nonresponse"):
    mac("du" + "".join(w.capitalize() for w in k.replace("52plus", "fiftytwo").replace("0", "zero").split("_")), intc(D[k]))
h = D["hazard"]["EP"]
mac("duHR", f"{h['hr']:.2f}")
mac("duHRci", f"{h['hr_ci95'][0]:.2f}--{h['hr_ci95'][1]:.2f}")
pc = D["hazard_ph_check"]["EP_late"]
mac("duLate", f"{pc['hr']:.2f}")
mac("duLateci", f"{pc['hr_ci95'][0]:.2f}--{pc['hr_ci95'][1]:.2f}")
mac("duLatep", pv(pc["p"]))
FG3 = D["fine_gray"]
for cause, k in (("same", "S"), ("different", "D")):
    r = FG3[cause]
    mac(f"fgt{k}", f"{r['shr']:.2f}")
    mac(f"fgt{k}ci", f"{math.exp(r['ci95'][0]):.2f}--{math.exp(r['ci95'][1]):.2f}")
    mac(f"fgt{k}p", pv(r["p"]))
    mac(f"fgt{k}ph", pv(r["ph_test_EP"]["p"]))
    mac(f"fgt{k}ev", intc(r["events"]))
rows = []
for h_ in (13, 26, 39, 52):
    cells = []
    for k in ("any", "same", "different"):
        r = D[f"ci_{k}_{h_}"]
        cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}")
    rows.append(f"{'$<$52' if h_ == 52 else h_} weeks & " + " & ".join(cells) + " \\\\")
rows.append("\\midrule")
rows.append(f"Grouped hazard, HR per sd & \\multicolumn{{3}}{{l}}{{{h['hr']:.2f} [{h['hr_ci95'][0]:.2f}, {h['hr_ci95'][1]:.2f}], {pv(h['p'])}; "
            f"PH check, late-window ratio {pc['hr']:.2f} [{pc['hr_ci95'][0]:.2f}, {pc['hr_ci95'][1]:.2f}], {pv(pc['p'])}}} \\\\")
for cause, cn in (("same", "Fine--Gray SHR, same occupation"), ("different", "Fine--Gray SHR, different occupation")):
    r = FG3[cause]
    rows.append(f"{cn} & \\multicolumn{{3}}{{l}}{{{r['shr']:.2f} [{math.exp(r['ci95'][0]):.2f}, {math.exp(r['ci95'][1]):.2f}], {pv(r['p'])}; "
                f"events {intc(r['events'])}; \\texttt{{cox.zph}} $p$ for E$\\times$Post {pv(r['ph_test_EP']['p'])}}} \\\\")
write("c12_duration.tex", rows)
for h_ in (26, 52):
    for k, kn in (("same", "Same"), ("different", "Diff"), ("any", "Any")):
        r = D[f"ci_{k}_{h_}"]
        hn = "B" if h_ == 26 else "D"
        mac(f"cit{kn}{hn}", pp(r["beta"], sign=True))
        mac(f"cit{kn}{hn}ci", cito(r["ci95"]))

# C13 bounds jackknife
J = V3["C13_bounds_jackknife"]
rows = []
for y, nm in (("rho", "Kept pace (missing lost wage)"), ("fulltime", "Re-employed full time (missing hours)")):
    r = J[y]
    rows.append(f"{nm} & {pp(r['lower'], sign=True)} & {pp(r['upper'], sign=True)} & {pp(r['se_lower_jk'])} & {pp(r['se_upper_jk'])} & "
                f"[{pp(r['im95'][0])}, {pp(r['im95'][1])}] \\\\")
    t = "Rho" if y == "rho" else "Ft"
    mac(f"jk{t}", cito(r["im95"]))
    mac(f"jk{t}se", f"{pp(r['se_lower_jk'])} and {pp(r['se_upper_jk'])}")
write("c13_bounds.tex", rows)

# C14 composition and the estimand
C14 = V3["C14_composition"]
RZ = {1: "plant closed or moved", 2: "insufficient work", 3: "position or shift abolished"}
rows = []
for y in OUTS:
    base = next(x for x in F["confirmatory"] if x["outcome"] == y)
    rr = C14["reduced_adjustment"][y]
    st = C14["standardized"][y]
    tw = C14["twoway_cluster"][y]
    var = C14["variation"][y]
    inf = C14["influence"][y]
    rows.append(f"{NAME[y]} & {pp(base['beta'], sign=True)} {ci(base['ci95'])} & {pp(rr['beta'], sign=True)} {ci(rr['ci95'])} & "
                f"{pp(st['beta'], sign=True)} {ci(st['ci95'])} & {pp(tw['se_crv1_occ'], 2)} / {pp(tw['se_crv1_occ_state'], 2)} & "
                f"{100 * var['share_var_left_after_fe']:.0f}\\% & {100 * var['top10_occ_share_of_sum_wx2']:.0f}\\% & "
                f"[{pp(inf['loo_min'], sign=True)}, {pp(inf['loo_max'], sign=True)}] \\\\")
    t = TAG[y]
    mac(f"red{t}", pp(rr["beta"], sign=True))
    mac(f"red{t}ci", cito(rr["ci95"]))
    mac(f"std{t}", pp(st["beta"], sign=True))
    mac(f"std{t}ci", cito(st["ci95"]))
    mac(f"var{t}", f"{100 * var['share_var_left_after_fe']:.0f}")
    mac(f"topten{t}", f"{100 * var['top10_occ_share_of_sum_wx2']:.0f}")
    mac(f"loo{t}", f"{pp(inf['loo_min'], sign=True)} to {pp(inf['loo_max'], sign=True)}")
    mac(f"tw{t}", f"{pp(tw['se_crv1_occ_state'], 2)}")
    mac(f"twocc{t}", f"{pp(tw['se_crv1_occ'], 2)}")
write("c14_estimand.tex", rows)
rows = []
for rz in (1, 2, 3):
    cells = []
    for y in OUTS:
        r = C14["by_reason"][y][rz] if rz in C14["by_reason"][y] else C14["by_reason"][y][str(rz)]
        cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, $N$ {intc(r['n'])}")
    rows.append(f"{RZ[rz].capitalize()} & " + " & ".join(cells) + " \\\\")
write("c14_reason.tex", rows)

# C15 HonestDiD gap-aware
rows = []
for m in (1.0, 4.0):
    cells = []
    for y in OUTS:
        rr = next(x for x in V3["C15_honestdid"][y] if float(x["Mbar"]) == m)
        cells.append(ci([rr["lb"], rr["ub"]]))
        if m == 4.0:
            mac(f"hdg{TAG[y]}", cito([rr["lb"], rr["ub"]]))
    rows.append(f"$\\bar M={m:g}$" + (" (gap-aware upper case)" if m == 4 else " (as preregistered; ordinal steps)") + " & " + " & ".join(cells) + " \\\\")
write("c15_honestdid.tex", rows)

# C17 complete heterogeneity
rows = []
for dn, lab in list(DNAME.items())[:-1]:
    cells = []
    for o in OUTS:
        r = next(x for x in V3["C17_hetdiff_complete"] if x["outcome"] == o and x["difference"] == dn)
        cells.append(f"{pp(r['beta'], sign=True)} {ci(r['ci95'])}, {pv(r['p'])}")
    rows.append(f"{lab} & " + " & ".join(cells) + " \\\\")
write("c17_hetdiff.tex", rows)
mac("hetcPmin", f"{min(x['p'] for x in V3['C17_hetdiff_complete']):.2f}")

# C18 top coding
rows = []
for per in (0, 1):
    cells = []
    for ter in (1, 2, 3):
        r = next(x for x in V3["C18_topcode"] if x["post"] == per and x["tercile"] == ter)
        cells.append(f"{100 * r['share_topcoded']:.1f}\\% ({r['n_topcoded']}/{r['n']})")
    rows.append(f"{'Pre (2015--19)' if per == 0 else 'Post (2023--25)'} & " + " & ".join(cells) + " \\\\")
write("c18_topcode.tex", rows)
tc = [x["share_topcoded"] for x in V3["C18_topcode"]]
mac("tcRange", f"{100 * min(tc):.1f}--{100 * max(tc):.1f}\\%")
mac("vThreeCommit", V3["code_commit"][:7])

# C19 (v3.1): top-coded pairs as unknown keeping pace
TC = yaml.safe_load((AN / "postfreeze_v31_topcode.yaml").read_text())["C19_topcode"]
rows = []
for k, nm, mn in (("as_run", "As run (capped earnings)", "Run"),
                  ("all_topcoded_not_kept_pace", "All top-coded pairs set to not kept pace", "No"),
                  ("all_topcoded_kept_pace", "All top-coded pairs set to kept pace", "Yes"),
                  ("coef_lower_bound", "Lower bound on $\\beta$ (sign of weight)", "Lo"),
                  ("coef_upper_bound", "Upper bound on $\\beta$ (sign of weight)", "Hi")):
    r = TC[k]
    if k == "coef_lower_bound":
        rows.append("\\midrule")
        rows.append("\\multicolumn{4}{l}{\\emph{Panel B: sample bounds on $\\beta$ (no interval reported)}} \\\\")
    # v3.3: the fixed-fill interval is not printed beside a data-chosen bound endpoint
    cell = "" if k.startswith("coef_") else ci(r['ci95'])
    rows.append(f"{nm} & {pp(r['beta'], sign=True)} & {cell} & {intc(r['n'])} \\\\")
    mac(f"tcb{mn}", pp(r["beta"], sign=True))
    mac(f"tcb{mn}ci", cito(r["ci95"]))
write("c19_topcode.tex", rows)
mac("tcbN", intc(TC["n_topcoded_unknown"]))
top = {(x["post"], x["tercile"]): x for x in V3["C18_topcode"]}
mac("tcTopPre", f"{100 * top[(0, 3)]['share_topcoded']:.0f}")
mac("tcTopPost", f"{100 * top[(1, 3)]['share_topcoded']:.0f}")

(OUT / "macros.tex").write_text("% Written by make_tables.py; do not edit.\n" + "\n".join(MACROS) + "\n")
print(f"wrote {len(MACROS)} macros and tables to {OUT}")
