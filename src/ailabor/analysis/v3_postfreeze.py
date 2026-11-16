"""Paper 3, POST-FREEZE analyses C11-C18 for manuscript v3 (author approval 2026-11-16).

Logged in docs/decisions.md (2026-11-16, "Paper 3 v3: ...") before any of them ran. No verdicts.

- C11 corrected Romano-Wolf: one Rademacher vector per draw over the union of lost occupations,
  subset per outcome; WCR (null imposed), fixed effects re-estimated in every draw (re-demeaning),
  CRV1 studentization; step-down max-|t|. Holm benchmark. Joint-null simulation (`rwsim`).
- C12 duration on the s >= 2 sample with a common 52-week window (cloglog, PH check; Fine-Gray and
  cumulative incidence on the same sample, in R/p3_v3_postfreeze.R).
- C13 jackknife inference for the sign-of-weight missing-outcome bounds (optimization redone in each
  leave-one-occupation-out sample).
- C14 reduced adjustment set, composition standardization, decomposition by reason, identifying
  variation and occupation influence, two-way clustering.
- C15 HonestDiD with a gap-aware M-bar (R).
- C17 between-group differences with Post x group and E x group.
- C18 top-code prevalence by tercile x period.

Run (data from $P3_DATA_ROOT; R needs RENV_PATHS_LIBRARY in a worktree, METHODS.md 23.1):
    taskset -c 6 python -m ailabor.analysis.p3_v3_postfreeze run
    taskset -c 6 python -m ailabor.analysis.p3_v3_postfreeze rwsim
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import pyfixest as pf
import yaml
from scipy import stats

from ailabor.analysis import p3_dws as a
from ailabor.analysis import p3_v2_postfreeze as v2
from ailabor.utils import io

OUT = v2.OUT
FINDINGS = OUT / "postfreeze_v3.yaml"
SIMOUT = OUT / "postfreeze_v3_rwsim.yaml"
RSCRIPT = "R/p3_v3_postfreeze.R"
YS = list(a.CONFIRMATORY)
SEED = 20261116


# --- C11: corrected Romano-Wolf -----------------------------------------------------------------

def fe_codes(d: pd.DataFrame, fe: str = a.FE) -> np.ndarray:
    fl = []
    for f in [x.strip() for x in fe.split("+")]:
        key = d[f.split("^")].astype(str).agg("|".join, axis=1) if "^" in f else d[f].astype(str)
        fl.append(pd.factorize(key)[0])
    return np.column_stack(fl).astype(np.uint64)


def demean(x: np.ndarray, fl: np.ndarray, w: np.ndarray) -> np.ndarray:
    from pyfixest.estimation import demean as pf_demean
    res, ok = pf_demean(np.ascontiguousarray(x, dtype=float), fl, np.ascontiguousarray(w, dtype=float), tol=1e-10, maxiter=100_000)
    if not ok:
        raise RuntimeError("weighted demeaning did not converge")
    return res


def drop_singletons(d: pd.DataFrame, fe: str = a.FE) -> pd.DataFrame:
    """Iteratively drop observations alone in any fixed-effect level (pyfixest's default)."""
    s = d
    while True:
        codes = fe_codes(s, fe)
        keep = np.ones(len(s), bool)
        for j in range(codes.shape[1]):
            cnt = np.bincount(codes[:, j].astype(np.int64))
            keep &= cnt[codes[:, j].astype(np.int64)] > 1
        if keep.all():
            return s
        s = s[keep]


class Outcome:
    """One outcome's estimation sample (pyfixest's, after singleton removal) and its FWL pieces."""

    def __init__(self, d: pd.DataFrame, y: str, fe: str = a.FE):
        d0 = d[d[y].notna()]
        m = a.fit(d0, [y], vcov="CRV1", fe=fe)
        s = drop_singletons(d0, fe)
        if len(s) != m._N:
            raise RuntimeError(f"{y}: singleton removal {len(s)} != pyfixest N {m._N}")
        self.y = y
        self.w = s.DWSUPPWT.to_numpy(float)
        self.fl = fe_codes(s, fe)
        self.occ = s.lost_occ2010.to_numpy()
        self.n, self.G = len(s), len(np.unique(self.occ))
        self.cfac = self.G / (self.G - 1)  # CRV1 G/(G-1); (N-1)/(N-k) = 1 with k = 1 after FWL
        self.x = demean(s.EP.to_numpy(float)[:, None], self.fl, self.w)[:, 0]
        self.ur = demean(s[y].to_numpy(float)[:, None], self.fl, self.w)[:, 0]  # restricted resid.
        self.sxx = float(np.sum(self.w * self.x ** 2))
        self.beta_pf, self.se_pf = float(m.coef()["EP"]), float(m.se()["EP"])
        self.gid = pd.factorize(self.occ)[0]
        self.occ_ids = pd.factorize(self.occ)[1]

    def tstat(self, ytil: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """beta and CRV1 t for each column of a demeaned outcome matrix (n x B)."""
        ytil = ytil.reshape(self.n, -1)
        b = (self.w * self.x) @ ytil / self.sxx
        e = ytil - np.outer(self.x, b)
        sc = (self.w * self.x)[:, None] * e
        S = np.zeros((self.G, ytil.shape[1]))
        np.add.at(S, self.gid, sc)
        se = np.sqrt(self.cfac * np.sum(S ** 2, axis=0)) / self.sxx
        return b, b / se

    def boot_t(self, v_by_occ: dict | np.ndarray, union: np.ndarray | None = None) -> np.ndarray:
        """Bootstrap t (B,) given multipliers: (B x len(union)) matrix over union occupation IDs."""
        pos = np.searchsorted(union, self.occ_ids)
        V = v_by_occ[:, pos][:, self.gid].T  # n x B
        ystar = demean(V * self.ur[:, None], self.fl, self.w)
        return self.tstat(ystar)[1]


def rademacher(rng: np.random.Generator, B: int, G: int) -> np.ndarray:
    return rng.choice(np.array([-1.0, 1.0]), size=(B, G))


def rw_corrected(outs: list[Outcome], B: int, seed: int) -> dict:
    from pyfixest.estimation.post_estimation.multcomp import _get_rwolf_pval
    union = np.unique(np.concatenate([o.occ for o in outs]))
    V = rademacher(np.random.default_rng(seed), B, len(union))
    t0 = np.array([o.tstat(o.ur)[1][0] for o in outs])
    bt = np.column_stack([o.boot_t(V, union) for o in outs])
    return {"t": t0, "p_rw": _get_rwolf_pval(t0, bt),
            "p_boot_single": np.array([(np.sum(np.abs(bt[:, j]) >= abs(t0[j])) + 1) / (B + 1)
                                       for j in range(len(outs))])}


def rw_position_aligned(outs: list[Outcome], B: int, seed: int) -> np.ndarray:
    """The old defect: each outcome restarts the seed and maps draws by position in its sorted list."""
    from pyfixest.estimation.post_estimation.multcomp import _get_rwolf_pval
    t0 = np.array([o.tstat(o.ur)[1][0] for o in outs])
    cols = []
    for o in outs:
        srt = np.sort(o.occ_ids)
        V = rademacher(np.random.default_rng(seed), B, len(srt))
        cols.append(o.boot_t(V, srt))
    return _get_rwolf_pval(t0, np.column_stack(cols))


def holm(p: np.ndarray) -> np.ndarray:
    order = np.argsort(p)
    m = len(p)
    adj = np.maximum.accumulate(np.minimum(1, p[order] * (m - np.arange(m))))
    out = np.empty(m)
    out[order] = adj
    return out


def c11_rw(s: pd.DataFrame, c: dict, stored: dict) -> dict:
    outs = [Outcome(s, y) for y in YS]
    r = rw_corrected(outs, 999, SEED)
    conf = {x["outcome"]: x for x in stored["confirmatory"]}
    p_raw = np.array([conf[y]["p"] for y in YS])
    rows = []
    delta = c["outcomes"]["delta"]
    for j, (o, y) in enumerate(zip(outs, YS, strict=True)):
        if abs(o.tstat(o.ur)[0][0] - o.beta_pf) > 1e-8:
            raise RuntimeError(f"C11: FWL beta for {y} != pyfixest")
        rows.append({"outcome": y, "beta": o.beta_pf, "t_crv1": float(r["t"][j]),
                     "se_crv1_mine": float(o.beta_pf / r["t"][j]), "se_crv1_pyfixest": o.se_pf,
                     "p_raw_cr3": float(p_raw[j]), "p_rw_corrected": float(r["p_rw"][j]),
                     "p_boot_single": float(r["p_boot_single"][j]),
                     "p_holm": float(holm(p_raw)[j]), "p_rw_old_provenance": conf[y]["p_rw"],
                     "label_corrected": a.decide(conf[y], delta[y], float(r["p_rw"][j])),
                     "label_old": conf[y]["decision"], "n": o.n, "clusters": o.G})
    return {"B": 999, "seed": SEED, "union_occupations": len(np.unique(np.concatenate([o.occ for o in outs]))),
            "rows": rows}


def rwsim(s: pd.DataFrame, R: int = 500, B: int = 199) -> dict:
    """Joint-null calibration: correlated, logically compatible outcomes on the real design and masks."""
    rng = np.random.default_rng([SEED, 7])
    occs = s.lost_occ2010.to_numpy()
    uocc = np.unique(occs)
    pos = np.searchsorted(uocc, occs)
    rho_mask = s.rho.isna().to_numpy()
    ls_mask = s.long_spell.isna().to_numpy()
    rej = {"rw_corrected": [], "rw_position_aligned": [], "holm_crv1": [], "any_raw": []}
    for r_ in range(R):
        u = rng.normal(0, 0.06, len(uocc))[pos]
        emp = (rng.uniform(size=len(s)) < np.clip(0.71 + u, 0.01, 0.99)).astype(float)
        rho = emp * (rng.uniform(size=len(s)) < np.clip(0.55 + u, 0.01, 0.99))
        ls = np.where(emp == 1, rng.uniform(size=len(s)) < np.clip(0.25 - u, 0.01, 0.99),
                      rng.uniform(size=len(s)) < 0.9).astype(float)
        d = s.assign(employed=emp, rho=np.where(rho_mask, np.nan, rho),
                     long_spell=np.where(ls_mask, np.nan, ls))
        outs = [Outcome(d, y) for y in YS]
        seed = 10_000 + r_
        pc = rw_corrected(outs, B, seed)["p_rw"]
        po = rw_position_aligned(outs, B, seed)
        t = np.array([o.tstat(o.ur)[1][0] for o in outs])
        praw = np.array([2 * stats.t.sf(abs(t[j]), outs[j].G - 1) for j in range(3)])
        rej["rw_corrected"].append(bool((pc < 0.05).any()))
        rej["rw_position_aligned"].append(bool((po < 0.05).any()))
        rej["holm_crv1"].append(bool((holm(praw) < 0.05).any()))
        rej["any_raw"].append(bool((praw < 0.05).any()))
    out = {}
    for k, v in rej.items():
        p = float(np.mean(v))
        out[k] = {"familywise_rejection": p, "mcse": float(np.sqrt(p * (1 - p) / R))}
    return {"R": R, "B": B, "dgp": "employed ~ Bern(0.71 + u_o); rho = employed x Bern(0.55 + u_o); "
            "long spell ~ Bern(0.25 - u_o) if employed else Bern(0.9); u_o ~ N(0, 0.06^2) shared; "
            "real masks; true beta = 0", "rates": out}


# --- C12: duration on s >= 2, common 52-week window ---------------------------------------------

def duration_sample(s: pd.DataFrame) -> pd.DataFrame:
    t = s[s.years_since >= 2].copy()
    never = t.never_reemp == 1
    w = t.DWWKSUN.astype(float)  # raw, before the 52-week cap
    keep = never | w.notna()
    t = t[keep]
    never, w = never[keep], w[keep]
    ev = ~never & (w < 52)
    t["event"] = ev.astype(int)
    t["wraw"] = w
    t["time"] = np.where(ev, w + 0.5, 52.0)
    t["status"] = np.where(ev, t.occ_cause.fillna(3), 0).astype(int)
    return t


def duration_sample_with_ci(s: pd.DataFrame) -> pd.DataFrame:
    return duration_sample(s)


def c12_duration(s: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    t = duration_sample(s)
    rows = []
    for i, r in t[["event", "wraw"]].iterrows():
        last = int(r.wraw // 4) if r.event else 12
        for k in range(last + 1):
            rows.append((i, k, int(r.event and k == last)))
    pp = pd.DataFrame(rows, columns=["row", "interval", "exit"]).set_index("row").join(t)
    pp["EP_late"] = pp.EP * (pp.interval >= 7)
    out = {"n": len(t), "events": int(t.event.sum()), "never": int((t.never_reemp == 1).sum()),
           "censored_52plus": int(((t.never_reemp == 0) & (t.event == 0)).sum()),
           "week0_events": int(((t.event == 1) & (t.wraw == 0)).sum()),
           "dropped_weeks_nonresponse": int(((s.years_since >= 2) & (s.never_reemp == 0)
                                             & s.DWWKSUN.isna()).sum())}
    G = int(pp.lost_occ2010.nunique())
    for name, f in (("hazard", "exit ~ EP + E + C(interval) + C(sector) + C(loss_year) + C(years_since)"),
                    ("hazard_ph_check", "exit ~ EP + EP_late + E + C(interval) + C(sector) + C(loss_year) + C(years_since)")):
        m = smf.glm(f, data=pp, family=sm.families.Binomial(sm.families.links.CLogLog()),
                    freq_weights=pp.DWSUPPWT / pp.DWSUPPWT.mean())
        r = m.fit(cov_type="cluster", cov_kwds={"groups": pp.lost_occ2010.to_numpy()})
        res = {}
        for term in ("EP", "EP_late") if name.endswith("check") else ("EP",):
            b, se = float(r.params[term]), float(r.bse[term])
            q = stats.t.ppf(0.975, G - 1)
            res[term] = {"coef": b, "se": se, "hr": float(np.exp(b)),
                         "hr_ci95": [float(np.exp(b - q * se)), float(np.exp(b + q * se))],
                         "p": float(2 * stats.t.sf(abs(b / se), G - 1))}
        out[name] = res
    # cumulative incidence on the same sample: within h weeks (h < 52: w <= h; 52: w < 52)
    for h in (13, 26, 39, 52):
        within = (t.event == 1) & ((t.wraw <= h) if h < 52 else (t.wraw < 52))
        for k, cond in (("any", within), ("same", within & (t.status == 1)),
                        ("different", within & (t.status == 2))):
            t[f"ci_{k}_{h}"] = cond.astype(float)
            out[f"ci_{k}_{h}"] = a.tidy(a.fit(t, [f"ci_{k}_{h}"]))
    return out, t


# --- C13: jackknife for the bounds ---------------------------------------------------------------

def bound_endpoints(d: pd.DataFrame, y: str, unknown: np.ndarray) -> tuple[float, float]:
    ai = v2.reg_weights(d)
    lo, hi = v2.coef_bound_fills(d[y].fillna(0.0).to_numpy(), unknown, ai)
    return float(np.sum(ai * lo)), float(np.sum(ai * hi))


def c13_jackknife(s: pd.DataFrame) -> dict:
    out = {}
    specs = {"rho": (s.rho.isna() & (s.employed == 1)),
             "fulltime": (s.fulltime.isna() & (s.employed == 1))}
    for y, unk in specs.items():
        lo, hi = bound_endpoints(s, y, unk.to_numpy())
        occs = np.unique(s.lost_occ2010)
        jl, jh = [], []
        for g in occs:
            keep = (s.lost_occ2010 != g).to_numpy()
            a_, b_ = bound_endpoints(s[keep], y, unk.to_numpy()[keep])
            jl.append(a_)
            jh.append(b_)
        G = len(occs)
        se = [float(np.sqrt((G - 1) / G * np.sum((np.array(j) - np.mean(j)) ** 2))) for j in (jl, jh)]
        cim = a.imbens_manski_c(hi - lo, max(se), 0.95)
        out[y] = {"lower": lo, "upper": hi, "se_lower_jk": se[0], "se_upper_jk": se[1],
                  "im_c": float(cim), "im95": [lo - cim * se[0], hi + cim * se[1]], "G": G}
    return out


# --- C14: composition, adjustment set, variation, influence, dependence -------------------------

REDUCED_FE = "lost_occ2010 + sector^loss_year + years_since + age_bin + sex + eth + tenure_bin + ft_lost"


def c14(s: pd.DataFrame) -> dict:
    out = {"reduced_adjustment": {}, "standardized": {}, "by_reason": {}, "twoway_cluster": {},
           "variation": {}, "influence": {}}
    age3 = pd.cut(s.AGE, [20, 35, 55, 65], right=False).astype(str)
    cell = s.DWREAS.astype(str) + "_" + age3 + "_" + s.SEX.astype(str)
    grp = s.E_tercile.astype(str) + "_" + s.post.astype(str)
    w = s.DWSUPPWT
    pooled = w.groupby(cell).sum() / w.sum()
    cw = w.groupby([grp, cell]).sum()
    gw = w.groupby(grp).sum()
    within = cw / gw.reindex(cw.index.get_level_values(0)).to_numpy()
    mult = np.array([pooled[c_] / within[(g_, c_)] for g_, c_ in zip(grp, cell, strict=True)])
    sw = s.assign(W_STD=w * mult)
    for y in YS:
        d = s[s[y].notna()]
        out["reduced_adjustment"][y] = a.tidy(a.fit(d, [y], fe=REDUCED_FE))
        out["standardized"][y] = a.tidy(a.fit(sw[sw[y].notna()], [y], weights="W_STD"))
        m2 = a.fit(d, [y], vcov="CRV1")
        mm = pf.feols(f"{y} ~ EP | {a.FE}", d, vcov={"CRV1": "lost_occ2010+STATEFIP"},
                      weights="DWSUPPWT")
        out["twoway_cluster"][y] = {"se_crv1_occ": float(m2.se()["EP"]),
                                    "se_crv1_occ_state": float(mm.se()["EP"]),
                                    "p_occ_state": float(mm.pvalue()["EP"])}
        out["by_reason"][y] = {}
        for rz in (1, 2, 3):
            dr = d[d.DWREAS == rz]
            out["by_reason"][y][int(rz)] = a.tidy(a.fit(dr, [y]))
        o = Outcome(s, y)
        xt = o.x
        # weighted variance of EP before and after the fixed effects, on the estimation sample
        dd = s.loc[o_index(s, y)]
        ep = dd.EP.to_numpy(float)
        ww = dd.DWSUPPWT.to_numpy(float)
        tot = np.sum(ww * (ep - np.average(ep, weights=ww)) ** 2)
        contrib = pd.Series(o.w * xt ** 2).groupby(o.occ).sum().sort_values(ascending=False)
        out["variation"][y] = {"share_var_left_after_fe": float(np.sum(o.w * xt ** 2) / tot),
                               "top10_occ_share_of_sum_wx2": float(contrib.iloc[:10].sum() / contrib.sum())}
        # leave-one-occupation-out beta (FE re-estimated)
        betas = {}
        for g in np.unique(o.occ):
            betas[int(g)] = beta_fast(d[d.lost_occ2010 != g], y)
        bb = pd.Series(betas)
        dif = (bb - o.beta_pf).abs().sort_values(ascending=False)
        out["influence"][y] = {"beta": o.beta_pf, "max_abs_change": float(dif.iloc[0]),
                               "top5": {int(k): float(bb[k] - o.beta_pf) for k in dif.index[:5]},
                               "loo_min": float(bb.min()), "loo_max": float(bb.max())}
    return out


def beta_fast(d: pd.DataFrame, y: str) -> float:
    """Equation (1) beta by weighted FWL after pyfixest-style singleton removal (no variance)."""
    s = drop_singletons(d[d[y].notna()])
    fl, w = fe_codes(s), s.DWSUPPWT.to_numpy(float)
    z = demean(s[[y, "EP"]].to_numpy(float), fl, w)
    return float(np.sum(w * z[:, 1] * z[:, 0]) / np.sum(w * z[:, 1] ** 2))


def o_index(s: pd.DataFrame, y: str) -> pd.Index:
    return drop_singletons(s[s[y].notna()]).index


# --- C17, C18 -----------------------------------------------------------------------------------

def c17_hetdiff_complete(s: pd.DataFrame) -> list[dict]:
    rows = []
    for y in YS:
        for split, groups in a.HETEROGENEITY_SPLITS.items():
            g = pd.Series(np.nan, index=s.index)
            for k, name in enumerate(groups):
                g[a.HETEROGENEITY[name](s).fillna(False).astype(bool)] = k
            d = s[g.notna() & s[y].notna()].assign(grp=g)
            terms, extra = [], []
            for k, name in enumerate(groups[1:], start=1):
                d[f"EPx{k}"] = d.EP * (d.grp == k)
                d[f"Px{k}"] = d.post * (d.grp == k)
                d[f"Ex{k}"] = d.E * (d.grp == k)
                terms.append(f"EPx{k}")
                extra += [f"Px{k}", f"Ex{k}"]
            m = a.fit(d, [y], extra=" + ".join(terms + extra), fe=a.FE + " + grp")
            for k, name in enumerate(groups[1:], start=1):
                rows.append({"outcome": y, "split": split, "difference": f"{name} - {groups[0]}",
                             **a.tidy(m, f"EPx{k}")})
    return rows


def c18_topcode(s: pd.DataFrame) -> list[dict]:
    rows = []
    e = s[(s.employed == 1) & s.rho.notna()]
    for (per, ter), g in e.groupby(["post", "E_tercile"]):
        rows.append({"post": int(per), "tercile": int(ter), "n": len(g),
                     "share_topcoded": float(np.average(g.pair_topcoded.astype(float),
                                                        weights=g.DWSUPPWT)),
                     "n_topcoded": int(g.pair_topcoded.sum())})
    return rows


# --- C19 (v3.1): top-coded pairs as unknown keeping pace ------------------------------------------

TOPOUT = OUT / "postfreeze_v31_topcode.yaml"


def c19_topcode(s: pd.DataFrame) -> dict:
    d = s[s.rho.notna()].copy()
    unknown = ((d.employed == 1) & d.pair_topcoded.astype(bool)).to_numpy()
    base = d.rho.to_numpy(float)
    ai = v2.reg_weights(d)
    lo, hi = v2.coef_bound_fills(base, unknown, ai)
    out = {"n": len(d), "n_topcoded_unknown": int(unknown.sum())}
    fills = {"as_run": base, "all_topcoded_not_kept_pace": np.where(unknown, 0.0, base),
             "all_topcoded_kept_pace": np.where(unknown, 1.0, base),
             "coef_lower_bound": lo, "coef_upper_bound": hi}
    for name, y in fills.items():
        r = a.tidy(a.fit(d.assign(rb=y), ["rb"]))
        if abs(float(np.sum(ai * y)) - r["beta"]) > 1e-8:
            raise RuntimeError(f"C19 {name}: closed form != fit")
        out[name] = r
    return out


# --- R: C12 Fine-Gray + PH, C15 HonestDiD -------------------------------------------------------

def run_r(t: pd.DataFrame) -> dict:
    wd = v2.DATA_ROOT / "data" / "interim" / "p3" / "postfreeze_v3"
    wd.mkdir(parents=True, exist_ok=True)
    t[["time", "status", "EP", "E", "sector", "loss_year", "years_since", "lost_occ2010",
       "DWSUPPWT"]].to_parquet(wd / "competing_s2.parquet")
    es = v2.DATA_ROOT / "data" / "interim" / "p3" / "corrected" / "r" / "event_study.json"
    r = subprocess.run(["Rscript", RSCRIPT, str(wd / "competing_s2.parquet"), str(es),
                        str(wd / "r_out.json")], cwd=io.ROOT, capture_output=True, text=True,
                       check=False)
    if r.returncode:
        raise RuntimeError(f"R failed:\n{r.stderr[-3000:]}")
    return json.loads((wd / "r_out.json").read_text())


def main(cmd: str) -> None:
    dirty = v2.git("status", "--porcelain", "--", "src/ailabor/analysis", RSCRIPT)
    if dirty:
        raise SystemExit(f"uncommitted changes; commit first:\n{dirty}")
    v2.use_data_root()
    t0 = time.time()
    stored = yaml.safe_load((OUT / "findings_corrected.yaml").read_text())
    _, s, c = v2.real_sample()
    meta = {"code_commit": v2.git("rev-parse", "HEAD"), "cores": sorted(os.sched_getaffinity(0)),
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0))}
    if cmd == "topcode":
        res = {"label": "post-freeze C19 (author decision 2026-11-16); no verdict",
               "C19_topcode": c19_topcode(s), **meta, "seconds": round(time.time() - t0, 1)}
        TOPOUT.write_text(yaml.safe_dump(v2.plain(res), sort_keys=False, width=100))
        print(f"wrote {TOPOUT}")
        return
    if cmd == "rwsim":
        res = {"label": "post-freeze C11 joint-null simulation (2026-11-16)", **rwsim(s), **meta}
        res["seconds"] = round(time.time() - t0, 1)
        SIMOUT.write_text(yaml.safe_dump(v2.plain(res), sort_keys=False, width=100))
        print(f"wrote {SIMOUT}")
        return
    cache_f = v2.DATA_ROOT / "data" / "interim" / "p3" / "postfreeze_v3" / f"cache_{meta['code_commit'][:12]}.json"
    cache_f.parent.mkdir(parents=True, exist_ok=True)
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}

    def step(key, fn):
        if key not in cache:
            cache[key] = v2.plain(fn())
            cache_f.write_text(json.dumps(cache))
            print(f"done {key} at {round(time.time() - t0)} s", flush=True)
        return cache[key]

    res = {"label": "post-freeze C11-C18 (author approval 2026-11-16; docs/decisions.md); no verdicts",
           "C11_rw": step("C11_rw", lambda: c11_rw(s, c, stored))}
    dur, t = c12_duration(s) if "C12_duration" not in cache else (cache["C12_duration"], duration_sample_with_ci(s))
    res["C12_duration"] = step("C12_duration", lambda: dur)
    res["C13_bounds_jackknife"] = step("C13", lambda: c13_jackknife(s))
    res["C14_composition"] = step("C14", lambda: c14(s))
    res["C17_hetdiff_complete"] = step("C17", lambda: c17_hetdiff_complete(s))
    res["C18_topcode"] = step("C18", lambda: c18_topcode(s))
    rr = run_r(t)
    res["C12_duration"]["fine_gray"] = rr["fine_gray"]
    res["C15_honestdid"] = rr["honestdid"]
    res.update(meta)
    res["seconds"] = round(time.time() - t0, 1)
    FINDINGS.write_text(yaml.safe_dump(v2.plain(res), sort_keys=False, width=100))
    print(f"wrote {FINDINGS} in {res['seconds']} s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run")
