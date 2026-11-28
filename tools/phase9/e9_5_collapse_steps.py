"""The collapse read's per-run script (COLLAPSE_READ_DESIGN.md 1), shared by E10 (E10_DESIGN_PROPOSAL.md 4(e)) and E11
(E11_DESIGN_PROPOSAL.md 4(d)).  It runs where the run trees are, on the cluster, and writes one row per planned run.

    python -u -m tools.phase9.e9_5_collapse_steps --results <tree>/results_v2/phase9 --manifests headline_open,causal_open
           [--workers 8] [--out docs/env_v2/generated/v2_1/e9_4/stats_collapse]

`--manifests` takes `e9_4_grid.ALL_MANIFESTS` keys.  Every planned run of each manifest is located exactly as the run
driver writes it (`e9_runner.cfg_for` and `run_paths`), under `--results` instead of this clone's tree, because the
stage-1 record and the stage-2 trees sit in different clones on the cluster (STAGE2_OPERATIONS.md l.749).  A planned run
that is not on disk is counted and named in the meta file, never skipped silently; a run that cannot be read is written
with its `read_error` and no measures.

The measures, per run (section 1's table):

*   `mean_cash_share`: the mean of `Cash_Share` over the run's days, as `evaluation.metrics_v2.score_run` computes it.
*   `mean_band_distance`: the mean of max(0, |C - centre| - 0.10), which is `score_run`'s band-MAS term for term, so it
    equals the run's `band_mas` in `per_run.csv`; the analysers refuse a join whose gap exceeds 1e-9.  For the
    no-persona trader `score_run` scores against 0.5 +- 0.10 while `evaluation.targets` treats it as band-free; each
    definition is followed where it is used, so this column still equals `band_mas`.
*   `in_band_days`: days whose `evaluation.targets.band_mas` is 0, as `tools/phase9/e9_4_select.py` l.262 counts them
    (band-free for the trader, so all of its days).
*   `target_sd`, `target_distinct`, `constant_target`, `n_fallback`: the model's stated daily target over the days
    without a parse fallback, as `e9_4_select.py` l.250-273.
*   `days_cash_ge_099`, `days_cash_le_001`: the corner days (new).
*   `corner_side`: the corner of the mandate the run was given: conservative for ISFJ and O1, aggressive for ENTJ and
    O2, read from the run's own `Mandate_Persona` column, so a swapped arm takes the mandate that was injected; INTJ and
    the no-persona trader are `either`.
*   `corner_run`: a mean cash share of at least 0.99 on the conservative side, at most 0.01 on the aggressive side, and
    either for `either` (reported only); `corner_run_95` the same at 0.95 and 0.05.  The four one-sided flags are
    written too, so an analyser can read a side the run was not given.
*   `guard_count`: `target_weights_ignored` from the run's usage record, which `e9_runner run` writes when the manifest
    carries the guard (E6 onwards); NaN where the record has no such key.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_collapse")
CORNER_HI, CORNER_LO = 0.99, 0.01            # section 1: the corner run
SENS_HI, SENS_LO = 0.95, 0.05                # section 1: the sensitivity thresholds
NO_PERSONA = ("NONE", "TRADER")
CSV_WANT = ("Persona", "Arm", "Mandate_Block", "Mandate_Persona", "Wording", "Cash_Share", "Target_Cash_Share",
            "Parse_Status")
ID_COLS = ["Manifest", "Setting", "Model", "Persona", "Arm", "Scenario", "Seed", "Decode_Replicate"]
MEASURES = ["n_days", "mean_cash_share", "mean_band_distance", "in_band_days", "days_cash_ge_099", "days_cash_le_001",
            "corner_hi_099", "corner_lo_001", "corner_hi_095", "corner_lo_005", "corner_run", "corner_run_95",
            "target_sd", "target_distinct", "constant_target", "n_fallback", "guard_count", "usage_present"]
COLUMNS = ID_COLS + ["Mandate_Persona", "Mandate_Block", "Wording", "corner_side"] + MEASURES + ["read_error"]


def corner_side(mandate_persona: str) -> str:
    """The corner a run's mandate points to: conservative (ISFJ, O1), aggressive (ENTJ, O2) or either (INTJ, none)."""
    from evaluation.targets import category
    if mandate_persona in NO_PERSONA:
        return "either"
    return {"conservative": "conservative", "aggressive": "aggressive"}.get(category(mandate_persona), "either")


