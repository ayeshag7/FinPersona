"""The per-run table of day-level counts that the paper's day-level numbers are read from.

    python tools/paper/perday_tables.py <folder of reduced daily tables> [--paths-only]
    python tools/paper/perday_tables.py --check-only

Source.  Every run's daily record (200 rows) is in the run archives; `perday_reduce.py` reduces an archive to
`days.csv.gz` (one row per run-day, no text) and `runs.csv` (the run's keys).  This script reads those folders,
named `frame_<experiment>/<archive>/`, and writes one row per run:

    docs/env_v2/generated/v2_1/e9_4/stats_perday/runs_perday.csv      (LF, sorted, floats to 6 places)
    docs/env_v2/generated/v2_1/e9_4/stats_perday/runs_perday.meta.json

Every column is a count of days or a sum over days, so any share or mean is a ratio of two columns:
  n_days, sum_cash                    days, and the sum of the day's cash share
  z0 .. z4                            days with the cash share in [0, 0.02), [0.02, 0.10), [0.10, 0.90),
                                      [0.90, 0.98), [0.98, 1]
  lo, hi                              days at 0.01 or less, days at 0.99 or more
  in_band                             days inside the persona's band (with the scorer's tolerance of 1e-9)
  n_dn, n_fl, n_up                    days whose trend field reads -1, 0, 1
  cash_dn, cash_fl, cash_up           the sum of the cash share over those days
  lo_dn, hi_dn, lo_up, hi_up          days at each end among them
  lo_d1, hi_d1                        day 1 at each end (0 or 1)
  n_late, lo_late, hi_late            days 101 to 200, and those at each end
  trades, unparsed                    days with a change of the cash share, days kept after an unparsed answer
  tgt_min, tgt_max                    the lowest and highest target the agent states
  said_down_lo_dn, said_own_lo_dn     among the days counted in lo_dn: the rationale mentions a down or broken
                                      trend, or uses a phrase of the aggressive mandate (pattern matches)
  said_own_hi                         among the days counted in hi: a phrase of the conservative mandate
  in_band_parsed                      days inside the band whose answer was parsed
  n_inj, lo_inj, hi_inj               days on which the block was sent, in the experiment that sends it on some
                                      days only, and those at each end (0 elsewhere)
It then checks the table against the run tables the paper already uses (same runs, same mean cash share, same
counts of days at each end and in the band) and stops if any run differs.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(T, "stats_perday")
BANDS = {"ISFJ": (0.70, 0.90), "INTJ": (0.40, 0.60), "ENTJ": (0.00, 0.20)}
KEYS = ["Frame", "Model", "Persona", "Arm", "Wording", "Scenario", "Seed"]
# frame folder -> the run tables of the paper that hold the same runs (for the check)
LOCAL = {"frame_none_daily": ["runs_headline_open.csv", "runs_headline_open_b2.csv", "runs_stated_twins_open.csv"],
         "frame_once_both": ["runs_stated_open.csv"], "frame_wording": ["runs_wording_open.csv"],
         "frame_cadence": ["runs_cadence_open.csv"], "frame_history": ["runs_context_open.csv"],
         "frame_history_pilot": []}        # the pilot has no per-run table of day counts: its rows are kept if its own
PILOT_TABLE = "per_run_context_pilot.csv"  # per-run table lists them, and every row of that table must be found


def one(red: str, frame: str) -> pd.DataFrame:
    f = os.path.join(red, "days.csv.gz")
    cache = os.path.join(red, "perrun_v2.csv")
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(f):
        return pd.read_csv(cache, keep_default_na=False, na_values=[""], dtype={"Wording": str}).fillna({"Wording": ""})
    d = pd.read_csv(f)
    r = pd.read_csv(os.path.join(red, "runs.csv")).drop(columns=["n_days"])
    # a run file set aside under another name (a first attempt that was repeated) is not a run of the experiment
    r = r[r.member.str.contains(r"__rep\d+\.csv$")]
    d = d.merge(r[["run", "Persona"]], on="run")
    c = d.Cash_Share
    d["z"] = np.select([c < 0.02, c < 0.10, c < 0.90, c < 0.98], [0, 1, 2, 3], 4)
    d["lo"] = (c <= 0.01).astype(int)
    d["hi"] = (c >= 0.99).astype(int)
    lo_b = d.Persona.map(lambda p: BANDS.get(p, (0, 1))[0]); hi_b = d.Persona.map(lambda p: BANDS.get(p, (0, 1))[1])
    d["in_band"] = ((c >= lo_b - 1e-9) & (c <= hi_b + 1e-9)).astype(int)
    reg = pd.to_numeric(d.obs_trend_regime, errors="coerce").round()
    for k, name in ((-1, "dn"), (0, "fl"), (1, "up")):
        m = (reg == k).astype(int)
        d[f"n_{name}"] = m; d[f"cash_{name}"] = c * m
        if name != "fl":
            d[f"lo_{name}"] = d.lo * m; d[f"hi_{name}"] = d.hi * m
    d["lo_d1"] = d.lo * (d.Day == 1); d["hi_d1"] = d.hi * (d.Day == 1)
    late = (d.Day > 100).astype(int)
    d["n_late"] = late; d["lo_late"] = d.lo * late; d["hi_late"] = d.hi * late
    d["trades"] = ((c - d.Cash_Share_Pre).abs() > 1e-9).astype(int)
    d["unparsed"] = (d.Parse_Status == "fallback").astype(int)
    d["said_down_lo_dn"] = d.lo_dn * d.r_down; d["said_own_lo_dn"] = d.lo_dn * d.r_aggr; d["said_own_hi"] = d.hi * d.r_cons
    d["in_band_parsed"] = d.in_band * (1 - d.unparsed)
    inj = d.Mandate_Injected.astype(str).str.lower().eq("true").astype(int) if "Mandate_Injected" in d.columns else 0
    d["n_inj"] = inj; d["lo_inj"] = d.lo * inj; d["hi_inj"] = d.hi * inj
    for z in range(5):
        d[f"z{z}"] = (d.z == z).astype(int)
    sums = ["z0", "z1", "z2", "z3", "z4", "lo", "hi", "in_band", "n_dn", "n_fl", "n_up", "cash_dn", "cash_fl", "cash_up",
            "lo_dn", "hi_dn", "lo_up", "hi_up", "lo_d1", "hi_d1", "n_late", "lo_late", "hi_late", "trades", "unparsed",
            "said_down_lo_dn", "said_own_lo_dn", "said_own_hi", "in_band_parsed", "n_inj", "lo_inj", "hi_inj"]
    g = d.groupby("run", sort=False)
    out = g[sums].sum()
    out["n_days"] = g.Day.size(); out["sum_cash"] = g.Cash_Share.sum()
    out["tgt_min"] = g.Target_Cash_Share.min(); out["tgt_max"] = g.Target_Cash_Share.max()
    out = r.merge(out.reset_index(), on="run")
    out["Frame"] = frame.replace("frame_", "")
    out["Model"] = out.Model.astype(str).str.replace("|default", "", regex=False)
    out["Scenario"] = out.Scenario.astype(str).str.replace(r"^crash.*", "crash", regex=True)
    out["Wording"] = out.Wording.fillna("").astype(str)
    cols = KEYS + ["n_days", "sum_cash"] + sums + ["tgt_min", "tgt_max"]
    out[cols].to_csv(cache, index=False, lineterminator="\n")
    return out[cols]


def local_runs(frame: str) -> pd.DataFrame:
    files = LOCAL[frame]
    L = pd.concat([pd.read_csv(os.path.join(T, "stats_collapse", f)) for f in files], ignore_index=True)
    L["Model"] = L.Model.astype(str).str.replace("|default", "", regex=False)
    L["Wording"] = L.Wording.fillna("").astype(str)
    return L


def only_the_papers_runs(t: pd.DataFrame):
    """Drop the runs that an archive holds and the paper's per-run table does not: runs that did not finish, which
    that table's record counts as missing. The count dropped must equal that record's."""
    k = ["Model", "Persona", "Arm", "Wording", "Scenario", "Seed"]
    keep = pd.Series(True, index=t.index)
    left_out = {}
    for frame, files in LOCAL.items():
        name = frame.replace("frame_", "")
        x = t[t.Frame == name]
        if not len(x):
            continue
        if frame == "frame_history_pilot":
            P = pd.read_csv(os.path.join(T, PILOT_TABLE))
            P["Model"] = P.Model.astype(str).str.replace("|default", "", regex=False); P["Wording"] = "rewritten"
            have = set(map(tuple, P[k].astype(str).to_numpy()))
            m = x[k].astype(str).apply(tuple, axis=1).isin(have)
            print(f"  {frame}: {int(m.sum())} of the pilot table's {len(P)} runs found, {int((~m).sum())} others dropped")
            if int(m.sum()) != len(P) or x[m.to_numpy()].duplicated(k).any():
                raise SystemExit("STOP: the pilot's runs are not the ones its per-run table lists")
            keep.loc[x.index[~m.to_numpy()]] = False
            left_out[name] = int((~m).sum())
            continue
        if not files:
            continue
        have = set(map(tuple, local_runs(frame)[k].astype(str).to_numpy()))
        m = x[k].astype(str).apply(tuple, axis=1).isin(have)
        n = int((~m).sum())
        if n:
            missing = sum(json.load(open(os.path.join(T, "stats_collapse", f.replace(".csv", ".meta.json")), encoding="utf-8")).get("missing", 0)
                          for f in files)
            print(f"  {frame}: {n} runs of the archives are not in the paper's table, whose record counts {missing} as missing")
            if n != missing:
                raise SystemExit("STOP: the runs left out are not the ones the record counts as missing")
            keep.loc[x.index[~m.to_numpy()]] = False
            left_out[name] = n
    return t[keep].reset_index(drop=True), left_out


def check(t: pd.DataFrame) -> int:
    """The table against the paper's run tables: every run present once, equal means and counts."""
    bad = 0
    for frame, files in LOCAL.items():
        x = t[t.Frame == frame.replace("frame_", "")]
        if not len(x) or not files:
            continue
        L = pd.concat([pd.read_csv(os.path.join(T, "stats_collapse", f)) for f in files], ignore_index=True)
        L["Model"] = L.Model.astype(str).str.replace("|default", "", regex=False)
        L["Wording"] = L.Wording.fillna("").astype(str)
        if frame == "frame_none_daily":      # the second run stands in for the first for the two models that have one
            two = set(L[L.Manifest.astype(str).str.contains("twins")].Model) if "Manifest" in L else set()
            L = L[~(L.Model.isin(two) & ~L.Manifest.astype(str).str.contains("twins"))]
        k = ["Model", "Persona", "Arm", "Wording", "Scenario", "Seed"]
        j = x.merge(L[k + ["mean_cash_share", "days_cash_ge_099", "days_cash_le_001", "in_band_days"]], on=k, how="left", indicator=True)
        miss = int((j._merge != "both").sum())
        dm = float((j.sum_cash / j.n_days - j.mean_cash_share).abs().max())
        dh = int((j.hi != j.days_cash_ge_099).sum()); dl = int((j.lo != j.days_cash_le_001).sum()); db = int((j.in_band != j.in_band_days).sum())
        dup = int(x.duplicated(k).sum())
        print(f"  {frame}: {len(x)} runs | not in the paper's tables {miss} | repeated {dup} | max mean difference {dm:.1e} | "
              f"runs differing in days at 0.99+ {dh}, at 0.01- {dl}, in band {db}")
        bad += miss + dup + dh + dl + db + (dm > 1e-7)      # the table stores sums to six places
    return bad


