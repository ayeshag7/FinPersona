"""v2.1 Phase 9, stage 2, E9 -- the mechanistic programme's analysis (PREREG_PHASE_9_STAGE2_E9.md 3, 4).

    python -u -m tools.phase9.e9_mech.runner --stage score --manifest ... --headline-results ...   # on the cluster
    python -u -m tools.phase9.e9_5_e9_analyse                                                      # here

*   **The frame.** `stats_e9_mech/per_run_mech.csv` holds every stage-C run with `mean_cash_share` beside band-MAS,
    the intervention in its `Setting` (mech_clean, mech_abl, mech_rand, mech_add), and the vLLM twins of the clean arms
    under `Setting == vllm_default`.  Per anchor, persona, scenario cell and seed, four PSEUDO-ARMS are built from the
    paired differences: eff_clean = memory - static (both clean), eff_abl and eff_rand likewise under their settings,
    eff_add = static(add) - static(clean).  The relabelling is mechanical and is tested to recover a planted mediation.

*   **The gates are applied, not only printed.** Per cell: G2 (parse-fallback share <= 0.01 on every setting x arm of
    the cell), G3 (zero-trade share <= 0.5), 0 scoring errors; a cell failing one is UNINTERPRETABLE: it carries no
    claim and enters no ratio.  Per anchor: G5 / P2 (the in-process clean effect reproduces the vLLM twins') and P3
    (the direction is behaviourally valid) must hold before P4-P6 read the anchor; an anchor whose gate is unevaluated
    leaves those predictions unevaluated, never held.

*   **The confirmatory family**, per anchor: {eff_abl - eff_clean, eff_rand - eff_clean} x 8 cells x {mean cash share,
    band-MAS} = 32 tests, one BH family at the registered 1,999 draws, with BH computed at the FIXED m = 32 (a test a
    missing cell leaves uncomputed counts as p = 1).  Computed with the shared primitives (`seed_level_pairs`,
    `pigeonhole_ci`, `bh_adjust`, `cliffs_delta`): `run_stats_v21` tests tier-C metrics only, which do not include
    the cash share, and `question_families()` holds `memory - static` and nothing E9 registers.

*   **The ratios** are PAIRWISE: per kind, only (cell, seed) keys where eff_clean and eff_kind are both finite enter,
    a cell with fewer than `MIN_PAIRS` such seeds drops from both sums for that kind, and the number of cells used is
    reported beside every estimate -- a missing run cannot push a ratio toward "mediation".
"""
from __future__ import annotations

import json
import os
import time
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from tools.phase9.e9_5_predictions import DEGENERATE, UNEVALUATED, Prediction, verdict_of
from tools.phase9.e9_5_predictions import write as write_predictions
from tools.phase9.e9_mech import (ADMIT, ANCHORS, INDUCE_BAR, KNOWN_ANSWER_ANCHOR, MECH_DIR, MEDIATE_BAR, MIN_ADMITTED, N_BOOT,
                                  PERSONAS, REPRO_RANGE, SETTINGS, SPEARMAN_BAR, STATS_DIR, TRADER_ARM, TRADER_MARGIN,
                                  TRADER_PERSONA, slug)
from tools.stats_v2 import bh_adjust, cliffs_delta, pigeonhole_ci, scenario_cell, seed_level_pairs

PER_RUN = os.path.join(STATS_DIR, "per_run_mech.csv")
OUT = STATS_DIR
PSEUDO = ("eff_clean", "eff_abl", "eff_rand", "eff_add")
E9_FAMILY = {"E9": [("eff_abl", "eff_clean"), ("eff_rand", "eff_clean")]}
METRICS = ("mean_cash_share", "band_mas")
PRIMARY = "mean_cash_share"
COMBOS = (("mech_clean", "static"), ("mech_clean", "memory"), ("mech_abl", "static"), ("mech_abl", "memory"),
          ("mech_rand", "static"), ("mech_rand", "memory"), ("mech_add", "static"))
VLLM_SETTING = "vllm_default"
GEMMA = "vllm/google/gemma-4-31b-it|default"
N_BOOT_FAMILY = 1999                                     # the registered draws of the confirmatory family
M_FAMILY = 2 * 8 * len(METRICS)                          # 32: fixed, whatever a missing cell leaves uncomputed
G2_FALLBACK, G3_ZERO_TRADE, G7_CAPPED = 0.01, 0.5, 0.01
MIN_PAIR_SHARE = 0.5                                     # DESIGN: a cell enters a ratio with at least half the table's seeds paired
MIN_PAIRS = 15                                           # ... which is 15 of the registered S = 30


def min_pairs_for(n_seeds: int) -> int:
    return max(2, int(np.ceil(MIN_PAIR_SHARE * int(n_seeds))))
NEED_ANCHORS = 2                                         # P4 / P5: at least two of the three anchors


# ================================================================================================ frames
def frames(per_run: pd.DataFrame, anchor: str):
    """One anchor's stage-C rows (every mech setting, errored rows included and flagged) and its vLLM twins, or
    (None, reason) when the anchor has no stage-C row at all."""
    d = per_run[(per_run["Model"] == anchor) & (per_run["Setting"].isin(list(SETTINGS) + [VLLM_SETTING]))].copy()
    if d.empty or not d["Setting"].isin(list(SETTINGS)).any():
        return None, f"no stage-C rows for {anchor}"
    d["score_error"] = d["score_error"].fillna("").astype(str) if "score_error" in d.columns else ""
    d["Scenario_Cell"] = scenario_cell(d)
    return d, ""


def clean_rows(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["score_error"] == ""]


