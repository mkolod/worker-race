"""Paper 3: blinded human-coded validation subsample of exposure (preregistration section 8).

program_plan.md (Paper 3, treatment): "anchor on the published Eloundou et al. scores, validate a
blinded human-coded subsample, and report results with both." The author rates a stratified random
sample of O*NET tasks with Eloundou et al.'s E0/E1/E2 rubric without seeing any existing label or
score; agreement with the GPT-4 and human labels is reported whatever it shows.

Sample (fixed by SEED): 25 OCC2010 occupations from each primary-exposure tercile among those in the
Paper 3 analysis sample, then 2 Core tasks per occupation from Eloundou's labelled tasks, in random
order. The page shows the occupation title and the task text only. The key (labels) stays in
data/interim/p3/validation/, never on the page.

Rubric: arXiv 2303.10130 v5, Appendix A.1 (CC BY-SA 4.0), shown verbatim on the page, with one
added instruction: rate the model as the rubric describes it (2023, 2,000-word input), not today's.

Run: python -m ailabor.analysis.p3_validation sample | page | agreement <ratings.json>
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ailabor.analysis import p3_dws as a
from ailabor.build.crosswalks import match_soc
from ailabor.utils import io

SEED = 20261024
PER_TERCILE, TASKS_PER_OCC = 25, 2
OUT = io.paths()["interim"] / "p3" / "validation"


def task_occ2010(labels: pd.DataFrame) -> pd.DataFrame:
    """Eloundou tasks with the OCC2010 cell of their O*NET-SOC code (SOC 2018 -> Census -> OCC2010)."""
    interim = io.paths()["interim"] / "p3"
    p18 = pd.read_parquet(interim / "census2018_soc_patterns.parquet")
    c18 = pd.read_parquet(interim / "census2018_to_occ2010.parquet").rename(
        columns={"census2018": "census"})
    soc = labels["O*NET-SOC Code"].str[:7]
    m = match_soc(soc.unique(), p18)[["soc", "census"]].merge(c18[["census", "occ2010"]], on="census")
    return labels.assign(soc=soc).merge(m[["soc", "occ2010"]], on="soc")


def draw() -> pd.DataFrame:
    c = a.cfg()
    d = a.add_terciles(a.prepare(a.load(), c), c)
    cells = d.groupby("lost_occ2010").E_tercile.first()
    labels = pd.read_csv(io.latest_pull("eloundou_gpts") / "full_labelset.tsv", sep="\t", index_col=0)
    t = task_occ2010(labels[labels["Task Type"] == "Core"])
    t = t[t.occ2010.isin(cells.index)]
    rng = np.random.default_rng(SEED)
    picks = []
    for terc in (1, 2, 3):
        occs = sorted(set(cells[cells == terc].index) & set(t.occ2010))
        for o in rng.choice(occs, PER_TERCILE, replace=False):
            pool = t[t.occ2010 == o]
            picks.append(pool.iloc[rng.choice(len(pool), min(TASKS_PER_OCC, len(pool)),
                                               replace=False)].assign(tercile=terc))
    s = pd.concat(picks).sample(frac=1, random_state=SEED).reset_index(drop=True)
    s["item"] = [f"t{i:03d}" for i in range(1, len(s) + 1)]
    return s


def read_ratings(raw: dict) -> tuple[dict, set]:
    """Ratings as {item: label} and the set of items flagged unsure. Accepts the rating page's
    export, {item: {"label", "unsure", "at"}} (validation/ratings_author.json), or plain
    {item: label}."""
    labels, unsure = {}, set()
    for item, v in raw.items():
        if isinstance(v, dict):
            labels[item] = v["label"]
            if v.get("unsure"):
                unsure.add(item)
        else:
            labels[item] = v
    return labels, unsure


def agreement(key: pd.DataFrame, ratings: dict, unsure: set | None = None) -> dict:
    """Cohen's kappa (3 categories and E1-vs-not) and raw agreement of the author's labels with the
    GPT-4 and human labels, the occupation-level Spearman correlation of the author's beta (E1 +
    0.5 E2) with eloundou_human_beta, the same item statistics without the items flagged unsure
    (section 8: "kept and also reported separately"), and, for reference, the agreement between
    Eloundou et al.'s own GPT-4 and human labels on the same items."""
    from sklearn.metrics import cohen_kappa_score
    k = key[key.item.isin(ratings)].copy()
    # E3 (image capabilities) is folded into E2, as Eloundou et al. do for all analyses.
    k["author"] = k.item.map(ratings).replace({"E3": "E2"})
    out = {"n_items": len(k)}

    def items(k: pd.DataFrame, suffix: str = "") -> dict:
        r = {}
        for ref in ("gpt4_exposure", "human_exposure_agg"):
            r[f"kappa_{ref}{suffix}"] = float(cohen_kappa_score(k.author, k[ref]))
            r[f"kappa_e1_{ref}{suffix}"] = float(cohen_kappa_score(k.author == "E1",
                                                                  k[ref] == "E1"))
            r[f"agree_{ref}{suffix}"] = float((k.author == k[ref]).mean())
            r[f"agree_e1_{ref}{suffix}"] = float(((k.author == "E1") == (k[ref] == "E1")).mean())
        return r

    out |= items(k)
    unsure = set(unsure or ()) & set(k.item)
    out["n_unsure"] = len(unsure)
    if unsure:
        out |= items(k[~k.item.isin(unsure)], "_without_unsure")
    ref = k.gpt4_exposure.replace({"E3": "E2"}), k.human_exposure_agg.replace({"E3": "E2"})
    out["reference_kappa_gpt4_vs_human"] = float(cohen_kappa_score(*ref))
    out["reference_agree_gpt4_vs_human"] = float((ref[0] == ref[1]).mean())
    beta = {"E0": 0.0, "E1": 1.0, "E2": 0.5}
    occ = k.assign(b=k.author.map(beta)).groupby("occ2010").b.mean()
    exp = pd.read_parquet(io.paths()["interim"] / "p3" / "exposure_occ2010.parquet").set_index(
        "occ2010").eloundou_human_beta
    j = pd.concat([occ, exp], axis=1, join="inner")
    out["occ_spearman_author_vs_human_beta"] = float(j.corr(method="spearman").iloc[0, 1])
    out["n_occ"] = len(j)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sample", "page", "agreement"])
    ap.add_argument("ratings", nargs="?")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.cmd == "sample":
        s = draw()
        s.to_parquet(OUT / "key.parquet")
        items = s[["item", "Title", "Task"]].rename(columns={"Title": "occupation", "Task": "task"})
        (OUT / "items.json").write_text(json.dumps(items.to_dict("records"), indent=1) + "\n")
        print(f"{len(s)} items from {s.occ2010.nunique()} occupations; terciles "
              f"{s.groupby('tercile').occ2010.nunique().to_dict()}")
    elif args.cmd == "page":
        tpl = io.ROOT / "papers" / "p3_worker_race" / "analysis" / "validation" / "rating.template.html"
        items = (OUT / "items.json").read_text()
        (OUT / "exposure_rating.html").write_text(tpl.read_text().replace("__ITEMS__", items))
        print(f"wrote {OUT / 'exposure_rating.html'}")
    else:
        key = pd.read_parquet(OUT / "key.parquet")
        labels, unsure = read_ratings(json.loads(Path(args.ratings).read_text()))
        res = agreement(key, labels, unsure)
        (OUT / "agreement.json").write_text(json.dumps(res, indent=1) + "\n")
        print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
