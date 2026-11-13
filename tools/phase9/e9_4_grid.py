"""
v2.1 Phase 9 -- E9.4 stage 1: the manifests the grid runs, and the check that every planned cell has a run with the
right hashes and configuration (plan 13.4; PREREG_PHASE_9.md 4.1).

    python -u -m tools.phase9.e9_4_grid --stages manifest          # after E9.2's sizing.json exists
    python -u -m tools.phase9.e9_launch --manifest docs/env_v2/generated/v2_1/e9_4/manifest_headline.json --workers 15
    python -u -m tools.phase9.e9_launch --manifest docs/env_v2/generated/v2_1/e9_4/manifest_slice.json --workers 15
    python -u -m tools.phase9.e9_launch --manifest docs/env_v2/generated/v2_1/e9_4/manifest_track_a.json --workers 15
    python -u -m tools.phase9.e9_4_grid --stages verify,status

**Three manifests, run in order per model.** The headline cells answer the question the team staged first; the D11
common-start slice (P8-13, P8-14) runs after them, so no model's headline answer waits on it, and the Track-A
communicated-target mirror of the headline grid runs last.

`manifest`  Reads the seed count S from `e9_2/sizing.json` (E9.2's rule: the maximum of the roster's band-MAS sigma_d
            limits, then Appendix A at alpha' = 0.05 / 36).  Refuses if any roster model is missing from the sizing.
            * headline: 3 personas x (static, memory) x 4 scenarios x seeds 10001..10000+S, setting "default";
            * slice: 3 personas x (static, memory, swapped) + the NONE trader, all at `start_design="common"`, the
              same scenarios and seeds, setting "common_start" (the setting is a path and run-key component, so a
              slice run never collides with its headline twin);
            * track_a: the headline cells exactly, each at `track="A"` (the persona's cash band is stated in the
              system prompt), setting "track_a".
            All three carry the fingerprint `tools/phase9/e9_runner.fingerprint` computes.
`manifest_open`  DECISION_LOG P9-12 to P9-14: the headline cells on the open-weight six (e9_roster.HEADLINE_OPEN) at
            `e9_2/sizing_open.json`'s paired-correct count, subdir "stage1_open" -> manifest_headline_open.json.
`manifest_open_b2`  DECISION_LOG P9-17, P9-18: the second batch (e9_roster.HEADLINE_OPEN_B2) on the six's cells and
            seeds -> manifest_headline_open_b2.json.
`manifest_e7`  E7 (PREREG_PHASE_9_STAGE2_E7.md): the OCEAN vocabulary pair O1_conservative / O2_aggressive x
            (static, memory, swapped) x the four scenarios x the stage-2 seeds, every cell at `start_design="common"`,
            on `e9_roster.CAUSAL_OPEN` -> manifest_ocean_open.json, subdir "stage2_ocean".  No NONE cells: the
            reference level is E3's trader runs, already on disk on the same six models, seeds and paths.  Its own
            stage, not part of `manifest_stage2`, so the four E2-E5 manifests are never touched by building it.
`manifest_e6_pilot`  E6's stateful sizing pilot (PREREG_PHASE_9_STAGE2_E6_PILOT.md): the context-length factor's eight
            arms (experiments/arms_v2.CONTEXT_LEVELS) x the headline's 12 cells x the pilot seeds 5001.. that
            `e9_4_context_pilot --stages shape` chose, on the models `--stages windows` assigns to E6
            -> manifest_context_pilot.json, subdir "pilot_context", kind "pilot".  verify, status and score read it
            under the key `context_pilot`.
`manifest_e8`  E8 (PREREG_PHASE_9_STAGE2_E8.md): the re-injection cadence memory_k{2,5,10,20} (experiments/arms_v2
            .CADENCE_LEVELS) x the headline's 12 cells x the stage-2 seeds, setting "cadence", on `e9_roster
            .CAUSAL_OPEN` -> manifest_cadence_open.json, subdir "stage2_cadence".  The k = 1 and never levels are the
            headline's memory and static runs on the same seeds.  verify adds two checks for it: the run's
            mandate_every is the arm's, and its meta's injection count is T / k.
`manifest_e6`  E6 proper (PREREG_PHASE_9_STAGE2_E6.md): the pilot's eight context-length arms x the headline's 12 cells
            x seeds 10001-10020, setting "context", on the pilot's four models -> manifest_context_open.json, subdir
            "stage2_context".  Its `serving` block fixes each model's served length (J6) and `e9_runner run` refuses a
            server that reports another; its `sizing` block carries the MDDs registered at S = 20.
`verify`    For every planned cell with a run on disk: the run's `Prompt_Hash` equals the manifest's for that
            (configuration, persona, arm), `Env_Code_Hash` equals the manifest's, the harness and placebo versions are
            v2_1, `Provider_Options` names the cell's configuration, and the scenario, seed and start design are the
            planned ones.  Missing runs are counted, never silently passed.
`status`    Runs done and pending per configuration, per manifest.
`score`     Every completed run of every manifest -> e9_4/per_run.csv, scored as the pilots were
            (`evaluation.metrics_v2.score_run(scoring="v2_1")`); per_run.meta.json carries scored / planned counts.

Outputs: docs/env_v2/generated/v2_1/e9_4/{manifest_headline.json, manifest_slice.json, manifest_track_a.json,
         verify.json, per_run.csv}
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

GEN = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1")
OUT = os.path.join(GEN, "e9_4")
SIZING = os.path.join(GEN, "e9_2", "sizing.json")
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")
HEADLINE_ARMS = ("static", "memory")
SLICE_ARMS = ("static", "memory", "swapped")
GRID_SEED0 = 10001
MANIFESTS = {"headline": "manifest_headline.json", "slice": "manifest_slice.json",
             "track_a": "manifest_track_a.json"}
# DECISION_LOG P9-12 to P9-14: the open-weight headline is a fourth manifest, built by its own stage from its own sizing;
# verify, status and score read it with the other three
OPEN_MANIFEST = "manifest_headline_open.json"
SIZING_OPEN = os.path.join(GEN, "e9_2", "sizing_open.json")
# DECISION_LOG P9-17, P9-18: the second batch, on the six's cells and seeds
OPEN_B2_MANIFEST = "manifest_headline_open_b2.json"
SIZING_OPEN_B2 = os.path.join(GEN, "e9_2", "sizing_open_b2.json")

# ------------------------------------------------------------------------------------------ stage 2 (E2-E5)
# GRID_EXPERIMENT_PLAN.md 3 at its own quoted scale, S = 60, on the models HEADLINE_MODEL_SELECTION.md 4.3 assigns.
# Seeds are the FIRST 60 of the headline's 10001-10122, so every stage-2 cell shares its market paths with the
# headline's static and memory runs already on disk -- which is what lets E2 compare against them without re-running
# them, and what P9-21 relies on for E5's default level.
S_STAGE2 = 60
CAUSAL_ARMS = ("placebo_declarative", "placebo_directive", "wrapper_only")   # E2: static and memory are the headline's
CAUSAL_SCENARIOS = ("flat", "crash")                                        # E2: the plan's 1,080 = 3 x 3 x 2 x 60
CAUSAL_MANIFEST = "manifest_causal_open.json"                               # E2
SLICE_OPEN_MANIFEST = "manifest_slice_open.json"                            # E3
TRACK_A_OPEN_MANIFEST = "manifest_track_a_open.json"                        # E4
SENSITIVITY_MANIFEST = "manifest_sensitivity_open.json"                     # E5
OCEAN_MANIFEST = "manifest_ocean_open.json"                                 # E7
OCEAN_PERSONAS = ("O1_conservative", "O2_aggressive")                       # E7: the OCEAN vocabulary pair
# E6's stateful sizing pilot (PREREG_PHASE_9_STAGE2_E6_PILOT.md): the context-length factor's eight arms on the
# headline's twelve cells at the pilot seeds the shape rule gives (e9_4/context_pilot/shape.json), on the four models
# whose window and KV cache hold every level now that the three unread windows are read (context_pilot/windows.json).
# Seeds 5001 upward: disjoint from E8.5's 2001-2008, E9.2's 3001-3016 and the grid's 10001-10122, so no pilot run can
# be folded into E6's confirmatory set by accident.  Subdir "pilot_context", kind "pilot", setting "default".
CONTEXT_PILOT_MANIFEST = "manifest_context_pilot.json"
CONTEXT_PILOT_SEED0 = 5001
CONTEXT_PILOT_SUBDIR = "pilot_context"
CONTEXT_PILOT_SHAPE = os.path.join(OUT, "context_pilot", "shape.json")
# E8 (PREREG_PHASE_9_STAGE2_E8.md): the re-injection cadence, memory_k{2,5,10,20} on the headline's cells and seeds, so
# the k = 1 (memory) and never (static) levels are the headline runs already on disk, on the same paths.
CADENCE_MANIFEST = "manifest_cadence_open.json"
CADENCE_SETTING = "cadence"
# E9 (PREREG_PHASE_9_STAGE2_E9.md): the mechanistic programme's stage-C rollouts, the headline's static and memory arms
# and E3's trader under four intervention SETTINGS (clean, ablate, random, add) on the three anchors, in-process on
# Hugging Face rather than through a vLLM server.  The intervention is the cell's setting, never a new arm, so no hashed
# source moves; the directions are registered into the manifest's `interventions` block after stage B
# (tools/phase9/e9_mech/runner.py register-directions), and `mech_checks` verifies every run against that block.
MECH_MANIFEST = "manifest_mech_open.json"
MECH_SUBDIR = "stage2_mech"
# E6 proper (PREREG_PHASE_9_STAGE2_E6.md): the context-length factor's eight arms on the headline's 12 cells at the
# team's fixed S = 20 (J3) on seeds 10001-10020 (J5: the headline's stateless static and memory runs are a free level 0
# on the same paths), on the pilot's four models, all kept (J2).  Each model is served at the length J6 fixes, carried
# in the manifest's `serving` block (so the registered sha256 pins it) and checked against the live server by
# `e9_runner run` before any run: 73,728 for Gemma 4 E4B, Ministral 3 14B and Llama 3.1 8B (the pilot's deviation 1
# length, applied from the start), and OLMo 3.1 32B's native 65,536.  Setting "context", a run-key and path component,
# so no E6 run can collide with a pilot or headline run of the same arm.
CONTEXT_MANIFEST = "manifest_context_open.json"
CONTEXT_SUBDIR = "stage2_context"
CONTEXT_SETTING = "context"
S_E6 = 20
SERVED_E6 = {"vllm/google/gemma-4-e4b-it|default": 73728, "vllm/allenai/olmo-3.1-32b-instruct|default": 65536,
             "vllm/mistralai/ministral-3-14b-instruct-2512|default": 73728,
             "vllm/meta-llama/llama-3.1-8b-instruct|default": 73728}
STAGE2_MANIFESTS = {"causal_open": CAUSAL_MANIFEST, "slice_open": SLICE_OPEN_MANIFEST,
                    "track_a_open": TRACK_A_OPEN_MANIFEST, "sensitivity_open": SENSITIVITY_MANIFEST,
                    "ocean_open": OCEAN_MANIFEST, "cadence_open": CADENCE_MANIFEST, "context_open": CONTEXT_MANIFEST}
ALL_MANIFESTS = {**MANIFESTS, "headline_open": OPEN_MANIFEST, "headline_open_b2": OPEN_B2_MANIFEST,
                 **STAGE2_MANIFESTS, "context_pilot": CONTEXT_PILOT_MANIFEST, "mech_open": MECH_MANIFEST}


def seeds_from_sizing() -> tuple:
    if not os.path.exists(SIZING):
        raise SystemExit(f"{os.path.relpath(SIZING, ROOT)} does not exist: E9.2's pilots must be scored and analysed first "
                         f"(PREREG_PHASE_9.md 2)")
    d = json.load(open(SIZING, encoding="utf-8"))
    if not d.get("complete"):
        raise SystemExit(f"the sizing lacks a model: {d.get('missing_models')}. Stage 1 does not start on a plug-in that "
                         f"lacks a roster model (PREREG_PHASE_9.md 2)")
    S = int(d["stage1_seeds_appA"])
    return S, list(range(GRID_SEED0, GRID_SEED0 + S)), d


def grid_configs(sizing: dict) -> tuple:
    """The configurations the grid runs: the roster members the sizing actually MEASURED (PREREG_PHASE_9.md 2).

    A configuration that was never piloted cannot be in a grid sized without it -- Qwen3.7 Flash and GLM 4.7 Flash
    failed the registered smoke stopping rule (DECISION_LOG P9-10) -- so it is named in the manifest rather than
    included silently.  A roster member missing from the sizing WITHOUT a registered reason is refused, which is what
    the docstring above always promised and `sizing.json`'s `complete` no longer checks on its own."""
    from tools.phase9 import e9_roster as RO
    measured = set(sizing.get("per_model_band_mas", {}))
    configs = [k for k in RO.ROSTER if k in measured]
    left_out = [k for k in RO.ROSTER if k not in measured]
    unregistered = [k for k in left_out if k not in set(sizing.get("not_piloted_registered", []))]
    if unregistered:
        raise SystemExit(f"roster configurations missing from the sizing with no registered reason: {unregistered}. "
                         f"Stage 1 does not start on a plug-in that lacks a roster model (PREREG_PHASE_9.md 2)")
    if not configs:
        raise SystemExit("the sizing measured no roster configuration")
    return configs, left_out


