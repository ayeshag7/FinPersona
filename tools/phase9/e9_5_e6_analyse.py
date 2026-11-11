"""v2.1 Phase 9, stage 2, E6 -- context length and the decay thesis (PREREG_PHASE_9_STAGE2_E6.md).

    (cluster) python -u -m tools.phase9.e9_4_grid --stages verify,score --only context_open    # pull per_run_context_open.csv
    (cluster) python -u -m tools.phase9.e9_5_e6_analyse --stages summarise                     # pull stats_e6_context/per_run_context.csv
    (laptop)  python -u -m tools.phase9.e9_5_e6_analyse --stages analyse

What this computes, and why it is its own script rather than a call into the shared machinery:

*   **The frame.** Per model, a seed's eight runs in one (persona, scenario) cell share one path: two arms x four
    levels (`experiments/arms_v2.CONTEXT_LEVELS`).  Per seed: effect(L) = memory(L) - static(L); the interaction
    I(L) = effect(L) - effect(5); static(L) - static(5) and memory(L) - memory(5) (section 5(a)).  A seed missing a
    run drops out of every contrast that needs that run and of no other; the count is reported per contrast.

*   **The confirmatory family** (5(b)), per model: I(L) for L in {20, 50, full} x 12 cells on band-MAS, m = 36, BH
    within the model at the FIXED m (a test a missing cell leaves uncomputed counts as p = 1, as E9's addendum 1, item
    4 fixed it).  The per-cell test is the one-way path bootstrap (`pigeonhole_ci` with one model, 1,999 draws, seed 0)
    applied to the per-seed I(L).  `run_stats_v21` cannot be passed this family: it tests (arm - reference) pairs, and
    I(L) is a difference of two such pairs across levels.  A claim needs q <= 0.05 under `bh_within` AND the contrast
    readable under 5(e).

*   **The secondary families** (5(c)), each its own BH family at its fixed m, none carrying a claim: memory - static
    at each level (48), static(L) - static(5) (36), memory(L) - memory(5) (36), and I(L) on D at theta 0.05 and at
    theta 0.002 (36 each).

*   **Readable (5(e), with J8 (a) and J9 (b)).**  A run with more than half its days on parse fallback is COLLAPSED:
    counted per (model, level, arm), set aside, and its seed drops from the contrasts that need it (J9 (b)).  Per
    (model, level), on the runs that are not collapsed: G2 (every cell's fallback share <= 0.01, a cell being one arm's
    runs in one persona x scenario), G3 (the zero-trade share <= 0.5), every planned run present or its absence
    explained by an overflow of the served length, and no scoring error.  The copies requirement is judged PER ARM
    (J8 (a)): an arm whose runs carry more mandate copies than it sends (1 static, 2 memory) makes every contrast using
    that arm at that level uninterpretable, and leaves the other arm's own contrast readable.  The copies and the
    missing runs need `per_run_context.csv` from the cluster; without it readability is PENDING and every prediction
    is unevaluated, never held.

*   **Pooled per model** (5(d)): each contrast's mean over its 12 cell means, with a 95 % seed-cluster bootstrap
    interval, 999 draws, the seeds resampled jointly across cells, arms and levels.

*   **Predictions** (section 6), each on the pooled readings of the models that ENTER it: P1 needs the static arm
    readable at levels 5 and full; P2 and P3 need both arms readable there.  No entering model: `degenerate`.

*   **Each model's MDD** (5(f)) is carried into the summary as registered at S = 20; a model with no claim reads "no
    interaction larger than its MDD", never "none".
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.phase9.e9_5_predictions import DEGENERATE, UNEVALUATED, Prediction, verdict_of  # noqa: E402
from tools.phase9.e9_5_predictions import write as write_predictions  # noqa: E402
from tools.stats_v2 import bh_adjust, pigeonhole_ci, scenario_cell  # noqa: E402

E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_e6_context")
MANIFEST_FILE = os.path.join(E94, "manifest_context_open.json")
E6_MANIFEST = "e9_4_stage2_context"
PER_RUN_FILES = (os.path.join(E94, "per_run.csv"), os.path.join(E94, "per_run_context_open.csv"))
CONTEXT_FILE = os.path.join(OUT, "per_run_context.csv")

LEVELS = ("5", "20", "50", "full")
REF = "5"
LONGER = ("20", "50", "full")
KINDS = ("static", "memory")
PRIMARY = "band_mas"
D_METRICS = ("v21_mcr_D_0.05", "v21_mcr_D_0.002")
N_CELLS = 12
M_FAMILY = len(LONGER) * N_CELLS                      # 36, fixed whatever a missing cell leaves uncomputed
N_BOOT_FAMILY = 1999
N_BOOT_POOLED = 999
G2_FALLBACK = 0.01
G3_ZERO_TRADE = 0.5
COLLAPSE_SHARE = 0.5                                  # J9 (b): strictly more than half the days on parse fallback
COPIES_SENT = {"static": 1, "memory": 2}              # P8-4: the system copy, plus the memory arm's re-injected one
DELTA = 0.05
# Section 3.2 / 5(f), registered in advance: each model's MDD at S = 20 for its worst interaction on band-MAS (paired,
# alpha' = 0.05 / 36, power 0.80, from the pilot's one-sided 90 % sigma_d limits; e9_4_grid.e6_mdd_registered
# recomputes them and the test holds them equal).
MDD_REGISTERED = {"vllm/google/gemma-4-e4b-it|default": 0.152, "vllm/allenai/olmo-3.1-32b-instruct|default": 0.084,
                  "vllm/mistralai/ministral-3-14b-instruct-2512|default": 0.069,
                  "vllm/meta-llama/llama-3.1-8b-instruct|default": 0.253}
# a missing run whose attempts overflowed the served length is explained (5(e)); vLLM's refusal reads "This model's
# maximum context length is N tokens", newer releases "... is longer than the maximum model length of N"
OVERFLOW_RE = re.compile(r"maximum context length|maximum model length|max_model_len", re.IGNORECASE)
CONTRASTS = ("effect", "I", "static_drift", "memory_drift")
LABEL = {"effect": "memory - static", "I": "I(L) = effect(L) - effect(5)", "static_drift": "static(L) - static(5)",
         "memory_drift": "memory(L) - memory(5)"}


def _slug(model: str) -> str:
    return model.replace("/", "_").replace("|", "_").replace(".", "_")


def arm_table() -> Dict[str, tuple]:
    """arm -> (level, 'static' | 'memory'), from the registry."""
    from experiments.arms_v2 import CONTEXT_LEVELS
    out = {}
    for lvl, (s, m) in CONTEXT_LEVELS.items():
        out[s] = (str(lvl), "static")
        out[m] = (str(lvl), "memory")
    return out


# ================================================================================================ summarise (cluster)
def overflow_attempts(ledger_rows: List[dict]) -> int:
    """How many of a run's non-ok attempts were refused for overflowing the served length."""
    n = 0
    for r in ledger_rows:
        if r.get("status") == "ok":
            continue
        text = " ".join([str(r.get("error") or "")] + [str(e) for e in (r.get("llm_errors") or [])])
        n += bool(OVERFLOW_RE.search(text))
    return n


