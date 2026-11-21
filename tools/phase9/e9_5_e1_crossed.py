"""E1's crossed mixed model across models (`PREREG_PHASE_9_STAGE1_OPEN.md` 5, "E1 at the better REML optimum (P8-17)";
`PREREG_PHASE_9_STAGE1_OPEN_B2.md` 5, "everything in ... 5, for these three models"): exploratory, no claim.

    python -u -m tools.phase9.e9_5_e1_crossed --stage fit --set six|three|nine --metric METRIC [--per-run PATH] [--out DIR]
    python -u -m tools.phase9.e9_5_e1_crossed --stage merge [--out DIR]

"E1" is Phase 8's name for the crossed mixed model (`PREREG_PHASE_8.md` 3.2), not the headline experiment:

    y ~ C(Arm, Treatment('static')) * C(Persona) * C(Scenario)
        + u_model + v_model x arm + w_path + residual

fitted by `tools.stats_v2.crossed_mixed_model(optimizer="best")`, the better of the lbfgs and Powell REML optima, as
P8-17 adopted it: **descriptive**.  P8-17 also records that at six models with a model x arm sd of 0.03 neither E1 nor
E2 holds size, so no p-value from this fit decides anything.  The per-model fits (the path component only) are already
in each model's `*_v21_variance_components.csv`; this fits the model sets the registrations name -- the six of the first
batch and the three of the second -- and all nine together, beside them.

Per (model set, metric) it writes the fit's fixed-effect table, its variance components with their square roots, the
residual, the components at the zero boundary, the convergence flag and the optimizer, and derives from the fixed
effects each of the 12 cells' memory - static contrast (the sum of the arm terms that apply to the cell), beside the raw
mean of the seed-level differences over the set's models in that cell.  The component that answers the question a
crossed model adds is sigma_{M x A}: how much the memory effect varies between models beyond its fixed cell means.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from typing import Dict, List

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_e1_headline", "crossed")

HEADLINE = ("e9_4_stage1_headline_open", "e9_4_stage1_headline_open_b2")
SIX = ("vllm/google/gemma-4-31b-it|default", "vllm/google/gemma-4-e4b-it|default", "vllm/openai/gpt-oss-20b|default",
       "vllm/meta/muse-glimmer-30b|default", "vllm/allenai/olmo-3.1-32b-instruct|default",
       "vllm/mistralai/ministral-3-14b-instruct-2512|default")
THREE = ("vllm/meta-llama/llama-3.1-8b-instruct|default", "vllm/meta-llama/llama-3.1-70b-instruct|default",
         "vllm/microsoft/phi-4|default")
SETS = {"six": SIX, "three": THREE, "nine": SIX + THREE}
METRICS = ("band_mas", "v21_mcr_D_0.05", "v21_mcr_D_0.002")
ARM_TERM = "C(Arm, Treatment('static'))[T.memory]"


def frame(per_run: pd.DataFrame, models) -> pd.DataFrame:
    return per_run[per_run["Manifest"].isin(HEADLINE) & (per_run["Setting"] == "default") & per_run["Model"].isin(models)
                   & per_run["Persona"].isin(("ISFJ", "INTJ", "ENTJ")) & per_run["Arm"].isin(("memory", "static"))].copy()


def cell_contrasts(fixed: pd.DataFrame, personas: List[str], scenarios: List[str]) -> pd.DataFrame:
    """Each cell's memory - static from the fixed effects: the arm term, plus its persona, scenario and three-way
    interactions where the cell is not at the reference level (patsy's treatment coding, references first in sort)."""
    coef = dict(zip(fixed["term"], fixed["coef"]))
    p_ref, s_ref = sorted(personas)[0], sorted(scenarios)[0]
    rows = []
    for p in personas:
        for s in scenarios:
            v = coef.get(ARM_TERM, np.nan)
            if p != p_ref:
                v += coef.get(f"{ARM_TERM}:C(Persona)[T.{p}]", 0.0)
            if s != s_ref:
                v += coef.get(f"{ARM_TERM}:C(Scenario)[T.{s}]", 0.0)
            if p != p_ref and s != s_ref:
                v += coef.get(f"{ARM_TERM}:C(Persona)[T.{p}]:C(Scenario)[T.{s}]", 0.0)
            rows.append({"Persona": p, "Scenario": s, "fixed_effect_contrast": float(v)})
    return pd.DataFrame(rows)


def raw_cell_means(d: pd.DataFrame, metric: str) -> pd.DataFrame:
    from tools.stats_v2 import scenario_cell, seed_level_pairs
    pairs = seed_level_pairs(d, metric, "memory", "static")
    return pairs.groupby(["Persona", "Scenario_Cell"])["d"].mean().rename("raw_mean_difference").reset_index() \
        .rename(columns={"Scenario_Cell": "Scenario"})


def stage_fit(set_name: str, metric: str, per_run_path: str, out: str) -> dict:
    from tools.stats_v2 import crossed_mixed_model
    pr = pd.read_csv(per_run_path)
    d = frame(pr, SETS[set_name])
    t0 = time.time()
    r = crossed_mixed_model(d, metric, optimizer="best")
    secs = round(time.time() - t0, 1)
    os.makedirs(out, exist_ok=True)
    tag = f"{set_name}_{metric}"
    rec = {"set": set_name, "models": list(SETS[set_name]), "metric": metric, "n_rows": int(len(d)), "seconds": secs,
           **{k: v for k, v in r.items() if k not in ("fixed", "variance_components")},
           "variance_components": r.get("variance_components"),
           "sd_components": {k: float(np.sqrt(max(v, 0.0))) for k, v in (r.get("variance_components") or {}).items()},
           "sd_residual": float(np.sqrt(r["residual"])) if r.get("residual") is not None else None,
           "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if "fixed" in r:
        r["fixed"].to_csv(os.path.join(out, f"{tag}_fixed.csv"), index=False, lineterminator="\n")
        d2 = d.copy()
        from tools.stats_v2 import scenario_cell
        d2["Scenario"] = scenario_cell(d2)
        cc = cell_contrasts(r["fixed"], sorted(d2["Persona"].unique()), sorted(d2["Scenario"].unique()))
        cc = cc.merge(raw_cell_means(d, metric), on=["Persona", "Scenario"], how="left")
        cc.to_csv(os.path.join(out, f"{tag}_cells.csv"), index=False, lineterminator="\n")
        rec["mean_fixed_effect_contrast"] = float(cc["fixed_effect_contrast"].mean())
        rec["mean_raw_difference"] = float(cc["raw_mean_difference"].mean())
        rec["max_abs_fixed_minus_raw"] = float((cc["fixed_effect_contrast"] - cc["raw_mean_difference"]).abs().max())
    json.dump(rec, open(os.path.join(out, f"{tag}.json"), "w", encoding="utf-8", newline="\n"), indent=1, default=str)
    print(json.dumps({k: rec.get(k) for k in ("set", "metric", "n_rows", "converged", "optimizer", "sd_components",
                                              "sd_residual", "at_boundary", "error", "seconds")}, default=str), flush=True)
    return rec


def stage_merge(out: str) -> pd.DataFrame:
    rows = []
    for s in SETS:
        for m in METRICS:
            p = os.path.join(out, f"{s}_{m}.json")
            if not os.path.exists(p):
                rows.append({"set": s, "metric": m, "status": "not fitted"})
                continue
            r = json.load(open(p, encoding="utf-8"))
            sd = r.get("sd_components") or {}
            rows.append({"set": s, "metric": m, "status": "error" if r.get("error") else "fitted", "n_rows": r.get("n_rows"),
                         "converged": r.get("converged"), "optimizer": r.get("optimizer"), "reml_llf": r.get("reml_llf"),
                         "sd_model": sd.get("model"), "sd_model_arm": sd.get("model_arm"), "sd_path": sd.get("path"),
                         "sd_residual": r.get("sd_residual"), "at_boundary": ",".join(r.get("at_boundary") or []),
                         "mean_fixed_effect_contrast": r.get("mean_fixed_effect_contrast"),
                         "max_abs_fixed_minus_raw": r.get("max_abs_fixed_minus_raw"), "seconds": r.get("seconds"),
                         "error": r.get("error", "")})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(out, "crossed_summary.csv"), index=False, lineterminator="\n")
    print(t.to_string(index=False))
    return t


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("fit", "merge"), required=True)
    ap.add_argument("--set", choices=tuple(SETS), default="six")
    ap.add_argument("--metric", choices=METRICS, default="band_mas")
    ap.add_argument("--per-run", default=os.path.join(E94, "per_run.csv"))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    if a.stage == "fit":
        stage_fit(a.set, a.metric, a.per_run, a.out)
    else:
        stage_merge(a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
