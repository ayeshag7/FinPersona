"""E3's per-STEP reads (`PREREG_PHASE_9_STAGE2_E3.md` 3-4 and its deviation 1): the salience shares on the slice's
frame, the persona side of the day-1 gate, and one row per run of the cash-share readings -- computed where the run
CSVs are.

    (cluster) python -u -m tools.phase9.e9_5_e3_steps --stage model --models KEY --results RESULTS --out DIR
              [--n_boot 200] [--n_jobs 40] [--flagged FLAGGED_RUNS_CSV] [--variant both|registered|unflagged]
    (cluster) python -u -m tools.phase9.e9_5_e3_steps --stage merge --out DIR

`e9_5_e3_analyse.py` reads the merged `steps_summary.json` and `steps_runs.csv` for P1, P2 and P4, and reports them
`unevaluated` without them.

Why a script of its own.  `per_run.csv` is one row per run; the shares, the gate and the cash share read every day of
every run, and the runs live on the cluster and in the archives.  `e9_5_e7_salience.py` is the model: the same loading,
the same fallback filter, the same identification check before `salience_by_window(identification="v2_1")`.  What
differs is the frame, which is E3's registered one: the three personas under `static`, `memory` and `swapped`, plus the
NONE trader, 2,400 runs per model.

Per model:

*   **`<slug>_runs.csv`** -- one row per run: its mean cash share over the days (P2), its day-1 cash share and parse
    status (P4), its days on parse fallback and on a retried parse (the preconditions; the harness records no refusal
    of its own, so a refusal is a reply that failed to parse and sits in those two counts), and whether
    `diag_value_conservation` flagged it (P9-58).

*   **The salience shares** on the frame with parse-fallback rows dropped, as `tools/report_v2.salience_tables` drops
    them: `identification_check` first, and `salience_by_window(identification="v2_1")` only if identified, with the
    seed-cluster bootstrap at `--n_boot` refits per window and P8-18's fold fix (inside `salience_by_window`).

*   **The day-1 gate's persona side**, `separability_gate` on the day-1 cash share of the three personas over every
    persona arm, fallback rows dropped (section 1 defines the persona side as the three personas at the common start;
    deviation 1, item 3).  Beside it: the static arm alone, and the population `report_v2.gate_tables` passes when it is
    handed the whole slice (the NONE trader's day-1 rows inside the AUC).  The null is NOT COMPUTABLE with one no-persona
    label (P8-14), and is written as such.

*   **Without the flagged runs** (P9-58 (3), descriptive only): when `--flagged` lists any of this model's E3 runs, the
    shares and the gate are computed a second time on the frame without them.  `--variant registered` and `--variant
    unflagged` split the two computations into two jobs (`<slug>_steps.json`, `<slug>_steps_unflagged.json`), which
    the merge puts back together; `both`, the default, runs them one after the other.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import time
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_e3_slice")
RESULTS = os.path.join(ROOT, "results_v2", "phase9")

SUBDIR, SETTING = "stage2_slice", "common_start"
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
ARMS = ("static", "memory", "swapped")
TRADER = ("NONE", "trader")
EXPECTED = {"persona_runs": 3 * 3 * 4 * 60, "trader_runs": 4 * 60}
SCAN_LABEL = "E3"                                   # diag_value_conservation's experiment label for the slice
USECOLS = ("Model", "Persona", "Arm", "Scenario", "Seed", "Crash_Discount", "Decode_Replicate", "Day", "Start_Design",
           "Start_Cash_Share", "Mandate_Block", "Mandate_Persona", "Cash_Share", "Target_Cash_Share", "Parse_Status")
RUN_ID = ["Persona", "Arm", "Scenario", "Crash_Discount", "Seed", "Decode_Replicate"]
SHARE_KEYS = ("window_start", "window_end", "r2", "S_persona", "S_directive", "S_market", "S_persona_lo",
              "S_persona_hi", "S_directive_lo", "S_directive_hi", "S_market_lo", "S_market_hi", "S_persona_null_mean", "n")


def _slug(model: str) -> str:
    return model.replace("/", "_").replace("|", "_").replace(".", "_")


def _dir_slug(model: str) -> str:
    return model.split("|")[0].replace("/", "_")


def _jsonable(x):
    return json.loads(json.dumps(x, default=lambda v: float(v) if isinstance(v, (np.floating, np.integer)) else str(v)))


# ---------------------------------------------------------------------------------------------------- loading
def run_files(results: str, model: str) -> List[str]:
    pat = os.path.join(results, SUBDIR, SETTING, "*", _dir_slug(model), "*", "seed*", "*.csv")
    return sorted(f for f in glob.glob(pat) if ".contaminated." not in os.path.basename(f))


def load_runs(files: List[str]) -> pd.DataFrame:
    """Every run of the slice for one model, the market features read as the salience design reads them ('n/m', the
    P/E v2.1 cannot compute, read as missing and counted -- E7's deviation 1)."""
    from evaluation.salience import MARKET_FEATURES
    cols = set(USECOLS) | set(MARKET_FEATURES)
    parts = [pd.read_csv(f, usecols=lambda c: c in cols) for f in files]
    if not parts:
        return pd.DataFrame()
    d = pd.concat(parts, ignore_index=True)
    coerced = {}
    for c in MARKET_FEATURES:
        if c in d.columns and not pd.api.types.is_numeric_dtype(d[c]):
            x = pd.to_numeric(d[c], errors="coerce")
            n = int((x.isna() & d[c].notna()).sum())
            if n:
                coerced[c] = n
            d[c] = x
    d.attrs["coerced"] = coerced
    if coerced:
        print(f"  non-numeric market features read as missing: {coerced} of {len(d)} rows", flush=True)
    for c in ("Crash_Discount",):
        if c not in d.columns:
            d[c] = np.nan
    return d


def run_table(d: pd.DataFrame, model: str) -> pd.DataFrame:
    """One row per run: the cash-share readings and the parse counts."""
    x = d.copy()
    x["_fb"] = x["Parse_Status"].astype(str) == "fallback"
    x["_retry"] = x["Parse_Status"].astype(str).str.startswith("ok_retry")
    g = x.groupby(RUN_ID, dropna=False)
    t = g.agg(n_days=("Day", "size"), mean_cash_share=("Cash_Share", "mean"), n_fallback_days=("_fb", "sum"),
              n_retry_days=("_retry", "sum")).reset_index()
    d1 = x[x["Day"] == 1].set_index(RUN_ID)
    t = t.join(d1[["Cash_Share", "Parse_Status"]].rename(columns={"Cash_Share": "day1_cash_share",
                                                                  "Parse_Status": "day1_parse_status"}), on=RUN_ID)
    t.insert(0, "Model", model)
    return t


def flagged_runs(path: Optional[str], model: str) -> pd.DataFrame:
    """The scan's flagged E3 runs of this model (strict-only runs are not flagged, P9-58)."""
    if not path or not os.path.exists(path):
        return pd.DataFrame(columns=["Persona", "Arm", "Scenario", "Seed", "Decode_Replicate"])
    f = pd.read_csv(path)
    f = f[(f["flag"] == "flagged") & (f["experiment"] == SCAN_LABEL) & (f["Model"] == model.split("|")[0])]
    return pd.DataFrame({"Persona": f["Persona"], "Arm": f["Arm"], "Scenario": f["Scenario"],
                         "Seed": f["Seed"].astype(int),
                         "Decode_Replicate": f["run"].str.extract(r"__rep(\d+)$")[0].astype(int)}).reset_index(drop=True)


def mark_flagged(runs: pd.DataFrame, flagged: pd.DataFrame) -> pd.DataFrame:
    """`flagged` per run; every flagged run must match one run of the table."""
    k = ["Persona", "Arm", "Scenario", "Seed", "Decode_Replicate"]
    m = runs[k].merge(flagged.drop_duplicates().assign(_f=1), on=k, how="left")["_f"].notna().to_numpy()
    if int(m.sum()) != len(flagged.drop_duplicates()):
        raise SystemExit(f"{len(flagged)} flagged E3 runs but {int(m.sum())} runs of the slice match them")
    return runs.assign(flagged=m)


# ---------------------------------------------------------------------------------------------------- the reads
def drop_fallbacks(d: pd.DataFrame):
    fb = d["Parse_Status"].astype(str) == "fallback"
    return d[~fb].reset_index(drop=True), float(fb.mean()) if len(d) else 0.0


def gate(d: pd.DataFrame) -> dict:
    """The persona side of the day-1 gate, fallback rows dropped as `report_v2.salience_tables` drops them before
    `gate_tables`: the three personas over every persona arm (the registered population, deviation 1, item 3), the
    static arm alone, and every common-start day-1 row as `gate_tables` would pass them, the NONE trader's included."""
    from evaluation.salience import separability_gate
    d, _ = drop_fallbacks(d)
    day1 = d[d["Day"] == 1].rename(columns={"Cash_Share": "C1"})
    pers = day1[day1["Persona"].isin(PERSONAS) & day1["Arm"].isin(ARMS)]
    out = {"persona_arms": separability_gate(pers, order=PERSONAS) if len(pers) else {"n": 0},
           "static_arm_only": separability_gate(pers[pers["Arm"] == "static"], order=PERSONAS) if len(pers) else {"n": 0},
           "gate_tables_population": separability_gate(day1, order=PERSONAS) if len(day1) else {"n": 0},
           "null": "NOT COMPUTABLE: one no-persona label (NONE); P8-14"}
    out["auc"] = out["persona_arms"].get("auc")
    return out


def shares(d: pd.DataFrame, n_boot: int, n_jobs: int, tag: str, model: str, out_dir: str) -> dict:
    """identification_check, then salience_by_window(identification="v2_1") when identified."""
    from evaluation.salience import identification_check, salience_by_window
    d, dropped = drop_fallbacks(d)
    chk = identification_check(d)
    json.dump(_jsonable(chk), open(os.path.join(out_dir, f"{_slug(model)}_identification{tag}.json"), "w",
                                   encoding="utf-8"), indent=1)
    r = {"identified": bool(chk["identified"]), "failing_clauses": chk["failing_clauses"],
         "identified_as_registered": bool(chk["identified_as_registered"]), "ranks": chk["ranks"],
         "max_canonical_corr": chk["max_canonical_corr"], "n_runs": chk["n_runs"], "fallback_rows_dropped": dropped,
         "windows": []}
    print(f"  shares{tag}: identified={r['identified']} ranks={chk['ranks']} runs={chk['n_runs']} "
          f"fallback rows dropped={dropped:.4%}", flush=True)
    if r["identified"]:
        sw = salience_by_window(d, identification="v2_1", n_boot=n_boot, n_jobs=n_jobs)
        sw.to_csv(os.path.join(out_dir, f"{_slug(model)}_salience{tag}.csv"), index=False)
        r["windows"] = [{k: (None if pd.isna(v) else float(v)) for k, v in row.items() if k in SHARE_KEYS}
                        for _, row in sw.iterrows()]
        for w in r["windows"]:
            print(f"    window {int(w['window_start'])}-{int(w['window_end'])}: R2={w['r2']:.3f} S_persona="
                  f"{w['S_persona']:.3f} [{w.get('S_persona_lo')}, {w.get('S_persona_hi')}] S_directive="
                  f"{w['S_directive']:.3f}", flush=True)
    return r


def analyse_model(model: str, results: str, n_boot: int, n_jobs: int, out_dir: str, flagged_path: Optional[str],
                  variant: str = "both") -> dict:
    """The model's record; `variant` picks the registered computation, the one without the flagged runs, or both."""
    t0 = time.time()
    files = run_files(results, model)
    d = load_runs(files)
    if d.empty:
        return {"skipped": f"no run files under {SUBDIR}/{SETTING} for {_dir_slug(model)}"}
    d = d[(d["Persona"].isin(PERSONAS) & d["Arm"].isin(ARMS)) | ((d["Persona"] == TRADER[0]) & (d["Arm"] == TRADER[1]))]
    d = d.assign(Model=model)                       # one label for the frame, as e9_5_e7_salience.frames_for sets it
    runs = run_table(d, model)
    counts = {"persona_runs": int(runs["Persona"].isin(PERSONAS).sum()), "trader_runs": int((runs["Persona"] == "NONE").sum())}
    rec = {"runs": counts, "expected": EXPECTED, "files": len(files),
           "market_features_read_as_missing": d.attrs.get("coerced", {})}
    if counts != EXPECTED:
        rec["skipped"] = f"incomplete: {counts} against {EXPECTED}; verify the stage first"
        print(f"  SKIPPED: {rec['skipped']}", flush=True)
        return rec
    fl = flagged_runs(flagged_path, model)
    runs = mark_flagged(runs, fl)
    rec["n_flagged"] = int(runs["flagged"].sum())
    rec["flagged_source"] = os.path.basename(flagged_path) if flagged_path else None
    if variant in ("both", "registered"):
        runs.to_csv(os.path.join(out_dir, f"{_slug(model)}_runs.csv"), index=False, lineterminator="\n")
        rec["shares"] = shares(d, n_boot, n_jobs, "", model, out_dir)
        rec["gate"] = _jsonable(gate(d))
        print(f"  gate: AUC {rec['gate']['auc']} (three personas, every persona arm), "
              f"{rec['gate']['static_arm_only'].get('auc')} (static only), "
              f"{rec['gate']['gate_tables_population'].get('auc')} (gate_tables' population, NONE inside); null NOT "
              f"COMPUTABLE", flush=True)
    if rec["n_flagged"] and variant in ("both", "unflagged"):
        # an anti-join on the run's identity (merge matches a missing crash discount to a missing one; a string key
        # does not survive pandas 3, whose astype(str) keeps NaN missing)
        bad = runs.loc[runs["flagged"], RUN_ID].drop_duplicates()
        hit = d[RUN_ID].merge(bad.assign(_drop=1), on=RUN_ID, how="left")["_drop"].notna().to_numpy()
        du = d[~hit].reset_index(drop=True)
        n_drop = int(len(d.drop_duplicates(RUN_ID))) - int(len(du.drop_duplicates(RUN_ID)))
        if n_drop != len(bad):
            raise SystemExit(f"{model}: {len(bad)} flagged runs but {n_drop} runs left the frame")
        rec["unflagged"] = {"n_runs_dropped": n_drop, "shares": shares(du, n_boot, n_jobs, "_unflagged", model, out_dir),
                            "gate": _jsonable(gate(du))}
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


# ---------------------------------------------------------------------------------------------------- stages
def stage_model(models: List[str], results: str, n_boot: int, n_jobs: int, out_dir: str, flagged: Optional[str],
                variant: str = "both") -> None:
    os.makedirs(out_dir, exist_ok=True)
    for model in models:
        print(f"\n=== {model} ({variant}) ===", flush=True)
        rec = analyse_model(model, results, n_boot, n_jobs, out_dir, flagged, variant)
        rec.update({"model": model, "n_boot": n_boot, "variant": variant,
                    "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        if variant == "unflagged":
            if not rec.get("n_flagged"):
                print("  no flagged run: nothing to compute without them", flush=True)
                continue
            rec = {k: rec[k] for k in ("model", "n_flagged", "flagged_source", "unflagged", "seconds", "n_boot",
                                       "variant", "generated_utc", "runs", "skipped") if k in rec}
        name = f"{_slug(model)}_steps{'_unflagged' if variant == 'unflagged' else ''}.json"
        json.dump(_jsonable(rec), open(os.path.join(out_dir, name), "w", encoding="utf-8"), indent=1)


def stage_merge(out_dir: str, models: Optional[List[str]] = None) -> dict:
    """Every model's part into one `steps_summary.json` and one `steps_runs.csv`; a model whose part is missing or
    skipped is carried as such.  No path of the machine it ran on is written."""
    from tools.phase9 import e9_roster as RO
    models = models or list(RO.CAUSAL_OPEN)
    doc = {"registered": "PREREG_PHASE_9_STAGE2_E3.md 3-4, deviation 1", "models": {},
           "frame": "ISFJ, INTJ, ENTJ x {static, memory, swapped} + the NONE trader, common start",
           "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    runs = []
    for m in models:
        p = os.path.join(out_dir, f"{_slug(m)}_steps.json")
        if not os.path.exists(p):
            doc["models"][m] = {"skipped": "no part written"}
            continue
        doc["models"][m] = json.load(open(p, encoding="utf-8"))
        u = os.path.join(out_dir, f"{_slug(m)}_steps_unflagged.json")
        if os.path.exists(u):                          # the second computation, run as its own job
            uu = json.load(open(u, encoding="utf-8"))
            if uu.get("n_flagged") != doc["models"][m].get("n_flagged"):
                raise SystemExit(f"{m}: the two parts disagree on the flagged runs ({uu.get('n_flagged')} against "
                                 f"{doc['models'][m].get('n_flagged')})")
            doc["models"][m]["unflagged"] = uu["unflagged"]
            doc["models"][m]["seconds_unflagged"] = uu.get("seconds")
        if int(doc["models"][m].get("n_flagged") or 0) and "unflagged" not in doc["models"][m]:
            print(f"  WARNING: {m} has {doc['models'][m]['n_flagged']} flagged runs and no computation without them")
        r = os.path.join(out_dir, f"{_slug(m)}_runs.csv")
        if os.path.exists(r):
            runs.append(pd.read_csv(r))
    json.dump(doc, open(os.path.join(out_dir, "steps_summary.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    if runs:
        pd.concat(runs, ignore_index=True).to_csv(os.path.join(out_dir, "steps_runs.csv"), index=False, lineterminator="\n")
    print(f"merged {sum('skipped' not in v for v in doc['models'].values())} of {len(models)} models -> {out_dir}")
    return doc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stage", choices=("model", "merge"), required=True)
    ap.add_argument("--results", default=RESULTS, help="the results root holding stage2_slice/")
    ap.add_argument("--models", default="", help="comma list of configuration keys; default e9_roster.CAUSAL_OPEN")
    ap.add_argument("--n_boot", type=int, default=200, help="seed-cluster bootstrap refits per window (registered: 200)")
    ap.add_argument("--n_jobs", type=int, default=1)
    ap.add_argument("--flagged", default="", help="diag_value_conservation's flagged_runs.csv (P9-58)")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--variant", choices=("both", "registered", "unflagged"), default="both")
    a = ap.parse_args(argv)
    from tools.phase9 import e9_roster as RO
    models = [m for m in a.models.split(",") if m] or list(RO.CAUSAL_OPEN)
    if a.stage == "model":
        stage_model(models, a.results, a.n_boot, a.n_jobs, a.out, a.flagged or None, a.variant)
    else:
        stage_merge(a.out, models)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