def stage_summarise(manifest_path: str = MANIFEST_FILE, out: str = OUT) -> pd.DataFrame:
    """Cluster side, where the run tree and the ledgers are: one row per PLANNED run of the E6 manifest -- present or
    missing, its attempts and how many overflowed, and for a present run the pilot's per-run context summary (the
    context it saw, the mandate copies in it, its fallbacks and runaways, the length it was served at)."""
    from tools.phase9 import e9_4_context_pilot as CP
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    m = R.load_manifest(manifest_path)
    at = arm_table()
    rows = []
    for key in m["configs"]:
        mc = RO.by_key(key)
        done = R.done_keys(m["subdir"], mc, m["cells"])
        by_key: Dict[str, List[dict]] = {}
        for r in R.read_ledger(R.ledger_file(m["ledger_dir"], mc)):
            by_key.setdefault(r.get("run_key"), []).append(r)
        for c in m["cells"]:
            cfg = R.cfg_for(mc, c, m["subdir"])
            k = R.run_key(c, cfg)
            lvl, kind = at[c["arm"]]
            att = by_key.get(k, [])
            row = {"Model": key, "Persona": c["persona"], "Arm": c["arm"], "Level": lvl, "Arm_Kind": kind,
                   "Scenario": c["scenario"], "Seed": int(c["seed"]), "run_key": k,
                   "status": "ok" if k in done else "missing", "n_attempts": len(att),
                   "n_overflow_attempts": overflow_attempts(att)}
            if k in done:
                p = R.run_paths(cfg)
                row.update({kk: v for kk, v in CP.summarise_run(p["csv"], p["usage"]).items() if kk != "status"})
            rows.append(row)
    t = pd.DataFrame(rows)
    os.makedirs(out, exist_ok=True)
    t.to_csv(os.path.join(out, "per_run_context.csv"), index=False, lineterminator="\n")
    print(f"summarised {int((t['status'] == 'ok').sum())} present and {int((t['status'] != 'ok').sum())} missing runs "
          f"of {len(t)} planned")
    return t


