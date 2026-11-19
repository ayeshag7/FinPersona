"""DECISION_LOG P9-58 (3): every registered read that admits Gemma 4 E4B or Llama 3.1 8B, read twice more and
reported beside its verdict.

    python -m tools.phase9.e9_5_defect_reread --stage run [--experiments E1 E2 E3 E4 E5 E7 E8 E9]
           [--variants registered clean unflagged] [--work DIR] [--jobs N]
    python -m tools.phase9.e9_5_defect_reread --stage tables [--work DIR]
    python -m tools.phase9.e9_5_defect_reread --stage e6pilot

The variants
    registered  the record as registered, re-run through this driver.  The tables stage refuses to write unless it
                reproduces every committed verdict and claim: otherwise the driver is not reading what the analyser
                read, and the other two variants mean nothing.
    clean       without Gemma 4 E4B and Llama 3.1 8B: the clean check.
    unflagged   without the runs `diag_value_conservation` flagged.  Descriptive only: which runs are flagged depends
                on the arm, the persona, the cadence and the level, so dropping them selects on the outcome each
                experiment manipulates.  The 7 strict-only runs stay in, as P9-58 counts them.

How.  Each analyser reads `per_run.csv` from its module's `E94` and writes into its `OUT`.  The driver points both at
a work directory holding the variant's `per_run.csv` and calls the analyser's own `main()` in a fresh process, so no
read is re-implemented here.  Two inputs come from per-step series that the per-run table does not carry:
    E8's `steps_summary.csv` is rebuilt from `steps_runs.csv` (one row per run) with `e9_5_e8_steps.aggregate`, after
        the same filter; the registered variant's rebuild must equal the committed file.
    E7's `salience_summary.json` was built on the cluster from the run trees.  The clean variant drops the two
        models' entries.  The unflagged variant reads `salience_summary_unflagged.json`, the two models' OCEAN and
        MBTI-pair frames rebuilt on the cluster without their flagged runs (`e9_5_e7_salience --flagged`), beside the
        other four models' registered entries, which carry no flagged run.  Without that file it gets none, so the
        predictions that read it come out `unevaluated` there, never computed with the registered salience standing in.
    E3's `steps_summary.json` and `steps_runs.csv` (`e9_5_e3_steps.py`, P9-63) carry the two models' shares and gate
        computed a second time on the cluster without their flagged runs, and every run's flag.  The clean variant drops
        the two models; the unflagged variant takes their second computation and drops the flagged runs from the
        per-run table.  Without the committed files E3's P1, P2 and P4 are `unevaluated` in every variant.
E6 (P9-66) reads its own scored table, `per_run_context_open.csv`, and the cluster's readability table
`stats_e6_context/per_run_context.csv`; both are filtered per variant and passed to its `stage_analyse`.  E6 ran with
J10's guard, and its own scan (`diag_conservation/scan_e6/summary.json`) flags none of its runs, so its unflagged
variant is the registered read; the stage refuses it if that scan ever counts a flagged run.
E1, the headline (P9-64), reads `per_run.csv` like E2-E8; its static arm's cash share comes from the record's
`selection/per_run.csv`, joined on the run, so each variant reads the cash share of exactly the runs it holds.
The tables stage replaces the rows of the experiments it is given and keeps every other experiment's rows.
The E6 pilot's P2 (`PREREG_PHASE_9_STAGE2_E6_PILOT.md` 4; P9-47) is not in `per_run.csv`: `--stage e6pilot` recomputes
its ratios from the pilot's scored table and the headline's, through the pilot's own `sigma_table`, in the three
variants, and writes `e6_pilot_p2.csv` beside the tables.  The registered variant must give the committed ratios back.
E9 reads `stats_e9_mech/per_run_mech.csv` and the committed `mech/` files, with its paths passed to its `main()`.
Llama 3.1 8B is one of its anchors, so the clean variant reads Phi-4 and Gemma 4 31B; the unflagged variant drops the
flagged stage-C runs and the flagged vLLM twins, which are headline runs.  P0, P1 and P3 read `mech/` files, not the
table, and carry a note saying what a variant can and cannot change in them (`NOTES`).
"""
from __future__ import annotations

import argparse
import contextlib
import glob
import hashlib
import importlib
import json
import os
import shutil
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
# P9-58's scan repeated on 15 Nov, after E9's stage C had finished: row for row P9-58's `flagged_runs.csv` outside
# E9, and E9's stage C complete (131 flagged runs where P9-58 saw 67 of a stage still running)
FLAGGED = os.path.join(E94, "diag_conservation", "scan_1115", "flagged_runs.csv")
TABLES = os.path.join(E94, "defect_reread")
WORK = os.path.join(tempfile.gettempdir(), "finpersona_defect_reread")

E4B = "vllm/google/gemma-4-e4b-it|default"
LLAMA8B = "vllm/meta-llama/llama-3.1-8b-instruct|default"
TWO = (E4B, LLAMA8B)
# the analysers name a model's tables with its key slugged ('/', '|', '.' -> '_')
TWO_SLUGS = tuple(m.replace("/", "_").replace("|", "_").replace(".", "_") for m in TWO)
VARIANTS = ("registered", "clean", "unflagged")

