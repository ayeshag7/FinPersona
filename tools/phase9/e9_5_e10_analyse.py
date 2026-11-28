"""v2.1 Phase 9, stage 2, E10 -- the stated-once control (PREREG_PHASE_9_STAGE2_E10.md; E10_DESIGN_PROPOSAL.md 4).

    python -u -m tools.phase9.e9_4_grid --stages verify,score --only stated_open,stated_twins_open,stated_bridge_open
    python -u -m tools.phase9.e9_5_collapse_steps --manifests stated_open,stated_twins_open,stated_bridge_open
    python -u -m tools.phase9.e9_5_e10_analyse            # here, once the scored block is appended to per_run.csv

E1's `static` arm carries no core mandate, so E1 measures a daily mandate block against no mandate.  E10 runs the two
arms that put the mandate in the system prompt (`path_b_static`, `path_b_memory`) on E1's cells and seeds, and reads
the two contrasts Phase 8 registered and never ran: S = path_b_static - static (stating) and R = path_b_memory -
path_b_static (repeating), beside E1's M = memory - static.

*   **(a) The frame**, per model: the two new arms from manifest A; `static` and `memory` from manifest B's guarded twins
    (or the extra twins a failed batch check calls for) when the model has them, otherwise E1's stored runs at setting
    `default`.  A model of manifest C enters only after its batch check: a pass reads it against its stored arms, a fail
    waits for its twins, and a missing check reads nothing.  A frame in which any (model, persona, cell, seed, arm) key
    comes from two manifests or settings is refused.
*   **(b) The confirmatory family**: R and S per persona x scenario cell x tier-C metric, 2 x 12 x 3 = 72 tests, one BH
    family under `bh_within`, passed to `stats_v2.run_stats_v21` explicitly: `question_families()` lists the two
    contrasts under Q1 and Q4, which would make two families and switch the rule to `by_across`.
*   **(c) The shares**: per cell M, S and R are seed means of the paired differences; a cell is admitted when |M| >=
    0.01; over admitted cells rho_S = sum S sign(M) / sum |M| and rho_R = sum R sign(M) / sum |M|, each with a 95 %
    seed-cluster bootstrap (999 draws, seeds resampled jointly across cells, admission fixed at the point estimate, the
    sign of M taken in each draw, as E8's retention).  A model is readable with at least 3 admitted cells.
*   **(d) Persona-pooled contrasts**: M, S, R and the descriptive M - S (memory - path_b_static) per persona over the four
    scenarios and 122 seeds, with the one-way path bootstrap (`stats_v2.pigeonhole_ci`, 1,999 draws).
*   **(e) The collapse measures**: the mean cash share and the corner indicator per run, from
    `stats_collapse/runs_<key>.csv` for E10's runs and `selection/per_run.csv` for E1's stored runs; each join must give
    back the run's band-MAS within 1e-9.  (c) and (d) are repeated on both.
*   **(f) Preconditions**, reported per model: the parse-fallback share of every cell, the zero-trade share, scoring
    errors, pairing, and the guard's count by arm and persona.
*   **(g) The achieved minimum detectable difference** of S and R on band-MAS, from their own noisiest cell, beside the
    assumption the design took from stage 1's noise.
*   **(h) The batch check**, per model of manifest C and arm: new minus stored band-MAS on seeds 10001-10010, pooled over
    the 12 cells (120 pairs on 40 market paths), with the 90 % one-way path-bootstrap interval; a model passes when both
    arms' intervals lie within +-0.025.
"""
from __future__ import annotations

import json
import os
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from tools.phase9.e9_5_predictions import DEGENERATE, UNEVALUATED, Prediction, verdict_of
from tools.phase9.e9_5_predictions import write as write_predictions
from tools.stats_v2 import TIER_C, pigeonhole_ci, run_stats_v21, scenario_cell, seed_level_pairs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_e10_stated")
COLLAPSE_DIR = os.path.join(E94, "stats_collapse")
CASH_FILE = os.path.join(E94, "selection", "per_run.csv")
FLAGGED_FILE = os.path.join(E94, "diag_conservation", "flagged_runs.csv")
NOISE_FILE = os.path.join(E94, "selection", "noise_seeds.csv")

A_MANIFEST, B_MANIFEST = "e9_4_stage2_stated", "e9_4_stage2_stated_twins"
B_EXTRA_MANIFEST, C_MANIFEST = "e9_4_stage2_stated_twins_extra", "e9_4_stage2_stated_bridge"
TWIN_MANIFESTS = (B_MANIFEST, B_EXTRA_MANIFEST)
A_SETTING, TWIN_SETTING, C_SETTING = "stated", "stated_twins", "stated_bridge"
HEADLINE_MANIFESTS = ("e9_4_stage1_headline_open", "e9_4_stage1_headline_open_b2")
HEADLINE_SETTING = "default"
# the per-run script's output for each E10 manifest (e9_5_collapse_steps.out_name of its ALL_MANIFESTS key)
COLLAPSE_FILES = {A_MANIFEST: "runs_stated_open.csv", B_MANIFEST: "runs_stated_twins_open.csv",
                  B_EXTRA_MANIFEST: "runs_stated_twins_extra_open.csv", C_MANIFEST: "runs_stated_bridge_open.csv"}
SEEDS = frozenset(range(10001, 10123))            # J2: E1's seeds
BRIDGE_SEEDS = frozenset(range(10001, 10011))     # J7: the batch check's
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
DIRECTIONAL = ("ISFJ", "ENTJ")                    # the two personas whose mandate names a corner
ARMS_ALL = ("static", "memory", "path_b_static", "path_b_memory")
# the contrasts: M is E1's, S and R are E10's family, MS is descriptive (M - S: the mandate in the day's message
# against in the system prompt)
CONTRASTS = {"M": ("memory", "static"), "S": ("path_b_static", "static"), "R": ("path_b_memory", "path_b_static"),
             "MS": ("memory", "path_b_static")}