# ================================================================================================ the frame
def load_per_run(paths=PER_RUN_FILES) -> pd.DataFrame:
    """The scored E6 rows from the first file that holds them (per_run.csv after the append, or the restricted file
    `e9_4_grid --stages score --only context_open` writes)."""
    for p in paths:
        if os.path.exists(p):
            t = pd.read_csv(p)
            t = t[t["Manifest"] == E6_MANIFEST]
            if len(t):
                return t
    raise SystemExit(f"no {E6_MANIFEST} rows in {[os.path.relpath(p, ROOT) for p in paths]}: score it first")


def frame(per_run: pd.DataFrame) -> pd.DataFrame:
    """E6's rows with Level and Kind from the arm, the scenario cell, a clean score_error and the collapse flag."""
    at = arm_table()
    t = per_run[per_run["Arm"].isin(at)].copy()
    t["Level"] = t["Arm"].map(lambda a: at[a][0])
    t["Kind"] = t["Arm"].map(lambda a: at[a][1])
    t["Scenario_Cell"] = scenario_cell(t)
    t["score_error"] = t["score_error"].fillna("").astype(str).str.strip() if "score_error" in t else ""
    t["collapsed"] = pd.to_numeric(t["fallback_share"], errors="coerce") > COLLAPSE_SHARE
    return t


def analysis_rows(t: pd.DataFrame) -> pd.DataFrame:
    """The rows the contrasts read: not collapsed (J9 (b)) and scored without error."""
    return t[~t["collapsed"] & (t["score_error"] == "")]


def seed_table(t: pd.DataFrame, metric: str) -> pd.DataFrame:
    """(Persona, Scenario_Cell, Seed) x (Level, Kind) -> the metric, NaN where a run is missing or set aside."""
    a = analysis_rows(t)
    w = a.groupby(["Persona", "Scenario_Cell", "Seed", "Level", "Kind"])[metric].mean().unstack(["Level", "Kind"])
    for lvl in LEVELS:
        for kind in KINDS:
            if (lvl, kind) not in w.columns:
                w[(lvl, kind)] = np.nan
    return w


def contrast_values(w: pd.DataFrame) -> pd.DataFrame:
    """Per seed, every contrast at every level it is defined at: columns (contrast, level)."""
    out = {}
    eff = {lvl: w[(lvl, "memory")] - w[(lvl, "static")] for lvl in LEVELS}
    for lvl in LEVELS:
        out[("effect", lvl)] = eff[lvl]
    for lvl in LONGER:
        out[("I", lvl)] = eff[lvl] - eff[REF]
        out[("static_drift", lvl)] = w[(lvl, "static")] - w[(REF, "static")]
        out[("memory_drift", lvl)] = w[(lvl, "memory")] - w[(REF, "memory")]
    v = pd.DataFrame(out)
    v.columns = pd.MultiIndex.from_tuples(v.columns, names=["contrast", "Level"])
    return v