EXPERIMENTS = {
    "E1": {"module": "tools.phase9.e9_5_e1_analyse", "out": "stats_e1_headline"},
    "E2": {"module": "tools.phase9.e9_5_e2_analyse", "out": "stats_e2_causal"},
    "E3": {"module": "tools.phase9.e9_5_e3_analyse", "out": "stats_e3_slice"},
    "E4": {"module": "tools.phase9.e9_5_e4_analyse", "out": "stats_e4_track_a"},
    "E5": {"module": "tools.phase9.e9_5_e5_analyse", "out": "stats_e5_sensitivity"},
    # E6 reads its own two tables, passed to `stage_analyse` (run_one)
    "E6": {"module": "tools.phase9.e9_5_e6_analyse", "out": "stats_e6_context"},
    "E7": {"module": "tools.phase9.e9_5_e7_analyse", "out": "stats_e7_ocean"},
    "E8": {"module": "tools.phase9.e9_5_e8_analyse", "out": "stats_e8_cadence"},
    # E9 reads its own table, `per_run_mech.csv`, and takes its paths as arguments
    "E9": {"module": "tools.phase9.e9_5_e9_analyse", "out": "stats_e9_mech"},
}
E9_TABLE = "per_run_mech.csv"
E6_TABLE, E6_CONTEXT = "per_run_context_open.csv", "per_run_context.csv"
E6_SCAN = os.path.join(E94, "diag_conservation", "scan_e6", "summary.json")
E9_KEY = ["Setting", "Model", "Persona", "Arm", "Scenario", "Seed", "Decode_Replicate"]
E9_TWIN_SOURCES = ("headline", "headline (B2)")   # E9's vLLM twins are the headline's runs (Setting vllm_default)

# diag_value_conservation's experiment label -> the manifest the per-run table files the same runs under
SCAN_MANIFEST = {"headline": "e9_4_stage1_headline_open", "headline (B2)": "e9_4_stage1_headline_open_b2",
                 "E2": "e9_4_stage2_causal", "E3": "e9_4_stage2_slice", "E4": "e9_4_stage2_track_a",
                 "E5": "e9_4_stage2_sens", "E7": "e9_4_stage2_ocean", "E8": "e9_4_stage2_cadence"}
RUN_KEY = ["Manifest", "Setting", "Model", "Persona", "Arm", "Scenario", "Seed", "Decode_Replicate"]
STEP_KEY = ["Model", "Persona", "Scenario_Cell", "arm", "Seed"]
CLAIM_KEY = ["family", "question", "tier", "contrast", "Model", "Level", "Persona", "Scenario_Cell", "metric"]
# predictions whose input a variant cannot change, or cannot rebuild here, and why: printed beside them
FIVE_OF_SIX = ("clean variant: the bar counts five of the six models and four remain, so it fails as written "
               "whatever they show; the evidence says how many of the four meet it")
FOUR_OF_SIX = ("clean variant: the bar counts four of the six models and four remain, so it holds only if every one "
               "of them meets it")
NOT_IN_CLEAN = "clean variant: the model is not in it, so the prediction is unevaluated there"
E3_STEPS = ("unflagged variant: Gemma 4 E4B's and Llama 3.1 8B's shares and gate were computed a second time on the "
            "cluster without their flagged runs (e9_5_e3_steps.py)")
NOTES = {
    "E1": {"P2": "clean variant: one of the six (Gemma 4 E4B) is not in it, so the bar of five holds only if all five "
                 "that remain meet it",
           "P3": NOT_IN_CLEAN, "P3b": NOT_IN_CLEAN, "P1 Gemma 4 E4B INTJ": NOT_IN_CLEAN,
           **{f"P1b Llama 3.1 8B {p}": NOT_IN_CLEAN for p in ("ENTJ", "INTJ", "ISFJ")}},
    "E3": {"P1": FIVE_OF_SIX + "; " + E3_STEPS, "P2": FOUR_OF_SIX, "P3": FIVE_OF_SIX, "P4": FOUR_OF_SIX + "; " + E3_STEPS},
    "E5": {"P1": "unflagged variant: R5 needs every model's paired difference on every seed, so a row whose level "
                 "lost a flagged run reads 'robust (sign only; criteria ii/iii not computable)', which P1 does not "
                 "count: the variant cannot be read against P1's bar (DECISION_LOG P9-62 gives the rows' verdicts)",
           "P4": FIVE_OF_SIX},
    "E7": {p: "unflagged variant: reads salience_summary_unflagged.json, Gemma 4 E4B's and Llama 3.1 8B's OCEAN and "
                 "MBTI-pair frames rebuilt on the cluster without their flagged runs (the other four carry none); "
                 "unevaluated without it" for p in ("P1", "P5")},
    "E6": {p: "unflagged variant: E6 ran with J10's guard and its own scan flags none of its 7,680 runs, so it is the "
                 "registered read; clean variant: Gemma 4 E4B and Llama 3.1 8B are not in it"
           for p in ("P1", "P2", "P3")},
    "E9": {"P0": "cost per anchor, from its servers' busy hours: the flagged runs' share cannot be taken out, so the "
                 "unflagged variant repeats the registered figure",
           "P1": "Llama 3.1 8B's known-answer test on refusal prompts (G0), not a trading run, so the defect cannot "
                 "reach it; it is read from `mech/` in every variant, the clean one included",
           "P3": "stage B's validation, from which the replay check (G4) had already excluded every flagged run "
                 "(P9-58: 96 of Llama 3.1 8B's 1,080), so the unflagged variant repeats it"},
}


# ---------------------------------------------------------------------------------------------------- the filters
def flagged_keys(flagged: pd.DataFrame) -> pd.DataFrame:
    """The scan's flagged runs, keyed as the per-run table keys them.  Strict-only runs are not flagged (P9-58)."""
    f = flagged[(flagged["flag"] == "flagged") & flagged["experiment"].isin(SCAN_MANIFEST)].copy()
    f["Manifest"] = f["experiment"].map(SCAN_MANIFEST)
    f["Setting"] = f["setting"].fillna("").replace("", "default")
    f["Model"] = f["Model"] + "|default"
    f["Decode_Replicate"] = f["run"].str.extract(r"__rep(\d+)$")[0].astype(int)
    f["Scenario_Cell"] = f["run"].str.split("__").str[3]
    return f


