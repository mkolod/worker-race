"""Paper 3: LaTeX table rows and number macros for the manuscript, supplement and plain-language version.

Presentation only. Every number is read from the stored outputs of the frozen run and its logged
successors, never re-estimated:

- ../analysis/findings.yaml               frozen run (tag prereg-p3-v1, 2026-10-25)
- ../analysis/findings_deviation1.yaml    deviation 1 (robustness item 11)
- ../analysis/findings_corrected.yaml     corrections run (2026-10-28, author-approved)
- ../analysis/exploratory_drdid_fe.yaml   exploratory S0-S5 check (2026-10-28)
- ../analysis/power/*.yaml|json           post-freeze power report and planted effects (2026-10-31)
- ../analysis/dryrun/*.csv                dry run on simulated outcomes (before the freeze; -2 Delta late)

The only arithmetic is unit scaling (x100 for percentage points), rounding, exp() of stored
hazard-ratio interval ends, and the largest absolute frozen-vs-corrected difference of the three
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
    mac(f"c{t}rw", f"{r['p_rw']:.2f}")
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
        f"{pv(r['p'])} & {r['p_rw']:.2f} & {intc(r['n'])} & {r['clusters']} & {'; '.join(pos)} & \\emph{{{r['decision']}}} \\\\"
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
    "11 missing wage, lower bound": "11. Missing lost wage, lower fill (deviation 1)",
    "11 missing wage, upper bound": "11. Missing lost wage, upper fill (deviation 1)",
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

(OUT / "macros.tex").write_text("% Written by make_tables.py; do not edit.\n" + "\n".join(MACROS) + "\n")
print(f"wrote {len(MACROS)} macros and tables to {OUT}")