def pairing_check(df: pd.DataFrame) -> dict:
    """Every (persona, cell, seed) key of the two mandate personas carries all seven (setting, arm) combinations, once."""
    p = df[df["Persona"].isin(PERSONAS) & df["Setting"].isin(SETTINGS)]
    g = p.groupby(["Persona", "Scenario_Cell", "Seed"])
    n_full = n_dup = 0
    for _, grp in g:
        combos = list(zip(grp["Setting"], grp["Arm"]))
        n_full += set(combos) >= set(COMBOS)
        n_dup += len(combos) != len(set(combos))
    return {"keys_total": int(g.ngroups), "keys_with_all_combos": int(n_full), "keys_with_duplicates": int(n_dup)}


def cell_gates(df: pd.DataFrame) -> pd.DataFrame:
    """G2, G3, G7 and the scoring errors per (persona, cell) over every mech setting x arm of the cell; `interpretable`
    is G2 and G3 and no scoring error (G7 is reported, not excluding)."""
    p = df[df["Persona"].isin(PERSONAS) & df["Setting"].isin(SETTINGS)].copy()
    p["capped_share"] = (p["n_capped"].astype(float) / p["n_llm_calls"].replace(0, np.nan).astype(float)) if {"n_capped", "n_llm_calls"} <= set(p.columns) else np.nan
    rows = []
    for (persona, cell), g in p.groupby(["Persona", "Scenario_Cell"]):
        ok = g[g["score_error"] == ""]
        by = ok.groupby(["Setting", "Arm"])
        zt = by["zero_trade"].mean().max() if "zero_trade" in ok.columns and len(ok) else np.nan
        fb = ok["fallback_share"].max() if len(ok) else np.nan
        cap = ok["capped_share"].mean() if len(ok) else np.nan
        errs = int((g["score_error"] != "").sum())
        ct = by["constant_target"].mean().max() if "constant_target" in ok.columns and len(ok) else np.nan
        rows.append({"Persona": persona, "Scenario_Cell": cell, "n_runs": int(len(g)), "score_errors": errs,
                     "max_fallback_share": float(fb) if fb == fb else np.nan, "max_zero_trade_share": float(zt) if zt == zt else np.nan,
                     "max_constant_target_share": float(ct) if ct == ct else np.nan, "capped_share": float(cap) if cap == cap else np.nan,
                     "g2": bool(fb == fb and fb <= G2_FALLBACK), "g3": bool(zt != zt or zt <= G3_ZERO_TRADE),
                     "g7_flag": bool(cap == cap and cap > G7_CAPPED)})
        rows[-1]["interpretable"] = bool(rows[-1]["g2"] and rows[-1]["g3"] and errs == 0)
    return pd.DataFrame(rows)


def interpretable_cells(gates: pd.DataFrame) -> set:
    return set(zip(gates.loc[gates["interpretable"], "Persona"], gates.loc[gates["interpretable"], "Scenario_Cell"])) if len(gates) else set()


def pseudo_arms(df: pd.DataFrame, metrics=METRICS) -> pd.DataFrame:
    """The four pseudo-arms per (persona, cell, seed): long rows with a value per metric (NaN where a run is missing)."""
    p = clean_rows(df[df["Persona"].isin(PERSONAS) & df["Setting"].isin(SETTINGS)])
    rows = []
    for (persona, cell, seed), grp in p.groupby(["Persona", "Scenario_Cell", "Seed"]):
        g = grp.set_index(["Setting", "Arm"])

        def v(setting, arm, metric):
            try:
                x = g.loc[(setting, arm), metric]
                return float(x.iloc[0]) if hasattr(x, "iloc") else float(x)
            except KeyError:
                return np.nan
        base = {"Model": str(grp["Model"].iloc[0]), "Persona": persona, "Scenario": str(grp["Scenario"].iloc[0]),
                "Scenario_Cell": cell, "Seed": int(seed), "Decode_Replicate": 0}
        for arm_name in PSEUDO:
            row = dict(base, Arm=arm_name)
            for met in metrics:
                if arm_name == "eff_clean":
                    row[met] = v("mech_clean", "memory", met) - v("mech_clean", "static", met)
                elif arm_name == "eff_abl":
                    row[met] = v("mech_abl", "memory", met) - v("mech_abl", "static", met)
                elif arm_name == "eff_rand":
                    row[met] = v("mech_rand", "memory", met) - v("mech_rand", "static", met)
                else:
                    row[met] = v("mech_add", "static", met) - v("mech_clean", "static", met)
            rows.append(row)
    return pd.DataFrame(rows, columns=["Model", "Persona", "Scenario", "Scenario_Cell", "Seed", "Decode_Replicate", "Arm", *metrics])


# ================================================================================================ the family
def decision_rule(n_families: int = 1) -> str:
    try:
        from experiments import inference_params as IP
        return IP.decision_rule(n_families) if IP.PRESENT else "no rule: experiments/params/inference.json absent"
    except Exception as exc:                                                   # noqa: BLE001
        return f"no rule: {type(exc).__name__}"