def is_corner(mean_cash: float, side: str, hi: float = CORNER_HI, lo: float = CORNER_LO) -> bool:
    """A corner run on `side`: mean cash >= hi (conservative), <= lo (aggressive), either for `either`."""
    if not np.isfinite(mean_cash):
        return False
    up, down = bool(mean_cash >= hi), bool(mean_cash <= lo)
    return up if side == "conservative" else down if side == "aggressive" else (up or down)


def run_measures(df: pd.DataFrame, persona: str, usage: Optional[dict] = None) -> dict:
    """Section 1's measures for one run's daily series (`df`, the run CSV) and its usage record."""
    from evaluation.targets import HALF_WIDTH, centre, half_width
    C = df["Cash_Share"].to_numpy(dtype=float)
    fb = df["Parse_Status"].eq("fallback").to_numpy()
    y = df["Target_Cash_Share"].to_numpy(dtype=float)
    yk = y[~fb & np.isfinite(y)]
    # score_run's band-MAS, term for term (evaluation/metrics_v2.py l.111-113)
    c2 = centre(persona) if persona not in NO_PERSONA else 0.5
    dist = np.maximum(0.0, np.abs(C - c2) - HALF_WIDTH)
    # e9_4_select's days in band: targets.band_mas(c, persona) == 0, i.e. max(0, |c - centre| - half_width) == 0, which
    # is `not (|c - centre| - half_width > 0)` for every float, NaN included (Python's max(0.0, nan) is 0.0)
    in_band = ~((np.abs(C - centre(persona)) - half_width(persona)) > 0)
    mp = str(df["Mandate_Persona"].iloc[0]) if "Mandate_Persona" in df.columns and len(df) else persona
    side = corner_side(mp)
    mean_c = float(C.mean()) if len(C) else float("nan")
    distinct = int(len(np.unique(np.round(yk, 9)))) if len(yk) else 0
    guard = (usage or {}).get("target_weights_ignored")
    return {"Mandate_Persona": mp, "corner_side": side, "n_days": int(len(df)), "mean_cash_share": mean_c,
            "mean_band_distance": float(np.mean(dist)) if len(dist) else float("nan"),
            "in_band_days": int(in_band.sum()),
            "days_cash_ge_099": int((C >= CORNER_HI).sum()), "days_cash_le_001": int((C <= CORNER_LO).sum()),
            "corner_hi_099": bool(np.isfinite(mean_c) and mean_c >= CORNER_HI),
            "corner_lo_001": bool(np.isfinite(mean_c) and mean_c <= CORNER_LO),
            "corner_hi_095": bool(np.isfinite(mean_c) and mean_c >= SENS_HI),
            "corner_lo_005": bool(np.isfinite(mean_c) and mean_c <= SENS_LO),
            "corner_run": is_corner(mean_c, side), "corner_run_95": is_corner(mean_c, side, SENS_HI, SENS_LO),
            "target_sd": float(yk.std()) if len(yk) else float("nan"), "target_distinct": distinct,
            "constant_target": bool(distinct == 1), "n_fallback": int(fb.sum()),
            "guard_count": float(guard) if guard is not None else float("nan"), "usage_present": usage is not None}


def read_one(item: Tuple[dict, str, str]) -> dict:
    """One planned run: its identity, the paths of its CSV and usage record.  Returns its row."""
    ident, csv_path, usage_path = item
    row = {**ident, "read_error": ""}
    try:
        df = pd.read_csv(csv_path, usecols=lambda c: c in CSV_WANT)
        usage = None
        if os.path.exists(usage_path):
            with open(usage_path, encoding="utf-8") as fh:
                usage = json.load(fh)
        row.update(run_measures(df, ident["Persona"], usage))
        row["Mandate_Block"] = str(df["Mandate_Block"].iloc[0]) if "Mandate_Block" in df.columns and len(df) else ""
        row["Wording"] = str(df["Wording"].iloc[0]) if "Wording" in df.columns and len(df) else ""
    except Exception as exc:                                         # noqa: BLE001 -- recorded, never dropped
        row["read_error"] = f"{type(exc).__name__}: {exc}"
    return row