def drop_flagged(per_run: pd.DataFrame, keys: pd.DataFrame) -> pd.DataFrame:
    """The per-run table without the flagged runs; every flagged run must match exactly one row."""
    k = keys[RUN_KEY].drop_duplicates()
    hit = per_run[RUN_KEY].merge(k.assign(_flag=1), on=RUN_KEY, how="left")["_flag"].notna().values
    if int(hit.sum()) != len(k):
        raise SystemExit(f"{len(k)} flagged runs but {int(hit.sum())} per-run rows match them")
    return per_run[~hit].reset_index(drop=True)


def e9_flagged_keys(flagged: pd.DataFrame) -> pd.DataFrame:
    """The flagged runs E9's table can hold, keyed as it keys them: the stage-C runs under their own setting, and the
    headline's runs under `vllm_default`, the setting E9 files its vLLM twins under."""
    f = flagged[(flagged["flag"] == "flagged") & flagged["experiment"].isin(("E9 stage C",) + E9_TWIN_SOURCES)]
    return pd.DataFrame({
        "Setting": np.where(f["experiment"] == "E9 stage C", f["setting"], "vllm_default"),
        "Model": f["Model"] + "|default", "Persona": f["Persona"], "Arm": f["Arm"], "Scenario": f["Scenario"],
        "Seed": f["Seed"].astype(int), "Decode_Replicate": f["run"].str.extract(r"__rep(\d+)$")[0].astype(int),
    }).reset_index(drop=True)


def e9_variant(table: pd.DataFrame, variant: str, keys: pd.DataFrame) -> pd.DataFrame:
    """E9's table for a variant.  Unflagged: every flagged stage-C run must match one row; of the headline's flagged
    runs, those inside the twins' frame (anchor, persona, arm, seed) must, and the rest are not E9's."""
    if variant == "registered":
        return table
    if variant == "clean":
        return table[~table["Model"].isin(TWO)].reset_index(drop=True)
    if table.duplicated(E9_KEY).any():
        raise SystemExit(f"{E9_TABLE}: a run key appears twice")
    twins = table[table["Setting"] == "vllm_default"]
    is_twin = (keys["Setting"] == "vllm_default").values
    inside = np.logical_and.reduce([keys[c].isin(set(twins[c].unique())) for c in ("Model", "Persona", "Arm", "Seed")])
    want = keys[~is_twin | inside].drop_duplicates()
    hit = table[E9_KEY].merge(want.assign(_flag=1), on=E9_KEY, how="left")["_flag"].notna().values
    if int(hit.sum()) != len(want):
        raise SystemExit(f"{len(want)} flagged runs in E9's frame but {int(hit.sum())} rows of {E9_TABLE} match them")
    return table[~hit].reset_index(drop=True)


def e6_variant(table: pd.DataFrame, variant: str, scan_path: str = None) -> pd.DataFrame:
    """E6's tables under the variant.  Unflagged is the registered read only while E6's own scan flags nothing."""
    if variant == "registered":
        return table
    if variant == "clean":
        return table[~table["Model"].isin(TWO)].reset_index(drop=True)
    scan = json.load(open(scan_path or E6_SCAN, encoding="utf-8"))
    if int(scan.get("n_bad_runs", -1)) != 0:
        raise SystemExit(f"E6's own scan counts {scan.get('n_bad_runs')} flagged runs: the unflagged variant needs them")
    return table


def variant_frame(per_run: pd.DataFrame, variant: str, keys: pd.DataFrame) -> pd.DataFrame:
    if variant == "registered":
        return per_run
    if variant == "clean":
        return per_run[~per_run["Model"].isin(TWO)].reset_index(drop=True)
    if variant == "unflagged":
        return drop_flagged(per_run, keys)
    raise ValueError(variant)


def variant_steps(steps_runs: pd.DataFrame, variant: str, keys: pd.DataFrame) -> pd.DataFrame:
    """E8's per-run step readings under the variant: its cadence arms are E8's runs, its static and memory arms the
    headline's (`e9_5_e8_steps.collect`)."""
    if variant == "registered":
        return steps_runs
    if variant == "clean":
        return steps_runs[~steps_runs["Model"].isin(TWO)].reset_index(drop=True)
    if steps_runs.duplicated(STEP_KEY).any():
        raise SystemExit("steps_runs.csv is not one row per run")
    k = keys[keys["experiment"].isin(("E8", "headline", "headline (B2)"))].rename(columns={"Arm": "arm"})
    # inside E8's frame on every dimension but the cell, so a cell spelled differently is refused, not skipped
    inside = np.logical_and.reduce([k[c].isin(set(steps_runs[c].unique())) for c in ("Model", "Persona", "arm", "Seed")])
    k = k[inside][STEP_KEY].drop_duplicates()
    hit = steps_runs[STEP_KEY].merge(k.assign(_flag=1), on=STEP_KEY, how="left")["_flag"].notna().values
    if int(hit.sum()) != len(k):
        raise SystemExit(f"{len(k)} flagged E8/headline runs in E8's frame but {int(hit.sum())} step rows match them")
    return steps_runs[~hit].reset_index(drop=True)