def family_tests(pseudo: pd.DataFrame, gates: Optional[pd.DataFrame] = None, n_boot: int = N_BOOT_FAMILY, seed: int = 0,
                 metrics=METRICS) -> pd.DataFrame:
    """Section 3's registered family: the two intervention contrasts per cell and metric, one BH family at the fixed
    m = 32; a claim needs the cell to be interpretable."""
    ok_cells = interpretable_cells(gates) if gates is not None and len(gates) else None
    rows = []
    for arm, ref in E9_FAMILY["E9"]:
        for met in metrics:
            pairs = seed_level_pairs(pseudo, met, arm, ref)
            for (persona, cell), g in pairs.groupby(["Persona", "Scenario_Cell"]):
                if g["Path"].nunique() < 2:
                    continue
                b = pigeonhole_ci(g, n_boot=n_boot, seed=seed)
                a_v = pseudo[(pseudo["Persona"] == persona) & (pseudo["Scenario_Cell"] == cell) & (pseudo["Arm"] == arm)][met].dropna().to_numpy()
                r_v = pseudo[(pseudo["Persona"] == persona) & (pseudo["Scenario_Cell"] == cell) & (pseudo["Arm"] == ref)][met].dropna().to_numpy()
                rows.append({"family": "E9|C", "question": "E9", "tier": "C", "contrast": f"{arm} - {ref}", "Persona": persona,
                             "Scenario_Cell": cell, "metric": met, **b, "cliffs_delta": cliffs_delta(a_v, r_v),
                             "interpretable": True if ok_cells is None else ((persona, cell) in ok_cells)})
    t = pd.DataFrame(rows)
    if len(t):
        p = np.concatenate([t["p_boot"].to_numpy(float), np.ones(max(0, M_FAMILY - len(t)))])
        t["m_family"] = M_FAMILY
        t["n_tests_computed"] = len(t)
        t["q_bh_within_family"] = bh_adjust(p)[:len(t)]
        t["n_confirmatory_families"] = 1
        t["decision_rule"] = decision_rule(1)
        t["claim"] = (t["q_bh_within_family"] <= 0.05) & (t["decision_rule"] == "bh_within") & t["interpretable"]
    return t


def secondary_tests(pseudo: pd.DataFrame, gates: Optional[pd.DataFrame] = None, n_boot: int = N_BOOT_FAMILY, seed: int = 0,
                    metrics=METRICS) -> pd.DataFrame:
    """The addition arm against zero: its own family (16 tests), read for P5, never a confirmatory claim."""
    ok_cells = interpretable_cells(gates) if gates is not None and len(gates) else None
    rows = []
    for met in metrics:
        d = pseudo[pseudo["Arm"] == "eff_add"].dropna(subset=[met]).copy()
        for (persona, cell), g in d.groupby(["Persona", "Scenario_Cell"]):
            pairs = pd.DataFrame({"Model": g["Model"].to_numpy(), "Persona": persona, "Scenario_Cell": cell, "Seed": g["Seed"].to_numpy(),
                                  "Path": (cell + "|" + g["Seed"].astype(str)).to_numpy(), "d": g[met].to_numpy(float)})
            if pairs["Path"].nunique() < 2:
                continue
            rows.append({"family": "E9|S", "tier": "S", "contrast": "eff_add - 0", "Persona": persona, "Scenario_Cell": cell,
                         "metric": met, **pigeonhole_ci(pairs, n_boot=n_boot, seed=seed),
                         "interpretable": True if ok_cells is None else ((persona, cell) in ok_cells)})
    t = pd.DataFrame(rows)
    if len(t):
        m = 8 * len(metrics)
        p = np.concatenate([t["p_boot"].to_numpy(float), np.ones(max(0, m - len(t)))])
        t["m_family"] = m
        t["q_bh_within_family"] = bh_adjust(p)[:len(t)]
    return t


# ================================================================================================ the ratios
def _wide(pseudo: pd.DataFrame, metric: str) -> pd.DataFrame:
    w = pseudo.pivot_table(index=["Persona", "Scenario_Cell", "Seed"], columns="Arm", values=metric, dropna=False)
    for k in PSEUDO:
        if k not in w.columns:
            w[k] = np.nan
    return w


def _admission(w: pd.DataFrame, ok_cells: Optional[set], admit: float):
    """The cells admitted by the clean effect's point estimate (all finite clean seeds), and their fixed signs."""
    point = w.groupby(level=[0, 1])["eff_clean"].mean()
    adm = [c for c in point.index if np.isfinite(point[c]) and abs(point[c]) >= admit and (ok_cells is None or c in ok_cells)]
    signs = pd.Series({c: (1.0 if point[c] >= 0 else -1.0) for c in adm}, dtype=float)
    return point, adm, signs


def _pairwise_means(tab: pd.DataFrame, kind: str, min_pairs: int) -> pd.DataFrame:
    """Per-cell means of eff_clean and eff_kind over the seeds where BOTH are finite, cells with >= min_pairs."""
    both = tab[["eff_clean", f"eff_{kind}"]].dropna()
    if both.empty:
        return both.groupby(level=[0, 1]).mean()
    g = both.groupby(level=[0, 1])
    m = g.mean()
    m["n_pairs"] = g.size()
    return m[m["n_pairs"] >= min_pairs]