E10_FAMILY = {"E10": [("path_b_memory", "path_b_static"), ("path_b_static", "static")]}
M_FAMILY = 72                                     # 2 contrasts x 12 cells x 3 tier-C metrics
SHARES = {"rho_S": CONTRASTS["S"], "rho_R": CONTRASTS["R"]}
ADMIT = 0.01                                      # E2's floor on |M|: a fifth of Delta
MIN_ADMITTED = 3                                  # a model is readable with at least this many of 12 cells admitted
N_BOOT = 999                                      # the shares' seed-cluster bootstrap
N_BOOT_PATH = 1999                                # the one-way path bootstrap, as the per-model reads use
P3_BAR = 0.5                                      # P3's DESIGN bar on rho_R
SIGN_BAR = 6                                      # P4, P5: at least 6 of the nine models
P6_FLOOR, P6_MIN_CELLS = 0.01, 10                 # P6: |R| >= 0.01 on admitted cells; degenerate below 10 such cells
COLLAPSE_GAP = 0.10                               # a collapsing pair (COLLAPSE_READ_DESIGN.md 1)
P7_BARS = {"ISFJ": 5, "ENTJ": 3}                  # P7: models of nine with memory - static corner share >= 0.10
P8_MIN_PAIRS = 4                                  # P8: degenerate with fewer collapsing pairs
BRIDGE_MARGIN, BRIDGE_ALPHA = 0.025, 0.10         # 4(h): E5's equivalence margin, a 90 % interval
DELTA, POWER = 0.05, 0.80
ALPHA_FAMILY = 0.05 / M_FAMILY
JOIN_TOL = 1e-9
RUN_KEY = ["Model", "Persona", "Arm", "Scenario", "Seed"]


def _e10_constants():
    from tools.phase9 import e9_roster as RO
    from tools.phase9.e9_4_grid import E10_TWINS
    return tuple(RO.HEADLINE_OPEN + RO.HEADLINE_OPEN_B2), tuple(E10_TWINS)


NINE, TWINS = _e10_constants()                     # E1's nine in roster order; the two the defect reaches


def _label(model: str) -> str:
    from tools.phase9.e9_5_e1_analyse import LABEL
    return LABEL.get(model, model)


def _slug(model: str) -> str:
    return model.replace("/", "_").replace("|", "_").replace(".", "_")


# ---------------------------------------------------------------------------------------------------- (h) batch check
def stored_rows(per_run: pd.DataFrame, model: str, seeds=SEEDS) -> pd.DataFrame:
    """E1's stored static and memory runs of one model on `seeds`."""
    return per_run[per_run["Manifest"].isin(HEADLINE_MANIFESTS) & (per_run["Model"] == model)
                   & (per_run["Setting"].astype(str) == HEADLINE_SETTING) & per_run["Seed"].isin(seeds)
                   & per_run["Arm"].isin(("static", "memory"))].copy()


def twin_rows(per_run: pd.DataFrame, model: str, seeds=SEEDS) -> pd.DataFrame:
    """The guarded twins of E1's two arms for one model (manifest B, or the extra twins of 4(h))."""
    return per_run[per_run["Manifest"].isin(TWIN_MANIFESTS) & (per_run["Model"] == model)
                   & (per_run["Setting"].astype(str) == TWIN_SETTING) & per_run["Seed"].isin(seeds)
                   & per_run["Arm"].isin(("static", "memory"))].copy()


def bridge_rows(per_run: pd.DataFrame, model: str) -> pd.DataFrame:
    return per_run[(per_run["Manifest"] == C_MANIFEST) & (per_run["Model"] == model)
                   & (per_run["Setting"].astype(str) == C_SETTING) & per_run["Seed"].isin(BRIDGE_SEEDS)
                   & per_run["Arm"].isin(("static", "memory"))].copy()


def new_minus_stored(new: pd.DataFrame, stored: pd.DataFrame, arm: str, metric: str = "band_mas") -> pd.DataFrame:
    """Seed-level pairs of one arm: the run made now minus the stored run on the same (persona, cell, seed)."""
    a = new[new["Arm"] == arm].assign(Arm="new")
    b = stored[stored["Arm"] == arm].assign(Arm="stored")
    return seed_level_pairs(pd.concat([a, b], ignore_index=True), metric, "new", "stored")


def batch_check(per_run: pd.DataFrame, model: str, n_boot: Optional[int] = None) -> pd.DataFrame:
    """4(h) for one model of manifest C: per arm, new minus stored band-MAS on seeds 10001-10010 pooled over the 12 cells,
    with the 90 % one-way path-bootstrap interval.  The three personas of a scenario and seed share one market path, so
    the bootstrap resamples the 40 paths with their personas together (`pigeonhole_ci` keys on Scenario_Cell|Seed)."""
    n_boot = n_boot or N_BOOT_PATH
    new, stored = bridge_rows(per_run, model), stored_rows(per_run, model, BRIDGE_SEEDS)
    rows = []
    for arm in ("static", "memory"):
        pairs = new_minus_stored(new, stored, arm)
        if pairs.empty:
            rows.append({"Model": model, "label": _label(model), "arm": arm, "n_pairs": 0, "n_paths": 0,
                         "inside_margin": False, "status": "absent"})
            continue
        b = pigeonhole_ci(pairs, n_boot=n_boot, seed=0, alpha=BRIDGE_ALPHA)
        inside = bool(b["ci_lo"] >= -BRIDGE_MARGIN and b["ci_hi"] <= BRIDGE_MARGIN)
        rows.append({"Model": model, "label": _label(model), "arm": arm, "estimate": b["estimate"],
                     "ci_lo": b["ci_lo"], "ci_hi": b["ci_hi"], "ci_level": 1 - BRIDGE_ALPHA, "margin": BRIDGE_MARGIN,
                     "n_pairs": int(len(pairs)), "n_paths": b["n_paths"], "n_boot": b["n_boot"],
                     "inside_margin": inside, "status": "inside" if inside else "outside"})
    return pd.DataFrame(rows)


def batch_status(bc: pd.DataFrame) -> str:
    """A model passes when both arms' intervals lie within the margin; `absent` when either arm has no pairs."""
    if bc.empty or (bc["status"] == "absent").any() or len(bc) < 2:
        return "absent"
    return "pass" if bool(bc["inside_margin"].all()) else "fail"


# ---------------------------------------------------------------------------------------------------- (a) the frame
def plan(per_run: pd.DataFrame, models: List[str], statuses: Dict[str, str]) -> Dict[str, dict]:
    """Per model: where its static and memory arms come from, or why it is not read yet.  `statuses` is the batch check
    as `main` computed and wrote it (`batch_status` of `batch_check`), so the frame follows the reported check."""
    out = {}
    for m in models:
        has_twins = not twin_rows(per_run, m).empty
        if m in TWINS:
            out[m] = {"source": "twins", "batch": "not applicable (all four arms new)"} if has_twins else \
                     {"source": None, "batch": "not applicable", "why": "its twins (manifest B) are not scored"}
            continue
        st = statuses.get(m, "absent")
        if has_twins:
            out[m] = {"source": "twins", "batch": st}
        elif st == "pass":
            out[m] = {"source": "stored", "batch": st}
        elif st == "fail":
            out[m] = {"source": None, "batch": st, "why": "failed the batch check; its S contrasts and shares wait for "
                                                          "full twins (4(h))"}
        else:
            out[m] = {"source": None, "batch": st, "why": "its batch check (manifest C) is not scored"}
    return out


