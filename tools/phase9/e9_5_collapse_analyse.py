"""The collapse read -- corner runs in the experiments already run (PREREG_PHASE_9_COLLAPSE_READ.md;
COLLAPSE_READ_DESIGN.md).  Secondary and descriptive throughout; no new run.

    python -u -m tools.phase9.e9_5_collapse_steps --results <tree> --manifests headline_open,...   # on the cluster
    python -u -m tools.phase9.e9_5_collapse_analyse                                                # here

Reads the per-run script's files (`stats_collapse/runs_<key>.csv`) for E1, E2, E3, E4, E6, E7 and E8, 89,472 planned
runs, joins each run to its scored row (`per_run.csv`; E6's `per_run_context_open.csv`) and refuses the join when a
run's mean band distance is more than 1e-9 from its band-MAS.

*   **Tables, per experiment** (section 4): by model, persona and arm or level, with n: the corner share at 0.99 / 0.01
    and at 0.95 / 0.05, both one-sided shares, days in band, target spread, the constant-target share, the corner days
    and the guard's count where recorded.  Each in three variants, as the defect re-read reads them: `registered` (every
    run), `unflagged` (without the runs the value-conservation scan flags; descriptive only, because which runs are
    flagged depends on the arm) and `clean` (without Gemma 4 E4B and Llama 3.1 8B).
*   **C1, the dose (E8).** The collapsing pairs are read on E1's static and memory runs inside E8's frame (its six
    models, its 60 seeds, ISFJ and ENTJ): memory - static in corner share of at least 0.10, paired on scenario and seed.
    C1 holds when the corner share at k = 2 exceeds that at k = 20 in at least two thirds of them.
*   **C2, the content (E2).** The collapsing pairs inside E2's frame (its six models, its two scenarios, its 60 seeds).
    For each pair and each of E2's three content-free blocks, the block's corner share minus static's is compared with
    memory's minus static's on the same runs; C2 holds when the block's is less than half of memory's in at least two
    thirds of the pair-by-block combinations.
*   Both readings are `degenerate` with fewer than 3 collapsing pairs, and are computed in all three variants; the
    registered variant is the reading, the other two are reported beside it.
*   **The cost of collapse** (E1, descriptive): return and drawdown, memory minus static by scenario for ISFJ and ENTJ
    per model, over all pairs and split by whether the memory run is a corner run.
"""
from __future__ import annotations

import json
import os
import time
from typing import Optional, Tuple

import numpy as np
import pandas as pd

from tools.phase9.e9_5_predictions import DEGENERATE, Prediction, verdict_of
from tools.phase9.e9_5_predictions import write as write_predictions
from tools.stats_v2 import seed_level_pairs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
COLLAPSE_DIR = os.path.join(E94, "stats_collapse")
OUT = os.path.join(E94, "stats_collapse_read")
FLAGGED_FILE = os.path.join(E94, "diag_conservation", "flagged_runs.csv")
JOIN_TOL = 1e-9
# experiment -> its ALL_MANIFESTS keys, its manifest names, the scored table holding its band-MAS
EXPERIMENTS = {
    "E1": {"keys": ("headline_open", "headline_open_b2"),
           "manifests": ("e9_4_stage1_headline_open", "e9_4_stage1_headline_open_b2"), "scored": "per_run.csv"},
    "E2": {"keys": ("causal_open",), "manifests": ("e9_4_stage2_causal",), "scored": "per_run.csv"},
    "E3": {"keys": ("slice_open",), "manifests": ("e9_4_stage2_slice",), "scored": "per_run.csv"},
    "E4": {"keys": ("track_a_open",), "manifests": ("e9_4_stage2_track_a",), "scored": "per_run.csv"},
    "E6": {"keys": ("context_open",), "manifests": ("e9_4_stage2_context",), "scored": "per_run_context_open.csv"},
    "E7": {"keys": ("ocean_open",), "manifests": ("e9_4_stage2_ocean",), "scored": "per_run.csv"},
    "E8": {"keys": ("cadence_open",), "manifests": ("e9_4_stage2_cadence",), "scored": "per_run.csv"},
}
# diag_value_conservation's experiment label -> the manifest the same runs are filed under (e9_5_defect_reread)
SCAN_MANIFEST = {"headline": "e9_4_stage1_headline_open", "headline (B2)": "e9_4_stage1_headline_open_b2",
                 "E2": "e9_4_stage2_causal", "E3": "e9_4_stage2_slice", "E4": "e9_4_stage2_track_a",
                 "E7": "e9_4_stage2_ocean", "E8": "e9_4_stage2_cadence"}