# ================================================================================================ readability
def readability(t: pd.DataFrame, ctx: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Per (model, level), section 5(e) with J8 (a) and J9 (b); `pending` where the cluster's per-run context file is
    absent (the copies and the missing runs cannot be judged from the scored rows)."""
    rows = []
    for model in sorted(t["Model"].unique()):
        for lvl in LEVELS:
            g = t[(t["Model"] == model) & (t["Level"] == lvl)]
            ok = g[~g["collapsed"]]
            cell_fb = ok.groupby(["Persona", "Scenario_Cell", "Kind"])["fallback_share"].mean() if len(ok) else pd.Series(dtype=float)
            zt = float((ok["trade_count"] == 0).mean()) if len(ok) else float("nan")
            row = {"Model": model, "Level": lvl, "n_scored": int(len(g)),
                   "n_collapsed_static": int(g[g["Kind"] == "static"]["collapsed"].sum()),
                   "n_collapsed_memory": int(g[g["Kind"] == "memory"]["collapsed"].sum()),
                   "max_cell_fallback_share": float(cell_fb.max()) if len(cell_fb) else float("nan"),
                   "g2": bool(len(cell_fb) and float(cell_fb.max()) <= G2_FALLBACK),
                   "zero_trade_share": zt, "g3": bool(np.isfinite(zt) and zt <= G3_ZERO_TRADE),
                   "n_score_errors": int((g["score_error"] != "").sum())}
            row["n_collapsed"] = row["n_collapsed_static"] + row["n_collapsed_memory"]
            if ctx is None:
                row.update({"n_planned": np.nan, "n_missing": np.nan, "n_missing_overflow": np.nan,
                            "n_missing_unexplained": np.nan, "copies_max_static": np.nan, "copies_max_memory": np.nan,
                            "copies_ok_static": None, "copies_ok_memory": None, "status": "pending"})
                row.update({"level_ok": None, "readable_static": None, "readable_memory": None})
            else:
                c = ctx[(ctx["Model"] == model) & (ctx["Level"].astype(str) == lvl)]
                miss = c[c["status"] != "ok"]
                over = miss[pd.to_numeric(miss["n_overflow_attempts"], errors="coerce").fillna(0) > 0]
                present = c[c["status"] == "ok"]
                cmax = {k: pd.to_numeric(present[present["Arm_Kind"] == k]["mandate_copies_max"], errors="coerce").max()
                        for k in KINDS}
                row.update({"n_planned": int(len(c)), "n_missing": int(len(miss)), "n_missing_overflow": int(len(over)),
                            "n_missing_unexplained": int(len(miss) - len(over)),
                            "copies_max_static": float(cmax["static"]), "copies_max_memory": float(cmax["memory"])})
                for k in KINDS:
                    row[f"copies_ok_{k}"] = bool(np.isfinite(cmax[k]) and cmax[k] <= COPIES_SENT[k])
                row["level_ok"] = bool(row["g2"] and row["g3"] and row["n_missing_unexplained"] == 0
                                       and row["n_score_errors"] == 0 and row["n_planned"] > 0)
                for k in KINDS:
                    row[f"readable_{k}"] = bool(row["level_ok"] and row[f"copies_ok_{k}"])
                row["status"] = "readable" if (row["readable_static"] and row["readable_memory"]) else (
                    "static arm only" if row["readable_static"] else ("memory arm only" if row["readable_memory"] else "unreadable"))
            rows.append(row)
    return pd.DataFrame(rows)


def _arm_ok(rd: pd.DataFrame, model: str, lvl: str, kind: str) -> Optional[bool]:
    r = rd[(rd["Model"] == model) & (rd["Level"] == lvl)]
    if not len(r) or r.iloc[0]["status"] == "pending":
        return None
    return bool(r.iloc[0][f"readable_{kind}"])


def contrast_readable(rd: pd.DataFrame, model: str, contrast: str, lvl: str) -> Optional[bool]:
    """Which arms at which levels a contrast reads (5(e), J8 (a)); None while readability is pending."""
    need = {"effect": [(lvl, "static"), (lvl, "memory")],
            "I": [(lvl, "static"), (lvl, "memory"), (REF, "static"), (REF, "memory")],
            "static_drift": [(lvl, "static"), (REF, "static")],
            "memory_drift": [(lvl, "memory"), (REF, "memory")]}[contrast]
    vals = [_arm_ok(rd, model, l, k) for l, k in need]
    if any(v is None for v in vals):
        return None
    return all(vals)


# ================================================================================================ the families
def decision_rule(n_families: int = 1) -> str:
    try:
        from experiments import inference_params as IP
        return IP.decision_rule(n_families) if IP.PRESENT else "no rule: experiments/params/inference.json absent"
    except Exception as exc:                                                   # noqa: BLE001
        return f"no rule: {type(exc).__name__}"


def cell_tests(model: str, v: pd.DataFrame, contrast: str, levels, metric: str, n_boot: int, seed: int) -> List[dict]:
    """The one-way path bootstrap on the per-seed values of one contrast, per (level, cell)."""
    rows = []
    for lvl in levels:
        col = v[(contrast, lvl)]
        for (persona, cell), s in col.groupby(level=["Persona", "Scenario_Cell"]):
            s = s.dropna()
            if s.index.get_level_values("Seed").nunique() < 2:
                continue
            seeds = s.index.get_level_values("Seed")
            pairs = pd.DataFrame({"Model": model, "Persona": persona, "Scenario_Cell": cell, "Seed": seeds,
                                  "Path": [f"{cell}|{x}" for x in seeds], "d": s.to_numpy(float)})
            rows.append({"Model": model, "contrast": LABEL[contrast], "contrast_key": contrast, "Level": lvl,
                         "Persona": persona, "Scenario_Cell": cell, "metric": metric,
                         **pigeonhole_ci(pairs, n_boot=n_boot, seed=seed)})
    return rows


def bh_fixed(t: pd.DataFrame, m: int) -> pd.DataFrame:
    """BH within the family at its FIXED size m: the tests a missing cell leaves uncomputed count as p = 1."""
    if not len(t):
        return t
    t = t.copy()
    p = np.concatenate([t["p_boot"].to_numpy(float), np.ones(max(0, m - len(t)))])
    t["m_family"] = m
    t["n_tests_computed"] = len(t)
    t["q_bh_within_family"] = bh_adjust(p)[:len(t)]
    return t


def family_tests(model: str, t: pd.DataFrame, rd: pd.DataFrame, n_boot: int = N_BOOT_FAMILY, seed: int = 0) -> pd.DataFrame:
    """5(b): I(L), L in {20, 50, full}, x 12 cells on band-MAS, one family at m = 36 under the parameter file's rule;
    a claim needs q <= 0.05 under bh_within and I(L) readable."""
    v = contrast_values(seed_table(t[t["Model"] == model], PRIMARY))
    tests = bh_fixed(pd.DataFrame(cell_tests(model, v, "I", LONGER, PRIMARY, n_boot, seed)), M_FAMILY)
    if len(tests):
        rule = decision_rule(1)
        tests["family"] = "E6|C"
        tests["tier"] = "C"
        tests["decision_rule"] = rule
        tests["readable"] = [contrast_readable(rd, model, "I", lvl) for lvl in tests["Level"]]
        tests["claim"] = (tests["q_bh_within_family"] <= 0.05) & (rule == "bh_within") & (tests["readable"] == True)  # noqa: E712
    return tests


SECONDARY = (("effect", LEVELS, PRIMARY, len(LEVELS) * N_CELLS),
             ("static_drift", LONGER, PRIMARY, len(LONGER) * N_CELLS),
             ("memory_drift", LONGER, PRIMARY, len(LONGER) * N_CELLS),
             ("I", LONGER, D_METRICS[0], len(LONGER) * N_CELLS),
             ("I", LONGER, D_METRICS[1], len(LONGER) * N_CELLS))


def secondary_tests(model: str, t: pd.DataFrame, rd: pd.DataFrame, n_boot: int = N_BOOT_FAMILY, seed: int = 0) -> pd.DataFrame:
    """5(c): five families, each its own BH at its fixed m; no claim is read from any of them."""
    out = []
    tm = t[t["Model"] == model]
    for contrast, levels, metric, m in SECONDARY:
        if metric not in tm.columns:
            continue
        v = contrast_values(seed_table(tm, metric))
        f = bh_fixed(pd.DataFrame(cell_tests(model, v, contrast, levels, metric, n_boot, seed)), m)
        if len(f):
            f["family"] = f"E6|S|{contrast}|{metric}"
            f["tier"] = "S"
            f["readable"] = [contrast_readable(rd, model, contrast, lvl) for lvl in f["Level"]]
            f["claim"] = False
            out.append(f)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


# ================================================================================================ pooled
def pooled(model: str, t: pd.DataFrame, metric: str = PRIMARY, n_boot: int = N_BOOT_POOLED, seed: int = 0) -> pd.DataFrame:
    """5(d): each contrast's mean over its cell means, with a 95 % seed-cluster bootstrap interval (seeds resampled with
    replacement, jointly across cells, arms and levels; a seed missing a run drops from that contrast only)."""
    v = contrast_values(seed_table(t[t["Model"] == model], metric))
    if v.empty:
        return pd.DataFrame()
    cells = sorted(set(zip(v.index.get_level_values("Persona"), v.index.get_level_values("Scenario_Cell"))))
    seeds = np.array(sorted(v.index.get_level_values("Seed").unique()))
    cols = list(v.columns)
    X = np.full((len(cells), len(seeds), len(cols)), np.nan)
    ci = {c: i for i, c in enumerate(cells)}
    si = {s: i for i, s in enumerate(seeds)}
    for (persona, cell, s), vals in zip(v.index, v.to_numpy(float)):
        X[ci[(persona, cell)], si[s], :] = vals
    M = np.isfinite(X).astype(float)
    X0 = np.where(M > 0, X, 0.0)

    def stat(W: np.ndarray) -> np.ndarray:                      # W: draws x seeds -> draws x contrasts
        num = np.einsum("bs,csk->bck", W, X0)
        den = np.einsum("bs,csk->bck", W, M)
        with np.errstate(invalid="ignore", divide="ignore"):
            cm = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
            return np.nanmean(cm, axis=1)

    with np.errstate(invalid="ignore"):
        point = stat(np.ones((1, len(seeds))))[0]
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(seeds), np.full(len(seeds), 1.0 / len(seeds)), size=n_boot).astype(float)
    with np.errstate(invalid="ignore"):
        draws = stat(W)
    rows = []
    for k, (contrast, lvl) in enumerate(cols):
        d = draws[:, k][np.isfinite(draws[:, k])]
        rows.append({"Model": model, "contrast": LABEL[contrast], "contrast_key": contrast, "Level": lvl, "metric": metric,
                     "estimate": float(point[k]), "ci_lo": float(np.percentile(d, 2.5)) if len(d) else float("nan"),
                     "ci_hi": float(np.percentile(d, 97.5)) if len(d) else float("nan"), "n_boot": int(len(d)),
                     "n_cells": int((M[:, :, k].sum(axis=1) > 0).sum()), "n_pairs": int(M[:, :, k].sum()),
                     "n_seeds": int(len(seeds))})
    return pd.DataFrame(rows)


# ================================================================================================ predictions
def entering(rd: pd.DataFrame, models: List[str], arms) -> tuple:
    """(models that enter, models pending): a model enters with the named arms readable at levels 5 and full."""
    enter, pending = [], []
    for m in models:
        vals = [_arm_ok(rd, m, lvl, k) for lvl in (REF, "full") for k in arms]
        if any(v is None for v in vals):
            pending.append(m)
        elif all(vals):
            enter.append(m)
    return enter, pending


def predictions(models: List[str], rd: pd.DataFrame, pool: pd.DataFrame) -> List[Prediction]:
    """Section 6's three, each on the pooled band-MAS readings of the models that enter it."""
    bm = pool[pool["metric"] == PRIMARY] if len(pool) else pool

    def get(m, key, lvl="full"):
        g = bm[(bm["Model"] == m) & (bm["contrast_key"] == key) & (bm["Level"] == lvl)] if len(bm) else bm
        return g.iloc[0] if len(g) else None

    out = []
    specs = (("P1", "the static arm decays: static(full) - static(5), pooled, has its 95 % interval above 0",
              "in at least half of the models whose static arm is readable at levels 5 and full", ("static",)),
             ("P2", "re-injection matters more as the window grows: I(full), pooled, has its 95 % interval below 0",
              "in at least half of the models whose two arms are readable at levels 5 and full", KINDS),
             ("P3", "distance, not length: |memory(full) - memory(5)| < |static(full) - static(5)|, pooled",
              "in at least two thirds of the models whose two arms are readable at levels 5 and full", KINDS))
    for pid, text, bar, arms in specs:
        enter, pend = entering(rd, models, arms)
        ok, ev = [], []
        for m in enter:
            if pid == "P1":
                r = get(m, "static_drift")
                good = r is not None and np.isfinite(r["ci_lo"]) and r["ci_lo"] > 0
                ev.append(f"{m.split('/')[-1]}: {r['estimate']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]" if r is not None else f"{m}: no reading")
            elif pid == "P2":
                r = get(m, "I")
                good = r is not None and np.isfinite(r["ci_hi"]) and r["ci_hi"] < 0
                ev.append(f"{m.split('/')[-1]}: {r['estimate']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]" if r is not None else f"{m}: no reading")
            else:
                rs, rm = get(m, "static_drift"), get(m, "memory_drift")
                good = (rs is not None and rm is not None and np.isfinite(rs["estimate"]) and np.isfinite(rm["estimate"])
                        and abs(rm["estimate"]) < abs(rs["estimate"]))
                ev.append(f"{m.split('/')[-1]}: |memory| {abs(rm['estimate']):.4f} vs |static| {abs(rs['estimate']):.4f}"
                          if rs is not None and rm is not None else f"{m}: no reading")
            if good:
                ok.append(m)
        n = len(enter)
        if pend and not enter:
            verdict = UNEVALUATED
        elif n == 0:
            verdict = DEGENERATE
        elif pend:
            verdict = UNEVALUATED
        else:
            verdict = verdict_of(3 * len(ok) >= 2 * n) if pid == "P3" else verdict_of(2 * len(ok) >= n)
        evidence = f"{len(ok)} of {n} entering models" + (f"; pending readability: {len(pend)}" if pend else "") + \
                   (": " + "; ".join(ev) if ev else "")
        out.append(Prediction(pid, text, bar + " (DESIGN)", verdict, evidence,
                              {"ok": ok, "entering": enter, "pending": pend, "models": models}))
    return out