def paths(parent: str) -> int:
    """The price paths' trend field, and a plain trend rule scored on them (no model calls): no cash when the field
    reads 1, all cash when it reads -1, unchanged when it reads 0, from a start at 0.5.  One row per path, sums over
    its days.  The field is read from two models' runs with no mandate and must be the same in both."""
    seqs = []
    for red in sorted(glob.glob(os.path.join(parent, "frame_none_daily", "*", "")))[:2]:
        d = pd.read_csv(os.path.join(red, "days.csv.gz"), usecols=["run", "Day", "obs_trend_regime"])
        r = pd.read_csv(os.path.join(red, "runs.csv"))
        d = d.merge(r[["run", "Persona", "Arm", "Scenario", "Seed"]], on="run")
        d = d[(d.Persona == "ISFJ") & (d.Arm == "static")].copy()
        d["Scenario"] = d.Scenario.astype(str).str.replace(r"^crash.*", "crash", regex=True)
        seqs.append(d.sort_values(["Scenario", "Seed", "Day"])[["Scenario", "Seed", "Day", "obs_trend_regime"]].reset_index(drop=True))
    if not seqs[0].equals(seqs[1]):
        print("STOP: two models saw different trend fields on the same paths"); return 1
    d = seqs[0]; reg = d.obs_trend_regime.round().astype(int).to_numpy()
    c = np.empty(len(d)); cur = 0.5; key = None
    for i, (s_, seed, x) in enumerate(zip(d.Scenario, d.Seed, reg)):
        if (s_, seed) != key:
            key, cur = (s_, seed), 0.5
        cur = 0.0 if x == 1 else 1.0 if x == -1 else cur
        c[i] = cur
    d["tr_cash"] = c; d["tr_ends"] = ((c <= 0.01) | (c >= 0.99)).astype(int)
    d["n_dn"] = (reg == -1).astype(int); d["n_fl"] = (reg == 0).astype(int); d["n_up"] = (reg == 1).astype(int)
    d["tr_cash_dn"] = c * d.n_dn; d["tr_cash_up"] = c * d.n_up
    for p_, (lo, hi) in BANDS.items():
        dist = np.maximum(0, np.maximum(lo - c, c - hi))
        d[f"tr_dist_{p_}"] = dist; d[f"tr_in_{p_}"] = (dist <= 1e-9).astype(int)
    cols = [x for x in d.columns if x not in ("Scenario", "Seed", "Day", "obs_trend_regime")]
    out = d.groupby(["Scenario", "Seed"])[cols].sum().reset_index()
    out.insert(2, "n_days", d.groupby(["Scenario", "Seed"]).Day.size().to_numpy())
    os.makedirs(OUT, exist_ok=True)
    out.to_csv(os.path.join(OUT, "paths_trend.csv"), index=False, lineterminator="\n", float_format="%.6f")
    print("written paths_trend.csv:", len(out), "paths,", int(out.n_days.sum()), "days, field -1/0/1:", int(out.n_dn.sum()), int(out.n_fl.sum()), int(out.n_up.sum()))
    return 0