def variant_e3_steps(summary: dict, runs: pd.DataFrame, variant: str):
    """E3's per-step files under the variant (P9-63): clean drops the two models; unflagged takes each model's second
    computation without its flagged runs and drops those runs from the per-run table.  A model with flagged runs and
    no second computation is refused, never read off its registered shares."""
    if variant == "registered":
        return summary, runs
    s = json.loads(json.dumps(summary))
    if variant == "clean":
        s["models"] = {m: v for m, v in (s.get("models") or {}).items() if m not in TWO}
        return s, runs[~runs["Model"].isin(TWO)].reset_index(drop=True)
    for m, v in (s.get("models") or {}).items():
        if int(v.get("n_flagged") or 0):
            if "unflagged" not in v:
                raise SystemExit(f"E3 steps: {m} has {v['n_flagged']} flagged runs and no computation without them")
            v["shares"], v["gate"] = v["unflagged"]["shares"], v["unflagged"]["gate"]
    flag = runs["flagged"].astype(str).str.lower().isin(("true", "1", "1.0"))
    return s, runs[~flag].reset_index(drop=True)


def variant_salience(sal: dict, variant: str, unflagged: dict = None, flagged: pd.DataFrame = None):
    """E7's salience summary under the variant.  Unflagged: the models rebuilt without their flagged runs replace their
    registered entries; every model left as registered must carry no flagged E7 or E3 run, or the variant is refused."""
    if variant == "registered":
        return sal
    if variant == "clean":
        s = json.loads(json.dumps(sal))
        s["models"] = {m: v for m, v in (s.get("models") or {}).items() if m not in TWO}
        s["assembled_from_parts"] = [p for p in s.get("assembled_from_parts", []) if p.get("model") not in TWO]
        return s
    if unflagged is None:
        return None                                 # the rebuild is made on the cluster, from the run trees
    s = json.loads(json.dumps(sal))
    rebuilt = unflagged.get("models") or {}
    if flagged is not None:
        f = flagged[(flagged["flag"] == "flagged") & flagged["experiment"].isin(("E7", "E3"))]
        hit = sorted({m + "|default" for m in f["Model"]} & set(s.get("models") or {}) - set(rebuilt))
        if hit:
            raise SystemExit(f"E7 salience: {hit} carry flagged runs and no rebuild without them")
    for m, v in rebuilt.items():
        if "skipped" in v:
            raise SystemExit(f"E7 salience: the rebuild of {m} was skipped ({v['skipped']})")
        s["models"][m] = v
    s["variant"] = "unflagged"
    return s


# ---------------------------------------------------------------------------------------------------- the E6 pilot
PILOT_MANIFEST = "e9_4_context_pilot"
PILOT_KEY = ["Model", "Persona", "Arm", "Scenario", "Seed"]
PILOT_BAR = 2.0                                   # the pilot's P2: max(r, 1/r) <= 2


def _drop_flagged_runs(df: pd.DataFrame, flagged: pd.DataFrame, labels) -> pd.DataFrame:
    """`df` without the scan's flagged runs of the given experiment labels; every one of them inside `df`'s models
    must match exactly one row."""
    f = flagged[(flagged["flag"] == "flagged") & flagged["experiment"].isin(labels)]
    f = f.assign(Model=f["Model"] + "|default")[PILOT_KEY].drop_duplicates()
    f = f[f["Model"].isin(set(df["Model"]))]
    hit = df[PILOT_KEY].merge(f.assign(_f=1), on=PILOT_KEY, how="left")["_f"].notna().to_numpy()
    if int(hit.sum()) != len(f):
        raise SystemExit(f"{len(f)} flagged runs of {labels} but {int(hit.sum())} rows match them")
    return df[~hit].reset_index(drop=True)


def e6_pilot_ratios(pilot: pd.DataFrame, head: pd.DataFrame) -> pd.DataFrame:
    """The pilot's P2 per model: level-5 stateful sigma_d of memory - static on band-MAS (`e9_4_context_pilot.sigma_table`)
    against the stateless sigma_d, the RMS over the headline's 12 cells of the seed-level differences' sd
    (`e9_4_select.noise_table`'s `sigma_rms_bm`), and the factor max(r, 1/r)."""
    from tools.phase9 import e9_4_context_pilot as CP
    from tools.stats_v2 import seed_level_pairs
    sig = CP.sigma_table(CP.frame(pilot), ["band_mas"])
    s5 = sig[sig["Level"] == "5"].set_index("Model")
    pairs = seed_level_pairs(head, "band_mas", "memory", "static")
    sd = pairs.groupby(["Model", "Persona", "Scenario_Cell"])["d"].std(ddof=1)
    rms = np.sqrt((sd ** 2).groupby(level="Model").mean())
    out = pd.DataFrame({"sigma_level5": s5["sigma"], "n_pairs_level5": s5["n_pairs"],
                        "sigma_stateless_rms": rms.reindex(s5.index),
                        "n_pairs_stateless": pairs.groupby("Model").size().reindex(s5.index)})
    out["ratio"] = out["sigma_level5"] / out["sigma_stateless_rms"]
    out["factor"] = np.maximum(out["ratio"], 1 / out["ratio"])
    out["within_bar"] = out["factor"] <= PILOT_BAR
    return out.reset_index()