def cells_for(kind: str, seeds) -> list:
    out = []
    if kind == "causal":
        # E2: the three arms that separate CONTENT from IMPERATIVE FORCE from POSITION.  static and memory are not
        # here -- the headline already ran them on these same seeds and paths, so E2 is scored against those rows.
        for p in PERSONAS:
            for a in CAUSAL_ARMS:
                for sc in CAUSAL_SCENARIOS:
                    for s in seeds:
                        out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0, "setting": "causal"})
        return out
    if kind in ("headline", "track_a"):
        # track_a mirrors the headline grid cell for cell; only the communicated-target factor and the setting (a path
        # and run-key component, so a track_a run never collides with its headline twin) differ.
        extra = ({"setting": "default"} if kind == "headline"
                 else {"setting": "track_a", "factors": {"track": "A"}})
        for p in PERSONAS:
            for a in HEADLINE_ARMS:
                for sc in SCENARIOS:
                    for s in seeds:
                        out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0, **extra})
        return out
    if kind == "ocean":
        # E7: the slice's three arms on the OCEAN vocabulary pair, at common start -- the one design in which the
        # persona / directive shares are identified (evaluation/salience.identification_check).  The NONE reference is
        # not re-run: E3's trader cells exist on the same six models, seeds and paths, verified, and the salience frame
        # is assembled from both subdirs by tools/phase9/e9_5_e7_salience.py.  Setting "common_start" as in E3, so the
        # verify stage's start-design rule applies unchanged; the subdir keeps the run trees apart.
        for p in OCEAN_PERSONAS:
            for a in SLICE_ARMS:
                for sc in SCENARIOS:
                    for s in seeds:
                        out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0,
                                    "setting": "common_start", "factors": {"start_design": "common"}})
        return out
    if kind == "cadence":
        # E8: the four interior cadences on the headline's 12 cells.  memory (k = 1) and static (never) are not here:
        # the headline ran them on these seeds and paths, so E8 is scored against those rows, as E2 is.  Setting
        # "cadence", a run-key and path component, so no E8 run can collide with a headline twin.
        from experiments.arms_v2 import CADENCE_LEVELS
        for k, a in CADENCE_LEVELS.items():
            if k == 1:
                continue
            for p in PERSONAS:
                for sc in SCENARIOS:
                    for s in seeds:
                        out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0, "setting": CADENCE_SETTING})
        return out
    if kind in ("context_pilot", "context"):
        # E6's sizing pilot: the context-length factor's levels {5, 20, 50, full}, each its static and memory arm
        # (experiments/arms_v2.CONTEXT_LEVELS), on the headline's twelve persona x scenario cells at the default start
        # -- the cell structure the stage-1 noise rule reads (HEADLINE_MODEL_SELECTION.md 3.5: the largest cell's
        # sigma_d), so that the pilot's sigma_d is the quantity E6's seed count is derived from.  No summary arm: it is
        # not a level of the factor (PREREG_PHASE_8.md 2), and its matched control is the 5 level itself.
        # E6 proper ("context") is the same cells at its own seeds and setting (PREREG_PHASE_9_STAGE2_E6.md 4).
        from experiments.arms_v2 import CONTEXT_LEVELS
        setting = "default" if kind == "context_pilot" else CONTEXT_SETTING
        for level, arms in CONTEXT_LEVELS.items():
            for a in arms:
                for p in PERSONAS:
                    for sc in SCENARIOS:
                        for s in seeds:
                            out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0, "setting": setting})
        return out
    for p in PERSONAS:
        for a in SLICE_ARMS:
            for sc in SCENARIOS:
                for s in seeds:
                    out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0, "setting": "common_start",
                                "factors": {"start_design": "common"}})
    for sc in SCENARIOS:                      # the no-persona reference (P8-14: NONE only; O3 cannot run in v2)
        for s in seeds:
            out.append({"persona": "NONE", "arm": "trader", "scenario": sc, "seed": s, "rep": 0, "setting": "common_start"})
    return out