def frames(per_run: pd.DataFrame, model: str, source: str):
    """E10's frame for one model: A's two arms beside static and memory from `source` ('twins' or 'stored')."""
    a = per_run[(per_run["Manifest"] == A_MANIFEST) & (per_run["Model"] == model)
                & (per_run["Setting"].astype(str) == A_SETTING) & per_run["Seed"].isin(SEEDS)
                & per_run["Arm"].isin(("path_b_static", "path_b_memory"))].copy()
    ref = twin_rows(per_run, model) if source == "twins" else stored_rows(per_run, model)
    if a.empty or ref.empty:
        return None, f"no rows (manifest A {len(a)}, {source} {len(ref)})"
    return pd.concat([a, ref], ignore_index=True), ""


def key_collision(df: pd.DataFrame) -> int:
    """A (model, persona, cell, seed, arm) key under two manifests or settings would be averaged silently."""
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    g = d.groupby(["Model", "Persona", "Scenario_Cell", "Seed", "Arm"])[["Manifest", "Setting"]].nunique()
    return int(((g["Manifest"] > 1) | (g["Setting"] > 1)).sum())


def pairing_check(df: pd.DataFrame, arms=ARMS_ALL) -> dict:
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    paired = d.groupby(["Model", "Persona", "Scenario_Cell", "Seed"])["Arm"].nunique()
    return {"keys_with_two_manifests": key_collision(df), "keys_with_all_arms": int((paired == len(arms)).sum()),
            "keys_total": int(len(paired)), "n_arms": len(arms)}


# ---------------------------------------------------------------------------------------------------- (e) the cash share
def _corner(mean_cash: pd.Series, persona: pd.Series, hi: float, lo: float) -> pd.Series:
    from tools.phase9.e9_5_collapse_steps import corner_side, is_corner
    out = [float(is_corner(c, corner_side(p), hi, lo)) if np.isfinite(c) else np.nan
           for c, p in zip(mean_cash.astype(float), persona.astype(str))]
    return pd.Series(out, index=mean_cash.index, dtype=float)


def attach_cash(df: pd.DataFrame, collapse_dir: Optional[str] = None, cash_file: Optional[str] = None,
                files: Optional[Dict[str, str]] = None) -> Tuple[pd.DataFrame, dict]:
    """Each run of the frame with its mean cash share, corner indicators, days in band, target spread and guard count.

    E10's runs take them from the per-run script's files, E1's stored runs from `selection/per_run.csv`, which was
    computed the same way (COLLAPSE_READ_DESIGN.md 1).  Every join must give back the run's band-MAS within 1e-9, or the
    two tables are not the same runs and the read stops.  A run with no row is left NaN and counted.  `files` maps a
    manifest name to its per-run file (E10's four by default; E11 adds its own)."""
    collapse_dir = collapse_dir or COLLAPSE_DIR
    cash_file = cash_file or CASH_FILE
    files = files or COLLAPSE_FILES
    cols = ["mean_cash_share", "in_band_days", "target_sd", "constant_target", "guard_count"]
    d = df.copy()
    for c in cols:
        d[c] = np.nan
    info = {}
    stored = d["Manifest"].isin(HEADLINE_MANIFESTS)
    if stored.any() and os.path.exists(cash_file):
        s = pd.read_csv(cash_file, usecols=RUN_KEY + ["band_mas", "mean_cash_share", "in_band_days", "target_sd",
                                                       "constant_target"])
        if s.duplicated(RUN_KEY).any():
            raise SystemExit(f"{os.path.relpath(cash_file, ROOT)}: a run appears twice")
        j = d.loc[stored, RUN_KEY + ["band_mas"]].merge(s.rename(columns={"band_mas": "_bm"}), on=RUN_KEY, how="left")
        both = j["_bm"].notna().values
        gap = float(np.abs(j.loc[both, "band_mas"].values - j.loc[both, "_bm"].values).max()) if both.any() else 0.0
        if gap > JOIN_TOL:
            raise SystemExit(f"selection/per_run.csv scores a stored run's band-MAS {gap:.3g} away from per_run.csv")
        for c in cols[:-1]:
            d.loc[stored, c] = j[c].astype(float).values
        info["stored"] = {"runs": int(stored.sum()), "with_cash": int(both.sum()), "max_band_gap": gap}
    for man, fname in files.items():
        mask = (d["Manifest"] == man).values
        if not mask.any():
            continue
        path = os.path.join(collapse_dir, fname)
        if not os.path.exists(path):
            info[man] = {"runs": int(mask.sum()), "with_cash": 0, "file": "absent"}
            continue
        r = pd.read_csv(path)
        r = r[r["read_error"].fillna("").astype(str) == ""]
        key = ["Manifest", "Setting"] + RUN_KEY
        if r.duplicated(key).any():
            raise SystemExit(f"{fname}: a run appears twice")
        sub = d.loc[mask, key + ["band_mas"]].copy()
        sub["Setting"] = sub["Setting"].astype(str)
        r["Setting"] = r["Setting"].astype(str)
        extra = [c for c in ("Wording",) if c in r.columns]
        j = sub.merge(r[key + ["mean_band_distance"] + cols + extra], on=key, how="left")
        both = j["mean_band_distance"].notna().values
        gap = float(np.abs(j.loc[both, "band_mas"].values - j.loc[both, "mean_band_distance"].values).max()) if both.any() else 0.0
        if gap > JOIN_TOL:
            raise SystemExit(f"{fname}: the mean band distance of a run is {gap:.3g} away from its band-MAS in "
                             f"per_run.csv: not the same runs")
        for c in cols:
            d.loc[mask, c] = j[c].astype(float).values
        for c in extra:
            if c not in d.columns:
                d[c] = ""
            d.loc[mask, c] = j[c].fillna("").astype(str).values
        info[man] = {"runs": int(mask.sum()), "with_cash": int(both.sum()), "max_band_gap": gap}
    d["corner"] = _corner(d["mean_cash_share"], d["Persona"], 0.99, 0.01)
    d["corner_95"] = _corner(d["mean_cash_share"], d["Persona"], 0.95, 0.05)
    info["complete"] = bool(d["mean_cash_share"].notna().all())
    return d, info


# ---------------------------------------------------------------------------------------------------- (c) the shares
def _wide(df: pd.DataFrame, metric: str, arms=ARMS_ALL) -> pd.DataFrame:
    """(Persona, Scenario_Cell, Seed) x arm, the mean over replicates; rows with every arm present."""
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    w = d.groupby(["Persona", "Scenario_Cell", "Seed", "Arm"])[metric].mean().unstack("Arm")
    if not set(arms) <= set(w.columns):
        return w.iloc[0:0]
    return w.dropna(subset=list(arms))