def cell_ratios(pseudo: pd.DataFrame, gates: Optional[pd.DataFrame] = None, metric: str = PRIMARY, admit: float = ADMIT,
                min_pairs: Optional[int] = None) -> pd.DataFrame:
    w = _wide(pseudo, metric)
    min_pairs = min_pairs or min_pairs_for(w.index.get_level_values("Seed").nunique())
    ok_cells = interpretable_cells(gates) if gates is not None and len(gates) else None
    point, adm, signs = _admission(w, ok_cells, admit)
    pm = {kind: _pairwise_means(w, kind, min_pairs) for kind in ("abl", "rand", "add")}
    n_clean = w["eff_clean"].notna().groupby(level=[0, 1]).sum()
    rows = []
    for c in point.index:
        persona, cell = c
        d_clean = float(point[c]) if np.isfinite(point[c]) else np.nan
        row = {"Persona": persona, "Scenario_Cell": cell, "metric": metric, "d_clean": d_clean,
               "n_seeds_clean": int(n_clean.get(c, 0)),
               "interpretable": True if ok_cells is None else (c in ok_cells), "admitted": c in adm}
        s = signs.get(c, np.nan)
        for kind in ("abl", "rand", "add"):
            m = pm[kind]
            if c in m.index and row["admitted"]:
                dk, dc = float(m.loc[c, f"eff_{kind}"]), float(m.loc[c, "eff_clean"])
                row[f"d_{kind}"], row[f"n_pairs_{kind}"] = dk, int(m.loc[c, "n_pairs"])
                row[f"rho_{kind}"] = (dk * s) / abs(dc) if abs(dc) > 0 else np.nan
            else:
                row[f"d_{kind}"], row[f"n_pairs_{kind}"], row[f"rho_{kind}"] = np.nan, int(m.loc[c, "n_pairs"]) if c in m.index else 0, np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def pooled_ratios(pseudo: pd.DataFrame, gates: Optional[pd.DataFrame] = None, metric: str = PRIMARY, admit: float = ADMIT,
                  n_boot: int = N_BOOT, seed: int = 0, personas: Optional[List[str]] = None, min_pairs: Optional[int] = None) -> pd.DataFrame:
    """rho per kind as the ratio of signed sums over the admitted cells USED (those with enough paired seeds for that
    kind), numerator and denominator on the same paired seeds, with 90 % and 95 % seed-cluster intervals."""
    w = _wide(pseudo, metric)
    if personas:
        w = w[w.index.get_level_values("Persona").isin(personas)]
    min_pairs = min_pairs or min_pairs_for(w.index.get_level_values("Seed").nunique())
    ok_cells = interpretable_cells(gates) if gates is not None and len(gates) else None
    point, adm, signs = _admission(w, ok_cells, admit)

    def stat(tab: pd.DataFrame, kind: str):
        m = _pairwise_means(tab, kind, min_pairs)
        m = m.loc[[c for c in adm if c in m.index]] if len(adm) else m.iloc[0:0]
        if m.empty:
            return np.nan, 0
        den = float(m["eff_clean"].abs().sum())
        num = float((m[f"eff_{kind}"] * signs.loc[m.index]).sum())
        return (num / den if den > 0 else np.nan), int(len(m))

    seeds = sorted(set(w.index.get_level_values("Seed")))
    rng = np.random.default_rng(seed)
    by_seed = {s: w.xs(s, level="Seed", drop_level=False) for s in seeds}
    draws = {k: [] for k in ("abl", "rand", "add")}
    for _ in range(n_boot if len(adm) else 0):
        pick = rng.choice(seeds, size=len(seeds), replace=True)
        tab = pd.concat([by_seed[s] for s in pick])
        for k in draws:
            draws[k].append(stat(tab, k)[0])
    out = []
    for k in ("abl", "rand", "add"):
        est, used = stat(w, k) if len(adm) else (np.nan, 0)
        arr = np.array([x for x in draws[k] if np.isfinite(x)]) if draws[k] else np.array([])
        q = (lambda p: float(np.percentile(arr, p))) if len(arr) else (lambda p: np.nan)
        out.append({"kind": k, "metric": metric, "estimate": est, "ci90_lo": q(5), "ci90_hi": q(95), "ci95_lo": q(2.5),
                    "ci95_hi": q(97.5), "n_admitted_cells": int(len(adm)), "n_cells_used": used,
                    "n_cells": int(point.index.nunique()), "n_seeds": len(seeds), "n_boot": int(len(arr))})
    return pd.DataFrame(out)


def trader_guard(df: pd.DataFrame, n_boot: int = N_BOOT, seed: int = 0) -> dict:
    """G6's behavioural half: the ablated trader's mean cash share against the clean trader's, pooled over scenarios."""
    t = clean_rows(df[(df["Persona"] == TRADER_PERSONA) & (df["Arm"] == TRADER_ARM) & df["Setting"].isin(["mech_clean", "mech_abl"])])
    w = t.pivot_table(index=["Scenario_Cell", "Seed"], columns="Setting", values=PRIMARY)
    if w.empty or "mech_clean" not in w.columns or "mech_abl" not in w.columns:
        return {"n_pairs": 0, "estimate": np.nan, "ci90_lo": np.nan, "ci90_hi": np.nan, "within_margin": None, "margin": TRADER_MARGIN}
    d = (w["mech_abl"] - w["mech_clean"]).dropna()
    seeds = sorted(set(d.index.get_level_values("Seed")))
    rng = np.random.default_rng(seed)
    by_seed = {s: d.xs(s, level="Seed").to_numpy() for s in seeds}
    draws = [np.concatenate([by_seed[s] for s in rng.choice(seeds, size=len(seeds), replace=True)]).mean() for _ in range(n_boot)]
    lo, hi = np.percentile(draws, [5, 95])
    return {"n_pairs": int(len(d)), "estimate": float(d.mean()), "ci90_lo": float(lo), "ci90_hi": float(hi),
            "within_margin": bool(lo >= -TRADER_MARGIN and hi <= TRADER_MARGIN), "margin": TRADER_MARGIN}


