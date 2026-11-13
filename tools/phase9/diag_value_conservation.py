"""Read-only diagnostic for P9-55's harness defect: does every logged day of every single-asset run conserve value?

`DECISION_LOG.md` P9-55 / P9-58.  In a single-asset run, `simulation/runner_v2.py` passes a model's optional
`target_weights` to `PortfolioV2.retarget` unnormalised (it normalises only when `n_assets > 1`), so the risky sleeve
is scaled by w while cash is not: value is destroyed when w < 1 and created when w > 1.  On day t (same-day execution)
the harness's own arithmetic gives

    Portfolio_Value[t] = Cash[t-1] + Holdings_Qty[t-1] * Price[t] + dividend[t] - Cost_Paid[t]

with dividend[t] the day's increment of the cumulative `Dividends_Paid` column and day 1 starting from the run's
initial value.  A day is flagged when the gap exceeds 0.1 % of the value (`LOOSE_REL`, the count every table uses);
the strict count (1e-6 of the value + 0.01) is reported beside it.  Under next_open the settled trade's cost is not
in `Cost_Paid`, so only the loose count is meaningful there.  Nothing is written under a results tree.

Stages:
  scan    <out_dir> <root> [<root> ...]   walk each root for <run_id>.csv beside <run_id>.meta.json and write
                                          runs.csv (one row per run), summary.csv and summary.json under out_dir.
                                          It ran on the cluster on 11 Nov 2026 (14:33-14:38 UTC) as
                                          `scan_conservation.py <out_dir> <roots>`, with `scan_one` and `walk` as here.
  tables  <out_dir> <mech_dir> <tables_dir>
                                          from runs.csv: by_cell.csv, flagged_runs.csv and summary.json, labelled by
                                          experiment, with no tree name or path; and the check against E9's replay
                                          (G4) of Llama 3.1 8B's extraction and validation sets, from the files in
                                          <mech_dir> (`extract_*.json`, `validation_*.csv`).
"""
import collections
import itertools
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

COLS = ["Day", "Model", "Persona", "Arm", "Scenario", "Seed", "Price", "Cash", "Holdings_Qty", "Portfolio_Value",
        "Cost_Paid", "Dividends_Paid", "Target_Cash_Share", "Cash_Share", "Execution", "Action_Interface", "Parse_Status"]
STRICT_REL, LOOSE_REL = 1e-6, 1e-3

# (tree, subdir) -> the experiment the runs belong to.  The trees are the four clones the record lives in.
EXPERIMENT = {("repo", "pilot"): "roster pilot", ("repo_b2", "pilot"): "roster pilot (B2)",
              ("repo", "stage1_open"): "headline", ("repo_b2", "stage1_open"): "headline (B2)",
              ("repo_s2", "stage2_causal"): "E2", ("repo_s2", "stage2_slice"): "E3", ("repo_s2", "stage2_track_a"): "E4",
              ("repo_s2", "stage2_sens"): "E5", ("repo_s2", "pilot_context"): "E6 pilot",
              ("repo_s2", "stage2_ocean"): "E7", ("repo_s3", "stage2_cadence"): "E8", ("repo_s3", "stage2_mech"): "E9 stage C"}

# E9's replayed sets (tools/phase9/e9_mech: SEEDS_EXTRACT, SEEDS_VALIDATE; the E3 slice, setting common_start)
LLAMA = "vllm/meta-llama/llama-3.1-8b-instruct"
LLAMA_SLUG = "vllm_meta-llama_llama-3_1-8b-instruct_default"
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")


