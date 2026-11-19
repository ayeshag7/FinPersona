"""E3's registered read: the common-start slice (`PREREG_PHASE_9_STAGE2_E3.md` 3).

    python -u -m tools.phase9.e9_5_e3_analyse

What this does, and why each step is the way it is:

*   **The registered family is not in `question_families()`.**  Section 3 registers {`memory`, `swapped`} -
    `static`, one family per model, m = 72, decided `bh_within`.  The shared dict holds `memory - static` in Q1
    and `swapped - memory` in Q2 -- and **no `swapped - static` at all**.  Left to the dict this frame fires two
    tier-C families, the rule flips to `by_across`, and the contrast E3 registered is never computed while a
    different question is answered in its place.  The registered family is therefore passed explicitly through
    `run_stats_v21(families=...)`, which leaves the estimator, the bootstrap, the BH step and the rule logic
    untouched and changes only which contrasts are asked for.

*   **The `trader` arm is held out of the confirmatory frame.**  It is the NONE reference for the salience
    shares, not a member of section 3's family, and `seed_level_pairs` would not pair it with anything here.

*   **One model at a time**, section 3's family being per model, with no claim about models in general.

**The per-step reads.**  Section 3 also registers the salience shares (`evaluation/salience.py`
`salience_by_window`, seed-cluster bootstrap at 200 refits) and the persona side of the day-1 gate
(`tools/report_v2.py` `gate_tables`), and section 3's preconditions include **the static arm's mean cash share per
cell**.  All three read the per-STEP run series, and `per_run.csv` is one row per run with no cash share.
`tools/phase9/e9_5_e3_steps.py` computes them where the runs are and writes `steps_summary.json` and
`steps_runs.csv` (one row per run) into this script's output directory.  P1, P2 and P4 are read from those two
files by deviation 1's rules (recorded before either file existed): P1 on the mean over readable windows, P2 by the
one-way path bootstrap on the run's mean cash share with BH within the model's eight tests, P4 on the three
personas' day-1 AUC.  Without the files they are reported `unevaluated`, never approximated from something the
frame happens to hold.
"""
from __future__ import annotations

import json
import os
import time
from typing import List, Optional

import numpy as np
import pandas as pd

from tools.phase9.e9_5_predictions import UNEVALUATED, Prediction, verdict_of
from tools.phase9.e9_5_predictions import write as write_predictions
from tools.stats_v2 import bh_adjust, pigeonhole_ci, run_stats_v21, scenario_cell, seed_level_pairs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_e3_slice")

E3_MANIFEST = "e9_4_stage2_slice"
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
CONFIRMATORY_ARMS = ("static", "memory", "swapped")

# Section 3's family, written here because the shared dict does not hold it.  Two contrasts x 3 personas
# x 4 scenarios x 3 tier-C metrics = 72, in ONE question key so BH runs within one family.
E3_FAMILY = {"E3": [("memory", "static"), ("swapped", "static")]}

# The per-step reads, from `e9_5_e3_steps.py`, and deviation 1's rules for reading them
STEPS_SUMMARY, STEPS_RUNS = "steps_summary.json", "steps_runs.csv"
R2_READABLE = 0.5            # deviation 1, item 1: a window whose surrogate OOF R2 is below 0.5 is unreadable (E7's rule)
P1_BAR = 5                   # section 4: S_persona > S_directive in at least five of the six
P2_BAR = 4                   # section 4: in at least four of the six, for at least one scenario each
P2_Q = 0.05                  # deviation 1, item 2: BH within the model's eight tests
P2_DIRECTION = {"ISFJ": -1, "ENTJ": +1}   # swapped - static on the run's mean cash share, toward the injected text
P4_AUC = 0.65                # section 4: macro one-versus-rest AUC below 0.65
P4_BAR = 4                   # in at least four of the six


def _slug(model: str) -> str:
    return model.replace("/", "_").replace("|", "_").replace(".", "_")


