"""v2.1 Phase 9, stage 1 -- E1, the open-weight headline's registered read (PREREG_PHASE_9_STAGE1_OPEN.md 3-4,
PREREG_PHASE_9_STAGE1_OPEN_B2.md 3-4).

What is locked here:

* the registered prediction tables are the registrations' own, cell for cell, and the rule that wrote them
  (|t| >= 2 and |mean| >= 0.005) reproduces every direction from the pilot numbers carried beside it;
* the family: one model's frame gives one tier-C family of 36 under `bh_within`, with tier S in its own family;
* the frame refuses a key under two manifests, skips a model whose verify has not passed, and joins the cash share
  run for run, refusing a selection table that scores the same run differently;
* the predictions read the pooled sign, P2's count and P3's |mean over 12 cells|, and a model absent from the frame
  leaves its predictions `unevaluated`;
* main runs end to end on a synthetic grid with planted directions and reads them back.
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
import pytest

from tools.phase9 import e9_5_e1_analyse as A

PERSONAS = ("ISFJ", "INTJ", "ENTJ")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")


def synth(models, n_seeds=6, effect=None, seed=0):
    """A headline-shaped per-run table: memory and static per persona x scenario x seed; `effect` maps
    (model, persona) -> the planted memory - static shift on band-MAS (D metrics shifted by half of it)."""
    rng = np.random.default_rng(seed)
    effect = effect or {}
    rows = []
    for m in models:
        man = "e9_4_stage1_headline_open" if m in A.SIX else "e9_4_stage1_headline_open_b2"
        for p in PERSONAS:
            for sc in SCENARIOS:
                for s in range(10001, 10001 + n_seeds):
                    base = 0.10 + 0.02 * rng.standard_normal()
                    for arm in ("static", "memory"):
                        e = effect.get((m, p), 0.0) if arm == "memory" else 0.0
                        bm = max(0.0, base + e + 0.002 * rng.standard_normal())
                        rows.append({"Manifest": man, "Setting": "default", "Model": m, "Persona": p, "Arm": arm,
                                     "Scenario": sc, "Seed": s, "Decode_Replicate": 0, "score_error": "",
                                     "band_mas": bm, "v21_mcr_D_0.05": bm / 2, "v21_mcr_D_0.002": bm / 3,
                                     "turnover": 1.0 + rng.random(), "mdd_pct": 10 + rng.random(),
                                     "return_pct": rng.standard_normal(), "fallback_share": 0.0,
                                     "trade_count": int(rng.integers(0, 5))})
    return pd.DataFrame(rows)


def cash_table(per_run):
    c = per_run[A.RUN_KEY + ["band_mas"]].copy()
    c["mean_cash_share"] = np.where(c["Arm"] == "static", 0.6, 0.7)
    return c


def verify_file(path, models, fail=()):
    rows = [{"manifest": "headline_open" if m in A.SIX else "headline_open_b2", "config": m, "planned": 2928,
             "verified": 2928 - (1 if m in fail else 0), "missing": 1 if m in fail else 0, "mismatched": 0}
            for m in models]
    json.dump({"rows": rows, "pass": True}, open(path, "w", encoding="utf-8"))


# ---------------------------------------------------------------------------------------------------- registered
def test_prediction_tables_are_the_registrations_and_the_rule_reproduces_them():
    six = {A.GEMMA31: ("higher", "higher", "higher"), A.E4B: ("none", "higher", "none"),
           A.GPTOSS: ("none", "none", "higher"), A.GLIMMER: ("none", "higher", "higher"),
           A.OLMO: ("lower", "lower", "higher"), A.MINISTRAL: ("lower", "higher", "higher")}
    three = {A.LLAMA8: ("lower", "lower", "higher"), A.LLAMA70: ("lower", "none", "higher"),
             A.PHI4: ("lower", "higher", "higher")}
    for table, want in ((A.P1_TABLE, six), (A.P1B_TABLE, three)):
        assert set(table) == set(want)
        for m, dirs in want.items():
            got = tuple(A.WORD[table[m][p][0]] for p in ("ENTJ", "INTJ", "ISFJ"))
            assert got == dirs, m
            for p in ("ENTJ", "INTJ", "ISFJ"):
                d, mean, t = table[m][p]
                rule = 0 if (t is None or abs(t) < 2 or abs(mean) < 0.005) else int(np.sign(mean))
                assert rule == d, (m, p)
    assert sum(1 for t in (A.P1_TABLE, A.P1B_TABLE) for m in t.values() for v in m.values() if v[0]) == 13 + 8
    assert set(A.SIX) | set(A.THREE) == set(A.LABEL) and A.M_FAMILY == 36 and A.P2_BAR == 5


def test_one_model_frame_is_one_family_of_36_under_bh_within(tmp_path):
    df = synth([A.GEMMA31], n_seeds=5)
    t = A.run_stats_v21(df, str(tmp_path / "g"))["contrasts"]
    tc = t[t["tier"] == "C"]
    assert len(tc) == 36 and set(tc["contrast"]) == {"memory - static"} and set(tc["m_family"]) == {36}
    assert set(t["decision_rule"]) == {"bh_within"} and int(t["n_confirmatory_families"].iloc[0]) == 1
    ts = t[t["tier"] == "S"]
    assert len(ts) == 36 and set(ts["family"]) == {"Q1|S"}


# ---------------------------------------------------------------------------------------------------- the frame
def test_key_collision_and_verify_and_cash_join(tmp_path):
    df = synth([A.GEMMA31], n_seeds=3)
    assert A.key_collision(df) == 0
    twice = pd.concat([df, df.assign(Manifest="e9_4_stage1_headline_open_b2")], ignore_index=True)
    assert A.key_collision(twice) == len(df)

    vf = tmp_path / "verify.json"
    verify_file(vf, [A.GEMMA31, A.E4B], fail=(A.E4B,))
    v = A.verify_status(str(vf))
    assert v[A.GEMMA31]["passes"] and not v[A.E4B]["passes"]

    cf = tmp_path / "cash.csv"
    cash_table(df).iloc[1:].to_csv(cf, index=False)                     # one run without a cash share
    j = A.cash_share(df, str(cf))
    assert len(j) == len(df) and int(j["mean_cash_share"].isna().sum()) == 1
    bad = cash_table(df)
    bad.loc[0, "band_mas"] += 0.01
    bad.to_csv(cf, index=False)
    with pytest.raises(SystemExit):
        A.cash_share(df, str(cf))
    pre = A.preconditions(df, A.cash_share(df, str(tmp_path / "absent.csv")))
    assert len(pre) == 3 * 4 * 2 and pre["mean_cash_share"].isna().all()


# ---------------------------------------------------------------------------------------------------- predictions
def test_predictions_read_the_pooled_sign_the_count_and_the_size():
    def pooled_row(m, p, v):
        return {"Model": m, "Persona": p, "metric": "band_mas", "pooled_mean": v, "n_pairs": 488, "ci_lo": v - 0.01,
                "ci_hi": v + 0.01}
    rows = []
    for m in A.SIX + A.THREE:
        for p in PERSONAS:
            want = (A.P1_TABLE.get(m) or A.P1B_TABLE[m])[p][0]
            rows.append(pooled_row(m, p, 0.02 * (want or 1)))
    pooled = pd.DataFrame(rows)
    pooled.loc[(pooled["Model"] == A.OLMO) & (pooled["Persona"] == "ENTJ"), "pooled_mean"] = 0.003   # wrong sign
    pooled.loc[(pooled["Model"] == A.GPTOSS) & (pooled["Persona"] == "ISFJ"), "pooled_mean"] = -0.001
    means = {m: 0.03 for m in A.SIX + A.THREE}
    means[A.E4B], means[A.LLAMA8] = -0.05, 0.01
    preds = {p.pid: p for p in A.predictions(pooled, means, set(A.SIX + A.THREE))}
    assert len([k for k in preds if k.startswith("P1 ")]) == 13 and len([k for k in preds if k.startswith("P1b ")]) == 8
    assert preds["P1 OLMo 3.1 32B ENTJ"].verdict == "fails" and preds["P1 OLMo 3.1 32B ISFJ"].verdict == "holds"
    assert preds["P1 gpt-oss-20b ISFJ"].verdict == "fails"
    assert preds["P2"].verdict == "holds" and preds["P2"].stat["positive"] == 5          # gpt-oss is the one below
    assert preds["P3"].verdict == "fails"                                               # |-0.05| > |0.03|
    assert preds["P3b"].verdict == "holds"                                              # |0.01| < |0.03|
    assert "P1 Gemma 4 E4B ENTJ" not in preds and "P1b Llama 3.1 70B INTJ" not in preds  # no direction predicted

    # the clean variant: the two models are absent and every prediction about them is unevaluated
    keep = set(A.SIX + A.THREE) - {A.E4B, A.LLAMA8}
    clean = {p.pid: p for p in A.predictions(pooled[pooled["Model"].isin(keep)],
                                             {k: v for k, v in means.items() if k in keep}, keep)}
    assert clean["P1 Gemma 4 E4B INTJ"].verdict == "unevaluated" and clean["P3"].verdict == "unevaluated"
    assert clean["P3b"].verdict == "unevaluated" and clean["P1b Llama 3.1 8B ENTJ"].verdict == "unevaluated"
    assert clean["P2"].stat["read"] == 5 and clean["P2"].verdict == "fails"            # 4 of 5 positive, bar 5


# ---------------------------------------------------------------------------------------------------- end to end
def test_main_end_to_end_on_a_synthetic_grid(tmp_path, monkeypatch):
    models = [A.GEMMA31, A.E4B, A.LLAMA8, A.LLAMA70]
    effect = {(A.GEMMA31, "ENTJ"): 0.05, (A.GEMMA31, "INTJ"): 0.04, (A.GEMMA31, "ISFJ"): 0.03,
              (A.E4B, "INTJ"): -0.02, (A.E4B, "ISFJ"): 0.01,
              (A.LLAMA8, "ENTJ"): -0.04, (A.LLAMA8, "INTJ"): -0.01, (A.LLAMA8, "ISFJ"): 0.02,
              (A.LLAMA70, "ENTJ"): -0.08, (A.LLAMA70, "ISFJ"): 0.02}
    per_run = synth(models, n_seeds=6, effect=effect)
    e94 = tmp_path / "e9_4"; out = e94 / "stats_e1_headline"
    (e94 / "selection").mkdir(parents=True)
    per_run.to_csv(e94 / "per_run.csv", index=False)
    cash_table(per_run).to_csv(e94 / "selection" / "per_run.csv", index=False)
    verify_file(e94 / "verify.json", models)
    for k, v in (("E94", str(e94)), ("OUT", str(out)), ("CASH_FILE", str(e94 / "selection" / "per_run.csv")),
                 ("VERIFY_FILE", str(e94 / "verify.json")), ("COST_FILE", str(e94 / "selection" / "cost.csv"))):
        monkeypatch.setattr(A, k, v)
    assert A.main() == 0
    s = json.load(open(out / "summary.json", encoding="utf-8"))
    g = s["models"][A.GEMMA31]
    assert g["m_family"] == [36] and g["decision_rule"] == "bh_within" and g["family_as_registered"]
    assert g["n_claims"] >= 12 and g["claims_by_sign"]["negative"] == 0
    assert g["preconditions"]["static_mean_cash_share_min"] == pytest.approx(0.6)
    assert g["preconditions"]["runs_without_cash_share"] == 0
    preds = pd.read_csv(out / "predictions.csv").set_index("prediction")
    assert preds.at["P1 Gemma 4 31B ENTJ", "verdict"] == "holds"
    assert preds.at["P1 Gemma 4 E4B INTJ", "verdict"] == "fails"                       # planted lower, predicted higher
    assert preds.at["P1b Llama 3.1 8B ENTJ", "verdict"] == "holds"
    assert preds.at["P3", "verdict"] == "holds" and preds.at["P3b", "verdict"] == "holds"
    assert preds.at["P1 OLMo 3.1 32B ISFJ", "verdict"] == "unevaluated"                # not in this grid
    assert preds.at["P2", "verdict"] == "fails"                                         # two of six read
    for f in ("persona_pooled.csv", "r5_exploratory.csv", "preconditions_all.csv",
              "vllm_google_gemma-4-31b-it_default_v21_contrasts.csv",
              "vllm_google_gemma-4-31b-it_default_preconditions.csv"):
        assert (out / f).exists(), f
    r5 = pd.read_csv(out / "r5_exploratory.csv")
    assert set(r5["model_set"]) == {"six", "nine"} and r5[r5["model_set"] == "nine"]["n_models"].max() == 4


def test_a_model_whose_verify_fails_is_skipped_not_read(tmp_path, monkeypatch):
    per_run = synth([A.GEMMA31, A.E4B], n_seeds=4)
    e94 = tmp_path / "e9_4"; out = e94 / "stats_e1_headline"
    (e94 / "selection").mkdir(parents=True)
    per_run.to_csv(e94 / "per_run.csv", index=False)
    cash_table(per_run).to_csv(e94 / "selection" / "per_run.csv", index=False)
    verify_file(e94 / "verify.json", [A.GEMMA31, A.E4B], fail=(A.E4B,))
    for k, v in (("E94", str(e94)), ("OUT", str(out)), ("CASH_FILE", str(e94 / "selection" / "per_run.csv")),
                 ("VERIFY_FILE", str(e94 / "verify.json")), ("COST_FILE", str(e94 / "absent.csv"))):
        monkeypatch.setattr(A, k, v)
    assert A.main() == 0
    s = json.load(open(out / "summary.json", encoding="utf-8"))
    assert "skipped" in s["models"][A.E4B] and "skipped" not in s["models"][A.GEMMA31]
    preds = pd.read_csv(out / "predictions.csv").set_index("prediction")
    assert preds.at["P3", "verdict"] == "unevaluated" and preds.at["P1 Gemma 4 E4B INTJ", "verdict"] == "unevaluated"