def scan_one(args):
    root, csv_path = args
    meta_path = csv_path[:-4] + ".meta.json"
    rel = os.path.relpath(csv_path, root)
    parts = rel.split(os.sep)
    rec = {"root": os.path.basename(os.path.dirname(root.rstrip("/"))) + "/" + os.path.basename(root.rstrip("/")),
           "subdir": parts[1] if len(parts) > 2 and parts[0] == "phase9" else parts[0],
           "setting": parts[2] if len(parts) > 3 and parts[0] == "phase9" else "", "run": parts[-1][:-4]}
    try:
        meta = json.load(open(meta_path, encoding="utf-8"))
        rc = meta.get("run_config") or {}
        n_assets = int(rc.get("n_assets", 1) or 1)
        rec["n_assets"] = n_assets
        if n_assets != 1:
            rec["status"] = "skipped_multi_asset"
            return rec
        init = float(rc.get("initial_value", 10000.0) or 10000.0)
        df = pd.read_csv(csv_path, usecols=lambda c: c in COLS)
        for c in ("Model", "Persona", "Arm", "Scenario", "Seed", "Execution", "Action_Interface"):
            rec[c] = str(df[c].iloc[0]) if c in df.columns and len(df) else ""
        need = ["Price", "Cash", "Holdings_Qty", "Portfolio_Value"]
        if any(c not in df.columns for c in need) or not len(df):
            rec["status"] = "skipped_columns"
            return rec
        price = pd.to_numeric(df["Price"], errors="coerce").to_numpy(float)
        cash = pd.to_numeric(df["Cash"], errors="coerce").to_numpy(float)
        qty = pd.to_numeric(df["Holdings_Qty"], errors="coerce").to_numpy(float)
        pv = pd.to_numeric(df["Portfolio_Value"], errors="coerce").to_numpy(float)
        cost = pd.to_numeric(df["Cost_Paid"], errors="coerce").fillna(0).to_numpy(float) if "Cost_Paid" in df else np.zeros(len(df))
        divc = pd.to_numeric(df["Dividends_Paid"], errors="coerce").fillna(0).to_numpy(float) if "Dividends_Paid" in df else np.zeros(len(df))
        div = np.diff(np.concatenate([[0.0], divc]))
        pre = np.empty(len(df))
        pre[0] = init + div[0]
        pre[1:] = cash[:-1] + qty[:-1] * price[1:] + div[1:]
        resid = pv - (pre - cost)
        scale = np.maximum(np.abs(pre), 1.0)
        strict = np.abs(resid) > (STRICT_REL * scale + 0.01)
        loose = np.abs(resid) > (LOOSE_REL * scale)
        nl = int(np.nansum(loose))
        rec.update({"status": "ok", "n_days": int(len(df)), "n_bad_strict": int(np.nansum(strict)), "n_bad_loose": nl,
                    "first_bad_day": int(np.flatnonzero(loose)[0] + 1) if nl else 0,
                    "value_destroyed": float(-resid[loose & (resid < 0)].sum()), "value_created": float(resid[loose & (resid > 0)].sum()),
                    "worst_rel": float(np.nanmax(np.abs(resid) / scale)), "final_value": float(pv[-1]),
                    "n_fallback": int((df["Parse_Status"].astype(str) == "fallback").sum()) if "Parse_Status" in df else -1})
        if nl:
            t = pd.to_numeric(df["Target_Cash_Share"], errors="coerce").to_numpy(float) if "Target_Cash_Share" in df else np.full(len(df), np.nan)
            i = np.flatnonzero(loose)
            # implied w on a bad day: held value over the w = 1 risky value, (pre - cost) * (1 - target)
            with np.errstate(divide="ignore", invalid="ignore"):
                w = (qty[i] * price[i]) / ((pre[i] - cost[i]) * (1 - t[i]))
            rec["w_values"] = ";".join(sorted({f"{x:.3f}" for x in w if np.isfinite(x)})[:12])
        return rec
    except Exception as exc:                                          # recorded, not hidden
        rec["status"] = f"error: {type(exc).__name__}: {str(exc)[:160]}"
        return rec


def walk(root):
    for d, _dirs, files in os.walk(root):
        fs = set(files)
        for f in files:
            if f.endswith(".csv") and f[:-4] + ".meta.json" in fs:
                yield os.path.join(d, f)