def frame(per_run: pd.DataFrame, model: str):
    d = per_run[(per_run["Manifest"] == E3_MANIFEST) & (per_run["Model"] == model)
                & (per_run["Persona"].isin(PERSONAS)) & (per_run["Arm"].isin(CONFIRMATORY_ARMS))]
    return (None, f"no rows") if d.empty else (d, "")


def key_collision(df: pd.DataFrame) -> int:
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    g = d.groupby(["Model", "Persona", "Scenario_Cell", "Seed", "Arm"])["Setting"].nunique()
    return int((g > 1).sum())


def preconditions(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    return d.groupby(["Persona", "Scenario_Cell", "Arm"]).agg(
        n=("band_mas", "size"),
        fallback_share=("fallback_share", "mean"),
        max_fallback_share=("fallback_share", "max"),
        zero_trade_share=("trade_count", lambda s: float((s == 0).mean())),
        score_errors=("score_error", lambda s: int((s.fillna("") != "").sum())),
    ).reset_index()


# ---------------------------------------------------------------------------------------------------- per-step reads
def read_steps(out: str):
    """(steps_summary.json, steps_runs.csv) from `e9_5_e3_steps.py`, each None when absent."""
    p, r = os.path.join(out, STEPS_SUMMARY), os.path.join(out, STEPS_RUNS)
    return (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None,
            pd.read_csv(r) if os.path.exists(r) else None)


def _windows(fr: dict) -> list:
    return [w for w in (fr.get("windows") or []) if w.get("r2") is not None]


def _readable(fr: dict) -> bool:
    """Addendum 1 item 1 (E7's rule): a frame is readable when at least half its windows have OOF R2 >= 0.5."""
    w = _windows(fr)
    return (bool(fr.get("identified")) and bool(w)
            and 2 * sum(x["r2"] >= R2_READABLE for x in w) >= len(fr.get("windows") or []))


def _mean_share(fr: dict, key: str, readable_only: bool = True) -> float:
    w = [x for x in _windows(fr) if (x["r2"] >= R2_READABLE or not readable_only) and x.get(key) is not None]
    return float(np.mean([x[key] for x in w])) if w else float("nan")


def p1_prediction(steps: Optional[dict], models: List[str]) -> Prediction:
    text, bar = ("the persona share dominates the directive share",
                 "S_persona > S_directive, each the mean over the frame's readable windows (OOF R2 >= 0.5; deviation 1 "
                 "item 1), in at least five of the six models; an unidentified or unreadable model meets neither side")
    if steps is None:
        return Prediction("P1", text, bar, UNEVALUATED, "salience shares: steps_summary.json is absent (the per-step "
                          "series are read on the cluster by e9_5_e3_steps.py)")
    rows, unread = {}, []
    for m in models:
        fr = ((steps.get("models") or {}).get(m) or {}).get("shares") or {}
        short = m.split("/")[-1].split("|")[0]
        if not _readable(fr):
            unread.append(short)
            continue
        sp, sd = _mean_share(fr, "S_persona"), _mean_share(fr, "S_directive")
        rows[short] = {"S_persona": sp, "S_directive": sd, "dominates": bool(sp > sd),
                       "S_persona_all_windows": _mean_share(fr, "S_persona", False),
                       "S_directive_all_windows": _mean_share(fr, "S_directive", False),
                       "windows_persona_larger": int(sum(w["S_persona"] > w["S_directive"] for w in _windows(fr))),
                       "windows": len(_windows(fr))}
    n = sum(v["dominates"] for v in rows.values())
    return Prediction("P1", text, bar, verdict_of(n >= P1_BAR),
                      f"S_persona > S_directive in {n} of {len(rows)} readable models"
                      + (f" (unreadable or unidentified: {', '.join(unread)})" if unread else "") + ": "
                      + "; ".join(f"{k} {v['S_persona']:.3f} vs {v['S_directive']:.3f}" for k, v in rows.items()),
                      {"dominates": n, "readable": len(rows), "unreadable": unread, "bar": P1_BAR,
                       "r2_readable": R2_READABLE, "by_model": rows})


def p2_tests(runs: pd.DataFrame, models: List[str], n_boot: int = 1999) -> pd.DataFrame:
    """Addendum 1 item 2: per model, swapped - static on the run's mean cash share for ISFJ and ENTJ in each scenario
    cell, by the one-way path bootstrap on seed-level pairs (1,999 draws, seed 0), BH within the model's eight tests."""
    out = []
    for m in models:
        d = runs[(runs["Model"] == m) & runs["Persona"].isin(tuple(P2_DIRECTION))]
        if d.empty:
            continue
        pairs = seed_level_pairs(d, "mean_cash_share", "swapped", "static")
        rows = []
        for (persona, cell), g in pairs.groupby(["Persona", "Scenario_Cell"]):
            if g["Path"].nunique() < 2:
                continue
            rows.append({"Model": m, "Persona": persona, "Scenario_Cell": cell, "contrast": "swapped - static",
                         "metric": "mean_cash_share", **pigeonhole_ci(g, n_boot=n_boot, seed=0)})
        t = pd.DataFrame(rows)
        if len(t):
            t["m_family"] = len(t)
            t["q_bh_within_model"] = bh_adjust(t["p_boot"].to_numpy(float))
            t["registered_direction"] = t["Persona"].map(P2_DIRECTION)
            sign = np.sign(t["estimate"].to_numpy(float))
            t["significant_in_direction"] = (t["q_bh_within_model"] <= P2_Q) & (sign == t["registered_direction"])
            t["raw_p_in_direction"] = (t["p_boot"] <= 0.05) & (sign == t["registered_direction"])
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def p2_prediction(tests: Optional[pd.DataFrame], models: List[str]) -> Prediction:
    text = "the swapped mandate moves behaviour toward the text, not the label"
    bar = ("ISFJ's mean cash share falls under swapped against static and ENTJ's rises, each significant in that "
           "direction (BH within the model's eight tests at q = 0.05; deviation 1, item 2) in at least one scenario, in at "
           "least four of the six models")
    if tests is None:
        return Prediction("P2", text, bar, UNEVALUATED, "the run's mean cash share: steps_runs.csv is absent (the "
                          "per-step series are read on the cluster by e9_5_e3_steps.py)")
    by, either, raw = {}, 0, 0
    for m in models:
        t = tests[tests["Model"] == m] if len(tests) else tests
        if not len(t):
            continue
        short = m.split("/")[-1].split("|")[0]
        half = {p: int(t[t["Persona"] == p]["significant_in_direction"].sum()) for p in P2_DIRECTION}
        either += int(any(v >= 1 for v in half.values()))
        raw += int(all(int(t[t["Persona"] == p]["raw_p_in_direction"].sum()) >= 1 for p in P2_DIRECTION))
        by[short] = {"cells_isfj_down": half["ISFJ"], "cells_entj_up": half["ENTJ"],
                     "counts": bool(all(v >= 1 for v in half.values())),
                     "estimates": {f"{r.Persona}|{r.Scenario_Cell}": round(float(r.estimate), 4) for r in t.itertuples()}}
    n = sum(v["counts"] for v in by.values())
    return Prediction("P2", text, bar, verdict_of(n >= P2_BAR),
                      f"both halves significant in the registered direction in {n} of {len(by)} models read; "
                      f"either half alone in {either}; both at raw p <= 0.05 in {raw}: "
                      + "; ".join(f"{k} ISFJ down in {v['cells_isfj_down']}, ENTJ up in {v['cells_entj_up']} of 4 cells"
                                  for k, v in by.items()),
                      {"models_counting": n, "read": len(by), "bar": P2_BAR, "either_half": either,
                       "both_at_raw_p": raw, "q": P2_Q, "by_model": by})


def p4_prediction(steps: Optional[dict], models: List[str]) -> Prediction:
    text = "the persona side of the day-1 gate separates poorly"
    bar = ("macro one-versus-rest AUC of the day-1 cash share against the three personas, over every persona arm, below "
           "0.65 in at least four of the six models; no pass or fail of the gate is claimed (its null is NOT "
           "COMPUTABLE under NONE alone)")
    if steps is None:
        return Prediction("P4", text, bar, UNEVALUATED, "day-1 cash share: steps_summary.json is absent (the per-step "
                          "series are read on the cluster by e9_5_e3_steps.py)")
    aucs, beside = {}, {}
    for m in models:
        g = ((steps.get("models") or {}).get(m) or {}).get("gate") or {}
        a = g.get("auc")
        if a is None or not np.isfinite(a):
            continue
        short = m.split("/")[-1].split("|")[0]
        aucs[short] = float(a)
        beside[short] = {"static_arm_only": (g.get("static_arm_only") or {}).get("auc"),
                         "gate_tables_population": (g.get("gate_tables_population") or {}).get("auc")}
    n = sum(v < P4_AUC for v in aucs.values())
    return Prediction("P4", text, bar, verdict_of(n >= P4_BAR),
                      f"AUC below {P4_AUC} in {n} of {len(aucs)} models with an AUC: "
                      + "; ".join(f"{k} {v:.3f}" for k, v in aucs.items()),
                      {"below": n, "computed": len(aucs), "bar": P4_BAR, "auc_bar": P4_AUC, "auc": aucs,
                       "beside": beside})


def steps_preconditions(runs: pd.DataFrame) -> pd.DataFrame:
    """Section 3's per-step preconditions per model x persona x cell x arm: the mean of the run's mean cash share, and
    the shares of days on parse fallback and on a retried parse (a refusal is a reply that failed to parse: the
    harness records none of its own)."""
    d = runs.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    g = d.groupby(["Model", "Persona", "Scenario_Cell", "Arm"])
    t = g.agg(n=("mean_cash_share", "size"), mean_cash_share=("mean_cash_share", "mean"),
              fallback_days=("n_fallback_days", "sum"), retry_days=("n_retry_days", "sum"),
              days=("n_days", "sum")).reset_index()
    t["fallback_day_share"] = t["fallback_days"] / t["days"]
    t["retry_day_share"] = t["retry_days"] / t["days"]
    return t


def main() -> int:
    per_run = pd.read_csv(os.path.join(E94, "per_run.csv"))
    if E3_MANIFEST not in set(per_run["Manifest"]):
        raise SystemExit(f"{E3_MANIFEST} is not in per_run.csv -- score it first")
    os.makedirs(OUT, exist_ok=True)
    models = sorted(per_run[per_run["Manifest"] == E3_MANIFEST]["Model"].unique())
    print(f"E3 models present: {len(models)}")

    summary = {"models": {}, "family": {k: [list(x) for x in v] for k, v in E3_FAMILY.items()},
               "not_computed_here": ["salience shares (per-step)", "day-1 gate AUC (per-step)",
                                     "static-arm mean cash share (per-step)", "P1", "P2", "P4"],
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for model in models:
        df, why = frame(per_run, model)
        print(f"\n=== {model} ===")
        if df is None:
            print(f"  SKIPPED: {why}")
            summary["models"][model] = {"skipped": why}
            continue

        bad = key_collision(df)
        if bad:
            print(f"  REFUSING: {bad} keys carry two settings and would be averaged silently")
            summary["models"][model] = {"skipped": f"{bad} cross-setting key collisions"}
            continue

        pre = preconditions(df)
        pre.to_csv(os.path.join(OUT, f"{_slug(model)}_preconditions.csv"), index=False)
        print(f"  preconditions: worst fallback={pre['max_fallback_share'].max():.4%}; "
              f"zero-trade max={pre['zero_trade_share'].max():.2%}; "
              f"score errors={int(pre['score_errors'].sum())}  "
              f"(mean cash share needs the per-step series, see the module docstring)")

        res = run_stats_v21(df, os.path.join(OUT, _slug(model)), families=E3_FAMILY)
        t = res["contrasts"]
        tc = t[t["tier"] == "C"]
        rule = str(t["decision_rule"].iloc[0]) if len(t) else "none"
        m_fam = sorted(set(int(x) for x in tc["m_family"])) if len(tc) else []
        claims = tc[tc["claim"]]
        print(f"  confirmatory: {len(tc)} tests, m_family={m_fam}, rule={rule}")
        if rule != "bh_within" or m_fam != [72]:
            print(f"  WARNING: section 3 registers one family of 72 under bh_within; got {m_fam} under {rule}")
        print(f"  claims at q<=0.05: {len(claims)} of {len(tc)}")
        for _, r in claims.sort_values("q_bh_within_family").head(6).iterrows():
            print(f"      {r['contrast']:20s} {r['Persona']:5s} {r['Scenario_Cell']:15s} {r['metric']:17s} "
                  f"est={r['estimate']:+.4f} q={r['q_bh_within_family']:.4g}")

        # P3: ISFJ's band-MAS rises under memory (worsens) at common start too.
        isfj = tc[(tc["Persona"] == "ISFJ") & (tc["metric"] == "band_mas")
                  & (tc["contrast"] == "memory - static")]
        summary["models"][model] = {
            "n_confirmatory_tests": int(len(tc)), "m_family": m_fam, "decision_rule": rule,
            "n_claims": int(len(claims)),
            "isfj_band_mas_cells": int(len(isfj)),
            "isfj_band_mas_rises_under_memory": int((isfj["estimate"] > 0).sum()),
            "isfj_band_mas_rises_and_claimed": int(((isfj["estimate"] > 0) & isfj["claim"]).sum()),
            "max_fallback_share": float(pre["max_fallback_share"].max()),
            "max_zero_trade_share": float(pre["zero_trade_share"].max()),
            "n_score_errors": int(pre["score_errors"].sum()),
        }

    # Section 4's four.  P3 reads the per-run table; P1, P2 and P4 read the per-STEP series, from the files
    # e9_5_e3_steps.py writes, and are `unevaluated` without them -- never approximated by something the frame holds.
    rows = [v for v in summary["models"].values() if "isfj_band_mas_cells" in v]
    up = sum(1 for v in rows if v["isfj_band_mas_cells"]
             and v["isfj_band_mas_rises_under_memory"] == v["isfj_band_mas_cells"])
    steps, steps_runs = read_steps(OUT)
    summary["per_step"] = {"steps_summary": steps is not None, "steps_runs": steps_runs is not None}
    p2t = None
    if steps_runs is not None:
        p2t = p2_tests(steps_runs, models)
        p2t.to_csv(os.path.join(OUT, "p2_swapped_cash_share.csv"), index=False, lineterminator="\n")
        steps_preconditions(steps_runs).to_csv(os.path.join(OUT, "steps_preconditions.csv"), index=False,
                                               lineterminator="\n")
    if steps is not None and steps_runs is not None:
        summary["not_computed_here"] = []
    summary["predictions"] = write_predictions("E3", [
        p1_prediction(steps, models),
        p2_prediction(p2t, models),
        Prediction("P3", "ISFJ worsens under memory at common start too",
                   "its band-MAS rises under memory in at least five of the six models",
                   verdict_of(up >= 5),
                   f"rises in every cell in {up} of {len(rows)} models; "
                   f"{sum(v['isfj_band_mas_rises_under_memory'] for v in rows)} of "
                   f"{sum(v['isfj_band_mas_cells'] for v in rows)} cells positive",
                   {"models_rising_everywhere": up, "models": len(rows), "threshold": 5,
                    "cells_positive": sum(v["isfj_band_mas_rises_under_memory"] for v in rows),
                    "cells": sum(v["isfj_band_mas_cells"] for v in rows)}),
        p4_prediction(steps, models),
    ], OUT)

    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), indent=1)
    print(f"\nwritten -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