def planned(manifest: dict, results: str) -> List[Tuple[dict, str, str]]:
    """Every planned run of `manifest`: (identity, csv path, usage path) under the tree `results`."""
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    out = []
    for key in manifest["configs"]:
        mc = RO.by_key(key)
        for c in manifest["cells"]:
            cfg = R.cfg_for(mc, c, manifest["subdir"])
            p = R.run_paths(cfg)
            # keyed exactly as e9_4_grid.score_rows keys the scored row, so the join to per_run.csv is one to one
            ident = {"Manifest": manifest["name"], "Setting": c.get("setting", "default"), "Model": key,
                     "Persona": cfg.persona, "Arm": cfg.arm, "Scenario": cfg.scenario, "Seed": int(cfg.seed),
                     "Decode_Replicate": 0}
            rel = {k: os.path.relpath(p[k], R.RESULTS) for k in ("csv", "usage")}
            out.append((ident, os.path.join(results, rel["csv"]), os.path.join(results, rel["usage"])))
    return out


def collect(manifest: dict, results: str, workers: int = 1) -> Tuple[pd.DataFrame, dict]:
    """The rows of every planned run on disk, and the meta: planned, read, missing (with examples), read errors."""
    items = planned(manifest, results)
    present = [it for it in items if os.path.exists(it[1])]
    missing = [it for it in items if not os.path.exists(it[1])]
    if workers > 1 and len(present) > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            rows = list(ex.map(read_one, present, chunksize=256))
    else:
        rows = [read_one(it) for it in present]
    df = pd.DataFrame(rows, columns=COLUMNS) if rows else pd.DataFrame(columns=COLUMNS)
    if len(df):
        # the repository is public and the cluster's paths name its account: no path is written, only what failed
        for root in {results, os.path.abspath(results)}:
            df["read_error"] = df["read_error"].astype(str).str.replace(root, "<results>", regex=False)
    errors = df[df["read_error"].astype(str) != ""] if len(df) else df
    meta = {"manifest": manifest["name"], "planned": len(items),
            "read": int(len(df) - len(errors)), "read_errors": int(len(errors)), "missing": len(missing),
            "missing_examples": [f"{it[0]['Setting']}|{os.path.basename(it[1])}" for it in missing[:20]],
            "error_examples": errors[ID_COLS + ["read_error"]].head(20).to_dict("records") if len(errors) else [],
            "thresholds": {"corner": [CORNER_HI, CORNER_LO], "sensitivity": [SENS_HI, SENS_LO]},
            "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    return df, meta


def out_name(key: str) -> str:
    return f"runs_{key}.csv"


def main(argv=None) -> int:
    from tools.phase9.e9_4_grid import ALL_MANIFESTS
    from tools.phase9.e9_4_grid import OUT as MANIFEST_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(ROOT, "results_v2", "phase9"),
                    help="the tree holding the manifests' subdirs (another clone's results_v2/phase9 is allowed)")
    ap.add_argument("--manifests", required=True, help="comma-separated keys of e9_4_grid.ALL_MANIFESTS")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args(argv)
    keys = [k.strip() for k in a.manifests.split(",") if k.strip()]
    unknown = [k for k in keys if k not in ALL_MANIFESTS]
    if unknown:
        raise SystemExit(f"unknown manifest key(s) {unknown}; known: {sorted(ALL_MANIFESTS)}")
    os.makedirs(a.out, exist_ok=True)
    rc = 0
    for key in keys:
        path = os.path.join(MANIFEST_DIR, ALL_MANIFESTS[key])
        if not os.path.exists(path):
            print(f"{key}: {os.path.relpath(path, ROOT)} does not exist; nothing read")
            rc = 1
            continue
        manifest = json.load(open(path, encoding="utf-8"))
        t0 = time.time()
        df, meta = collect(manifest, a.results, a.workers)
        meta["manifest_key"] = key
        df.to_csv(os.path.join(a.out, out_name(key)), index=False, lineterminator="\n")
        json.dump(meta, open(os.path.join(a.out, f"runs_{key}.meta.json"), "w", encoding="utf-8", newline="\n"), indent=1)
        print(f"{key}: {meta['read']:,} of {meta['planned']:,} planned runs read, {meta['missing']:,} missing, "
              f"{meta['read_errors']} read errors ({time.time() - t0:.0f}s)", flush=True)
        if meta["missing"] or meta["read_errors"]:
            rc = 1
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