TWO = ("vllm/google/gemma-4-e4b-it|default", "vllm/meta-llama/llama-3.1-8b-instruct|default")
VARIANTS = ("registered", "unflagged", "clean")
KEY = ["Manifest", "Setting", "Model", "Persona", "Arm", "Scenario", "Seed"]
DIRECTIONAL = ("ISFJ", "ENTJ")
COLLAPSE_GAP = 0.10
READ_BAR = 2 / 3
MIN_PAIRS = 3
E2_SCENARIOS = ("flat", "crash")
E2_BLOCKS = ("placebo_declarative", "placebo_directive", "wrapper_only")
STAGE2_SEEDS = frozenset(range(10001, 10061))


# ---------------------------------------------------------------------------------------------------- loading
def load_runs(collapse_dir: Optional[str] = None, e94: Optional[str] = None) -> Tuple[pd.DataFrame, dict]:
    """Every experiment's per-run rows, joined to their scored band-MAS (refused beyond 1e-9) and labelled with the
    experiment.  A missing file is reported, never filled."""
    collapse_dir, e94 = collapse_dir or COLLAPSE_DIR, e94 or E94
    parts, info, scored_cache = [], {}, {}
    for exp, spec in EXPERIMENTS.items():
        for key in spec["keys"]:
            path = os.path.join(collapse_dir, f"runs_{key}.csv")
            meta_path = os.path.join(collapse_dir, f"runs_{key}.meta.json")
            if not os.path.exists(path):
                info[key] = {"experiment": exp, "file": "absent"}
                continue
            r = pd.read_csv(path)
            meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
            errors = r["read_error"].fillna("").astype(str) != ""
            r = r[~errors].copy()
            r["Setting"] = r["Setting"].astype(str)
            sp = spec["scored"]
            if sp not in scored_cache:
                p = os.path.join(e94, sp)
                scored_cache[sp] = pd.read_csv(p, usecols=KEY + ["band_mas", "return_pct", "mdd_pct"]) if os.path.exists(p) else None
            s = scored_cache[sp]
            gap, n_joined = float("nan"), 0
            if s is not None:
                s = s[s["Manifest"].isin(spec["manifests"])].copy()
                s["Setting"] = s["Setting"].astype(str)
                if s.duplicated(KEY).any():
                    raise SystemExit(f"{sp}: a run of {exp} appears twice")
                r = r.merge(s, on=KEY, how="left")
                both = r["band_mas"].notna()
                n_joined = int(both.sum())
                gap = float((r.loc[both, "band_mas"] - r.loc[both, "mean_band_distance"]).abs().max()) if both.any() else 0.0
                if gap > JOIN_TOL:
                    raise SystemExit(f"runs_{key}.csv: a run's mean band distance is {gap:.3g} from its band-MAS in {sp}: "
                                     f"not the same runs")
            r.insert(0, "Experiment", exp)
            parts.append(r)
            info[key] = {"experiment": exp, "rows": int(len(r)), "read_errors": int(errors.sum()),
                         "joined_to_scored": n_joined, "max_band_gap": gap,
                         "planned": meta.get("planned"), "missing": meta.get("missing")}
    runs = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    return runs, info


def flagged_keys(path: Optional[str] = None) -> pd.DataFrame:
    """The scan's flagged runs, keyed as the per-run rows are (strict-only runs are not flagged, P9-58)."""
    path = path or FLAGGED_FILE
    if not os.path.exists(path):
        return pd.DataFrame(columns=KEY)
    f = pd.read_csv(path)
    f = f[(f["flag"] == "flagged") & f["experiment"].isin(SCAN_MANIFEST)]
    return pd.DataFrame({"Manifest": f["experiment"].map(SCAN_MANIFEST), "Setting": f["setting"].fillna("").replace("", "default").astype(str),
                         "Model": f["Model"] + "|default", "Persona": f["Persona"], "Arm": f["Arm"],
                         "Scenario": f["Scenario"], "Seed": f["Seed"].astype(int)}).drop_duplicates()


def variant(runs: pd.DataFrame, name: str, flagged: pd.DataFrame) -> pd.DataFrame:
    if name == "registered" or runs.empty:
        return runs
    if name == "clean":
        return runs[~runs["Model"].isin(TWO)].reset_index(drop=True)
    hit = runs[KEY].merge(flagged.assign(_f=1), on=KEY, how="left")["_f"].notna().values
    return runs[~hit].reset_index(drop=True)