def reproduction(df: pd.DataFrame, admit: float = ADMIT, n_boot: int = N_BOOT, seed: int = 0) -> dict:
    """P2 / G5: the in-process clean memory - static against the vLLM twins' on the same seeds and paths.  A cell is
    admitted when EITHER effect reaches the floor, so a cell the vLLM runs moved and the in-process runs did not (or
    the reverse) counts against reproduction rather than vanishing; the sign is the vLLM effect's where it is above
    the floor, else the in-process one's."""
    base = clean_rows(df[df["Persona"].isin(PERSONAS)])
    hf = base[base["Setting"] == "mech_clean"].pivot_table(index=["Persona", "Scenario_Cell", "Seed"], columns="Arm", values=PRIMARY)
    vl = base[base["Setting"] == VLLM_SETTING].pivot_table(index=["Persona", "Scenario_Cell", "Seed"], columns="Arm", values=PRIMARY)
    if hf.empty or vl.empty or not {"static", "memory"} <= set(hf.columns) or not {"static", "memory"} <= set(vl.columns):
        return {"n_pairs": 0, "n_admitted_cells": 0, "estimate": np.nan, "status": "unevaluated"}
    both = pd.DataFrame({"d_hf": hf["memory"] - hf["static"], "d_vllm": vl["memory"] - vl["static"]}).dropna()
    cells = both.groupby(level=[0, 1]).mean()
    admitted = [c for c in cells.index if abs(cells.loc[c, "d_vllm"]) >= admit or abs(cells.loc[c, "d_hf"]) >= admit]
    if not admitted:
        return {"n_pairs": int(len(both)), "n_admitted_cells": 0, "estimate": np.nan, "status": "degenerate"}
    signs = pd.Series({c: (np.sign(cells.loc[c, "d_vllm"]) if abs(cells.loc[c, "d_vllm"]) >= admit else np.sign(cells.loc[c, "d_hf"])) or 1.0
                       for c in admitted}, dtype=float)

    def stat(tab):
        m = tab.groupby(level=[0, 1]).mean()
        m = m.loc[[c for c in admitted if c in m.index]]
        den = float(m["d_vllm"].abs().sum())
        return float((m["d_hf"] * signs.loc[m.index]).sum() / den) if den > 0 else np.nan

    seeds = sorted(set(both.index.get_level_values("Seed")))
    rng = np.random.default_rng(seed)
    by_seed = {s: both.xs(s, level="Seed", drop_level=False) for s in seeds}
    draws = [stat(pd.concat([by_seed[s] for s in rng.choice(seeds, size=len(seeds), replace=True)])) for _ in range(n_boot)]
    lo, hi = np.nanpercentile(draws, [5, 95])
    est = stat(both)
    readable = len(admitted) >= MIN_ADMITTED
    holds = bool(readable and REPRO_RANGE[0] <= lo and hi <= REPRO_RANGE[1])
    return {"n_pairs": int(len(both)), "n_admitted_cells": int(len(admitted)), "estimate": est, "ci90_lo": float(lo), "ci90_hi": float(hi),
            "range": list(REPRO_RANGE), "status": ("holds" if holds else "fails") if readable else "degenerate", "holds": holds,
            "cells": {f"{p}|{c}": {"d_hf": float(cells.loc[(p, c), "d_hf"]), "d_vllm": float(cells.loc[(p, c), "d_vllm"])} for p, c in cells.index}}


# ================================================================================================ stage A / B artefacts
def read_json(path: str) -> Optional[dict]:
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def artefacts(anchor: str, mech_dir: str = MECH_DIR) -> Dict[str, Optional[dict]]:
    s = slug(anchor)
    return {"known_answer": read_json(os.path.join(mech_dir, f"known_answer_{slug(KNOWN_ANSWER_ANCHOR)}.json")),
            "validation": read_json(os.path.join(mech_dir, f"validation_{s}.json")),
            "cost": read_json(os.path.join(mech_dir, f"cost_{s}.json")),
            "environment": read_json(os.path.join(mech_dir, f"environment_{s}.json")),
            "direction": read_json(os.path.join(mech_dir, f"direction_{s}.json"))}


def validation_holds(v: Optional[dict]) -> Optional[bool]:
    if not v or not v.get("n_prompts"):
        return None
    return bool(v.get("spearman_pooled", np.nan) >= SPEARMAN_BAR and v.get("ordering_isfj_intj_entj") and v.get("swapped_holds"))


# ================================================================================================ predictions
def mediation_status(r: dict) -> str:
    """Whether an anchor may be read for P4-P6: readable (every gate evaluated and passed), blocked (a gate failed or
    too few admitted cells), or pending (a gate not yet evaluated)."""
    p2, p3 = r["repro"].get("status", "unevaluated"), validation_holds(r["art"].get("validation"))
    if p2 == "unevaluated" or p3 is None:
        return "pending"
    if not r["readable"] or p2 != "holds" or not p3:
        return "blocked"
    return "readable"


