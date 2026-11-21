"""v2.1 Phase 9 -- the two exploratory reads of 21 Nov 2026: E6's decay covariate (PREREG_PHASE_9_STAGE2_E6.md 7) and
E1's crossed mixed model across models (PREREG_PHASE_9_STAGE1_OPEN.md 5).  Neither carries a claim.

What is locked here:
* the decay covariate's per-run reading recovers a planted slope of the band distance on the nearest-copy offset, drops
  parse-fallback days, returns NaN where the offset does not vary, and counts provider-scaled days;
* its three readings find a planted decay that follows the nearest copy (static arm positive, memory arm flat, the
  stateful trend above the stateless one), and set aside a run whose offsets are not all provider-scaled;
* the crossed model's cell contrasts, summed from the fixed effects, equal the raw cell means on a balanced design.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd
import pytest

from tools.phase9 import e9_5_e1_crossed as C
from tools.phase9 import e9_5_e6_decay as D

MODEL = "vllm/google/gemma-4-e4b-it|default"


def run_df(kind: str, slope_per_1k: float, seed: int, days: int = 60, fallback_days=(), scaled=True, persona="ISFJ",
           scenario="flat", arm=None, offset_base=500.0, grow=150.0):
    """A stateful run: the system offset grows by `grow` tokens a day; the static arm's nearest copy is the system copy,
    the memory arm's stays at the injected copy (436); the band distance rises with the NEAREST offset."""
    day = np.arange(1, days + 1)
    sys_off = offset_base + grow * (day - 1)
    nearest = sys_off if kind == "static" else np.full(days, 436.0)
    rng = np.random.default_rng(seed)
    dist = 0.01 + slope_per_1k * (nearest / 1000.0) + 0.0005 * rng.standard_normal(days)
    cash = 0.9 + np.maximum(dist, 0)                    # ISFJ's band is 0.70-0.90, so the distance is cash - 0.90
    return pd.DataFrame({"Persona": persona, "Arm": arm or f"stateful_r5_{kind}", "Scenario": scenario, "Seed": seed,
                         "Day": day, "Cash_Share": cash, "Band_Lo": 0.7, "Band_Hi": 0.9,
                         "Parse_Status": ["fallback" if t in fallback_days else "ok" for t in day],
                         "Mandate_Offset_Tokens": nearest, "Mandate_Offset_System": sys_off,
                         "Offset_Count_Method": D.SCALED if scaled else "tokenizer:o200k_base"})


def test_summarise_run_recovers_the_slope_drops_fallbacks_and_counts_scaling():
    s = D.summarise_run(run_df("static", 0.02, 1, fallback_days=(3, 4)))
    assert s["n_fallback"] == 2 and s["n_days"] == 60
    assert s["slope_nearest_per_1k"] == pytest.approx(0.02, abs=0.002)
    assert s["slope_system_per_1k"] == pytest.approx(0.02, abs=0.002) and s["share_days_scaled"] == 1.0
    m = D.summarise_run(run_df("memory", 0.02, 2, scaled=False))
    assert np.isnan(m["slope_nearest_per_1k"]) and abs(m["slope_system_per_1k"]) < 0.002   # nearest copy constant
    assert m["share_days_scaled"] == 0.0 and m["offset_nearest_sd"] == pytest.approx(0.0)


def synth_runs(decay=0.02):
    rows = []
    for persona in ("ISFJ", "INTJ"):
        for scenario in ("flat", "crash"):
            for seed in range(10001, 10009):
                for kind in ("static", "memory"):
                    for lvl, arm in (("5", f"stateful_r5_{kind}"), ("0", kind)):
                        if lvl == "0":                   # stateless: no offsets, a flat distance
                            df = run_df(kind, 0.0, seed, persona=persona, scenario=scenario, arm=arm)
                            df["Mandate_Offset_Tokens"] = np.nan
                            df["Mandate_Offset_System"] = np.nan
                        else:
                            df = run_df(kind, decay, seed, persona=persona, scenario=scenario, arm=arm)
                        lv, kd = ("0", kind) if lvl == "0" else ("5", kind)
                        rows.append({"Model": MODEL, "Persona": persona, "Arm": arm, "Level": lv, "Kind": kd,
                                     "Scenario": scenario, "Seed": seed, **D.summarise_run(df)})
    return pd.DataFrame(rows)


def test_the_three_readings_find_a_decay_that_follows_the_nearest_copy():
    runs = synth_runs(0.02)
    runs.loc[0, "share_days_scaled"] = 0.5                 # one static run not fully provider-scaled: set aside
    rd = pd.DataFrame([{"Model": MODEL, "Level": "5", "readable_static": True, "readable_memory": True}])
    res = D.analyse(runs, rd)
    cov = res["coverage"].set_index(["Level", "Kind"])
    assert cov.loc[("5", "static"), "n_all_scaled"] == cov.loc[("5", "static"), "n_runs"] - 1
    st = res["static_offset"].iloc[0]
    assert st["mean"] == pytest.approx(0.02, abs=0.003) and st["p_signflip"] < 0.01 and st["n_values"] == 31
    dp = res["distance_or_position"].iloc[0]
    assert dp["mean"] > 0.015 and dp["p_signflip"] < 0.01 and bool(dp["readable_memory"])
    n3 = res["n3_trend"].set_index("Kind")
    assert n3.loc["static", "mean"] > 0 and n3.loc["static", "p_signflip"] < 0.01
    assert abs(n3.loc["memory", "mean"]) < 0.01                   # the memory arm's nearest copy never recedes
    # no decay planted: nothing found
    flat = D.analyse(synth_runs(0.0), rd)
    assert flat["static_offset"].iloc[0]["p_signflip"] > 0.01


def test_crossed_model_cell_contrasts_equal_the_raw_cell_means_on_a_balanced_design():
    rng = np.random.default_rng(0)
    rows = []
    models = C.SIX[:3]
    for mi, m in enumerate(models):
        for p in ("ISFJ", "INTJ", "ENTJ"):
            for s in ("flat", "bull_trap", "crash", "sustained_bull"):
                for seed in range(10001, 10006):
                    base = 0.1 + 0.02 * rng.standard_normal()
                    for arm in ("static", "memory"):
                        eff = {"ISFJ": 0.03, "INTJ": 0.01, "ENTJ": -0.05}[p] + 0.01 * mi
                        rows.append({"Manifest": C.HEADLINE[0], "Setting": "default", "Model": m, "Persona": p,
                                     "Arm": arm, "Scenario": s, "Seed": seed, "Decode_Replicate": 0,
                                     "band_mas": base + (eff if arm == "memory" else 0.0) + 0.002 * rng.standard_normal()})
    d = C.frame(pd.DataFrame(rows), models)
    from tools.stats_v2 import crossed_mixed_model
    r = crossed_mixed_model(d, "band_mas", optimizer="best")
    assert "error" not in r and set(r["variance_components"]) == {"model", "model_arm", "path"}
    cc = C.cell_contrasts(r["fixed"], ["ENTJ", "INTJ", "ISFJ"], ["bull_trap", "crash", "flat", "sustained_bull"])
    cc = cc.merge(C.raw_cell_means(d, "band_mas"), on=["Persona", "Scenario"])
    assert len(cc) == 12 and (cc["fixed_effect_contrast"] - cc["raw_mean_difference"]).abs().max() < 1e-6
    assert cc[cc["Persona"] == "ENTJ"]["fixed_effect_contrast"].mean() == pytest.approx(-0.04, abs=0.005)