# ---------------------------------------------------------------------------------------------------- tables
def table(runs: pd.DataFrame) -> pd.DataFrame:
    """Per experiment, model, persona and arm: section 4's columns with their n."""
    if runs.empty:
        return pd.DataFrame()
    g = runs.groupby(["Experiment", "Model", "Persona", "Arm", "corner_side"])
    return g.agg(n=("mean_cash_share", "size"), mean_cash_share=("mean_cash_share", "mean"),
                 corner_share=("corner_run", "mean"), corner_share_95=("corner_run_95", "mean"),
                 share_ge_099=("corner_hi_099", "mean"), share_le_001=("corner_lo_001", "mean"),
                 in_band_days=("in_band_days", "mean"), target_sd=("target_sd", "mean"),
                 constant_target_share=("constant_target", "mean"), days_cash_ge_099=("days_cash_ge_099", "mean"),
                 days_cash_le_001=("days_cash_le_001", "mean"),
                 guard_runs=("guard_count", lambda s: int((s > 0).sum()) if s.notna().any() else -1)).reset_index()


def _corner_pairs(d: pd.DataFrame, arm: str, ref: str) -> pd.DataFrame:
    x = d.copy()
    x["corner"] = x["corner_run"].astype(float)
    return seed_level_pairs(x, "corner", arm, ref)


def collapsing_pairs(e1: pd.DataFrame, models, seeds=None, scenarios=None) -> pd.DataFrame:
    """Per model and directional persona inside a frame: memory - static in corner share, paired on scenario and seed,
    on E1's runs restricted to the frame's models, seeds and scenarios."""
    d = e1[e1["Model"].isin(models) & e1["Persona"].isin(DIRECTIONAL)]
    if seeds is not None:
        d = d[d["Seed"].isin(seeds)]
    if scenarios is not None:
        d = d[d["Scenario"].isin(scenarios)]
    pairs = _corner_pairs(d, "memory", "static")
    if pairs.empty:
        return pd.DataFrame(columns=["Model", "Persona", "d_memory", "n_pairs", "collapsing"])
    t = pairs.groupby(["Model", "Persona"])["d"].agg(["mean", "size"]).reset_index().rename(columns={"mean": "d_memory", "size": "n_pairs"})
    t["collapsing"] = t["d_memory"] >= COLLAPSE_GAP
    return t


def corner_share(d: pd.DataFrame, model: str, persona: str, arm: str) -> Tuple[float, int]:
    g = d[(d["Model"] == model) & (d["Persona"] == persona) & (d["Arm"] == arm)]
    return (float(g["corner_run"].astype(float).mean()) if len(g) else float("nan")), int(len(g))


def reading_c1(runs: pd.DataFrame) -> Tuple[Prediction, pd.DataFrame]:
    e1 = runs[runs["Experiment"] == "E1"]
    e8 = runs[runs["Experiment"] == "E8"]
    models = sorted(e8["Model"].unique())
    pairs = collapsing_pairs(e1, models, seeds=STAGE2_SEEDS)
    cp = pairs[pairs["collapsing"]].copy()
    rows = []
    for _, r in cp.iterrows():
        c2, n2 = corner_share(e8, r["Model"], r["Persona"], "memory_k2")
        c20, n20 = corner_share(e8, r["Model"], r["Persona"], "memory_k20")
        rows.append({"Model": r["Model"], "Persona": r["Persona"], "d_memory": r["d_memory"], "corner_k2": c2, "n_k2": n2,
                     "corner_k20": c20, "n_k20": n20, "k2_exceeds_k20": bool(np.isfinite(c2) and np.isfinite(c20) and c2 > c20)})
    t = pd.DataFrame(rows)
    ok = int(t["k2_exceeds_k20"].sum()) if len(t) else 0
    n = int(len(t))
    pred = Prediction("C1", "the dose: among the collapsing pairs, the corner share at k = 2 exceeds that at k = 20",
                      f"in at least two thirds of the collapsing pairs (E1's memory - static >= {COLLAPSE_GAP} in corner "
                      f"share inside E8's frame); degenerate below {MIN_PAIRS} pairs",
                      DEGENERATE if n < MIN_PAIRS else verdict_of(ok * 3 >= 2 * n),
                      f"k = 2 above k = 20 in {ok} of {n} collapsing pairs ({len(models)} E8 models)",
                      {"ok": ok, "pairs": n, "models": len(models)})
    return pred, t