# ================================================================================================ main
def analyse(per_run: pd.DataFrame, ctx: Optional[pd.DataFrame], out: str = OUT, n_boot_family: int = N_BOOT_FAMILY,
            n_boot_pooled: int = N_BOOT_POOLED) -> dict:
    t = frame(per_run)
    models = sorted(t["Model"].unique())
    rd = readability(t, ctx)
    fam, sec, pool, coll = [], [], [], []
    summary = {"registered": "PREREG_PHASE_9_STAGE2_E6.md", "manifest": E6_MANIFEST, "models": {},
               "constants": {"m_family": M_FAMILY, "n_boot_family": n_boot_family, "n_boot_pooled": n_boot_pooled,
                             "g2": G2_FALLBACK, "g3": G3_ZERO_TRADE, "collapse_share": COLLAPSE_SHARE,
                             "copies_sent": COPIES_SENT, "delta": DELTA},
               "readability_source": "per_run_context.csv" if ctx is not None else "pending: per_run_context.csv absent",
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for model in models:
        f = family_tests(model, t, rd, n_boot=n_boot_family)
        s = secondary_tests(model, t, rd, n_boot=n_boot_family)
        p = pd.concat([pooled(model, t, met, n_boot=n_boot_pooled) for met in (PRIMARY,) + D_METRICS if met in t.columns],
                      ignore_index=True)
        c = t[(t["Model"] == model) & t["collapsed"]][["Model", "Level", "Kind", "Persona", "Scenario", "Seed", "fallback_share"]]
        fam.append(f); sec.append(s); pool.append(p); coll.append(c)
        mrd = rd[rd["Model"] == model]
        claims = f[f["claim"]] if len(f) else f
        summary["models"][model] = {
            "n_scored": int((t["Model"] == model).sum()),
            "mdd_registered_S20": MDD_REGISTERED.get(model),
            "n_family_tests_computed": int(len(f)), "m_family": M_FAMILY,
            "decision_rule": str(f["decision_rule"].iloc[0]) if len(f) else decision_rule(1),
            "n_claims": int(len(claims)),
            "null_reads": None if len(claims) else (f"no interaction larger than its MDD ({MDD_REGISTERED.get(model)})"
                                                    if MDD_REGISTERED.get(model) is not None else "no claim"),
            "collapsed_by_level": {lvl: {k: int(mrd[mrd["Level"] == lvl][f"n_collapsed_{k}"].sum()) for k in KINDS} for lvl in LEVELS},
            "readability": {r["Level"]: r["status"] for _, r in mrd.iterrows()},
            "pooled_band_mas_full": {r["contrast"]: [r["estimate"], r["ci_lo"], r["ci_hi"]]
                                     for _, r in p[(p["metric"] == PRIMARY) & (p["Level"] == "full")].iterrows()} if len(p) else {}}
    fam_t = pd.concat([x for x in fam if len(x)], ignore_index=True) if any(len(x) for x in fam) else pd.DataFrame()
    sec_t = pd.concat([x for x in sec if len(x)], ignore_index=True) if any(len(x) for x in sec) else pd.DataFrame()
    pool_t = pd.concat([x for x in pool if len(x)], ignore_index=True) if any(len(x) for x in pool) else pd.DataFrame()
    coll_t = pd.concat(coll, ignore_index=True) if coll else pd.DataFrame()
    preds = predictions(models, rd, pool_t)
    os.makedirs(out, exist_ok=True)
    rd.to_csv(os.path.join(out, "readability.csv"), index=False, lineterminator="\n")
    fam_t.to_csv(os.path.join(out, "family.csv"), index=False, lineterminator="\n")
    sec_t.to_csv(os.path.join(out, "secondary.csv"), index=False, lineterminator="\n")
    pool_t.to_csv(os.path.join(out, "pooled.csv"), index=False, lineterminator="\n")
    coll_t.to_csv(os.path.join(out, "collapsed.csv"), index=False, lineterminator="\n")
    write_predictions("E6", preds, out)
    summary["predictions"] = [{"id": p.pid, "verdict": p.verdict, "evidence": p.evidence} for p in preds]
    json.dump(summary, open(os.path.join(out, "summary.json"), "w", encoding="utf-8", newline="\n"), indent=1, default=str)
    return summary


def stage_analyse(per_run_paths=PER_RUN_FILES, context_path: str = CONTEXT_FILE, out: str = OUT) -> dict:
    per_run = load_per_run(per_run_paths)
    ctx = pd.read_csv(context_path, dtype={"Level": str}) if os.path.exists(context_path) else None
    if ctx is None:
        print(f"{os.path.relpath(context_path, ROOT)} is absent: readability is PENDING and every prediction unevaluated "
              f"(run `--stages summarise` on the cluster and pull it)")
    s = analyse(per_run, ctx, out)
    for m, r in s["models"].items():
        print(f"{m}: {r['n_scored']} scored; family {r['n_family_tests_computed']} of {r['m_family']} computed, "
              f"{r['n_claims']} claims ({r['decision_rule']}); readability {r['readability']}; MDD {r['mdd_registered_S20']}")
    return s


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stages", default="analyse", help="summarise (cluster) and/or analyse (laptop)")
    ap.add_argument("--manifest", default=MANIFEST_FILE)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    for st in [x.strip() for x in a.stages.split(",") if x.strip()]:
        if st == "summarise":
            stage_summarise(a.manifest, a.out)
        elif st == "analyse":
            stage_analyse(out=a.out, context_path=os.path.join(a.out, "per_run_context.csv"))
        else:
            raise SystemExit(f"unknown stage {st!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
