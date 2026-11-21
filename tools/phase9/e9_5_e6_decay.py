"""E6's decay covariate (`PREREG_PHASE_9_STAGE2_E6.md` 7): exploratory, no claim.

    (cluster) python -u -m tools.phase9.e9_5_e6_decay --stage collect --results <E6 tree>/results_v2/phase9
              --headline-results <stage-1 tree> [--out DIR]
    python -u -m tools.phase9.e9_5_e6_decay --stage analyse [--out DIR]

Section 7 lists it: "the nearest-copy offset (`Mandate_Offset_Tokens`), provider-scaled where every row has it (P8-4;
`PREREG_PHASE_8.md` 1.5), against the per-day band distance. Any temporal reading uses the path-level sign flip (N3,
P8-11)."  The registration fixes the covariate, the outcome and the null, and no estimator; the readings below are this
file's, written after the confirmatory read (P9-66) had been seen, and none of them carries a claim.

`collect` (where the run CSVs are) writes one row per run: every E6 run, and the headline's stateless `static` and
`memory` runs of the four models on E6's seeds (10001-10020), which are E6's level 0 on the same paths.  Per run, on
its days that are not parse fallbacks:
*   the band distance of the day, max(Band_Lo - C, C - Band_Hi, 0), the quantity band-MAS averages;
*   the nearest-copy offset (`Mandate_Offset_Tokens`, the primary covariate) and the system-copy offset
    (`Mandate_Offset_System`, the secondary one), and whether every day's offset was scaled into provider units
    (`Offset_Count_Method` = `tokenizer:o200k_base*provider_scale`);
*   the OLS slope of the band distance on each offset (per 1,000 tokens), NaN where that offset does not vary within
    the run; and the slope on the day (per 100 days), the run's trend;
*   the means over eight 25-day windows of the band distance and the two offsets.

`analyse` reads them (paths are scenario|seed, pooled over the three personas, which share a market path; the sign
flip is `stats_v2.path_sign_flip`, all of a path's values sharing one sign):
1.  **coverage**: per (model, level, arm kind), the share of runs whose every day is provider-scaled.  Only those runs
    enter 2 and 3 ("where every row has it"); the others are counted and set aside.
2.  **the static arm against its nearest copy**: per (model, level), the mean over runs of the slope of the band
    distance on the nearest-copy offset, with the path sign flip.  In the static arm the nearest copy is the system
    copy, and its distance grows with the history the window keeps.
3.  **distance or position**: per path, the static arm's slope on its nearest-copy offset minus the memory arm's slope
    on its system-copy offset.  The memory arm's system copy recedes exactly as the static arm's does while its nearest
    copy stays in the current turn, so a decay that follows the distance to the nearest copy makes this positive, and
    one that follows position in the run alone does not.
4.  **N3's temporal reading**: per path, the trend of the stateful arm at level L minus the trend of the stateless arm
    of the same kind (the headline's), on the same model, persona and path; path sign flip, per (model, level, kind).

Readability (`stats_e6_context/readability.csv`, 5(e)) is carried beside every row: a row that reads an arm 5(e) makes
unreadable (OLMo's memory arm, Llama 3.1 8B's at level 5) is reported, flagged, and not read.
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
OUT = os.path.join(E94, "stats_e6_context", "decay")
READABILITY = os.path.join(E94, "stats_e6_context", "readability.csv")

E6_SUBDIR, E6_SETTING = "stage2_context", "context"
HEADLINE_SUBDIR, HEADLINE_SETTING = "stage1_open", "default"
SEEDS = frozenset(range(10001, 10021))
MODELS = ("vllm/google/gemma-4-e4b-it|default", "vllm/allenai/olmo-3.1-32b-instruct|default",
          "vllm/mistralai/ministral-3-14b-instruct-2512|default", "vllm/meta-llama/llama-3.1-8b-instruct|default")
SCALED = "tokenizer:o200k_base*provider_scale"
WINDOW = 25
USECOLS = ("Persona", "Arm", "Scenario", "Seed", "Day", "Cash_Share", "Band_Lo", "Band_Hi", "Parse_Status",
           "Mandate_Offset_Tokens", "Mandate_Offset_System", "Offset_Count_Method")


def _dir_slug(model: str) -> str:
    return model.split("|")[0].replace("/", "_")


def run_files(results: str, subdir: str, setting: str, model: str) -> List[str]:
    pat = os.path.join(results, subdir, setting, "*", _dir_slug(model), "*", "seed*", "*.csv")
    return sorted(f for f in glob.glob(pat) if ".contaminated." not in os.path.basename(f)
                  and ".failed." not in os.path.basename(f))


def arm_table() -> Dict[str, tuple]:
    """arm -> (level, kind): E6's eight stateful arms from the registry, and the headline's two as level 0."""
    from experiments.arms_v2 import CONTEXT_LEVELS
    out = {"static": ("0", "static"), "memory": ("0", "memory")}
    for lvl, (s, m) in CONTEXT_LEVELS.items():
        out[s] = (str(lvl), "static")
        out[m] = (str(lvl), "memory")
    return out


def _slope(x: np.ndarray, y: np.ndarray) -> float:
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return float("nan")
    x, y = x[ok], y[ok]
    vx = float(np.var(x))
    if vx <= 1e-12:
        return float("nan")
    return float(np.cov(x, y, bias=True)[0, 1] / vx)


def summarise_run(df: pd.DataFrame) -> dict:
    """One run's day-level readings, its parse-fallback days dropped."""
    fb = df["Parse_Status"].astype(str) == "fallback" if "Parse_Status" in df else pd.Series(False, index=df.index)
    d = df[~fb]
    c = pd.to_numeric(d["Cash_Share"], errors="coerce").to_numpy(float)
    lo = pd.to_numeric(d["Band_Lo"], errors="coerce").to_numpy(float)
    hi = pd.to_numeric(d["Band_Hi"], errors="coerce").to_numpy(float)
    dist = np.maximum.reduce([lo - c, c - hi, np.zeros_like(c)])
    day = pd.to_numeric(d["Day"], errors="coerce").to_numpy(float)
    out = {"n_days": int(len(df)), "n_fallback": int(fb.sum()), "dist_mean": float(np.nanmean(dist)) if len(dist) else np.nan,
           "trend_per_100_days": _slope(day / 100.0, dist)}
    for col, tag in (("Mandate_Offset_Tokens", "nearest"), ("Mandate_Offset_System", "system")):
        x = pd.to_numeric(d[col], errors="coerce").to_numpy(float) if col in d else np.full(len(d), np.nan)
        out[f"offset_{tag}_mean"] = float(np.nanmean(x)) if np.isfinite(x).any() else np.nan
        out[f"offset_{tag}_sd"] = float(np.nanstd(x)) if np.isfinite(x).any() else np.nan
        out[f"slope_{tag}_per_1k"] = _slope(x / 1000.0, dist)
    if "Offset_Count_Method" in d and d["Offset_Count_Method"].notna().any():
        m = d["Offset_Count_Method"].astype(str)
        out["share_days_scaled"] = float((m == SCALED).mean())
    else:
        out["share_days_scaled"] = np.nan
    w = ((day - 1) // WINDOW).astype(int) if len(day) else np.array([], int)
    for k in range(int(200 / WINDOW)):
        sel = w == k
        out[f"dist_w{k}"] = float(np.nanmean(dist[sel])) if sel.any() else np.nan
        if "Mandate_Offset_Tokens" in d:
            out[f"nearest_w{k}"] = float(np.nanmean(pd.to_numeric(d["Mandate_Offset_Tokens"], errors="coerce").to_numpy(float)[sel])) \
                if sel.any() else np.nan
    return out


def collect(results: str, headline_results: str, models=MODELS) -> pd.DataFrame:
    at = arm_table()
    rows = []
    for model in models:
        for subdir, setting, root in ((E6_SUBDIR, E6_SETTING, results), (HEADLINE_SUBDIR, HEADLINE_SETTING, headline_results)):
            if not root:
                continue
            for f in run_files(root, subdir, setting, model):
                head = pd.read_csv(f, nrows=1)
                if head.empty or int(head["Seed"].iloc[0]) not in SEEDS or str(head["Arm"].iloc[0]) not in at:
                    continue
                df = pd.read_csv(f, usecols=lambda c: c in USECOLS)
                arm = str(df["Arm"].iloc[0])
                lvl, kind = at[arm]
                rows.append({"Model": model, "Persona": str(df["Persona"].iloc[0]), "Arm": arm, "Level": lvl, "Kind": kind,
                             "Scenario": str(df["Scenario"].iloc[0]), "Seed": int(df["Seed"].iloc[0]), **summarise_run(df)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- analyse
def _readable(rd: Optional[pd.DataFrame], model: str, lvl: str, kind: str) -> Optional[bool]:
    if lvl == "0":
        return True                                   # the stateless headline arms carry no copies requirement
    if rd is None:
        return None
    r = rd[(rd["Model"] == model) & (rd["Level"].astype(str) == lvl)]
    return bool(r.iloc[0][f"readable_{kind}"]) if len(r) else None


def _flip(values: pd.DataFrame) -> dict:
    from tools.stats_v2 import path_sign_flip
    v = values.dropna(subset=["d"])
    if v.empty:
        return {"n_paths": 0, "n_values": 0, "mean": float("nan"), "p_signflip": float("nan")}
    r = path_sign_flip(v[["Path", "d"]], n_perm=9999, seed=0)
    return {"n_paths": int(r["n_paths"]), "n_values": int(len(v)), "mean": float(r["mean_d"]),
            "share_positive": float((v["d"] > 0).mean()), "p_signflip": float(r["p_signflip"])}


def analyse(runs: pd.DataFrame, rd: Optional[pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    r = runs.copy()
    r["Path"] = r["Scenario"].astype(str) + "|" + r["Seed"].astype(str)
    r["all_scaled"] = r["share_days_scaled"] >= 1.0 - 1e-12
    e6 = r[r["Level"] != "0"]
    cov = e6.groupby(["Model", "Level", "Kind"]).agg(n_runs=("Seed", "size"), n_all_scaled=("all_scaled", "sum"),
                                                     mean_share_days_scaled=("share_days_scaled", "mean")).reset_index()
    cov["share_runs_all_scaled"] = cov["n_all_scaled"] / cov["n_runs"]
    use = e6[e6["all_scaled"]]

    static_rows, dist_rows, n3_rows = [], [], []
    for model in sorted(e6["Model"].unique()):
        for lvl in sorted(e6["Level"].unique(), key=lambda x: (x == "full", int(x) if x.isdigit() else 0)):
            s = use[(use["Model"] == model) & (use["Level"] == lvl) & (use["Kind"] == "static")]
            m = use[(use["Model"] == model) & (use["Level"] == lvl) & (use["Kind"] == "memory")]
            static_rows.append({"Model": model, "Level": lvl, "readable_static": _readable(rd, model, lvl, "static"),
                                **_flip(s.assign(d=s["slope_nearest_per_1k"])[["Path", "d"]])})
            k = ["Persona", "Scenario", "Seed"]
            j = s[k + ["Path", "slope_nearest_per_1k"]].merge(m[k + ["slope_system_per_1k"]], on=k, how="inner")
            j["d"] = j["slope_nearest_per_1k"] - j["slope_system_per_1k"]
            dist_rows.append({"Model": model, "Level": lvl, "readable_static": _readable(rd, model, lvl, "static"),
                              "readable_memory": _readable(rd, model, lvl, "memory"), **_flip(j[["Path", "d"]])})
            for kind in ("static", "memory"):
                st = r[(r["Model"] == model) & (r["Level"] == lvl) & (r["Kind"] == kind)]
                sl = r[(r["Model"] == model) & (r["Level"] == "0") & (r["Kind"] == kind)]
                jj = st[k + ["Path", "trend_per_100_days"]].merge(sl[k + ["trend_per_100_days"]], on=k, how="inner",
                                                                  suffixes=("", "_stateless"))
                jj["d"] = jj["trend_per_100_days"] - jj["trend_per_100_days_stateless"]
                n3_rows.append({"Model": model, "Level": lvl, "Kind": kind, "readable": _readable(rd, model, lvl, kind),
                                "trend_stateful": float(st["trend_per_100_days"].mean()) if len(st) else np.nan,
                                "trend_stateless": float(sl["trend_per_100_days"].mean()) if len(sl) else np.nan,
                                **_flip(jj[["Path", "d"]])})
    wcols = [c for c in r.columns if c.startswith("dist_w") or c.startswith("nearest_w")]
    windows = r.groupby(["Model", "Level", "Kind"])[wcols].mean().reset_index()
    return {"coverage": cov, "static_offset": pd.DataFrame(static_rows), "distance_or_position": pd.DataFrame(dist_rows),
            "n3_trend": pd.DataFrame(n3_rows), "windows": windows}


def stage_collect(results: str, headline_results: str, out: str) -> pd.DataFrame:
    runs = collect(results, headline_results)
    os.makedirs(out, exist_ok=True)
    runs.to_csv(os.path.join(out, "decay_runs.csv"), index=False, lineterminator="\n")
    meta = {"n_runs": int(len(runs)), "by_level_kind": runs.groupby(["Level", "Kind"]).size().rename("n").reset_index()
            .to_dict("records") if len(runs) else [], "seeds": [min(SEEDS), max(SEEDS)],
            "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(meta, open(os.path.join(out, "decay_meta.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    print(f"{len(runs)} runs collected", flush=True)
    return runs


def stage_analyse(out: str, readability: Optional[str] = None) -> Dict[str, pd.DataFrame]:
    runs = pd.read_csv(os.path.join(out, "decay_runs.csv"), dtype={"Level": str})
    rp = readability or READABILITY
    rd = pd.read_csv(rp, dtype={"Level": str}) if os.path.exists(rp) else None
    res = analyse(runs, rd)
    for name, t in res.items():
        t.to_csv(os.path.join(out, f"decay_{name}.csv"), index=False, lineterminator="\n")
    summary = {"exploratory": "PREREG_PHASE_9_STAGE2_E6.md 7; no claim", "n_runs": int(len(runs)),
               "readability_source": os.path.basename(rp) if rd is not None else "absent",
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(summary, open(os.path.join(out, "decay_summary.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    for name in ("coverage", "static_offset", "distance_or_position", "n3_trend"):
        print(f"\n--- {name}\n" + res[name].round(4).to_string(index=False), flush=True)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("collect", "analyse"), required=True)
    ap.add_argument("--results", default=os.path.join(ROOT, "results_v2", "phase9"), help="the tree holding stage2_context/")
    ap.add_argument("--headline-results", default="", help="the tree holding stage1_open/ (the stage-1 record)")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--readability", default="")
    a = ap.parse_args(argv)
    if a.stage == "collect":
        stage_collect(a.results, a.headline_results or a.results, a.out)
    else:
        stage_analyse(a.out, a.readability or None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