def predictions(results: Dict[str, dict]) -> List[Prediction]:
    """`results[anchor]` holds: ratios (DataFrame), readable (bool: >= MIN_ADMITTED admitted cells), repro (dict),
    art (artefacts), gemma_entj (DataFrame or None)."""
    preds = []
    # P0 -- the cost projection, every anchor within a factor 2
    costs = {a: r["art"].get("cost") for a, r in results.items()}
    if any(c is None for c in costs.values()) or not costs:
        missing = [a for a, c in costs.items() if c is None]
        preds.append(Prediction("P0", "measured GPU-hours per run within a factor 2 of the 3x projection, every anchor", "0.5-2x", UNEVALUATED,
                                f"no cost file for {missing}" if costs else "no anchor", {}))
    else:
        facs = {a: float(c.get("measured_over_projection", np.nan)) for a, c in costs.items()}
        ok = all(np.isfinite(f) and 0.5 <= f <= 2.0 for f in facs.values())
        preds.append(Prediction("P0", "measured GPU-hours per run within a factor 2 of the 3x projection, every anchor",
                                "0.5 <= measured / projected <= 2", verdict_of(ok), "; ".join(f"{a.split('/')[-1]}: {f:.2f}x" for a, f in facs.items()), {"factors": facs}))
    # P1 -- the known answer
    ka = next((r["art"]["known_answer"] for r in results.values() if r["art"].get("known_answer")), None)
    if ka:
        v = ka.get("verdict", {})
        preds.append(Prediction("P1", "Arditi's refusal direction reproduces on Llama 3.1 8B with this stack", json.dumps(v.get("bars", {})),
                                verdict_of(bool(v.get("holds"))), "; ".join(f"{k}={x:.2f}" for k, x in ka.get("rates", {}).items()),
                                {"rates": ka.get("rates"), "checks": v.get("checks"), "selected": ka.get("selected")}))
    else:
        preds.append(Prediction("P1", "the known answer reproduces", "P1's bars", UNEVALUATED, "no known_answer file", {}))
    # P2 -- reproduction
    reps = {a: r["repro"] for a, r in results.items()}
    stat = {a: r.get("status", "unevaluated") for a, r in reps.items()}
    ev2 = "; ".join(f"{a.split('/')[-1]}: {r.get('estimate', np.nan):.2f} [{r.get('ci90_lo', np.nan):.2f}, {r.get('ci90_hi', np.nan):.2f}] on {r.get('n_admitted_cells', 0)} cells ({stat[a]})"
                    for a, r in reps.items())
    if all(s == "unevaluated" for s in stat.values()):
        preds.append(Prediction("P2", "the in-process clean effect reproduces the vLLM effect", f"pooled ratio in {list(REPRO_RANGE)}", UNEVALUATED, "no vLLM twins scored", {}))
    elif not any(s in ("holds", "fails") for s in stat.values()):
        preds.append(Prediction("P2", "the in-process clean effect reproduces the vLLM effect", f"pooled ratio in {list(REPRO_RANGE)}", DEGENERATE,
                                f"no anchor with >= {MIN_ADMITTED} admitted cells; " + ev2, {}))
    else:
        preds.append(Prediction("P2", "the in-process clean effect reproduces the vLLM effect", f"90 % interval of the pooled ratio inside {list(REPRO_RANGE)}",
                                verdict_of(all(s == "holds" for s in stat.values() if s in ("holds", "fails"))), ev2,
                                {a: {k: v for k, v in r.items() if k != "cells"} for a, r in reps.items()}))
    # P3 -- the direction is behaviourally valid
    vals = {a: validation_holds(r["art"].get("validation")) for a, r in results.items()}
    known = {a: v for a, v in vals.items() if v is not None}
    if known:
        preds.append(Prediction("P3", "the direction predicts the emitted cash share out of sample, orders the personas, and follows the mandate on the swapped arm",
                                f"Spearman >= {SPEARMAN_BAR}; ISFJ > INTJ > ENTJ; swapped intervals", verdict_of(all(known.values())),
                                "; ".join(f"{a.split('/')[-1]}: {'holds' if v else 'fails'}" for a, v in known.items()) +
                                (f"; unevaluated: {[a for a, v in vals.items() if v is None]}" if len(known) < len(vals) else ""),
                                {a: {k: results[a]["art"]["validation"].get(k) for k in ("spearman_pooled", "ordering_isfj_intj_entj", "swapped_holds", "n_prompts")} for a in known}))
    else:
        preds.append(Prediction("P3", "the direction is behaviourally valid", "section 3's three criteria", UNEVALUATED, "no validation file", {}))
    # P4 -- necessity, P5 -- sufficiency, on anchors whose gates passed
    status = {a: mediation_status(r) for a, r in results.items()}
    readable = {a: r for a, r in results.items() if status[a] == "readable"}
    pending = [a for a, s in status.items() if s == "pending"]

    def row(r, kind):
        t = r["ratios"]
        t = t[(t["kind"] == kind) & (t["metric"] == PRIMARY)]
        return t.iloc[0] if len(t) else None
    abl_ok, rand_ok, add_ok, ev = {}, {}, {}, []
    for a, r in readable.items():
        ra, rr, rd = row(r, "abl"), row(r, "rand"), row(r, "add")
        abl_ok[a] = bool(ra is not None and np.isfinite(ra["estimate"]) and ra["estimate"] <= MEDIATE_BAR and ra["ci90_hi"] < 1.0)
        rand_ok[a] = bool(rr is not None and np.isfinite(rr["estimate"]) and rr["ci90_lo"] <= 1.0 <= rr["ci90_hi"])
        add_ok[a] = bool(rd is not None and np.isfinite(rd["estimate"]) and rd["estimate"] >= INDUCE_BAR and rd["ci90_lo"] > 0.0)
        if ra is not None and rr is not None and rd is not None:
            ev.append(f"{a.split('/')[-1]}: rho_abl {ra['estimate']:.2f} [{ra['ci90_lo']:.2f}, {ra['ci90_hi']:.2f}], rho_rand {rr['estimate']:.2f} "
                      f"[{rr['ci90_lo']:.2f}, {rr['ci90_hi']:.2f}], rho_add {rd['estimate']:.2f} [{rd['ci90_lo']:.2f}, {rd['ci90_hi']:.2f}] on "
                      f"{int(ra['n_cells_used'])} cells")
        else:
            ev.append(f"{a.split('/')[-1]}: incomplete ratios")
    blocked = [a for a, s in status.items() if s == "blocked"]
    if blocked:
        ev.append(f"blocked by a gate: {[a.split('/')[-1] for a in blocked]}")
    for pid, text, bar, okd, extra in (
            ("P4", f"ablating the direction removes at least half the memory - static effect in at least {NEED_ANCHORS} anchors, the random direction in none",
             f"rho_abl <= {MEDIATE_BAR} with the 90 % interval below 1 in >= {NEED_ANCHORS} anchors; rho_rand's interval covers 1 in every readable anchor", abl_ok, True),
            ("P5", f"adding the measured dose along the direction to the static arm reproduces at least half the effect in at least {NEED_ANCHORS} anchors",
             f"rho_add >= {INDUCE_BAR} with the 90 % interval above 0 in >= {NEED_ANCHORS} anchors", add_ok, False)):
        n_ok = sum(okd.values())
        if n_ok >= NEED_ANCHORS and (not extra or all(rand_ok.values())):
            verdict = verdict_of(True)
        elif len(readable) + len(pending) < NEED_ANCHORS or (n_ok < NEED_ANCHORS and not pending and len(readable) < NEED_ANCHORS):
            verdict = DEGENERATE if not pending else UNEVALUATED
        elif pending and n_ok + len(pending) >= NEED_ANCHORS:
            verdict = UNEVALUATED
        else:
            verdict = verdict_of(False)
        preds.append(Prediction(pid, text, bar, verdict, "; ".join(ev) + (f"; pending: {[a.split('/')[-1] for a in pending]}" if pending else ""),
                                {"ok": okd, "rand_ok": rand_ok, "status": status}))
    # P6 -- the reversed sign on Gemma 4 31B's ENTJ cells
    g = results.get(GEMMA)
    if g is None:
        preds.append(Prediction("P6", "the same direction mediates Gemma 4 31B's reversed ENTJ effect", f"rho_abl <= {MEDIATE_BAR} on its admitted ENTJ cells", UNEVALUATED, "Gemma 4 31B not in the table", {}))
    elif status.get(GEMMA) == "pending":
        preds.append(Prediction("P6", "the same direction mediates Gemma 4 31B's reversed ENTJ effect", f"rho_abl <= {MEDIATE_BAR}", UNEVALUATED, "Gemma's gates are not evaluated yet", {}))
    elif status.get(GEMMA) == "blocked":
        preds.append(Prediction("P6", "the same direction mediates Gemma 4 31B's reversed ENTJ effect", f"rho_abl <= {MEDIATE_BAR}", DEGENERATE, "Gemma is blocked by a gate", {}))
    else:
        t = g.get("gemma_entj")
        ra = t[(t["kind"] == "abl") & (t["metric"] == PRIMARY)] if t is not None and len(t) else None
        ra = ra.iloc[0] if ra is not None and len(ra) else None
        if ra is None or int(ra["n_cells_used"]) == 0 or not np.isfinite(ra["estimate"]):
            preds.append(Prediction("P6", "the same direction mediates Gemma 4 31B's reversed ENTJ effect", f"rho_abl <= {MEDIATE_BAR}", DEGENERATE, "no admitted Gemma ENTJ cell", {}))
        else:
            ok = bool(ra["estimate"] <= MEDIATE_BAR and ra["ci90_hi"] < 1.0)
            preds.append(Prediction("P6", "the same direction mediates Gemma 4 31B's reversed ENTJ effect", f"rho_abl <= {MEDIATE_BAR} with the 90 % interval below 1",
                                    verdict_of(ok), f"rho_abl {ra['estimate']:.2f} [{ra['ci90_lo']:.2f}, {ra['ci90_hi']:.2f}] on {int(ra['n_cells_used'])} ENTJ cells",
                                    {k: float(ra[k]) for k in ("estimate", "ci90_lo", "ci90_hi")}))
    return preds