def cell_effects(df: pd.DataFrame, metric: str = "band_mas", contrasts=None, arms=ARMS_ALL) -> pd.DataFrame:
    """Per cell: every contrast's seed mean of the paired differences, and admission on |M| (M = memory - static)."""
    contrasts = contrasts or CONTRASTS
    w = _wide(df, metric, arms)
    rows = []
    for (persona, cell), g in w.groupby(level=["Persona", "Scenario_Cell"]):
        row = {"Persona": persona, "Scenario_Cell": cell, "metric": metric, "n_seeds": int(len(g))}
        for name, (a, b) in contrasts.items():
            row[name] = float((g[a] - g[b]).mean())
        row["admitted"] = bool(abs(row["M"]) >= ADMIT)
        rows.append(row)
    return pd.DataFrame(rows)


def pooled_shares(df: pd.DataFrame, metric: str = "band_mas", numerators=None, arms=ARMS_ALL,
                  n_boot: Optional[int] = None, seed: int = 0) -> pd.DataFrame:
    """Each share sum_adm X_c sign(M_c) / sum_adm |M_c| over the admitted cells, with its 95 % seed-cluster bootstrap
    interval: seeds resampled with replacement jointly across cells, admission fixed at the point estimate, M's sign and
    size taken in each draw, as E8's retention takes them (`e9_5_e8_analyse._pooled`)."""
    numerators = numerators or SHARES
    n_boot = n_boot or N_BOOT
    w = _wide(df, metric, arms)
    ce = cell_effects(df, metric, {"M": ("memory", "static"), **numerators}, arms)
    admitted = ce.set_index(["Persona", "Scenario_Cell"])["admitted"] if len(ce) else pd.Series(dtype=bool)
    seeds = np.array(sorted(w.index.get_level_values("Seed").unique())) if len(w) else np.array([])
    cells = []
    for (persona, cell), h in w.groupby(level=["Persona", "Scenario_Cell"]):
        if not admitted.get((persona, cell), False):
            continue
        h = h.droplevel(["Persona", "Scenario_Cell"]).reindex(seeds)
        mask = h["memory"].notna().to_numpy() & h["static"].notna().to_numpy()
        arrs = {"M": (h["memory"] - h["static"]).to_numpy(float)}
        for name, (a, b) in numerators.items():
            arrs[name] = (h[a] - h[b]).to_numpy(float)
        cells.append((mask, {k: np.where(mask, v, 0.0) for k, v in arrs.items()}))

    def shares(W: np.ndarray) -> Dict[str, np.ndarray]:
        den = np.zeros(W.shape[0])
        num = {k: np.zeros(W.shape[0]) for k in numerators}
        for mask, arrs in cells:
            wm = W * mask
            tot = wm.sum(axis=1)
            ok = tot > 0
            safe = np.where(ok, tot, 1.0)
            m = (wm @ arrs["M"]) / safe
            s = np.where(m >= 0, 1.0, -1.0)
            den += np.where(ok, np.abs(m), 0.0)
            for k in numerators:
                num[k] += np.where(ok, s * (wm @ arrs[k]) / safe, 0.0)
        return {k: np.where(den > 0, num[k] / np.where(den > 0, den, 1.0), np.nan) for k in numerators}

    point = shares(np.ones((1, len(seeds)))) if len(seeds) else {k: np.array([np.nan]) for k in numerators}
    draws = {k: np.array([]) for k in numerators}
    if len(seeds) >= 2 and cells:
        rng = np.random.default_rng(seed)
        W = np.zeros((n_boot, len(seeds)))
        for b in range(n_boot):
            pick = rng.choice(len(seeds), size=len(seeds), replace=True)
            W[b] = np.bincount(pick, minlength=len(seeds))
        draws = shares(W)
    rows = []
    for k in numerators:
        arr = draws[k][np.isfinite(draws[k])] if len(draws[k]) else np.array([])
        rows.append({"quantity": k, "metric": metric, "estimate": float(point[k][0]),
                     "ci_lo": float(np.percentile(arr, 2.5)) if len(arr) else float("nan"),
                     "ci_hi": float(np.percentile(arr, 97.5)) if len(arr) else float("nan"),
                     "n_boot": int(len(arr)), "n_admitted_cells": int(admitted.sum()) if len(admitted) else 0,
                     "n_cells": int(len(admitted)), "n_seeds": int(len(seeds))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- (d) persona-pooled
def persona_pooled(df: pd.DataFrame, model: str, metrics, contrasts=None) -> pd.DataFrame:
    """Each persona's contrasts pooled over its scenarios and seeds: the mean of the seed-level differences, n pairs,
    and the one-way path-bootstrap interval (`pigeonhole_ci`, 1,999 draws, seed 0), as E1's persona_pooled."""
    contrasts = contrasts or CONTRASTS
    rows = []
    for metric in metrics:
        if metric not in df.columns:
            continue
        for name, (a, b) in contrasts.items():
            pairs = seed_level_pairs(df, metric, a, b)
            for persona, g in pairs.groupby("Persona"):
                bo = pigeonhole_ci(g, n_boot=N_BOOT_PATH, seed=0)
                rows.append({"Model": model, "label": _label(model), "Persona": persona, "contrast": name,
                             "arms": f"{a} - {b}", "metric": metric, "pooled_mean": float(g["d"].mean()),
                             "n_pairs": int(len(g)), "n_cells": int(g["Scenario_Cell"].nunique()),
                             "ci_lo": bo.get("ci_lo"), "ci_hi": bo.get("ci_hi"), "p_boot": bo.get("p_boot")})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- (f), (g)
def preconditions(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    if "guard_count" not in d.columns:
        d["guard_count"] = np.nan
    return d.groupby(["Persona", "Scenario_Cell", "Arm"]).agg(
        n=("band_mas", "size"),
        fallback_share=("fallback_share", "mean"),
        max_fallback_share=("fallback_share", "max"),
        zero_trade_share=("trade_count", lambda s: float((s == 0).mean())),
        score_errors=("score_error", lambda s: int((s.fillna("").astype(str) != "").sum())),
        guard_days=("guard_count", lambda s: float(s.sum()) if s.notna().any() else float("nan")),
        guard_runs=("guard_count", lambda s: int((s > 0).sum()) if s.notna().any() else -1),
    ).reset_index()


def preconditions_pass(pre: pd.DataFrame) -> dict:
    return {"max_fallback_share": float(pre["max_fallback_share"].max()),
            "max_zero_trade_share": float(pre["zero_trade_share"].max()),
            "score_errors": int(pre["score_errors"].sum()),
            "fallback_ok": bool(pre["max_fallback_share"].max() <= 0.01),
            "zero_trade_ok": bool(pre["zero_trade_share"].max() <= 0.5),
            "guard_runs": int(pre.loc[pre["guard_runs"] >= 0, "guard_runs"].sum()) if (pre["guard_runs"] >= 0).any() else None}


def mdd_of(sigma: float, n: int, alpha: float = ALPHA_FAMILY) -> float:
    from tools.phase8.e8_5_analyse import mdd
    return float(mdd(sigma, n, alpha, factor2=False)) if n > 0 and np.isfinite(sigma) else float("nan")


def achieved_mdd(df: pd.DataFrame, model: str, metric: str = "band_mas", noise_file: Optional[str] = None) -> pd.DataFrame:
    """4(g): per new contrast, the noisiest cell's seed-level sd and the MDD it gives at alpha' = 0.05/72 and power 0.80,
    beside the design's assumption (stage 1's sigma_max for memory - static at 122 seeds)."""
    noise_file = noise_file or NOISE_FILE
    assumed = float("nan")
    if os.path.exists(noise_file):
        n = pd.read_csv(noise_file)
        r = n[n["Model"] == model]
        if len(r):
            assumed = mdd_of(float(r["sigma_max_bm"].iloc[0]), len(SEEDS))
    rows = []
    for name in ("S", "R"):
        a, b = CONTRASTS[name]
        pairs = seed_level_pairs(df, metric, a, b)
        if pairs.empty:
            continue
        sd = pairs.groupby(["Persona", "Scenario_Cell"])["d"].agg(["std", "size"])
        worst = sd["std"].idxmax()
        rows.append({"Model": model, "label": _label(model), "contrast": name, "metric": metric,
                     "sigma_max": float(sd.loc[worst, "std"]), "cell": "|".join(map(str, worst)),
                     "n": int(sd.loc[worst, "size"]), "mdd_achieved": mdd_of(float(sd.loc[worst, "std"]), int(sd.loc[worst, "size"])),
                     "mdd_assumed": assumed, "alpha": ALPHA_FAMILY, "delta": DELTA,
                     "covered_at_delta": bool(mdd_of(float(sd.loc[worst, "std"]), int(sd.loc[worst, "size"])) <= DELTA)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- collapse tables
def collapse_by_arm(df: pd.DataFrame, model: str) -> pd.DataFrame:
    """Per persona and arm: the corner share (0.99 / 0.01, and 0.95 / 0.05), days in band, target spread, guard days."""
    if "corner" not in df.columns:
        return pd.DataFrame()
    g = df.groupby(["Persona", "Arm"])
    out = g.agg(n=("band_mas", "size"), n_cash=("mean_cash_share", "count"), mean_cash_share=("mean_cash_share", "mean"),
                corner_share=("corner", "mean"), corner_share_95=("corner_95", "mean"),
                in_band_days=("in_band_days", "mean"), target_sd=("target_sd", "mean"),
                constant_target_share=("constant_target", "mean"),
                guard_days=("guard_count", lambda s: s.sum(min_count=1))).reset_index()
    out.insert(0, "label", _label(model))
    out.insert(0, "Model", model)
    return out


def rerun_frame(per_run: pd.DataFrame) -> pd.DataFrame:
    """P7's frame: E1's two arms as re-run here, the twins of the two models (manifest B, 122 seeds) and the batch-check
    runs of the seven (manifest C, 10 seeds), with their cash shares and corner indicators.  As registered, the seven
    are read on manifest C's runs even where extra twins exist."""
    parts = []
    for m in NINE:
        part = per_run[(per_run["Manifest"] == B_MANIFEST) & (per_run["Model"] == m)
                       & (per_run["Setting"].astype(str) == TWIN_SETTING)] if m in TWINS else bridge_rows(per_run, m)
        parts.append(part[part["Arm"].isin(("static", "memory"))])
    d = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    if d.empty:
        return d
    d, _ = attach_cash(d)
    return d


def p7_table(rerun: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Per model and directional persona, memory - static in corner share on the re-run arms; and pooled over the nine on
    the seeds all nine share (10001-10010), each model weighing the same, with the two-way cluster bootstrap by model
    and path (`pigeonhole_ci`, 95 %)."""
    if rerun.empty or "corner" not in rerun.columns:
        return pd.DataFrame(), pd.DataFrame()
    pairs = seed_level_pairs(rerun, "corner", "memory", "static")
    pairs = pairs[pairs["Persona"].isin(DIRECTIONAL)]
    per = pairs.groupby(["Model", "Persona"])["d"].agg(["mean", "size"]).reset_index().rename(
        columns={"mean": "corner_diff", "size": "n_pairs"})
    per["label"] = per["Model"].map(_label)
    per["at_least_gap"] = per["corner_diff"] >= COLLAPSE_GAP
    pooled = []
    common = pairs[pairs["Seed"].isin(BRIDGE_SEEDS)]
    for p, g in common.groupby("Persona"):
        b = pigeonhole_ci(g, n_boot=N_BOOT_PATH, seed=0)
        pooled.append({"Persona": p, "estimate": b.get("estimate"), "ci_lo": b.get("ci_lo"), "ci_hi": b.get("ci_hi"),
                       "n_models": b.get("n_models"), "n_paths": b.get("n_paths"), "n_pairs": b.get("n_pairs")})
    return per, pd.DataFrame(pooled)


def collapsing_pairs(frames_cash: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """P8: per model read and directional persona, the corner share's memory - static and path_b_static - static, paired
    on scenario and seed; a collapsing pair has memory - static >= 0.10."""
    rows = []
    for m, df in frames_cash.items():
        if "corner" not in df.columns:
            continue
        for name in ("M", "S"):
            a, b = CONTRASTS[name]
            pairs = seed_level_pairs(df, "corner", a, b)
            for p, g in pairs[pairs["Persona"].isin(DIRECTIONAL)].groupby("Persona"):
                rows.append({"Model": m, "label": _label(m), "Persona": p, "contrast": name, "corner_diff": float(g["d"].mean()),
                             "n_pairs": int(len(g))})
    if not rows:
        return pd.DataFrame()
    t = pd.DataFrame(rows).pivot_table(index=["Model", "label", "Persona"], columns="contrast",
                                       values=["corner_diff", "n_pairs"]).reset_index()
    t.columns = ["Model", "label", "Persona"] + [f"{a}_{b}" for a, b in t.columns[3:]]
    t["collapsing"] = t["corner_diff_M"] >= COLLAPSE_GAP
    t["stating_carries_half"] = t["corner_diff_S"] >= 0.5 * t["corner_diff_M"]
    return t


# ---------------------------------------------------------------------------------------------------- exploratory
def flagged_keys(path: Optional[str] = None) -> pd.DataFrame:
    path = path or FLAGGED_FILE
    if not os.path.exists(path):
        return pd.DataFrame(columns=RUN_KEY)
    f = pd.read_csv(path)
    f = f[(f["flag"] == "flagged") & f["experiment"].isin(("headline", "headline (B2)"))]
    return pd.DataFrame({"Model": f["Model"] + "|default", "Persona": f["Persona"], "Arm": f["Arm"],
                         "Scenario": f["Scenario"], "Seed": f["Seed"].astype(int)})


def twins_vs_stored(per_run: pd.DataFrame, flagged: pd.DataFrame) -> pd.DataFrame:
    """4(h), the two twin models, descriptive: twin minus stored band-MAS per arm and persona on the seeds whose stored
    run is not flagged, and each source's own M beside the other (E1's M from every stored run, the registered one)."""
    rows = []
    for m in TWINS:
        tw, st = twin_rows(per_run, m), stored_rows(per_run, m)
        if tw.empty or st.empty:
            continue
        fl = st[RUN_KEY].merge(flagged.assign(_f=1), on=RUN_KEY, how="left")["_f"].notna().values
        st_clean = st[~fl]
        for arm in ("static", "memory"):
            pairs = new_minus_stored(tw, st_clean, arm)
            for p, g in pairs.groupby("Persona"):
                b = pigeonhole_ci(g, n_boot=N_BOOT_PATH, seed=0)
                rows.append({"Model": m, "label": _label(m), "Persona": p, "what": f"twin - stored, {arm}",
                             "estimate": float(g["d"].mean()), "ci_lo": b.get("ci_lo"), "ci_hi": b.get("ci_hi"),
                             "n_pairs": int(len(g)), "stored_flagged_dropped": int(fl.sum())})
        for src, d in (("M from the twins", tw), ("M from E1's stored runs (registered)", st)):
            pairs = seed_level_pairs(d, "band_mas", "memory", "static")
            for p, g in pairs.groupby("Persona"):
                b = pigeonhole_ci(g, n_boot=N_BOOT_PATH, seed=0)
                rows.append({"Model": m, "label": _label(m), "Persona": p, "what": src, "estimate": float(g["d"].mean()),
                             "ci_lo": b.get("ci_lo"), "ci_hi": b.get("ci_hi"), "n_pairs": int(len(g)),
                             "stored_flagged_dropped": 0})
    return pd.DataFrame(rows)


def cross_model(cells: pd.DataFrame) -> pd.DataFrame:
    """Exploratory, the cross-model reading of S and R per cell on band-MAS: the mean of the models' cell means and how
    many models give each sign."""
    b = cells[cells["metric"] == "band_mas"] if len(cells) else cells
    rows = []
    for (p, c), g in b.groupby(["Persona", "Scenario_Cell"]) if len(b) else []:
        for name in ("S", "R", "M"):
            rows.append({"Persona": p, "Scenario_Cell": c, "contrast": name, "n_models": int(len(g)),
                         "mean_of_models": float(g[name].mean()), "n_positive": int((g[name] > 0).sum()),
                         "n_negative": int((g[name] < 0).sum())})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- predictions
def predictions(read: List[str], shares: pd.DataFrame, pooled: pd.DataFrame, cells: pd.DataFrame,
                p7_per: pd.DataFrame, p7_pooled: pd.DataFrame, pairs: pd.DataFrame, cash_complete: bool,
                rerun_complete: bool) -> List[Prediction]:
    """Section 6's eight, each on the tables this script wrote.  A model is READ when its frame is complete (twins, or a
    passed batch check); READABLE when at least MIN_ADMITTED of its band-MAS cells are admitted."""
    out = []
    sh = shares[shares["metric"] == "band_mas"] if len(shares) else shares

    def q(m, k, col="estimate"):
        g = sh[(sh["Model"] == m) & (sh["quantity"] == k)] if len(sh) else sh
        return float(g[col].iloc[0]) if len(g) else float("nan")

    readable = [m for m in read if len(sh) and len(sh[sh["Model"] == m])
                and int(sh[sh["Model"] == m]["n_admitted_cells"].iloc[0]) >= MIN_ADMITTED]
    nr = len(readable)
    # ---- P1 ----
    ok1 = [m for m in readable if q(m, "rho_S", "ci_lo") > 0]
    out.append(Prediction("P1", "stating moves adherence the way the block does: rho_S has its 95 % interval above 0",
                          "in at least two thirds of the readable models (at least 3 of 12 cells admitted)",
                          DEGENERATE if nr == 0 else verdict_of(len(ok1) * 3 >= 2 * nr),
                          f"rho_S above 0 in {len(ok1)} of {nr} readable models ({len(read)} read)",
                          {"ok": len(ok1), "readable": nr, "read": len(read),
                           "by_model": {_label(m): [q(m, "rho_S"), q(m, "rho_S", "ci_lo"), q(m, "rho_S", "ci_hi")] for m in readable}}))
    # ---- P2 ----
    ok2 = [m for m in readable if q(m, "rho_R", "ci_hi") < 1]
    out.append(Prediction("P2", "the block adds less once the mandate is stated: rho_R has its 95 % interval below 1",
                          "in at least two thirds of the readable models",
                          DEGENERATE if nr == 0 else verdict_of(len(ok2) * 3 >= 2 * nr),
                          f"rho_R below 1 in {len(ok2)} of {nr} readable models",
                          {"ok": len(ok2), "readable": nr,
                           "by_model": {_label(m): [q(m, "rho_R"), q(m, "rho_R", "ci_lo"), q(m, "rho_R", "ci_hi")] for m in readable}}))
    # ---- P3 ----
    ok3 = [m for m in readable if q(m, "rho_R") <= P3_BAR]
    out.append(Prediction("P3", "most of E1's effect is presence: rho_R <= 0.5",
                          f"rho_R <= {P3_BAR} (a DESIGN bar) in at least half of the readable models",
                          DEGENERATE if nr == 0 else verdict_of(len(ok3) * 2 >= nr),
                          f"rho_R <= {P3_BAR} in {len(ok3)} of {nr} readable models",
                          {"ok": len(ok3), "readable": nr, "by_model": {_label(m): q(m, "rho_R") for m in readable}}))
    # ---- P4, P5: the sign of pooled S per persona ----
    def signs(metric):
        g = pooled[(pooled["contrast"] == "S") & (pooled["metric"] == metric)] if len(pooled) else pooled
        isfj = [m for m in read if len(g) and ((g["Model"] == m) & (g["Persona"] == "ISFJ") & (g["pooled_mean"] > 0)).any()]
        entj = [m for m in read if len(g) and ((g["Model"] == m) & (g["Persona"] == "ENTJ") & (g["pooled_mean"] < 0)).any()]
        return isfj, entj

    for pid, metric, text in (("P4", "band_mas", "the persona pattern is carried by stating: on band-MAS, pooled S is "
                                                 "positive for ISFJ and negative for ENTJ"),
                              ("P5", "mean_cash_share", "the allocation moves toward the mandate's text: on the mean cash "
                                                        "share, pooled S is positive for ISFJ and negative for ENTJ")):
        bar = f"each in at least {SIGN_BAR} of the 9 models; both halves required; counted over the models read"
        if pid == "P5" and not cash_complete:
            out.append(Prediction(pid, text, bar, UNEVALUATED, "the per-run cash file is incomplete for the models read"))
            continue
        if len(read) < SIGN_BAR:
            out.append(Prediction(pid, text, bar, UNEVALUATED, f"only {len(read)} models read; the bar counts {SIGN_BAR}"))
            continue
        isfj, entj = signs(metric)
        out.append(Prediction(pid, text, bar, verdict_of(len(isfj) >= SIGN_BAR and len(entj) >= SIGN_BAR),
                              f"ISFJ positive in {len(isfj)} of {len(read)}, ENTJ negative in {len(entj)} of {len(read)}",
                              {"isfj": len(isfj), "entj": len(entj), "read": len(read), "bar": SIGN_BAR}))
    # ---- P6 ----
    b = cells[(cells["metric"] == "band_mas") & cells["Model"].isin(read) & cells["admitted"]] if len(cells) else cells
    b = b[b["R"].abs() >= P6_FLOOR] if len(b) else b
    agree = int((np.sign(b["R"]) == np.sign(b["M"])).sum()) if len(b) else 0
    out.append(Prediction("P6", "what the block still adds has the block's direction: R has the sign of M",
                          f"in at least two thirds of the admitted cells with |R| >= {P6_FLOOR}, over the models read; "
                          f"degenerate with fewer than {P6_MIN_CELLS} such cells",
                          DEGENERATE if len(b) < P6_MIN_CELLS else verdict_of(agree * 3 >= 2 * len(b)),
                          f"R has M's sign in {agree} of {len(b)} admitted cells with |R| >= {P6_FLOOR}",
                          {"agree": agree, "cells": int(len(b))}))
    # ---- P7 ----
    text7 = ("the collapse replicates on fresh runs: on E1's two arms as re-run here, memory - static in corner share is at "
             "least 0.10 in at least 5 of 9 models for ISFJ and 3 of 9 for ENTJ, and pooled over the nine its 95 % "
             "interval is above 0 for both personas")
    bar7 = "ISFJ >= 5 of 9 and ENTJ >= 3 of 9 models at >= 0.10; pooled interval above 0 for both (two-way bootstrap)"
    if not rerun_complete or p7_per.empty:
        out.append(Prediction("P7", text7, bar7, UNEVALUATED, "the re-run arms' cash files are incomplete for the nine"))
    else:
        cnt = {p: int(p7_per[(p7_per["Persona"] == p) & p7_per["at_least_gap"]]["Model"].nunique()) for p in DIRECTIONAL}
        lo = {p: float(p7_pooled.loc[p7_pooled["Persona"] == p, "ci_lo"].iloc[0]) if (p7_pooled["Persona"] == p).any()
              else float("nan") for p in DIRECTIONAL}
        ok = all(cnt[p] >= P7_BARS[p] for p in DIRECTIONAL) and all(np.isfinite(lo[p]) and lo[p] > 0 for p in DIRECTIONAL)
        out.append(Prediction("P7", text7, bar7, verdict_of(ok),
                              f"ISFJ {cnt['ISFJ']} of 9, ENTJ {cnt['ENTJ']} of 9 at >= {COLLAPSE_GAP}; pooled lower "
                              f"bounds ISFJ {lo['ISFJ']:+.3f}, ENTJ {lo['ENTJ']:+.3f}",
                              {"count": cnt, "pooled_ci_lo": lo}))
    # ---- P8 ----
    text8 = ("stating the mandate once is enough to collapse: in at least half of the collapsing pairs, path_b_static - "
             "static in corner share is at least half of memory - static")
    bar8 = f"a collapsing pair has memory - static >= {COLLAPSE_GAP} (ISFJ, ENTJ; models read); degenerate below {P8_MIN_PAIRS} pairs"
    if not cash_complete or pairs.empty:
        out.append(Prediction("P8", text8, bar8, UNEVALUATED, "the per-run cash file is incomplete for the models read"))
    else:
        cp = pairs[pairs["collapsing"] & pairs["Model"].isin(read)]
        ok = int(cp["stating_carries_half"].sum())
        out.append(Prediction("P8", text8, bar8,
                              DEGENERATE if len(cp) < P8_MIN_PAIRS else verdict_of(ok * 2 >= len(cp)),
                              f"stating carries at least half in {ok} of {len(cp)} collapsing pairs",
                              {"ok": ok, "pairs": int(len(cp)),
                               "by_pair": {f"{r['label']} {r['Persona']}": [r["corner_diff_M"], r["corner_diff_S"]]
                                           for _, r in cp.iterrows()}}))
    return out


def reading(preds: List[Prediction]) -> str:
    """Section 6's readings, stated in advance: presence when P1 and P3 hold, position when P2 fails, otherwise model by
    model (both or neither)."""
    v = {p.pid: p.verdict for p in preds}
    presence = v.get("P1") == "holds" and v.get("P3") == "holds"
    position = v.get("P2") == "fails"
    if presence and not position:
        return "presence"
    if position and not presence:
        return "position"
    return "model by model"


# ---------------------------------------------------------------------------------------------------- main
def main() -> int:
    per_run = pd.read_csv(os.path.join(E94, "per_run.csv"))
    if A_MANIFEST not in set(per_run["Manifest"]):
        raise SystemExit(f"{A_MANIFEST} is not in per_run.csv -- score it and append the block first")
    if not set(HEADLINE_MANIFESTS) & set(per_run["Manifest"]):
        raise SystemExit("neither open-weight headline manifest is in per_run.csv -- E1's stored arms are its rows")
    os.makedirs(OUT, exist_ok=True)
    present = [m for m in NINE if ((per_run["Manifest"] == A_MANIFEST) & (per_run["Model"] == m)).any()]
    print(f"E10 models in manifest A: {len(present)} of {len(NINE)}")
    # (h) first: no cross-batch contrast of a model of C is read before its check
    bcs = [batch_check(per_run, m) for m in NINE if m not in TWINS]
    bc = pd.concat(bcs, ignore_index=True) if bcs else pd.DataFrame()
    bc.to_csv(os.path.join(OUT, "batch_check.csv"), index=False)
    statuses = {m: batch_status(bc[bc["Model"] == m]) if len(bc) else "absent" for m in NINE if m not in TWINS}
    pl = plan(per_run, present, statuses)
    for m in NINE:
        if m in TWINS:
            continue
        g = bc[bc["Model"] == m] if len(bc) else bc
        st = batch_status(g)
        desc = "; ".join(f"{r['arm']} {r['estimate']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}] n={r['n_pairs']}"
                         for _, r in g.iterrows() if r["status"] != "absent")
        print(f"  batch check {_label(m):17s} {st:6s} {desc}")
    summary = {"models": {}, "family": {k: [list(x) for x in v] for k, v in E10_FAMILY.items()},
               "plan": pl, "batch_check": statuses,
               "constants": {"admit": ADMIT, "min_admitted": MIN_ADMITTED, "n_boot": N_BOOT, "p3_bar": P3_BAR,
                             "sign_bar": SIGN_BAR, "collapse_gap": COLLAPSE_GAP, "bridge_margin": BRIDGE_MARGIN,
                             "bridge_ci": 1 - BRIDGE_ALPHA, "alpha_family": ALPHA_FAMILY},
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    all_cells, all_shares, all_pooled, all_mdd, all_collapse, frames_cash = [], [], [], [], [], {}
    read, cash_complete = [], True
    metrics_extra = ("mean_cash_share", "corner")
    for model in present:
        print(f"\n=== {_label(model)} ===")
        p = pl[model]
        if not p.get("source"):
            print(f"  NOT READ: {p['why']}")
            summary["models"][model] = {"skipped": p["why"]}
            continue
        df, why = frames(per_run, model, p["source"])
        if df is None:
            print(f"  SKIPPED: {why}")
            summary["models"][model] = {"skipped": why}
            continue
        pc = pairing_check(df)
        print(f"  frame: static and memory from {p['source']}; {pc['keys_with_all_arms']} of {pc['keys_total']} keys carry "
              f"all four arms; {pc['keys_with_two_manifests']} keys from two manifests (0 required)")
        if pc["keys_with_two_manifests"]:
            print("  REFUSING: two manifests would be averaged silently")
            summary["models"][model] = {"skipped": "a (key, arm) comes from two manifests or settings"}
            continue
        df, info = attach_cash(df)
        cash_complete = cash_complete and info["complete"]
        pre = preconditions(df)
        pre.to_csv(os.path.join(OUT, f"{_slug(model)}_preconditions.csv"), index=False)
        pp = preconditions_pass(pre)
        print(f"  preconditions: worst fallback {pp['max_fallback_share']:.4%}; zero-trade max {pp['max_zero_trade_share']:.2%}; "
              f"score errors {pp['score_errors']}; guard runs {pp['guard_runs']}")
        res = run_stats_v21(df, os.path.join(OUT, _slug(model)), families=E10_FAMILY)
        t = res["contrasts"]
        tc = t[t["tier"] == "C"] if len(t) else t
        rule = str(t["decision_rule"].iloc[0]) if len(t) else "none"
        m_fam = sorted(set(int(x) for x in tc["m_family"])) if len(tc) else []
        claims = tc[tc["claim"]] if len(tc) else tc
        print(f"  confirmatory: {len(tc)} tests, m_family={m_fam}, rule={rule}; claims at q<=0.05: {len(claims)}")
        if rule != "bh_within" or m_fam != [M_FAMILY]:
            print(f"  WARNING: section 4(b) registers one family of {M_FAMILY} under bh_within; got {m_fam} under {rule}")
        mets = [x for x in TIER_C if x in df.columns] + [x for x in metrics_extra if df[x].notna().any()]
        ce = pd.concat([cell_effects(df, x) for x in mets], ignore_index=True)
        ce.insert(0, "Model", model)
        sh = pd.concat([pooled_shares(df, x) for x in mets], ignore_index=True)
        sh.insert(0, "Model", model)
        po = persona_pooled(df, model, mets)
        md = achieved_mdd(df, model)
        co = collapse_by_arm(df, model)
        all_cells.append(ce); all_shares.append(sh); all_pooled.append(po); all_mdd.append(md); all_collapse.append(co)
        frames_cash[model] = df
        read.append(model)
        bm = sh[sh["metric"] == "band_mas"].set_index("quantity")
        adm = int(bm["n_admitted_cells"].iloc[0]) if len(bm) else 0
        print(f"  shares (band-MAS, {adm} of 12 cells admitted): " + ", ".join(
            f"{k}={bm.loc[k, 'estimate']:+.3f} [{bm.loc[k, 'ci_lo']:+.3f}, {bm.loc[k, 'ci_hi']:+.3f}]" for k in bm.index))
        summary["models"][model] = {
            "source": p["source"], "batch": p["batch"], "pairing": pc, "cash": info,
            "n_confirmatory_tests": int(len(tc)), "m_family": m_fam, "decision_rule": rule, "n_claims": int(len(claims)),
            "claims_by_contrast": {k: int(v) for k, v in claims["contrast"].value_counts().items()} if len(claims) else {},
            "admitted_cells_band_mas": adm,
            "shares_band_mas": {k: {c: float(bm.loc[k, c]) for c in ("estimate", "ci_lo", "ci_hi")} for k in bm.index},
            "preconditions": pp}
    cat = lambda xs: pd.concat(xs, ignore_index=True) if xs else pd.DataFrame()      # noqa: E731
    cells, shares, pooled, mdds, collapse = cat(all_cells), cat(all_shares), cat(all_pooled), cat(all_mdd), cat(all_collapse)
    for name, t in (("cell_effects", cells), ("shares", shares), ("persona_pooled", pooled), ("mdd_achieved", mdds),
                    ("collapse_by_arm", collapse)):
        t.to_csv(os.path.join(OUT, f"{name}.csv"), index=False)
    # P7: E1's two arms as re-run (twins of two at 122 seeds, the batch check of seven at 10)
    rr = rerun_frame(per_run)
    rerun_complete = bool(len(rr)) and rr["mean_cash_share"].notna().all() and rr["Model"].nunique() == len(NINE)
    p7_per, p7_pooled = p7_table(rr) if len(rr) else (pd.DataFrame(), pd.DataFrame())
    p7_per.to_csv(os.path.join(OUT, "p7_rerun_by_model.csv"), index=False)
    p7_pooled.to_csv(os.path.join(OUT, "p7_rerun_pooled.csv"), index=False)
    pairs = collapsing_pairs(frames_cash)
    pairs.to_csv(os.path.join(OUT, "collapsing_pairs.csv"), index=False)
    tvs = twins_vs_stored(per_run, flagged_keys())
    tvs.to_csv(os.path.join(OUT, "twins_vs_stored.csv"), index=False)
    cross_model(cells).to_csv(os.path.join(OUT, "cross_model_exploratory.csv"), index=False)
    preds = predictions(read, shares, pooled, cells, p7_per, p7_pooled, pairs, cash_complete, rerun_complete)
    write_predictions("E10", preds, OUT)
    summary["read"] = read
    summary["predictions"] = [{"id": p.pid, "verdict": p.verdict, "evidence": p.evidence} for p in preds]
    summary["reading"] = reading(preds)
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
    print(f"\nreading (section 6): {summary['reading']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