def stage_e6pilot(out_dir: str = TABLES) -> pd.DataFrame:
    """P2 of the E6 pilot in the three variants; the registered one must equal the committed `summary.json`'s rows."""
    pilot = pd.read_csv(os.path.join(E94, "per_run_context_pilot.csv"))
    pilot = pilot[pilot["Manifest"] == PILOT_MANIFEST]
    pr = pd.read_csv(os.path.join(E94, "per_run.csv"))
    head = pr[pr["Manifest"].isin(SCAN_MANIFEST[k] for k in ("headline", "headline (B2)"))]
    head = head[head["Model"].isin(set(pilot["Model"]))]
    flagged = pd.read_csv(FLAGGED)
    rows = []
    for v in VARIANTS:
        if v == "registered":
            p, h = pilot, head
        elif v == "clean":
            p, h = pilot[~pilot["Model"].isin(TWO)], head[~head["Model"].isin(TWO)]
        else:
            p = _drop_flagged_runs(pilot, flagged, ("E6 pilot",))
            h = _drop_flagged_runs(head, flagged, ("headline", "headline (B2)"))
        r = e6_pilot_ratios(p, h)
        r.insert(0, "variant", v)
        r["p2_verdict_in_variant"] = "holds" if bool(r["within_bar"].all()) else "fails"
        rows.append(r)
    t = pd.concat(rows, ignore_index=True)
    committed = json.load(open(os.path.join(E94, "context_pilot", "summary.json"), encoding="utf-8"))
    p2 = {r["Model"]: r["ratio"] for p in committed["predictions"] if p["id"] == "P2" for r in p["rows"]}
    reg = t[t["variant"] == "registered"].set_index("Model")["ratio"]
    # the committed ratios read `selection/noise_seeds.csv`, whose RMS is written to 6 significant figures
    if set(p2) != set(reg.index) or any(abs(reg[m] - p2[m]) > 1e-5 * abs(p2[m]) for m in p2):
        raise SystemExit(f"the registered variant does not give the committed P2 ratios back: {dict(reg)} against {p2}")
    os.makedirs(out_dir, exist_ok=True)
    t.to_csv(os.path.join(out_dir, "e6_pilot_p2.csv"), index=False, lineterminator="\n")
    print(t[["variant", "Model", "n_pairs_level5", "sigma_level5", "sigma_stateless_rms", "factor", "within_bar",
             "p2_verdict_in_variant"]].round(4).to_string(index=False))
    return t


# ---------------------------------------------------------------------------------------------------- the run stage
def prepare(work: str, variants: List[str], experiments: List[str]) -> None:
    per_run = pd.read_csv(os.path.join(E94, "per_run.csv"))
    flagged = pd.read_csv(FLAGGED)
    keys, e9_keys = flagged_keys(flagged), e9_flagged_keys(flagged)
    for v in variants:
        vdir = os.path.join(work, v)
        os.makedirs(vdir, exist_ok=True)
        for e in experiments:                       # only the experiments about to run start from nothing
            if os.path.isdir(os.path.join(vdir, EXPERIMENTS[e]["out"])):
                shutil.rmtree(os.path.join(vdir, EXPERIMENTS[e]["out"]))
        frame = variant_frame(per_run, v, keys)
        p = os.path.join(vdir, "per_run.csv")
        # the variant's table is a pure function of the record, so one already written is kept: an analyser of an
        # earlier invocation may still be reading it
        if not (os.path.exists(p) and sum(1 for _ in open(p, encoding="utf-8")) - 1 == len(frame)):
            frame.to_csv(p, index=False)
        if "E8" in experiments:
            from tools.phase9.e9_5_e8_steps import aggregate
            out = os.path.join(vdir, EXPERIMENTS["E8"]["out"])
            os.makedirs(out, exist_ok=True)
            runs = variant_steps(pd.read_csv(os.path.join(E94, EXPERIMENTS["E8"]["out"], "steps_runs.csv")), v, keys)
            runs.to_csv(os.path.join(out, "steps_runs.csv"), index=False, lineterminator="\n")
            aggregate(runs).to_csv(os.path.join(out, "steps_summary.csv"), index=False, lineterminator="\n")
        if "E7" in experiments:
            out = os.path.join(vdir, EXPERIMENTS["E7"]["out"])
            os.makedirs(out, exist_ok=True)
            src = os.path.join(E94, EXPERIMENTS["E7"]["out"])
            unf = os.path.join(src, "salience_summary_unflagged.json")
            sal = variant_salience(json.load(open(os.path.join(src, "salience_summary.json"), encoding="utf-8")), v,
                                   json.load(open(unf, encoding="utf-8")) if os.path.exists(unf) else None, flagged)
            if sal is not None:
                json.dump(sal, open(os.path.join(out, "salience_summary.json"), "w", encoding="utf-8"), indent=1)
        if "E3" in experiments:
            src = os.path.join(E94, EXPERIMENTS["E3"]["out"])
            if os.path.exists(os.path.join(src, "steps_summary.json")) and os.path.exists(os.path.join(src, "steps_runs.csv")):
                out = os.path.join(vdir, EXPERIMENTS["E3"]["out"])
                os.makedirs(out, exist_ok=True)
                st, sr = variant_e3_steps(json.load(open(os.path.join(src, "steps_summary.json"), encoding="utf-8")),
                                          pd.read_csv(os.path.join(src, "steps_runs.csv")), v)
                json.dump(st, open(os.path.join(out, "steps_summary.json"), "w", encoding="utf-8"), indent=1)
                sr.to_csv(os.path.join(out, "steps_runs.csv"), index=False, lineterminator="\n")
        if "E6" in experiments:
            out = os.path.join(vdir, EXPERIMENTS["E6"]["out"])
            os.makedirs(out, exist_ok=True)
            for src, dst in ((os.path.join(E94, E6_TABLE), os.path.join(vdir, E6_TABLE)),
                             (os.path.join(E94, EXPERIMENTS["E6"]["out"], E6_CONTEXT), os.path.join(out, E6_CONTEXT))):
                t = e6_variant(pd.read_csv(src, dtype={"Level": str} if src.endswith(E6_CONTEXT) else None), v)
                t.to_csv(dst, index=False, lineterminator="\n")
        if "E9" in experiments:
            out = os.path.join(vdir, EXPERIMENTS["E9"]["out"])
            os.makedirs(out, exist_ok=True)
            t = e9_variant(pd.read_csv(os.path.join(E94, EXPERIMENTS["E9"]["out"], E9_TABLE)), v, e9_keys)
            t.to_csv(os.path.join(out, E9_TABLE), index=False, lineterminator="\n")
            print(f"  {v:<11} {E9_TABLE} {len(t):,} rows", flush=True)
        n = sum(1 for _ in open(os.path.join(vdir, "per_run.csv"), encoding="utf-8")) - 1
        print(f"  {v:<11} per_run.csv {n:,} rows", flush=True)