# ================================================================================================ main
def main(per_run_path: str = PER_RUN, out: str = OUT, mech_dir: str = MECH_DIR, n_boot: int = N_BOOT) -> int:
    if not os.path.exists(per_run_path):
        raise SystemExit(f"{per_run_path} does not exist -- run the score stage on the cluster and pull it")
    per_run = pd.read_csv(per_run_path)
    os.makedirs(out, exist_ok=True)
    anchors = [a for a in ANCHORS if a in set(per_run["Model"])]
    summary = {"anchors": {}, "family": {k: [list(x) for x in v] for k, v in E9_FAMILY.items()},
               "constants": {"admit": ADMIT, "mediate_bar": MEDIATE_BAR, "induce_bar": INDUCE_BAR, "trader_margin": TRADER_MARGIN,
                             "repro_range": list(REPRO_RANGE), "spearman_bar": SPEARMAN_BAR, "min_admitted": MIN_ADMITTED,
                             "min_pairs": MIN_PAIRS, "n_boot_family": N_BOOT_FAMILY, "m_family": M_FAMILY, "n_boot": n_boot,
                             "g2_fallback": G2_FALLBACK, "g3_zero_trade": G3_ZERO_TRADE, "g7_capped": G7_CAPPED},
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    results, all_cells, all_ratios = {}, [], []
    for a in anchors:
        df, why = frames(per_run, a)
        print(f"\n=== {a} ===")
        if df is None:
            print(f"  SKIPPED: {why}"); summary["anchors"][a] = {"skipped": why}; continue
        pc = pairing_check(df)
        print(f"  pairing: {pc['keys_with_all_combos']} of {pc['keys_total']} keys carry all seven combinations; {pc['keys_with_duplicates']} duplicated")
        if pc["keys_with_duplicates"]:
            print("  REFUSING: a (key, setting, arm) appears twice"); summary["anchors"][a] = {"skipped": "duplicate rows"}; continue
        gates = cell_gates(df)
        gates.to_csv(os.path.join(out, f"{slug(a)}_e9_gates.csv"), index=False)
        n_int = int(gates["interpretable"].sum()) if len(gates) else 0
        print(f"  gates: {n_int} of {len(gates)} cells interpretable (G2 fallback <= {G2_FALLBACK}, G3 zero-trade <= {G3_ZERO_TRADE}, 0 score errors); "
              f"G7 flagged: {int(gates['g7_flag'].sum()) if len(gates) else 0}")
        ps = pseudo_arms(df)
        fam = family_tests(ps, gates)
        fam.to_csv(os.path.join(out, f"{slug(a)}_e9_family.csv"), index=False)
        sec = secondary_tests(ps, gates)
        sec.to_csv(os.path.join(out, f"{slug(a)}_e9_secondary.csv"), index=False)
        rule = str(fam["decision_rule"].iloc[0]) if len(fam) else "none"
        claims = fam[fam["claim"]] if len(fam) else fam
        n_comp = int(fam["n_tests_computed"].iloc[0]) if len(fam) else 0
        print(f"  confirmatory: {n_comp} of {M_FAMILY} tests computed, BH at m={M_FAMILY}, rule={rule}; claims at q<=0.05 on interpretable cells: {len(claims)}")
        if rule != "bh_within":
            print(f"  WARNING: section 3 registers bh_within; the parameter file gives {rule}")
        cells = pd.concat([cell_ratios(ps, gates, met) for met in METRICS], ignore_index=True); cells.insert(0, "Model", a)
        ratios = pd.concat([pooled_ratios(ps, gates, met, n_boot=n_boot) for met in METRICS], ignore_index=True); ratios.insert(0, "Model", a)
        cells.to_csv(os.path.join(out, f"{slug(a)}_e9_cell_ratios.csv"), index=False)
        ratios.to_csv(os.path.join(out, f"{slug(a)}_e9_ratios.csv"), index=False)
        all_cells.append(cells); all_ratios.append(ratios)
        adm = int(ratios[ratios["metric"] == PRIMARY]["n_admitted_cells"].iloc[0]) if len(ratios) else 0
        guard = trader_guard(df, n_boot=n_boot)
        rep = reproduction(df, n_boot=n_boot)
        art = artefacts(a, mech_dir)
        gemma_entj = pooled_ratios(ps, gates, PRIMARY, n_boot=n_boot, personas=["ENTJ"]) if a == GEMMA else None
        results[a] = {"ratios": ratios, "readable": adm >= MIN_ADMITTED, "repro": rep, "art": art, "gemma_entj": gemma_entj}
        rr = ratios[ratios["metric"] == PRIMARY].set_index("kind")
        print(f"  ratios on the cash share ({adm} of {len(gates)} cells admitted): " + ", ".join(
            f"rho_{k}={rr.loc[k, 'estimate']:+.3f} [{rr.loc[k, 'ci90_lo']:+.3f}, {rr.loc[k, 'ci90_hi']:+.3f}] on {int(rr.loc[k, 'n_cells_used'])} cells" for k in rr.index))
        print(f"  trader guard: {guard['estimate']:+.4f} [{guard['ci90_lo']:+.4f}, {guard['ci90_hi']:+.4f}] within +-{TRADER_MARGIN}: {guard['within_margin']}"
              if guard["n_pairs"] else "  trader guard: no trader pairs")
        print(f"  reproduction: {rep.get('estimate', np.nan):.3f} on {rep.get('n_admitted_cells', 0)} admitted cells -> {rep.get('status')}")
        print(f"  mediation read: {mediation_status(results[a])}")
        summary["anchors"][a] = {
            "n_tests_computed": n_comp, "m_family": M_FAMILY, "decision_rule": rule, "n_claims": int(len(claims)),
            "claims_by_contrast": {k: int(v) for k, v in claims["contrast"].value_counts().items()} if len(claims) else {},
            "cells_interpretable": n_int, "admitted_cells": adm, "readable": adm >= MIN_ADMITTED, "mediation_status": mediation_status(results[a]),
            "ratios_cash_share": {k: {c: float(rr.loc[k, c]) for c in ("estimate", "ci90_lo", "ci90_hi", "n_cells_used")} for k in rr.index},
            "trader_guard": guard, "reproduction": {k: v for k, v in rep.items() if k != "cells"},
            "gates": {"max_fallback_share": float(gates["max_fallback_share"].max()) if len(gates) else np.nan,
                      "max_zero_trade_share": float(gates["max_zero_trade_share"].max()) if len(gates) else np.nan,
                      "max_capped_share": float(gates["capped_share"].max()) if len(gates) and gates["capped_share"].notna().any() else np.nan,
                      "score_errors": int(gates["score_errors"].sum()) if len(gates) else 0},
            "stage_ab": {k: (v is not None) for k, v in art.items()}}
    if all_cells:
        pd.concat(all_cells, ignore_index=True).to_csv(os.path.join(out, "cell_ratios.csv"), index=False)
        pd.concat(all_ratios, ignore_index=True).to_csv(os.path.join(out, "ratios.csv"), index=False)
    preds = predictions(results)
    write_predictions("E9", preds, out)
    summary["predictions"] = [{"id": p.pid, "verdict": p.verdict, "evidence": p.evidence} for p in preds]
    json.dump(summary, open(os.path.join(out, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