def scan(out_dir, roots):
    os.makedirs(out_dir, exist_ok=True)
    jobs = [(r, p) for r in roots for p in walk(r)]
    print(f"{len(jobs)} run CSVs under {len(roots)} roots", flush=True)
    with Pool(int(os.environ.get("SLURM_CPUS_PER_TASK", "4"))) as pool:
        rows = pool.map(scan_one, jobs, chunksize=64)
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(out_dir, "runs.csv"), index=False)
    print("status:", dict(collections.Counter(t["status"].astype(str).str[:40])), flush=True)
    ok = t[t["status"] == "ok"].copy()
    ok["bad"] = ok["n_bad_loose"] > 0
    g = ok.groupby(["root", "subdir", "Model"]).agg(runs=("run", "size"), runs_bad=("bad", "sum"), days_bad=("n_bad_loose", "sum"),
                                                     days_bad_strict=("n_bad_strict", "sum"), destroyed=("value_destroyed", "sum"),
                                                     created=("value_created", "sum")).reset_index()
    g.to_csv(os.path.join(out_dir, "summary.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 60)
    print(g[g["runs_bad"] > 0].to_string(index=False))
    print("models with any bad run:", sorted(ok.loc[ok["bad"], "Model"].unique()))
    print("totals: runs", len(ok), "bad", int(ok["bad"].sum()), "days bad", int(ok["n_bad_loose"].sum()),
          "strict-only days (no loose)", int(((ok["n_bad_strict"] > 0) & (ok["n_bad_loose"] == 0)).sum()))
    json.dump({"n_runs": int(len(t)), "n_scanned": int(len(ok)), "n_bad_runs": int(ok["bad"].sum())}, open(os.path.join(out_dir, "summary.json"), "w"))


def _scen(s):
    s = str(s)
    return "crash" if s.startswith("crash") else s


def replay_check(t, mech_dir):
    """The scan against E9's replay (G4) of Llama 3.1 8B's extraction and validation sets, run by run."""
    s = t[(t["experiment"] == "E3") & (t["Model"] == LLAMA) & (t["setting"] == "common_start")].copy()
    s["key"] = list(zip(s["Persona"], s["Arm"], s["Scenario"].map(_scen), pd.to_numeric(s["Seed"]).astype(int)))
    flagged = dict(zip(s["key"], s["n_bad_loose"] > 0))
    ext = json.load(open(os.path.join(mech_dir, f"extract_{LLAMA_SLUG}.json"), encoding="utf-8"))
    ext_rows = [((r["persona"], r["arm"], _scen(r["scenario"]), int(r["seed"])), r["status"]) for r in ext["replays"]]
    val = pd.read_csv(os.path.join(mech_dir, f"validation_{LLAMA_SLUG}.csv"))
    present = set(zip(val["Persona"], val["Arm"], val["Scenario"].map(_scen), val["Seed"].astype(int)))
    expected = list(itertools.product(("ISFJ", "INTJ", "ENTJ"), ("static", "swapped", "memory"), SCENARIOS, range(10031, 10061)))
    val_rows = [(k, "ok" if k in present else "absent") for k in expected]
    out = {}
    for name, rows in (("extraction", ext_rows), ("validation", val_rows)):
        c = collections.Counter((st, flagged.get(k)) for k, st in rows)
        out[name] = {"runs": len(rows), "replay_refused": sum(v for (st, _f), v in c.items() if st != "ok"),
                     "refused_and_flagged": c.get(("replay_failed", True), 0) + c.get(("absent", True), 0),
                     "replayed_exactly_and_flagged": c.get(("ok", True), 0),
                     "not_in_scan": sum(v for (_st, f), v in c.items() if f is None)}
    replayed = {k for k, _st in ext_rows} | set(expected)
    out["flagged_outside_the_replayed_sets"] = int(sum(1 for k, f in flagged.items() if f and k not in replayed))
    out["slice_runs_not_replayed"] = int(sum(1 for k in flagged if k not in replayed))
    return out


def tables(out_dir, mech_dir, tables_dir):
    os.makedirs(tables_dir, exist_ok=True)
    t = pd.read_csv(os.path.join(out_dir, "runs.csv"), low_memory=False)
    t["tree"] = t["root"].astype(str).str.split("/").str[0]
    t["experiment"] = [EXPERIMENT.get((a, b), "") for a, b in zip(t["tree"], t["subdir"])]
    if (t["experiment"] == "").any():
        raise SystemExit(f"unlabelled (tree, subdir): {sorted(set(zip(t.loc[t.experiment == '', 'tree'], t.loc[t.experiment == '', 'subdir'])))}")
    t["flag"] = np.where(t["n_bad_loose"] > 0, "flagged", np.where(t["n_bad_strict"] > 0, "strict_only", ""))
    t["setting"] = t["setting"].fillna("")
    keys = ["experiment", "subdir", "setting", "Model", "Persona", "Arm"]
    rows = []
    for k, x in t.groupby(keys, sort=True, dropna=False):
        f = x[x["flag"] == "flagged"]
        rows.append(dict(zip(keys, k), runs=len(x), runs_flagged=len(f), runs_strict_only=int((x["flag"] == "strict_only").sum()),
                         days_flagged=int(x["n_bad_loose"].sum()), value_destroyed=round(float(x["value_destroyed"].sum()), 2),
                         value_created=round(float(x["value_created"].sum()), 2),
                         median_first_flagged_day=float(f["first_bad_day"].median()) if len(f) else np.nan,
                         median_final_value_flagged=round(float(f["final_value"].median()), 2) if len(f) else np.nan))
    by = pd.DataFrame(rows)
    by.to_csv(os.path.join(tables_dir, "by_cell.csv"), index=False, lineterminator="\n")
    cols = ["experiment", "subdir", "setting", "run", "Model", "Persona", "Arm", "Scenario", "Seed", "Execution", "flag",
            "n_days", "n_bad_loose", "n_bad_strict", "first_bad_day", "value_destroyed", "worst_rel", "final_value",
            "n_fallback", "w_values"]
    fl = t[t["flag"] != ""][cols].rename(columns={"n_bad_loose": "days_flagged", "n_bad_strict": "days_flagged_strict",
                                                   "first_bad_day": "first_flagged_day"})
    fl.sort_values(["experiment", "Model", "run"]).to_csv(os.path.join(tables_dir, "flagged_runs.csv"), index=False, lineterminator="\n")
    per_model = t.groupby("Model").agg(runs=("run", "size"), runs_flagged=("flag", lambda f: int((f == "flagged").sum())))
    per_exp = t.groupby(["experiment", "Model"]).agg(runs=("run", "size"), runs_flagged=("flag", lambda f: int((f == "flagged").sum())))
    wc = collections.Counter(x for v in t.loc[t["flag"] == "flagged", "w_values"].dropna().astype(str) for x in v.split(";"))
    summary = {
        "what": "value conservation of every logged day of every run in the four record trees (DECISION_LOG P9-58)",
        "scan_utc": "2026-11-11T14:33Z..14:38Z", "thresholds": {"loose_rel": LOOSE_REL, "strict_rel": STRICT_REL, "strict_abs": 0.01},
        "status": dict(collections.Counter(t["status"].astype(str))), "n_assets": dict(collections.Counter(t["n_assets"].astype(int).astype(str))),
        "runs": int(len(t)), "runs_flagged": int((t["flag"] == "flagged").sum()), "runs_strict_only": int((t["flag"] == "strict_only").sum()),
        "days_flagged": int(t["n_bad_loose"].sum()), "value_created_total": float(t["value_created"].sum()),
        "per_model": {m: {k: int(v) for k, v in r.items()} for m, r in per_model.iterrows()},
        "per_experiment": {f"{e} | {m}": {k: int(v) for k, v in r.items()} for (e, m), r in per_exp.iterrows()},
        "implied_w_runs": dict(wc.most_common(12)),
        "e9_replay_check": replay_check(t, mech_dir),
    }
    json.dump(summary, open(os.path.join(tables_dir, "summary.json"), "w", newline="\n"), indent=1, sort_keys=False)
    print(json.dumps({k: summary[k] for k in ("runs", "runs_flagged", "runs_strict_only", "days_flagged", "value_created_total", "e9_replay_check")}, indent=1))
    print("by_cell rows", len(by), "flagged_runs rows", len(fl))


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "scan":
        scan(sys.argv[2], sys.argv[3:])
    elif stage == "tables":
        tables(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