def probe_paths(work: str, variants: List[str], experiments: List[str]) -> None:
    """E5 names three tables for every (level, model), the longest `_lvl_<level>_<model>_v21_variance_components.csv`.
    Windows without long-path support cannot open a path past 259 characters, and on 14 Nov E5 found that out at the
    fifth of its six models.  A file at that length is written and removed in every variant first."""
    if "E5" not in experiments:
        return
    from tools.phase9.e9_5_e5_analyse import E5_MANIFEST, _slug
    s = pd.read_csv(os.path.join(E94, "per_run.csv"), usecols=["Manifest", "Setting", "Model"])
    s = s[s["Manifest"] == E5_MANIFEST]
    name = max(("_lvl_" + _slug(L) + "_" + _slug(m) + "_v21_variance_components.csv"
                for L in s["Setting"].unique() for m in s["Model"].unique()), key=len)
    for v in variants:
        d = os.path.join(work, v, EXPERIMENTS["E5"]["out"])
        p = os.path.join(d, name)
        try:
            os.makedirs(d, exist_ok=True)
            with open(p, "w", encoding="utf-8"):
                pass
            os.remove(p)
        except OSError as e:
            raise SystemExit(f"E5 writes {len(os.path.abspath(p))}-character paths under this --work and this system "
                             f"cannot open one ({e}); pass a shorter --work") from e


def run_one(args) -> dict:
    """One analyser on one variant, in its own process: the module's paths point into the variant's directory.  An
    analyser that raises fails its own run, recorded with the traceback in its log, and not the batch."""
    exp, variant, work = args
    mod = importlib.import_module(EXPERIMENTS[exp]["module"])
    vdir = os.path.join(work, variant)
    out = os.path.join(vdir, EXPERIMENTS[exp]["out"])
    os.makedirs(out, exist_ok=True)
    mod.E94, mod.OUT = vdir, out
    if hasattr(mod, "STEPS_FILE"):
        mod.STEPS_FILE = os.path.join(out, "steps_summary.csv")
    t0 = time.time()
    with open(os.path.join(vdir, f"{exp}.log"), "w", encoding="utf-8") as fh, contextlib.redirect_stdout(fh):
        try:
            if exp == "E9":
                rc = mod.main(per_run_path=os.path.join(out, E9_TABLE), out=out, mech_dir=os.path.join(E94, "mech"))
            elif exp == "E6":
                mod.stage_analyse(per_run_paths=(os.path.join(vdir, E6_TABLE),),
                                  context_path=os.path.join(out, E6_CONTEXT), out=out)
                rc = 0
            else:
                rc = mod.main()
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else 1
            print(f"SystemExit: {e}")
        except Exception:
            rc = 1
            print(traceback.format_exc())
    sha = None
    if getattr(mod, "__file__", None):
        with open(mod.__file__, "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
    return {"experiment": exp, "variant": variant, "rc": rc, "seconds": round(time.time() - t0, 1),
            "analyser_sha256": sha}


def _write_runs(p: str, records: List[dict]) -> None:
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(records, fh, indent=1)


def stage_run(work: str, experiments: List[str], variants: List[str], jobs: int) -> List[dict]:
    os.makedirs(work, exist_ok=True)
    probe_paths(work, variants, experiments)
    # a run about to start has no record until it ends: a batch stopped half-way leaves its runs unrecorded, and
    # the tables stage refuses them, rather than vouching for outputs the stopped batch had already cleared
    p = os.path.join(work, "runs.json")
    pending = {(e, v) for e in experiments for v in variants}
    kept = [r for r in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else [])
            if (r["experiment"], r["variant"]) not in pending]
    _write_runs(p, kept)
    print(f"preparing {', '.join(variants)} in {work}", flush=True)
    prepare(work, variants, experiments)
    tasks = [(e, v, work) for e in experiments for v in variants]
    done = []
    with ProcessPoolExecutor(max_workers=max(1, jobs)) as ex:
        for r in ex.map(run_one, tasks):
            print(f"  {r['experiment']} {r['variant']:<11} rc={r['rc']} {r['seconds']:.0f} s", flush=True)
            done.append(r)
    # merged with the file as it stands now, not as it stood at the start: another invocation on other experiments
    # may have recorded its runs in the meantime
    now = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    _write_runs(p, [r for r in now if (r["experiment"], r["variant"]) not in pending] + done)
    return done


# ---------------------------------------------------------------------------------------------------- the tables
def _predictions(d: str) -> pd.DataFrame:
    p = os.path.join(d, "predictions.csv")
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame(columns=["prediction", "verdict", "evidence"])