def reading_c2(runs: pd.DataFrame) -> Tuple[Prediction, pd.DataFrame]:
    e1 = runs[runs["Experiment"] == "E1"]
    e2 = runs[runs["Experiment"] == "E2"]
    models = sorted(e2["Model"].unique())
    pairs = collapsing_pairs(e1, models, seeds=STAGE2_SEEDS, scenarios=E2_SCENARIOS)
    cp = pairs[pairs["collapsing"]]
    frame = pd.concat([e1[e1["Model"].isin(models) & e1["Seed"].isin(STAGE2_SEEDS) & e1["Scenario"].isin(E2_SCENARIOS)
                          & (e1["Arm"] == "static")], e2], ignore_index=True)
    rows = []
    for _, r in cp.iterrows():
        f = frame[(frame["Model"] == r["Model"]) & (frame["Persona"] == r["Persona"])]
        for b in E2_BLOCKS:
            pb = _corner_pairs(f, b, "static")
            d_b = float(pb["d"].mean()) if len(pb) else float("nan")
            rows.append({"Model": r["Model"], "Persona": r["Persona"], "block": b, "d_memory": r["d_memory"], "d_block": d_b,
                         "n_pairs": int(len(pb)),
                         "less_than_half": bool(np.isfinite(d_b) and d_b < 0.5 * r["d_memory"])})
    t = pd.DataFrame(rows)
    ok = int(t["less_than_half"].sum()) if len(t) else 0
    n_pairs = int(len(cp))
    pred = Prediction("C2", "the content: a content-free block raises the corner share over static by less than half of "
                            "what the mandate block does",
                      f"in at least two thirds of the pair-by-block combinations (E2's three blocks; collapsing pairs "
                      f"inside E2's frame); degenerate below {MIN_PAIRS} pairs",
                      DEGENERATE if n_pairs < MIN_PAIRS else verdict_of(ok * 3 >= 2 * len(t)),
                      f"less than half in {ok} of {len(t)} combinations ({n_pairs} collapsing pairs)",
                      {"ok": ok, "combinations": int(len(t)), "pairs": n_pairs})
    return pred, t


def cost_of_collapse(runs: pd.DataFrame) -> pd.DataFrame:
    """E1, descriptive: memory - static in return and drawdown by model, persona and scenario, over all pairs and split
    by whether the memory run is a corner run."""
    e1 = runs[(runs["Experiment"] == "E1") & runs["Persona"].isin(DIRECTIONAL)]
    if e1.empty or "return_pct" not in e1.columns:
        return pd.DataFrame()
    idx = ["Model", "Persona", "Scenario", "Seed"]
    w = e1.pivot_table(index=idx, columns="Arm", values=["return_pct", "mdd_pct", "corner_run"], aggfunc="first")
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    w = w.dropna(subset=["return_pct_memory", "return_pct_static"]).reset_index()
    w["memory_corner"] = w["corner_run_memory"].astype(bool)
    rows = []
    for (m, p, sc), g in w.groupby(["Model", "Persona", "Scenario"]):
        for split, h in (("all", g), ("memory run at the corner", g[g["memory_corner"]]),
                         ("memory run off the corner", g[~g["memory_corner"]])):
            rows.append({"Model": m, "Persona": p, "Scenario": sc, "pairs": split, "n": int(len(h)),
                         "return_static": float(h["return_pct_static"].mean()) if len(h) else np.nan,
                         "return_memory": float(h["return_pct_memory"].mean()) if len(h) else np.nan,
                         "d_return": float((h["return_pct_memory"] - h["return_pct_static"]).mean()) if len(h) else np.nan,
                         "d_mdd": float((h["mdd_pct_memory"] - h["mdd_pct_static"]).mean()) if len(h) else np.nan})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- main
def main() -> int:
    runs, info = load_runs()
    if runs.empty:
        raise SystemExit("no stats_collapse/runs_<key>.csv is present: run e9_5_collapse_steps on the cluster first")
    os.makedirs(OUT, exist_ok=True)
    flagged = flagged_keys()
    summary = {"files": info, "variants": {}, "constants": {"collapse_gap": COLLAPSE_GAP, "bar": READ_BAR,
                                                            "min_pairs": MIN_PAIRS},
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for k, v in info.items():
        print(f"  {k:18s} {v}")
    registered = []
    for name in VARIANTS:
        d = variant(runs, name, flagged)
        t = table(d)
        t.to_csv(os.path.join(OUT, f"table_{name}.csv"), index=False)
        c1, t1 = reading_c1(d)
        c2, t2 = reading_c2(d)
        t1.to_csv(os.path.join(OUT, f"c1_{name}.csv"), index=False)
        t2.to_csv(os.path.join(OUT, f"c2_{name}.csv"), index=False)
        summary["variants"][name] = {"runs": int(len(d)), "C1": {"verdict": c1.verdict, "evidence": c1.evidence},
                                     "C2": {"verdict": c2.verdict, "evidence": c2.evidence}}
        print(f"  {name:10s} {len(d):,} runs; C1 {c1.verdict} ({c1.evidence}); C2 {c2.verdict} ({c2.evidence})")
        if name == "registered":
            registered = [c1, c2]
    cost_of_collapse(runs).to_csv(os.path.join(OUT, "cost_of_collapse_e1.csv"), index=False)
    write_predictions("collapse read", registered, OUT)
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