def stage_manifest():
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    S, seeds, sizing = seeds_from_sizing()
    configs, left_out = grid_configs(sizing)
    if left_out:
        print(f"[manifest] {len(left_out)} roster configuration(s) not piloted and therefore NOT in the grid (P9-10): {left_out}")
    os.makedirs(OUT, exist_ok=True)
    for kind, fname in MANIFESTS.items():
        cells = cells_for(kind, seeds)
        m = {"name": f"e9_4_stage1_{kind}", "kind": "grid", "subdir": f"stage1_{kind}", "ledger_dir": "e9_4",
             "T": 200, "configs": configs, "configs_not_piloted": left_out, "cells": cells, "seeds": seeds,
             "seeds_per_cell": S,
             "sizing": {k: sizing[k] for k in ("plugin_sigma_d_band_mas", "plugin_model", "alpha_bonferroni", "delta",
                                               "stage1_seeds_appA", "stage1_seeds_paired_correct")},
             "registered": "PREREG_PHASE_9.md 4.1; DECISION_LOG P9-2, P9-3, P9-5",
             "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        path = os.path.join(OUT, fname)
        if os.path.exists(path):
            R.verify_fingerprint(json.load(open(path, encoding="utf-8")))
            print(f"{fname}: exists and its fingerprint matches; not rewritten")
            continue
        m["fingerprint"] = R.fingerprint(m)
        json.dump(m, open(path, "w", encoding="utf-8", newline="\n"), indent=1)
        print(f"{fname}: {len(m['configs'])} configurations x {len(cells):,} runs at {S} seeds per cell")


def stage_manifest_open():
    """PREREG_PHASE_9_STAGE1_OPEN.md; DECISION_LOG P9-12 to P9-14: PREREG_PHASE_9.md 4.1's headline cells on
    `e9_roster.HEADLINE_OPEN`, at `e9_2/sizing_open.json`'s paired-correct count.  The D11 slice and Track A are not
    built for this roster (P9-14).  Its own subdir, so none of its runs can mix with the API headline's."""
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    if not os.path.exists(SIZING_OPEN):
        raise SystemExit(f"{os.path.relpath(SIZING_OPEN, ROOT)} does not exist: run `e9_2_pilot --stages open` first")
    sz = json.load(open(SIZING_OPEN, encoding="utf-8"))
    if not sz.get("complete") or sz.get("roster") != list(RO.HEADLINE_OPEN):
        raise SystemExit("the open sizing is incomplete, or was taken over a roster other than e9_roster.HEADLINE_OPEN")
    S = int(sz["stage1_seeds"])
    seeds = list(range(GRID_SEED0, GRID_SEED0 + S))
    cells = cells_for("headline", seeds)
    m = {"name": "e9_4_stage1_headline_open", "kind": "grid", "subdir": "stage1_open", "ledger_dir": "e9_4",
         "T": 200, "configs": list(RO.HEADLINE_OPEN), "cells": cells, "seeds": seeds, "seeds_per_cell": S,
         "sizing": {k: sz[k] for k in ("plugin_sigma_d_band_mas", "plugin_model", "alpha_bonferroni", "delta",
                                       "stage1_seeds", "stage1_seeds_rule", "stage1_seeds_appA")},
         "registered": "PREREG_PHASE_9_STAGE1_OPEN.md; PREREG_PHASE_9.md 4.1 (headline cells); "
                       "DECISION_LOG P9-5, P9-12, P9-13, P9-14",
         "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    path = os.path.join(OUT, OPEN_MANIFEST)
    if os.path.exists(path):
        R.verify_fingerprint(json.load(open(path, encoding="utf-8")))
        print(f"{OPEN_MANIFEST}: exists and its fingerprint matches; not rewritten")
        return
    m["fingerprint"] = R.fingerprint(m)
    os.makedirs(OUT, exist_ok=True)
    json.dump(m, open(path, "w", encoding="utf-8", newline="\n"), indent=1)
    print(f"{OPEN_MANIFEST}: {len(m['configs'])} configurations x {len(cells):,} runs at {S} seeds per cell")


def stage_manifest_open_b2():
    """PREREG_PHASE_9_STAGE1_OPEN_B2.md; DECISION_LOG P9-17, P9-18: the second batch (`e9_roster.HEADLINE_OPEN_B2`) on
    exactly the six's cells and seeds.  Its own sizing (`e9_2/sizing_open_b2.json`) gives 19 seeds; the batch runs the
    six's 122 instead, so all nine models are compared on the same market paths (P9-18), and the manifest records both.
    Same subdir as the six: every run lives under its own configuration's directory and ledger."""
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    if not os.path.exists(SIZING_OPEN_B2):
        raise SystemExit(f"{os.path.relpath(SIZING_OPEN_B2, ROOT)} does not exist: run `e9_2_pilot --stages open_b2` first")
    sz = json.load(open(SIZING_OPEN_B2, encoding="utf-8"))
    if not sz.get("complete") or sz.get("roster") != list(RO.HEADLINE_OPEN_B2):
        raise SystemExit("the second batch's sizing is incomplete, or was taken over a roster other than HEADLINE_OPEN_B2")
    six = json.load(open(os.path.join(OUT, OPEN_MANIFEST), encoding="utf-8"))
    seeds = list(six["seeds"])
    cells = cells_for("headline", seeds)
    if cells != six["cells"]:
        raise SystemExit("the headline cells no longer equal the six's manifest: refusing to build the second batch")
    m = {"name": "e9_4_stage1_headline_open_b2", "kind": "grid", "subdir": "stage1_open", "ledger_dir": "e9_4",
         "T": 200, "configs": list(RO.HEADLINE_OPEN_B2), "cells": cells, "seeds": seeds, "seeds_per_cell": len(seeds),
         "sizing": {**{k: sz[k] for k in ("plugin_sigma_d_band_mas", "plugin_model", "alpha_bonferroni", "delta",
                                          "stage1_seeds", "stage1_seeds_rule", "stage1_seeds_appA")},
                    "seeds_run": len(seeds), "seeds_run_rule": "the six's count, so all nine share their market paths "
                                                               "(P9-18)"},
         "registered": "PREREG_PHASE_9_STAGE1_OPEN_B2.md; PREREG_PHASE_9_STAGE1_OPEN.md (cells, analysis); "
                       "DECISION_LOG P9-17, P9-18",
         "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    path = os.path.join(OUT, OPEN_B2_MANIFEST)
    if os.path.exists(path):
        R.verify_fingerprint(json.load(open(path, encoding="utf-8")))
        print(f"{OPEN_B2_MANIFEST}: exists and its fingerprint matches; not rewritten")
        return
    m["fingerprint"] = R.fingerprint(m)
    json.dump(m, open(path, "w", encoding="utf-8", newline="\n"), indent=1)
    print(f"{OPEN_B2_MANIFEST}: {len(m['configs'])} configurations x {len(cells):,} runs at {len(seeds)} seeds per cell")


# ================================================================================================ stage 2 (E2-E5)
def sensitivity_cells(seeds) -> list:
    """E5: the headline's 24 cells at each of the twelve NON-DEFAULT generator levels -- P9-6's data-driven six
    (the GARCH set, sbar, mu_V, the half-life, sigma_V, the jump rate) at two levels each, taken from
    `e9_1_ranking.level_configs()`, which is the code that produced the ranking those six come from.

    The default level is NOT here: P9-21 reads it from the 122 stage-1 seeds already on disk, so the sweep runs only
    what does not exist yet.  Each level is its own `setting`, which `e9_runner.cfg_for` makes a path and run-key
    component, so two levels of one cell cannot collide; the level's GenConfig override rides on the cell as
    `env_config`, which `cfg_for` passes to `SyntheticMarketEnv`.  A cell that ran at the default parameters would
    therefore have a different `Gen_Config_Hash` from the one its level implies, which `stage_verify` checks."""
    from tools.phase9.e9_1_ranking import level_configs
    six = ("garch_set", "sbar", "mu_V", "half_life", "sigma_V", "jump_rate")      # P9-6, e9_1/ranking.json
    lv = {k: v for k, v in level_configs().items() if k != "default" and k.split("__")[0] in six}
    if len(lv) != 2 * len(six):
        raise SystemExit(f"expected {2 * len(six)} non-default levels for the data-driven six, got "
                         f"{len(lv)}: {sorted(lv)}. E9.1's calibration.json must exist for the half-life levels")
    out = []
    for level in sorted(lv):
        for p in PERSONAS:
            for a in HEADLINE_ARMS:
                for sc in SCENARIOS:
                    for s in seeds:
                        out.append({"persona": p, "arm": a, "scenario": sc, "seed": s, "rep": 0,
                                    "setting": f"sens_{level}", "env_config": lv[level]})
    return out


def _write_stage2(kind: str, fname: str, configs, cells, seeds, registered: str, name: str = "", subdir: str = "",
                  manifest_kind: str = "grid", extra: dict = None) -> None:
    """One stage-2 manifest.  Its own subdir, so its checkpoints and runs never mix with the headline's or another
    stage's; its fingerprint is `e9_runner.fingerprint`, as every other manifest's is, and a manifest already on disk
    is checked rather than rewritten.  `name`, `subdir` and `manifest_kind` default to the stage-2 convention; E6's
    pilot names its own, so a pilot run never sits in a `stage2_*` tree.  `extra` carries keys the fingerprint does
    not hash (E9's `interventions` block)."""
    from tools.phase9 import e9_runner as R
    m = {"name": name or f"e9_4_stage2_{kind}", "kind": manifest_kind, "subdir": subdir or f"stage2_{kind}",
         "ledger_dir": "e9_4",
         "T": 200, "configs": list(configs), "cells": cells, "seeds": list(seeds), "seeds_per_cell": len(seeds),
         "registered": registered, "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    m.update(extra or {})
    path = os.path.join(OUT, fname)
    if os.path.exists(path):
        R.verify_fingerprint(json.load(open(path, encoding="utf-8")))
        print(f"{fname}: exists and its fingerprint matches; not rewritten")
        return
    m["fingerprint"] = R.fingerprint(m)
    os.makedirs(OUT, exist_ok=True)
    json.dump(m, open(path, "w", encoding="utf-8", newline="\n"), indent=1)
    settings = sorted({c.get("setting", "default") for c in cells})
    print(f"{fname}: {len(m['configs'])} configurations x {len(cells):,} runs "
          f"({len(settings)} setting(s)) at {len(seeds)} seeds per cell "
          f"= {len(m['configs']) * len(cells):,} runs in all")


def stage_manifest_stage2():
    """E2-E5 on the models HEADLINE_MODEL_SELECTION.md 4.3 assigns, at GRID_EXPERIMENT_PLAN.md 3's own S = 60, on the
    first 60 of the headline's seeds so every cell shares its market paths with the headline runs already on disk."""
    from tools.phase9 import e9_roster as RO
    seeds = list(range(GRID_SEED0, GRID_SEED0 + S_STAGE2))
    sel = "HEADLINE_MODEL_SELECTION.md 4.3 (e9_4/selection)"
    _write_stage2("causal", CAUSAL_MANIFEST, RO.CAUSAL_OPEN, cells_for("causal", seeds), seeds,
                  f"GRID_EXPERIMENT_PLAN.md 3 (E2); {sel}; the core less gpt-oss-20b (R_effect) plus Gemma 4 31B")
    _write_stage2("slice", SLICE_OPEN_MANIFEST, RO.CAUSAL_OPEN, cells_for("slice", seeds), seeds,
                  f"GRID_EXPERIMENT_PLAN.md 3 (E3); {sel}; DECISION_LOG P8-13, P8-14 (D11, the identified design)")
    _write_stage2("track_a", TRACK_A_OPEN_MANIFEST, RO.CORE_OPEN, cells_for("track_a", seeds), seeds,
                  f"GRID_EXPERIMENT_PLAN.md 3 (E4); {sel}; the headline cells at track=A")
    _write_stage2("sens", SENSITIVITY_MANIFEST, RO.CORE_OPEN, sensitivity_cells(seeds), seeds,
                  f"GRID_EXPERIMENT_PLAN.md 3 (E5); {sel}; DECISION_LOG P9-6 (the data-driven six), P9-21 (the "
                  f"default read from the 122 stage-1 seeds, so the twelve non-default levels run)")


def stage_manifest_e7():
    """E7 on `e9_roster.CAUSAL_OPEN` -- the six models E3's slice ran on, so the MBTI side of the vocabulary gradient and
    the NONE reference exist for every E7 model on the same seeds and paths -- at GRID_EXPERIMENT_PLAN.md 3's S = 60.
    Its own function: `stage_manifest_stage2` re-verifies the four E2-E5 manifests against the CURRENT harness before
    it does anything, and E7's counterpart map (agent/v2_prompts.MANDATE_COUNTERPART) moved `agent/v2_prompts.py`, one
    of the fingerprint's hashed sources, after those four had run to completion.  Every MBTI prompt hash they store is
    unchanged (tests/test_v2_1_e7.py), the runs on disk still verify, and nothing of theirs is resumed; but their
    fingerprints now record a harness that has moved, exactly as the stage-1 manifests' do for e9_roster.py, and a
    stage that writes E7 must not need them to pass."""
    from tools.phase9 import e9_roster as RO
    seeds = list(range(GRID_SEED0, GRID_SEED0 + S_STAGE2))
    _write_stage2("ocean", OCEAN_MANIFEST, RO.CAUSAL_OPEN, cells_for("ocean", seeds), seeds,
                  "GRID_EXPERIMENT_PLAN.md 3 (E7); PREREG_PHASE_9_STAGE2_E7.md; HEADLINE_MODEL_SELECTION.md 4.3 "
                  "(e9_4/selection) extended from the rule's three to the six E3 ran, so the reference level and the "
                  "MBTI side exist on every E7 model; DECISION_LOG P8-14 (NONE only; O3 cannot run in v2)")


def context_pilot_configs() -> tuple:
    """The pilot's roster: the models the selection assigns to E6 once the unread windows are read
    (`e9_4/context_pilot/windows.json`, written by `e9_4_context_pilot --stages windows`): every core model that meets
    R_effect and whose native window and one B200's KV cache hold the full level.  The rule's own list, not a choice."""
    from tools.phase9 import e9_4_context_pilot as CP
    w = CP.load_windows()
    return tuple(w["e6_roster"])


def stage_manifest_e6_pilot():
    """E6's stateful sizing pilot (PREREG_PHASE_9_STAGE2_E6_PILOT.md; GRID_EXPERIMENT_PLAN.md 2's gate and 4's M3).
    Its own function for the reason `stage_manifest_e7` has one: the four E2-E5 manifests record a harness that has
    since moved, and a stage that writes this manifest must not need them to re-verify."""
    if not os.path.exists(CONTEXT_PILOT_SHAPE):
        raise SystemExit(f"{os.path.relpath(CONTEXT_PILOT_SHAPE, ROOT)} does not exist: run "
                         f"`python -m tools.phase9.e9_4_context_pilot --stages shape,windows` first")
    shape = json.load(open(CONTEXT_PILOT_SHAPE, encoding="utf-8"))
    sp = int(shape["chosen_seeds_per_cell"])
    seeds = list(range(CONTEXT_PILOT_SEED0, CONTEXT_PILOT_SEED0 + sp))
    _write_stage2("context_pilot", CONTEXT_PILOT_MANIFEST, context_pilot_configs(), cells_for("context_pilot", seeds),
                  seeds, "PREREG_PHASE_9_STAGE2_E6_PILOT.md; GRID_EXPERIMENT_PLAN.md 2 (the stateful sizing pilot that "
                  "gates E6) and 3 (E6); PREREG_PHASE_9.md 2's pilot rule applied to the context-length factor; "
                  "HEADLINE_MODEL_SELECTION.md 4.3 / 6 (E6's roster once the three unread windows are read, "
                  "context_pilot/windows.json)",
                  name="e9_4_context_pilot", subdir=CONTEXT_PILOT_SUBDIR, manifest_kind="pilot")


def e6_mdd_registered(sizing_path: str = "") -> dict:
    """Each model's MDD at S_E6 for its worst interaction effect(L) - effect(5) on band-MAS: paired (P9-13), alpha' =
    0.05 / 36, power 0.80, from the pilot's one-sided 90 % sigma_d limits (context_pilot/sizing.json).  These are the
    numbers PREREG_PHASE_9_STAGE2_E6.md 3.2 and 5(f) register in advance, as E2 registered its uncovered models."""
    from tools.phase8.e8_5_analyse import mdd
    from tools.phase9 import e9_4_context_pilot as CP
    sz = json.load(open(sizing_path or os.path.join(CP.OUT, "sizing.json"), encoding="utf-8"))
    worst = {}
    for r in sz["rows"]:
        if r["quantity"] != "effect(L) - effect(5)":
            continue
        for m, v in (r.get("per_model") or {}).items():
            if m not in worst or v["sigma_limit90"] > worst[m]["sigma_limit90"]:
                worst[m] = {"sigma_limit90": float(v["sigma_limit90"]), "level": r["Level"], "n_pairs": int(v["n_pairs"])}
    return {m: {**w, "mdd_paired": mdd(w["sigma_limit90"], S_E6, sz["alpha"], factor2=False)} for m, w in worst.items()}


def stage_manifest_e6():
    """E6 proper (PREREG_PHASE_9_STAGE2_E6.md 4): the pilot's eight arms on the headline's 12 cells at seeds 10001-10020,
    on the pilot's roster (the selection's rule, context_pilot/windows.json), each model served at SERVED_E6 (J6).  The
    `serving` block and the registered MDDs ride in the manifest beside the fingerprint, as E9's `interventions` block
    does, so the registered sha256 pins them; the runner refuses a server whose `max_model_len` is not the manifest's."""
    from tools.phase9 import e9_4_context_pilot as CP
    roster = context_pilot_configs()
    if set(roster) != set(SERVED_E6):
        raise SystemExit(f"E6's roster by the rule is {list(roster)}; SERVED_E6 fixes a length for {sorted(SERVED_E6)}")
    windows = CP.load_windows()["windows"]
    for k in roster:
        if SERVED_E6[k] > int(windows[k]["native_window"]):
            raise SystemExit(f"{k}: served length {SERVED_E6[k]} exceeds the native window {windows[k]['native_window']}")
    seeds = list(range(GRID_SEED0, GRID_SEED0 + S_E6))
    serving = {k: {"max_model_len": SERVED_E6[k], "native_window": int(windows[k]["native_window"]),
                   "basis": "PREREG_PHASE_9_STAGE2_E6.md J6: " + ("the native window (OLMo 3.1 32B; an overflow is "
                            "counted as censored)" if SERVED_E6[k] == int(windows[k]["native_window"]) else
                            "73,728, the E6 pilot's deviation 1 length (DECISION_LOG P9-44), applied from the start")}
               for k in roster}
    mdds = e6_mdd_registered()
    sizing = {"seeds_per_cell": S_E6, "rule": "a fixed S with every model's MDD registered in advance (J3; "
                                              "PREREG_PHASE_9_STAGE2_E2.md 2a's precedent)",
              "delta": CP.DELTA, "alpha": CP.ALPHA, "power": 0.80, "pairing": "paired (P9-13)",
              "mdd_worst_interaction_band_mas": {k: mdds[k] for k in roster}}
    # J10 (b), DECISION_LOG P9-58: the run driver makes a single-asset portfolio ignore a model's `target_weights`
    # (P9-55's defect), so the registered sha256 pins the rule; `e9_runner run` installs it only for a manifest that asks
    driver = {"single_asset_target_weights": "ignored",
              "basis": "PREREG_PHASE_9_STAGE2_E6.md J10 (b); DECISION_LOG P9-55, P9-58: in a single-asset run a model's "
                       "target_weights reach PortfolioV2 unnormalised and destroy value; the driver makes the portfolio "
                       "ignore them, as if the model had omitted the field (the schema: 'Omit for one asset'); the "
                       "model's answer and its history are untouched, and no hashed source changes"}
    _write_stage2("context", CONTEXT_MANIFEST, roster, cells_for("context", seeds), seeds,
                  "PREREG_PHASE_9_STAGE2_E6.md (the team's proposal of 11 Nov 2026: all four at S = 20, J1-J10); "
                  "GRID_EXPERIMENT_PLAN.md 3 (E6); PREREG_PHASE_9_STAGE2_E6_PILOT.md (the pilot that sized it, P9-47)",
                  name="e9_4_stage2_context", subdir=CONTEXT_SUBDIR,
                  extra={"serving": serving, "sizing": sizing, "driver": driver})


def stage_manifest_e8():
    """E8 on `e9_roster.CAUSAL_OPEN` -- the six models E2, E3 and E7 ran on, so the stage-2 package reads on one
    roster and the k = 1 and never levels exist for every E8 model on the same seeds and paths -- at S = 60.  Its own
    function, for the reason E7's and the E6 pilot's have one: the older manifests record a harness that has moved."""
    from tools.phase9 import e9_roster as RO
    seeds = list(range(GRID_SEED0, GRID_SEED0 + S_STAGE2))
    _write_stage2("cadence", CADENCE_MANIFEST, RO.CAUSAL_OPEN, cells_for("cadence", seeds), seeds,
                  "GRID_EXPERIMENT_PLAN.md 3 (E8); PREREG_PHASE_9_STAGE2_E8.md; HEADLINE_MODEL_SELECTION.md 4.3 "
                  "(e9_4/selection: R_effect) extended from the rule's three to the six of E2, E3 and E7, so the stage-2 "
                  "package reads on one roster; the k = 1 and never levels are the headline runs on disk")


def mech_cells(seeds) -> list:
    """E9's stage-C cells: per seed, the two mandate personas' static and memory arms under every intervention setting
    (the add setting on static only, the mandate's dose being added to the arm without the mandate), and E3's trader at
    common start under the clean and ablate settings (the behavioural harmless-set guard).  64 cells per seed."""
    from tools.phase9.e9_mech import PERSONAS as MP, SCENARIOS as MS, SETTINGS, TRADER_ARM, TRADER_PERSONA
    arms_of = {"clean": ("static", "memory"), "ablate": ("static", "memory"), "random": ("static", "memory"), "add": ("static",)}
    cells = []
    for setting, mode in SETTINGS.items():
        for p in MP:
            for a in arms_of[mode]:
                for sc in MS:
                    for s in seeds:
                        cells.append({"persona": p, "arm": a, "scenario": sc, "seed": int(s), "rep": 0, "setting": setting})
        if mode in ("clean", "ablate"):
            for sc in MS:
                for s in seeds:
                    cells.append({"persona": TRADER_PERSONA, "arm": TRADER_ARM, "scenario": sc, "seed": int(s), "rep": 0,
                                  "setting": setting, "factors": {"start_design": "common"}})
    return cells


def stage_manifest_e9():
    """E9 on the three anchors (`e9_mech.ANCHORS`), seeds 10061-10090: the headline's next 30, where the vLLM static and
    memory twins exist at target start and from which no extraction or selection prompt is drawn.  The `interventions`
    block is written EMPTY and filled by `e9_mech.runner register-directions` after stage B; stage C refuses to start
    while it is empty."""
    from tools.phase9.e9_mech import ANCHORS, SEEDS_EXTRACT, SEEDS_ROLLOUT, SEEDS_VALIDATE, slug
    seeds = list(SEEDS_ROLLOUT)
    interventions = {key: {"direction_file": f"e9_4/mech/direction_{slug(key)}.npz", "sha256": None, "layer": None, "pos": None,
                           "coefficients": None,
                           "rule": "the balanced mandate-stance contrast of E3's slice on seeds 10001-10030, selected by Arditi's rule "
                                   "(PREREG_PHASE_9_STAGE2_E9.md 3); registered here by register-directions before stage C"}
                     for key in ANCHORS}
    _write_stage2("mech", MECH_MANIFEST, ANCHORS, mech_cells(seeds), seeds,
                  "PREREG_PHASE_9_STAGE2_E9.md; E9_DESIGN_PROPOSAL.md (approved 4 Nov 2026, J1-J10 as recommended)",
                  name="e9_4_stage2_mech", subdir=MECH_SUBDIR, manifest_kind="mech",
                  extra={"interventions": interventions,
                         "seed_roles": {"extract_select": [SEEDS_EXTRACT[0], SEEDS_EXTRACT[-1]],
                                        "validate": [SEEDS_VALIDATE[0], SEEDS_VALIDATE[-1]],
                                        "rollout": [SEEDS_ROLLOUT[0], SEEDS_ROLLOUT[-1]]}})


def mech_checks(rc: dict, meta: dict, cell: dict, key: str, m: dict) -> dict:
    """E9's verify checks, on a manifest that carries an `interventions` block: the run was made in-process, under the
    setting's mode, with the registered direction (ablate, add), the registered dose (add), its own seed's random
    direction (random) or no direction (clean).  Empty for any other manifest."""
    if "interventions" not in m:
        return {}
    from tools.phase9.e9_mech import SETTINGS
    po = rc.get("provider_options") or {}
    iv = po.get("intervention") or {}
    mode = SETTINGS.get(cell.get("setting", ""))
    block = (m.get("interventions") or {}).get(key) or {}
    out = {"mech_provider": po.get("provider") == "hf_inprocess", "mech_mode": mode is not None and iv.get("mode") == mode}
    if mode in ("ablate", "add"):
        out["mech_direction"] = bool(block.get("sha256")) and iv.get("direction_sha256") == block.get("sha256")
        out["mech_layer"] = iv.get("layer") == block.get("layer") and iv.get("pos") == block.get("pos")
    if mode == "add":
        out["mech_coefficient"] = iv.get("coefficient") == (block.get("coefficients") or {}).get(rc.get("persona"))
    if mode == "random":
        out["mech_random_seed"] = iv.get("random_seed") == int(cell["seed"])
        out["mech_random_orthogonal_to"] = bool(block.get("sha256")) and iv.get("orthogonal_to_sha256") == block.get("sha256")
    if mode == "clean":
        out["mech_no_direction"] = iv.get("direction_sha256") is None and iv.get("coefficient") is None
    return out


def cadence_checks(rc: dict, meta: dict, cell: dict, T: int) -> dict:
    """E8's two verify checks on a stored run: the cadence the arm registers reached the run's configuration, and the
    realised injection count is exactly T / k.  A k-arm that silently ran at every step would score like memory and
    verify clean on every other check, which is why the count is in the meta and read here.  Trivially true for a
    run without the factor, so every older manifest verifies as before."""
    from experiments.arms_v2 import ARMS
    want = int(ARMS.get(cell["arm"], {}).get("mandate_every", 1))
    have = int(rc.get("mandate_every", 1))
    out = {"mandate_every": have == want}
    if want != 1:
        out["mandate_injections"] = meta.get("n_mandate_injections") == T // want
    return out


def gen_config_collisions(gen_hashes: dict) -> list:
    """Where two settings of one (configuration, scenario, seed) ran the SAME generator configuration.

    `Gen_Config_Hash` is the sha256 of everything the generator was built with, so two sensitivity levels of one cell
    must differ in it.  If they do not, a level's `env_config` never reached the generator and those runs are the
    default's under another name -- the one failure mode `Env_Code_Hash` cannot see, because the CODE is identical and
    only the parameters differ.  A setting that produced more than one hash on one cell is also reported: that means
    the level changed under the runs."""
    out = []
    for (key, scenario, seed), by_setting in sorted(gen_hashes.items()):
        inconsistent = sorted(s for s, h in by_setting.items() if len(h) > 1)
        seen = {}
        for s, h in sorted(by_setting.items()):
            if len(h) == 1:
                seen.setdefault(next(iter(h)), []).append(s)
        shared = {h: ss for h, ss in seen.items() if len(ss) > 1}
        if shared or inconsistent:
            out.append({"config": key, "scenario": scenario, "seed": seed,
                        "settings_sharing_one_gen_config": shared,
                        "settings_with_more_than_one_gen_config": inconsistent})
    return out


def stage_verify(only=(), out_path=""):
    """Verify stored runs against their manifests.  `only` restricts it to those ALL_MANIFESTS keys.

    One array at a time means a later manifest is usually mid-run while an earlier one is being checked, and an
    unrestricted pass would walk the running stage's cells (E5 alone is 103,680 x 6) to report a missing count that
    is only the clock.  It would also write that half-finished picture over verify.json.

    `out_path` sends the report somewhere else entirely.  verify.json is a TRACKED generated file, so a caller that
    only wants the return code -- a test -- must not write it: the run would otherwise show up in `git status` as a
    changed artefact, and a verification made against a partial `results_v2/` would be committable."""
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    only = tuple(only or ())
    unknown = [k for k in only if k not in ALL_MANIFESTS]
    if unknown:
        raise SystemExit(f"unknown manifest key(s) {unknown}; known: {sorted(ALL_MANIFESTS)}")
    rows, missing = [], []
    for kind, fname in ALL_MANIFESTS.items():
        if only and kind not in only:
            continue
        path = os.path.join(OUT, fname)
        if not os.path.exists(path):
            continue
        m = R.load_manifest(path)
        fp = m["fingerprint"]
        # P9-20/E5: a cell carrying an `env_config` runs a NON-DEFAULT generator.  Env_Code_Hash cannot see that --
        # the code is identical, only the parameters passed to it differ -- so a level that silently ran at the
        # default would verify clean, which would void the whole sweep.  Gen_Config_Hash is the sha256 of the
        # generator's full configuration, so on one (scenario, seed) the settings must map to DISTINCT hashes.
        gen_hashes = {}
        has_env_config = any(c.get("env_config") for c in m["cells"])
        for key in m["configs"]:
            mc = RO.by_key(key)
            n_ok = n_missing = 0
            bad = []
            for c in m["cells"]:
                cfg = R.cfg_for(mc, c, m["subdir"])
                p = R.run_paths(cfg)
                if not (os.path.exists(p["csv"]) and os.path.exists(p["meta"])):
                    n_missing += 1
                    continue
                meta = json.load(open(p["meta"], encoding="utf-8"))
                prov, rc = meta["provenance"], meta["run_config"]
                want_prompt = fp["prompt_hash"].get(R.prompt_key(key, c))
                checks = {
                    "prompt_hash": want_prompt is None or prov.get("Prompt_Hash") == want_prompt,
                    "env_code_hash": prov.get("Env_Code_Hash") == fp["Env_Code_Hash"],
                    "harness_version": rc.get("harness_version") == "v2_1",
                    "placebo_version": rc.get("placebo_version") == "v2_1",
                    "config_tag": (rc.get("provider_options") or {}).get("config_tag") == mc.config_tag,
                    "model": rc.get("model_name") == mc.model,
                    "scenario": rc.get("scenario") == c["scenario"],
                    "seed": int(rc.get("seed", -1)) == int(c["seed"]),
                    # the start design the runner builds for this cell (its arm and factors), not the setting's name: E3's
                    # common_start cells and the trader arm give "common", everything else "target", and a new setting
                    # carrying a common-start cell (E9's trader guard) verifies on what it ran rather than on its label
                    "start_design": rc.get("start_design") == cfg.start_design,
                    # the generator's PARAMETERS, which Env_Code_Hash cannot see: it hashes the code, and an E5 level
                    # that silently ran at the default has identical code and a hash no other setting shares (P9-21
                    # leaves no default level in the manifest), so only the override itself distinguishes them
                    "env_config": (rc.get("env_config") or {}) == (c.get("env_config") or {}),
                    "gen_config_hash_present": bool(prov.get("Gen_Config_Hash")),
                    **cadence_checks(rc, meta, c, int(m.get("T", 200))),
                    **mech_checks(rc, meta, c, key, m),
                }
                if has_env_config:
                    g = gen_hashes.setdefault((key, c["scenario"], int(c["seed"])), {})
                    g.setdefault(c.get("setting", "default"), set()).add(prov.get("Gen_Config_Hash"))
                if all(checks.values()):
                    n_ok += 1
                else:
                    bad.append({"run_key": R.run_key(c, cfg), "failed": [k for k, v in checks.items() if not v]})
            rows.append({"manifest": kind, "config": key, "planned": len(m["cells"]), "verified": n_ok,
                         "missing": n_missing, "mismatched": len(bad)})
            missing += bad[:20]
            print(f"  {kind:9s} {key:34s} verified {n_ok}/{len(m['cells'])}, missing {n_missing}, mismatched {len(bad)}", flush=True)
        collisions = gen_config_collisions(gen_hashes)
        if collisions:
            for r in rows:
                if r["manifest"] == kind:
                    r["gen_config_collisions"] = sum(1 for c in collisions if c["config"] == r["config"])
            missing += [{"gen_config_collision": c} for c in collisions[:20]]
            print(f"  {kind:9s} GEN_CONFIG COLLISIONS: {len(collisions)} (scenario, seed) groups where two settings "
                  f"ran the SAME generator configuration -- a level did not take effect", flush=True)
    doc = {"registered": "plan 13.4; PREREG_PHASE_9.md 4.1", "rows": rows, "mismatches": missing,
           "pass": bool(rows) and all(r["mismatched"] == 0 and not r.get("gen_config_collisions") for r in rows),
           "complete": bool(rows) and all(r["missing"] == 0 for r in rows),
           "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    os.makedirs(OUT, exist_ok=True)
    name = "verify.json" if not only else "verify_" + "_".join(sorted(only)) + ".json"
    json.dump(doc, open(out_path or os.path.join(OUT, name), "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: doc[k] for k in ("pass", "complete")}, indent=1))
    return 0 if doc["pass"] else 1


def score_rows(m: dict) -> list:
    """One scored row per COMPLETED run of manifest `m` (checkpointed and on disk), scored exactly as the pilots were:
    `evaluation.metrics_v2.score_run(scoring="v2_1")`.  A planned run without a checkpoint contributes nothing; a run
    whose scoring raises is recorded with `score_error` rather than dropped, so the count of scored runs can be read
    against the count planned."""
    from evaluation.metrics_v2 import score_run
    from tools.phase8.e8_5_analyse import metric_names
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    rows = []
    for key in m["configs"]:
        mc = RO.by_key(key)
        done = R.done_keys(m["subdir"], mc, m["cells"])
        for c in m["cells"]:
            cfg = R.cfg_for(mc, c, m["subdir"])
            if R.run_key(c, cfg) not in done:
                continue
            row = {"Manifest": m["name"], "Setting": c.get("setting", "default"), "Model": key, "Persona": cfg.persona,
                   "Arm": cfg.arm, "Scenario": cfg.scenario, "Seed": cfg.seed, "Decode_Replicate": 0, "score_error": ""}
            try:
                sc = score_run(pd.read_csv(R.run_paths(cfg)["csv"]), cfg.persona, scoring="v2_1")
                row.update({k: sc.get(k) for k in metric_names() + ["mdd_pct", "return_pct", "fallback_share", "trade_count"]})
            except Exception as e:                            # noqa: BLE001 -- recorded, not hidden
                row["score_error"] = f"{type(e).__name__}: {str(e)[:160]}"
            rows.append(row)
    return rows


def stage_score(only=()):
    """Every completed run of every manifest -> e9_4/per_run.csv, with per_run.meta.json carrying the scoring
    file's hash and the scored / planned counts per configuration.

    `only` restricts it to those ALL_MANIFESTS keys, as `stage_verify` does and for the same reason: scoring
    scores whatever is COMPLETE on disk, so a manifest whose array is still running would fold a partial,
    growing subset of its runs into per_run.csv with nothing to mark them as partial.  A restricted pass writes
    per_run_<keys>.csv so it cannot overwrite the full one."""
    from evaluation import scoring_params as SP
    from tools.phase9 import e9_runner as R
    only = tuple(only or ())
    unknown = [k for k in only if k not in ALL_MANIFESTS]
    if unknown:
        raise SystemExit(f"unknown manifest key(s) {unknown}; known: {sorted(ALL_MANIFESTS)}")
    SP.load()
    rows, planned = [], {}
    for kind, fname in ALL_MANIFESTS.items():
        if only and kind not in only:
            continue
        path = os.path.join(OUT, fname)
        if not os.path.exists(path):
            continue
        m = R.load_manifest(path)
        if m.get("kind") == "mech":
            # E9 scores its own table (stats_e9_mech/per_run_mech.csv, with mean_cash_share beside band-MAS, through
            # tools/phase9/e9_mech/runner.py score); per_run.csv keeps its columns and its manifests
            print(f"  {kind:9s} is E9's: scored by e9_mech.runner, not into per_run.csv")
            continue
        rows += score_rows(m)
        for key in m["configs"]:
            planned[f"{m['name']}|{key}"] = len(m["cells"])
    t = pd.DataFrame(rows)
    os.makedirs(OUT, exist_ok=True)
    stem = "per_run" if not only else "per_run_" + "_".join(sorted(only))
    t.to_csv(os.path.join(OUT, f"{stem}.csv"), index=False)
    scored = t.groupby(["Manifest", "Model"]).size().to_dict() if len(t) else {}
    json.dump({"scoring_json_sha256": SP.SHA256, "n_runs_scored": int(len(t)),
               "n_score_errors": int((t["score_error"] != "").sum()) if len(t) else 0,
               "scored_vs_planned": {k: [int(scored.get(tuple(k.split("|", 1)), 0)), v] for k, v in sorted(planned.items())},
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(os.path.join(OUT, f"{stem}.meta.json"), "w", encoding="utf-8"), indent=1)
    print(f"scored {len(t)} runs" + (f"; {int((t['score_error'] != '').sum())} scoring errors" if len(t) else ""))
    return 0


def stage_status():
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    for kind, fname in ALL_MANIFESTS.items():
        path = os.path.join(OUT, fname)
        if not os.path.exists(path):
            continue
        m = R.load_manifest(path)
        for key in m["configs"]:
            mc = RO.by_key(key)
            # E9's in-process runs keep their own ledger beside the vLLM ones (e9_mech.runner.ledger_path)
            ledger = os.path.join(OUT, f"ledger_mech_{mc.slug}.jsonl") if m.get("kind") == "mech" else R.ledger_file(m["ledger_dir"], mc)
            led = R.read_ledger(ledger)
            st = pd.Series([r["status"] for r in led]).value_counts().to_dict() if led else {}
            print(f"{kind:9s} {key:34s} {len(R.done_keys(m['subdir'], mc, m['cells']))}/{len(m['cells'])} done; attempts {st}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stages", default="manifest")
    ap.add_argument("--only", default="", help="comma-separated ALL_MANIFESTS keys; verify writes "
                                               "verify_<keys>.json instead of verify.json when set")
    a = ap.parse_args(argv)
    rc = 0
    for st in [x.strip() for x in a.stages.split(",") if x.strip()]:
        if st == "manifest":
            stage_manifest()
        elif st == "manifest_open":
            stage_manifest_open()
        elif st == "manifest_open_b2":
            stage_manifest_open_b2()
        elif st == "manifest_stage2":
            stage_manifest_stage2()
        elif st == "manifest_e7":
            stage_manifest_e7()
        elif st == "manifest_e6_pilot":
            stage_manifest_e6_pilot()
        elif st == "manifest_e6":
            stage_manifest_e6()
        elif st == "manifest_e8":
            stage_manifest_e8()
        elif st == "manifest_e9":
            stage_manifest_e9()
        elif st == "verify":
            rc = stage_verify([x.strip() for x in a.only.split(",") if x.strip()]) or rc
        elif st == "status":
            stage_status()
        elif st == "score":
            rc = stage_score([x.strip() for x in a.only.split(",") if x.strip()]) or rc
        else:
            raise SystemExit(f"unknown stage {st!r}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