def _claims(d: str) -> Dict[str, pd.DataFrame]:
    """Every confirmatory table with a claim column: the v2.1 contrasts, and E9's family per anchor."""
    out = {}
    e6 = [os.path.join(d, "family.csv")] if os.path.exists(os.path.join(d, "family.csv")) else []
    for f in sorted(glob.glob(os.path.join(d, "*_v21_contrasts.csv")) + glob.glob(os.path.join(d, "*_e9_family.csv")) + e6):
        try:
            t = pd.read_csv(f)
        except pd.errors.EmptyDataError:          # a family with no test (E9's Gemma 4 31B, deviation 3) holds no claim
            continue
        if "claim" in t.columns:
            out[os.path.basename(f)] = t
    return out


def _claim_bool(s: pd.Series) -> pd.Series:
    return s.astype(str).str.lower().isin(("true", "1", "1.0"))


def compare_claims(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Two contrast tables of the same read: rows matched on the contrast's identity, claims compared."""
    key = [c for c in CLAIM_KEY if c in a.columns and c in b.columns]
    m = a.assign(_a=_claim_bool(a["claim"])).merge(b.assign(_b=_claim_bool(b["claim"])), on=key, how="outer",
                                                   suffixes=("", "_v"), indicator=True)
    both = m[m["_merge"] == "both"]
    est = pd.to_numeric(both.get("estimate"), errors="coerce") - pd.to_numeric(both.get("estimate_v"), errors="coerce")
    return {"rows": int(len(both)), "only_registered": int((m["_merge"] == "left_only").sum()),
            "only_variant": int((m["_merge"] == "right_only").sum()),
            "claims_registered": int(both["_a"].sum()), "claims_variant": int(both["_b"].sum()),
            "gained": int((~both["_a"].astype(bool) & both["_b"].astype(bool)).sum()),
            "lost": int((both["_a"].astype(bool) & ~both["_b"].astype(bool)).sum()),
            "max_abs_estimate_change": float(np.nanmax(np.abs(est.values))) if len(est.dropna()) else 0.0,
            "flips": both[both["_a"] != both["_b"]][key + ["estimate", "estimate_v", "_a", "_b"]]
                     .rename(columns={"estimate_v": "estimate_variant", "_a": "claim_registered", "_b": "claim_variant"})}


def stage_tables(work: str, experiments: List[str], out_dir: str = TABLES) -> dict:
    # every run read below ended, and ended well: a run that failed or was stopped has left part of its outputs, and
    # a table missing for that reason must not pass for a model the variant leaves out
    p = os.path.join(work, "runs.json")
    runs = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    last = {(r["experiment"], r["variant"]): r for r in runs}
    bad = [f"{e} {v}: " + ("no finished run recorded" if (e, v) not in last else f"rc={last[(e, v)]['rc']}")
           for e in experiments for v in VARIANTS if last.get((e, v), {"rc": 1})["rc"] not in (0, None)]
    if bad:
        raise SystemExit(f"runs not finished cleanly in {work}, so no variant is reported:\n  " + "\n  ".join(bad))

    pred_rows, claim_rows, flip_rows, problems, evidence_differs = [], [], [], [], []
    for exp in experiments:
        committed = os.path.join(E94, EXPERIMENTS[exp]["out"])
        reg_p = _predictions(committed).set_index("prediction")
        reg_c = _claims(committed)
        var_p = {v: _predictions(os.path.join(work, v, EXPERIMENTS[exp]["out"])).set_index("prediction") for v in VARIANTS}
        var_c = {v: _claims(os.path.join(work, v, EXPERIMENTS[exp]["out"])) for v in VARIANTS}

        # the registered re-run must be the record, verdict for verdict and claim for claim
        rr = var_p["registered"]
        for pid in reg_p.index:
            if pid not in rr.index or rr.at[pid, "verdict"] != reg_p.at[pid, "verdict"]:
                problems.append(f"{exp} {pid}: committed {reg_p.at[pid, 'verdict']}, re-run "
                                f"{rr.at[pid, 'verdict'] if pid in rr.index else 'absent'}")
            elif rr.at[pid, "evidence"] != reg_p.at[pid, "evidence"]:
                evidence_differs.append(f"{exp} {pid}")
        if exp == "E8":
            a = pd.read_csv(os.path.join(committed, "steps_summary.csv"))
            b = pd.read_csv(os.path.join(work, "registered", EXPERIMENTS[exp]["out"], "steps_summary.csv"))
            if a.shape != b.shape or not np.allclose(a.select_dtypes("number").values, b[a.select_dtypes("number").columns].values,
                                                     rtol=0, atol=1e-12, equal_nan=True):
                problems.append("E8 steps_summary.csv: the rebuild from steps_runs.csv is not the committed file")
        for f, t in reg_c.items():
            if f not in var_c["registered"]:
                problems.append(f"{exp} {f}: not produced by the re-run")
                continue
            c = compare_claims(t, var_c["registered"][f])
            if c["gained"] or c["lost"] or c["only_registered"] or c["only_variant"] or c["max_abs_estimate_change"] > 1e-9:
                problems.append(f"{exp} {f}: re-run differs ({ {k: v for k, v in c.items() if k != 'flips'} })")

        for pid in reg_p.index:
            row = {"experiment": exp, "prediction": pid, "registered": reg_p.at[pid, "verdict"]}
            for v in ("clean", "unflagged"):
                t = var_p[v]
                row[v] = t.at[pid, "verdict"] if pid in t.index else "absent"
                row[f"{v}_evidence"] = t.at[pid, "evidence"] if pid in t.index else ""
            row["note"] = NOTES.get(exp, {}).get(pid, "")
            row["registered_evidence"] = reg_p.at[pid, "evidence"]
            pred_rows.append(row)

        for f, t in reg_c.items():
            for v in ("clean", "unflagged"):
                if f not in var_c[v]:
                    if v == "clean" and any(s in f for s in TWO_SLUGS):
                        claim_rows.append({"experiment": exp, "file": f, "variant": v,
                                           "status": "model not in the variant", "rows": len(t),
                                           "claims_registered": int(_claim_bool(t["claim"]).sum())})
                    else:
                        problems.append(f"{exp} {f}: not produced by the {v} re-run")
                    continue
                c = compare_claims(t, var_c[v][f])
                flips = c.pop("flips")
                claim_rows.append({"experiment": exp, "file": f, "variant": v, "status": "read", **c})
                for _, r in flips.iterrows():
                    flip_rows.append({"experiment": exp, "file": f, "variant": v, **r.to_dict()})

    if problems:
        raise SystemExit("the registered re-run does not reproduce the record, or a variant lacks a table it should "
                         "have, so no variant is reported:\n  " + "\n  ".join(problems))
    n_files = sum(len(_claims(os.path.join(E94, EXPERIMENTS[e]["out"]))) for e in experiments)
    print(f"registered re-run reproduces the record: {len(pred_rows)} predictions, {n_files} contrast tables "
          f"({', '.join(experiments)}); evidence text differs in {len(evidence_differs)}")
    os.makedirs(out_dir, exist_ok=True)
    P, C, F = pd.DataFrame(pred_rows), pd.DataFrame(claim_rows), pd.DataFrame(flip_rows)
    # the rows of experiments not tabled now are kept as they stand: a re-read of one experiment does not erase another's
    kept = {}
    for name, new in (("predictions.csv", P), ("claims.csv", C), ("claim_flips.csv", F)):
        f = os.path.join(out_dir, name)
        try:
            old = pd.read_csv(f) if os.path.exists(f) else pd.DataFrame()
        except pd.errors.EmptyDataError:
            old = pd.DataFrame()
        if len(old) and "experiment" in old.columns:
            old = old[~old["experiment"].isin(experiments)]
            kept[name] = sorted(set(old["experiment"]))
            new = pd.concat([old, new], ignore_index=True) if len(new) else old
        if name == "predictions.csv":
            P = new
        elif name == "claims.csv":
            C = new
        else:
            F = new
    prev = os.path.join(out_dir, "summary.json")
    prev = json.load(open(prev, encoding="utf-8")) if os.path.exists(prev) else {}
    runs = [r for r in prev.get("runs", []) if r.get("experiment") not in experiments] + runs
    P.to_csv(os.path.join(out_dir, "predictions.csv"), index=False, lineterminator="\n")
    C.to_csv(os.path.join(out_dir, "claims.csv"), index=False, lineterminator="\n")
    F.to_csv(os.path.join(out_dir, "claim_flips.csv"), index=False, lineterminator="\n")
    summary = {"basis": "DECISION_LOG P9-58 (3)",
               "experiments": [e for e in EXPERIMENTS if e in set(experiments) | set(P["experiment"])],
               "experiments_tabled_last": experiments, "rows_kept_from_earlier_tables": kept,
               "variants": {"clean": f"without {E4B} and {LLAMA8B}",
                            "unflagged": "without the runs diag_value_conservation flagged (descriptive only)"},
               "registered_rerun": "reproduces every committed verdict and claim",
               "registered_rerun_evidence_text_differs": evidence_differs,
               "per_run_rows": {v: int(sum(1 for _ in open(os.path.join(work, v, "per_run.csv"), encoding="utf-8")) - 1)
                                for v in VARIANTS if os.path.exists(os.path.join(work, v, "per_run.csv"))},
               "per_run_rows_earlier": prev.get("per_run_rows") if kept else None,
               "per_run_mech_rows": {v: int(sum(1 for _ in open(p, encoding="utf-8")) - 1) for v in VARIANTS
                                     for p in [os.path.join(work, v, EXPERIMENTS["E9"]["out"], E9_TABLE)]
                                     if "E9" in experiments and os.path.exists(p)},
               "predictions_moved": {v: P[P[v] != P["registered"]][["experiment", "prediction", "registered", v]]
                                     .to_dict("records") for v in ("clean", "unflagged")},
               "claims": {v: {c: int(C.loc[C.variant == v, c].fillna(0).sum()) if c in C.columns else 0
                              for c in ("gained", "lost")} for v in ("clean", "unflagged")},
               "registered_rerun_evidence_text_differs_earlier": [x for x in prev.get(
                   "registered_rerun_evidence_text_differs", []) if x.split(" ")[0] not in experiments],
               "runs": runs, "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(summary, open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    print(f"written -> {out_dir}")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("run", "tables", "e6pilot"), required=True)
    ap.add_argument("--experiments", nargs="+", default=list(EXPERIMENTS), choices=list(EXPERIMENTS))
    ap.add_argument("--variants", nargs="+", default=list(VARIANTS), choices=list(VARIANTS))
    ap.add_argument("--work", default=WORK)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--out", default=TABLES)
    a = ap.parse_args(argv)
    if a.stage == "run":
        rs = stage_run(a.work, a.experiments, a.variants, a.jobs)
        return 0 if all(r["rc"] in (0, None) for r in rs) else 1
    if a.stage == "e6pilot":
        stage_e6pilot(a.out)
        return 0
    stage_tables(a.work, a.experiments, a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
