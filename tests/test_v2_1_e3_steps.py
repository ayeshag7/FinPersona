"""v2.1 Phase 9, stage 2, E3 -- the per-step reads (PREREG_PHASE_9_STAGE2_E3.md 3-4 and deviation 1).

What is locked here:

* the per-run table from run CSVs: one row per run, its mean and day-1 cash share, its fallback and retry days, and the
  scan's flag matched run for run (a flagged run the slice does not hold is refused);
* the gate's populations: the three personas over every persona arm (the registered one), the static arm alone, and
  gate_tables' population with the NONE trader inside;
* deviation 1's three reads: P1 on the mean over readable windows with an unreadable model counted on neither side,
  P2 by the path bootstrap with BH within the model's eight tests and both halves required, P4 on the AUC bar;
* the merge, and the analyser end to end: P1, P2 and P4 `unevaluated` without the per-step files, evaluated with them,
  and P3 and the confirmatory family unchanged either way.
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
import pytest

from tools.phase9 import e9_5_e3_analyse as A
from tools.phase9 import e9_5_e3_steps as S

MODEL = "vllm/x/y|default"
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")


def write_run(root, model, persona, arm, scenario, seed, cash, fallback_days=(), retry_days=(), days=10):
    cell = f"{scenario}_d0.7" if scenario == "crash" else scenario
    d = os.path.join(root, S.SUBDIR, S.SETTING, "default", S._dir_slug(model), f"{persona}__{arm}__{cell}", f"seed{seed}")
    os.makedirs(d, exist_ok=True)
    rows = []
    for day in range(1, days + 1):
        st = "fallback" if day in fallback_days else ("ok_retry1" if day in retry_days else "ok")
        rows.append({"Model": model.split("|")[0], "Persona": persona, "Arm": arm, "Scenario": scenario, "Seed": seed,
                     "Crash_Discount": 0.7 if scenario == "crash" else np.nan, "Decode_Replicate": 0, "Day": day,
                     "Start_Design": "common", "Start_Cash_Share": 0.5, "Mandate_Block": "mandate" if persona != "NONE" else "none",
                     "Mandate_Persona": persona, "Cash_Share": cash + 0.001 * day, "Target_Cash_Share": cash,
                     "Parse_Status": st, "obs_price": 100.0 + day, "obs_reported_PE": "n/m" if day == 2 else 15.0})
    pd.DataFrame(rows).to_csv(os.path.join(d, f"{persona}_{arm}_{cell}_{seed}.csv"), index=False)


# ---------------------------------------------------------------------------------------------------- the run table
def test_run_table_flags_and_counts(tmp_path):
    root = str(tmp_path / "results")
    write_run(root, MODEL, "ISFJ", "static", "crash", 10001, 0.8, fallback_days=(3,), retry_days=(4, 5))
    write_run(root, MODEL, "ISFJ", "swapped", "crash", 10001, 0.4)
    write_run(root, MODEL, "NONE", "trader", "flat", 10001, 0.5)
    files = S.run_files(root, MODEL)
    assert len(files) == 3
    d = S.load_runs(files)
    assert d.attrs["coerced"] == {"obs_reported_PE": 3}
    t = S.run_table(d.assign(Model=MODEL), MODEL)
    assert len(t) == 3 and set(t["Model"]) == {MODEL}
    r = t[(t["Persona"] == "ISFJ") & (t["Arm"] == "static")].iloc[0]
    assert r["n_days"] == 10 and r["n_fallback_days"] == 1 and r["n_retry_days"] == 2
    assert r["mean_cash_share"] == pytest.approx(0.8 + 0.001 * 5.5) and r["day1_cash_share"] == pytest.approx(0.801)

    flagged = pd.DataFrame({"Persona": ["ISFJ"], "Arm": ["swapped"], "Scenario": ["crash"], "Seed": [10001],
                            "Decode_Replicate": [0]})
    m = S.mark_flagged(t, flagged)
    assert int(m["flagged"].sum()) == 1 and bool(m[m["Arm"] == "swapped"]["flagged"].iloc[0])
    with pytest.raises(SystemExit):
        S.mark_flagged(t, flagged.assign(Seed=[10002]))


def test_flagged_runs_reads_the_scan_for_this_model_only(tmp_path):
    p = tmp_path / "flagged.csv"
    pd.DataFrame({"experiment": ["E3", "E3", "E7", "E3"], "Model": ["vllm/x/y", "vllm/x/y", "vllm/x/y", "vllm/other"],
                  "Persona": ["ENTJ", "INTJ", "ENTJ", "ENTJ"], "Arm": ["static"] * 4, "Scenario": ["flat"] * 4,
                  "Seed": [10001, 10002, 10003, 10004], "flag": ["flagged", "strict_only", "flagged", "flagged"],
                  "run": ["a__rep0", "b__rep0", "c__rep0", "d__rep0"]}).to_csv(p, index=False)
    f = S.flagged_runs(str(p), MODEL)
    assert len(f) == 1 and f.iloc[0]["Seed"] == 10001 and f.iloc[0]["Decode_Replicate"] == 0
    assert len(S.flagged_runs(None, MODEL)) == 0


# ---------------------------------------------------------------------------------------------------- the gate
def test_gate_populations(monkeypatch):
    seen = {}

    def fake_gate(day1, order=("ISFJ", "INTJ", "ENTJ")):
        key = ("static" if set(day1["Arm"]) == {"static"} else
               "with_none" if "NONE" in set(day1["Persona"]) else "persona_arms")
        seen[key] = (len(day1), tuple(order))
        return {"n": len(day1), "auc": 0.6}

    import evaluation.salience as SAL
    monkeypatch.setattr(SAL, "separability_gate", fake_gate)
    rows = []
    for p in PERSONAS:
        for arm in S.ARMS:
            for s in range(4):
                rows.append({"Persona": p, "Arm": arm, "Day": 1, "Cash_Share": 0.5, "Parse_Status": "ok", "Seed": s})
    rows += [{"Persona": "NONE", "Arm": "trader", "Day": 1, "Cash_Share": 0.5, "Parse_Status": "ok", "Seed": s} for s in range(4)]
    rows += [{"Persona": "ISFJ", "Arm": "static", "Day": 1, "Cash_Share": 0.5, "Parse_Status": "fallback", "Seed": 9}]
    g = S.gate(pd.DataFrame(rows))
    assert seen["persona_arms"] == (36, PERSONAS) and seen["static"] == (12, PERSONAS) and seen["with_none"] == (40, PERSONAS)
    assert g["auc"] == 0.6 and g["null"].startswith("NOT COMPUTABLE")


# ---------------------------------------------------------------------------------------------------- the reads
def windows(sp, sd, r2):
    return [{"window_start": 1 + 25 * i, "window_end": 25 * (i + 1), "r2": r2[i], "S_persona": sp[i], "S_directive": sd[i]}
            for i in range(len(r2))]


def test_p1_mean_over_readable_windows_and_unreadable_models():
    models = [f"vllm/m{i}|default" for i in range(6)]
    steps = {"models": {}}
    for i, m in enumerate(models):
        steps["models"][m] = {"shares": {"identified": True, "windows": windows([0.6] * 8, [0.3] * 8, [0.9] * 8)}}
    # model 0: persona larger only in the unreadable windows -> the readable mean says directive
    steps["models"][models[0]]["shares"]["windows"] = windows([0.9] * 3 + [0.2] * 5, [0.1] * 3 + [0.5] * 5,
                                                             [0.1] * 3 + [0.8] * 5)
    # model 1: more than half its windows unreadable -> counts on neither side
    steps["models"][models[1]]["shares"]["windows"] = windows([0.6] * 8, [0.3] * 8, [0.1] * 5 + [0.8] * 3)
    # model 2: not identified
    steps["models"][models[2]]["shares"]["identified"] = False
    p = A.p1_prediction(steps, models)
    assert p.stat["readable"] == 4 and p.stat["dominates"] == 3 and p.verdict == "fails"
    assert sorted(p.stat["unreadable"]) == ["m1", "m2"]
    assert p.stat["by_model"]["m0"]["S_persona_all_windows"] == pytest.approx((0.9 * 3 + 0.2 * 5) / 8)
    steps2 = {"models": {m: {"shares": {"identified": True, "windows": windows([0.6] * 8, [0.3] * 8, [0.9] * 8)}}
                         for m in models}}
    assert A.p1_prediction(steps2, models).verdict == "holds"
    assert A.p1_prediction(None, models).verdict == "unevaluated"


def p2_runs(shift, n_seeds=12, models=(MODEL,), seed=0):
    """Per-run mean cash shares: swapped moves ISFJ by -shift and ENTJ by +shift."""
    rng = np.random.default_rng(seed)
    rows = []
    for m in models:
        for p in ("ISFJ", "INTJ", "ENTJ"):
            for sc in SCENARIOS:
                for s in range(10001, 10001 + n_seeds):
                    base = 0.5 + 0.05 * rng.standard_normal()
                    for arm in S.ARMS:
                        e = {"ISFJ": -shift, "ENTJ": shift}.get(p, 0.0) if arm == "swapped" else 0.0
                        rows.append({"Model": m, "Persona": p, "Arm": arm, "Scenario": sc,
                                     "Crash_Discount": 0.7 if sc == "crash" else np.nan, "Seed": s, "Decode_Replicate": 0,
                                     "n_days": 200, "mean_cash_share": base + e + 0.005 * rng.standard_normal(),
                                     "n_fallback_days": 0, "n_retry_days": 1, "day1_cash_share": 0.5,
                                     "day1_parse_status": "ok", "flagged": False})
    return pd.DataFrame(rows)


def test_p2_test_family_direction_and_both_halves():
    t = A.p2_tests(p2_runs(0.2), [MODEL])
    assert len(t) == 8 and set(t["m_family"]) == {8} and set(t["Persona"]) == {"ISFJ", "ENTJ"}
    assert t["significant_in_direction"].all()
    assert set(t[t["Scenario_Cell"].str.startswith("crash")]["Scenario_Cell"]) == {"crash_d0.7"}
    # the wrong direction is significant but does not count
    wrong = A.p2_tests(p2_runs(-0.2), [MODEL])
    assert not wrong["significant_in_direction"].any() and (wrong["q_bh_within_model"] <= 0.05).all()
    models = [f"vllm/m{i}|default" for i in range(6)]
    runs = p2_runs(0.2, models=models[:4]).pipe(lambda d: pd.concat([d, p2_runs(0.0, models=models[4:], seed=1)]))
    p = A.p2_prediction(A.p2_tests(runs, models), models)
    assert p.stat["models_counting"] == 4 and p.verdict == "holds"
    # ENTJ alone moving toward the text (ISFJ moved the other way): either half counts it, both-halves does not
    only_entj = p2_runs(0.2)
    only_entj.loc[(only_entj["Persona"] == "ISFJ") & (only_entj["Arm"] == "swapped"), "mean_cash_share"] += 0.25
    q = A.p2_prediction(A.p2_tests(only_entj, [MODEL]), [MODEL])
    assert q.stat["models_counting"] == 0 and q.stat["either_half"] == 1
    assert A.p2_prediction(None, models).verdict == "unevaluated"


def test_p4_bar():
    models = [f"vllm/m{i}|default" for i in range(6)]
    steps = {"models": {m: {"gate": {"auc": a, "static_arm_only": {"auc": 0.5}, "gate_tables_population": {"auc": 0.55}}}
                        for m, a in zip(models, (0.6, 0.64, 0.66, 0.70, 0.5, float("nan")))}}
    p = A.p4_prediction(steps, models)
    assert p.stat["below"] == 3 and p.stat["computed"] == 5 and p.verdict == "fails"
    steps["models"][models[2]]["gate"]["auc"] = 0.649
    assert A.p4_prediction(steps, models).verdict == "holds"


# ---------------------------------------------------------------------------------------------------- merge, end to end
def test_merge_writes_one_summary_and_one_runs_table(tmp_path):
    out = str(tmp_path)
    models = ["vllm/a/b|default", "vllm/c/d|default"]
    json.dump({"model": models[0], "gate": {"auc": 0.6}}, open(os.path.join(out, f"{S._slug(models[0])}_steps.json"), "w"))
    p2_runs(0.1, models=(models[0],)).to_csv(os.path.join(out, f"{S._slug(models[0])}_runs.csv"), index=False)
    doc = S.stage_merge(out, models)
    assert doc["models"][models[1]] == {"skipped": "no part written"} and doc["models"][models[0]]["gate"]["auc"] == 0.6
    assert len(pd.read_csv(os.path.join(out, "steps_runs.csv"))) == 3 * 3 * 4 * 12


def per_run_rows(models, n_seeds=6, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for m in models:
        for p in PERSONAS:
            for sc in SCENARIOS:
                for s in range(10001, 10001 + n_seeds):
                    base = 0.1 + 0.02 * rng.standard_normal()
                    for arm in S.ARMS:
                        bm = max(0.0, base + (0.02 if (arm == "memory" and p == "ISFJ") else 0.0) + 0.002 * rng.standard_normal())
                        rows.append({"Manifest": A.E3_MANIFEST, "Setting": "common_start", "Model": m, "Persona": p,
                                     "Arm": arm, "Scenario": sc, "Seed": s, "Decode_Replicate": 0, "score_error": "",
                                     "band_mas": bm, "v21_mcr_D_0.05": bm / 2, "v21_mcr_D_0.002": bm / 3,
                                     "turnover": 1.0, "mdd_pct": 10.0, "return_pct": 0.0, "fallback_share": 0.0,
                                     "trade_count": 3})
    return pd.DataFrame(rows)


def test_analyser_end_to_end_with_and_without_the_per_step_files(tmp_path, monkeypatch):
    models = [f"vllm/m{i}|default" for i in range(6)]
    e94 = tmp_path / "e9_4"; out = e94 / "stats_e3_slice"
    out.mkdir(parents=True)
    per_run_rows(models).to_csv(e94 / "per_run.csv", index=False)
    monkeypatch.setattr(A, "E94", str(e94)); monkeypatch.setattr(A, "OUT", str(out))
    assert A.main() == 0
    before = pd.read_csv(out / "predictions.csv").set_index("prediction")
    assert list(before["verdict"]) == ["unevaluated", "unevaluated", "holds", "unevaluated"]
    fam_before = pd.read_csv(out / "vllm_m0_default_v21_contrasts.csv")

    steps = {"models": {m: {"shares": {"identified": True, "windows": windows([0.3] * 8, [0.6] * 8, [0.9] * 8)},
                            "gate": {"auc": 0.6}} for m in models}}
    json.dump(steps, open(out / "steps_summary.json", "w", encoding="utf-8"))
    p2_runs(0.2, n_seeds=6, models=models).to_csv(out / "steps_runs.csv", index=False)
    assert A.main() == 0
    after = pd.read_csv(out / "predictions.csv").set_index("prediction")
    assert after.at["P1", "verdict"] == "fails" and after.at["P2", "verdict"] == "holds"
    assert after.at["P3", "verdict"] == "holds" and after.at["P4", "verdict"] == "holds"
    assert after.at["P3", "evidence"] == before.at["P3", "evidence"]
    pd.testing.assert_frame_equal(fam_before, pd.read_csv(out / "vllm_m0_default_v21_contrasts.csv"))
    pre = pd.read_csv(out / "steps_preconditions.csv")
    assert set(pre["Arm"]) == set(S.ARMS) and pre["retry_day_share"].iloc[0] == pytest.approx(1 / 200)
    assert (out / "p2_swapped_cash_share.csv").exists()


def test_variant_split_and_merge(tmp_path, monkeypatch):
    """The registered and unflagged computations as two jobs, put back together by the merge."""
    root, out = str(tmp_path / "results"), str(tmp_path / "out")
    for p in PERSONAS:
        for arm in S.ARMS:
            for sc in SCENARIOS:
                for seed in (10001, 10002):
                    write_run(root, MODEL, p, arm, sc, seed, {"ISFJ": 0.8, "INTJ": 0.5, "ENTJ": 0.2}[p] + 0.01 * seed % 3)
    for sc in SCENARIOS:
        for seed in (10001, 10002):
            write_run(root, MODEL, "NONE", "trader", sc, seed, 0.5)
    monkeypatch.setattr(S, "EXPECTED", {"persona_runs": 3 * 3 * 4 * 2, "trader_runs": 4 * 2})
    monkeypatch.setattr(S, "shares", lambda d, n_boot, n_jobs, tag, model, out_dir: {
        "identified": True, "tag": tag, "n_runs": int(d.drop_duplicates(S.RUN_ID).shape[0]), "windows": []})
    fl = tmp_path / "flagged.csv"
    pd.DataFrame({"experiment": ["E3", "E3"], "Model": ["vllm/x/y"] * 2, "Persona": ["ENTJ", "ISFJ"],
                  "Arm": ["static", "swapped"], "Scenario": ["flat", "crash"], "Seed": [10001, 10002],
                  "flag": ["flagged"] * 2, "run": ["a__rep0", "b__rep0"]}).to_csv(fl, index=False)
    S.stage_model([MODEL], root, 0, 1, out, str(fl), "registered")
    reg = json.load(open(os.path.join(out, f"{S._slug(MODEL)}_steps.json"), encoding="utf-8"))
    assert reg["n_flagged"] == 2 and "unflagged" not in reg and reg["shares"]["n_runs"] == 80
    assert not os.path.exists(os.path.join(out, f"{S._slug(MODEL)}_steps_unflagged.json"))
    S.stage_model([MODEL], root, 0, 1, out, str(fl), "unflagged")
    unf = json.load(open(os.path.join(out, f"{S._slug(MODEL)}_steps_unflagged.json"), encoding="utf-8"))
    assert unf["unflagged"]["n_runs_dropped"] == 2 and unf["unflagged"]["shares"]["n_runs"] == 78
    assert "shares" not in unf and "gate" not in unf
    doc = S.stage_merge(out, [MODEL])
    m = doc["models"][MODEL]
    assert m["shares"]["tag"] == "" and m["unflagged"]["shares"]["tag"] == "_unflagged"
    assert m["gate"]["persona_arms"]["n"] == 72 and m["unflagged"]["gate"]["persona_arms"]["n"] == 70
    runs = pd.read_csv(os.path.join(out, "steps_runs.csv"))
    assert len(runs) == 80 and int(runs["flagged"].sum()) == 2