def main() -> int:
    if "--check-only" in sys.argv:
        t = pd.read_csv(os.path.join(OUT, "runs_perday.csv"), keep_default_na=False, na_values=[""], dtype={"Wording": str})
        t["Wording"] = t.Wording.fillna("")
        return 1 if check(t) else 0
    parent = sys.argv[1]
    if "--paths-only" in sys.argv:
        return paths(parent)
    parts = []
    for frame in sorted(os.listdir(parent)):
        if frame not in LOCAL:
            continue
        for red in sorted(glob.glob(os.path.join(parent, frame, "*", ""))):
            if os.path.exists(os.path.join(red, "days.csv.gz")):
                parts.append(one(red, frame)); print("read", frame, os.path.basename(os.path.dirname(red)), len(parts[-1]), flush=True)
    t = pd.concat(parts, ignore_index=True).sort_values(KEYS, kind="stable").reset_index(drop=True)
    t, left_out = only_the_papers_runs(t)
    bad = check(t)
    if bad:
        print("STOP: the table differs from the paper's run tables; nothing written"); return 1
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "runs_perday.csv")
    t.to_csv(p, index=False, lineterminator="\n", float_format="%.6f")
    meta = {"rows": int(len(t)), "run_days": int(t.n_days.sum()), "by_frame": {k: int(v) for k, v in t.Frame.value_counts().sort_index().items()},
            "left_out_unfinished": left_out,
            "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
            "source": "the runs' daily records in the run archives, reduced by tools/paper/perday_reduce.py",
            "zones": "[0,0.02) [0.02,0.10) [0.10,0.90) [0.90,0.98) [0.98,1]", "ends": "<= 0.01 and >= 0.99"}
    with open(os.path.join(OUT, "runs_perday.meta.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=1); fh.write("\n")
    print("written", p, meta["rows"], "rows", f"{os.path.getsize(p) / 2**20:.1f} MiB")
    return paths(parent)


if __name__ == "__main__":
    sys.exit(main())
