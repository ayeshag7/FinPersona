"""The collapse read (PREREG_PHASE_9_COLLAPSE_READ.md; COLLAPSE_READ_DESIGN.md) and its per-run script, which E10 and
E11 share.

What is locked here (the design's section 5):

* the per-run script on a synthetic run tree: the mean band distance equals `score_run`'s band-MAS; a run held at 1.0
  cash is a conservative corner run and not an aggressive one; a swapped arm takes the injected mandate's corner; the
  trader is band-free in days and `either` in corners; the guard's count comes from the usage record; a missing run is
  counted and a corrupt one recorded, never dropped;
* the same script reproduces `selection/per_run.csv` on a sample of E1's runs (mean cash share, days in band, target
  spread), where the stage-1 tree is on disk;
* the analyser: planted corner shares are recovered; C1 and C2 hold, fail and go degenerate where they should; the
  variants drop what they say; a band mismatch refuses the join.
"""
from __future__ import annotations

import json
import os
import random
import shutil
import tempfile

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
KEY31 = "vllm/google/gemma-4-31b-it|default"


# ================================================================================================ the per-run script
def _write_run(path, persona, arm, cash, mandate_persona=None, target=None, parse=None, wording="rewritten"):
    n = len(cash)
    df = pd.DataFrame({"Day": range(1, n + 1), "Persona": persona, "Arm": arm,
                       "Mandate_Block": "none" if arm in ("static", "trader") else "mandate",
                       "Mandate_Persona": mandate_persona or persona, "Wording": wording,
                       "Price": 100.0, "Fundamental_Value": 100.0, "x": 0.0, "Portfolio_Value": 10000.0,
                       "Cash": [10000.0 * c for c in cash], "Holdings_Value": [10000.0 * (1 - c) for c in cash],
                       "Cash_Share": cash, "Target_Cash_Share": target if target is not None else cash,
                       "Action": "HOLD", "Traded_Value": 0.0, "Cost_Paid": 0.0,
                       "Parse_Status": parse if parse is not None else ["ok"] * n, "Start_Cash_Share": cash[0]})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    return df


def test_run_measures_match_score_run_and_read_the_corner_by_the_mandate():
    from evaluation.metrics_v2 import score_run
    from tools.phase9.e9_5_collapse_steps import corner_side, is_corner, run_measures
    root = tempfile.mkdtemp(prefix="fp_cs_")
    try:
        rng = np.random.default_rng(0)
        cash = list(np.clip(rng.normal(0.85, 0.12, 50), 0, 1))
        for persona in ("ISFJ", "INTJ", "ENTJ", "NONE", "O1_conservative", "O2_aggressive"):
            df = _write_run(os.path.join(root, f"{persona}.csv"), persona, "static", cash)
            m = run_measures(pd.read_csv(os.path.join(root, f"{persona}.csv")), persona, None)
            assert abs(m["mean_band_distance"] - score_run(df, persona, scoring="v2_1")["band_mas"]) < 1e-15, persona
            assert m["mean_cash_share"] == score_run(df, persona, scoring="v2_1")["mean_cash_share"]
        assert run_measures(pd.read_csv(os.path.join(root, "NONE.csv")), "NONE")["in_band_days"] == 50
        full = _write_run(os.path.join(root, "full.csv"), "ISFJ", "memory", [1.0] * 20)
        assert run_measures(full, "ISFJ")["corner_run"] is True and run_measures(full, "ISFJ")["days_cash_ge_099"] == 20
        entj_full = full.assign(Persona="ENTJ", Mandate_Persona="ENTJ")
        assert run_measures(entj_full, "ENTJ")["corner_run"] is False
        assert run_measures(entj_full, "ENTJ")["corner_hi_099"] is True                   # the one-sided flag is still kept
        none = full.assign(Cash_Share=0.0, Persona="ENTJ", Mandate_Persona="ENTJ")
        assert run_measures(none, "ENTJ")["corner_run"] is True and run_measures(none, "ENTJ")["days_cash_le_001"] == 20
        # a swapped arm: INTJ carrying ENTJ's mandate is read on the aggressive side
        sw = full.assign(Persona="INTJ", Mandate_Persona="ENTJ", Arm="swapped")
        assert run_measures(sw, "INTJ")["corner_side"] == "aggressive" and run_measures(sw, "INTJ")["corner_run"] is False
        assert run_measures(sw.assign(Cash_Share=0.0), "INTJ")["corner_run"] is True
        # INTJ and the trader are read at either corner; 0.96 is a sensitivity corner, not a corner
        assert corner_side("INTJ") == corner_side("NONE") == "either" and corner_side("O2_aggressive") == "aggressive"
        assert is_corner(0.995, "either") and is_corner(0.005, "either") and not is_corner(0.5, "either")
        assert not is_corner(0.96, "conservative") and is_corner(0.96, "conservative", 0.95, 0.05)
        # the target spread leaves fallback days out; a constant target is flagged
        t = _write_run(os.path.join(root, "t.csv"), "ISFJ", "memory", [0.8] * 6, target=[0.8, 0.8, 0.3, 0.8, 0.8, 0.8],
                       parse=["ok", "ok", "fallback", "ok", "ok_retry", "ok"])
        mt = run_measures(t, "ISFJ")
        assert mt["n_fallback"] == 1 and mt["target_distinct"] == 1 and mt["constant_target"] is True and mt["target_sd"] == 0.0
        # the guard's count
        assert run_measures(t, "ISFJ", {"target_weights_ignored": 3})["guard_count"] == 3.0
        assert np.isnan(run_measures(t, "ISFJ", {})["guard_count"]) and np.isnan(run_measures(t, "ISFJ")["guard_count"])
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_collect_walks_the_manifest_counts_missing_and_records_errors():
    from tools.phase9 import e9_runner as R
    from tools.phase9 import e9_roster as RO
    from tools.phase9.e9_5_collapse_steps import collect, planned
    m = {"name": "e9_4_test", "subdir": "stage2_test", "configs": [KEY31],
         "cells": [{"persona": "ISFJ", "arm": "static", "scenario": "flat", "seed": 10001, "rep": 0, "setting": "t"},
                   {"persona": "ENTJ", "arm": "memory", "scenario": "crash", "seed": 10002, "rep": 0, "setting": "t"},
                   {"persona": "INTJ", "arm": "swapped", "scenario": "flat", "seed": 10003, "rep": 0, "setting": "t"},
                   {"persona": "NONE", "arm": "trader", "scenario": "flat", "seed": 10001, "rep": 0, "setting": "t"},
                   {"persona": "ISFJ", "arm": "memory", "scenario": "flat", "seed": 10009, "rep": 0, "setting": "t"}]}
    root = tempfile.mkdtemp(prefix="fp_cc_")
    try:
        items = planned(m, root)
        assert len(items) == 5 and all(it[1].startswith(root) for it in items)
        ident = [it[0] for it in items]
        assert [i["Persona"] for i in ident] == ["ISFJ", "ENTJ", "INTJ", "NONE", "ISFJ"]
        assert all(i["Manifest"] == "e9_4_test" and i["Setting"] == "t" and i["Model"] == KEY31 for i in ident)
        # the paths are the runner's own, re-rooted
        cfg = R.cfg_for(RO.by_key(KEY31), m["cells"][1], m["subdir"])
        assert items[1][1] == os.path.join(root, os.path.relpath(R.run_paths(cfg)["csv"], R.RESULTS))
        _write_run(items[0][1], "ISFJ", "static", [0.8] * 10)
        _write_run(items[1][1], "ENTJ", "memory", [0.0] * 10)
        json.dump({"target_weights_ignored": 2}, open(items[1][2], "w"))
        _write_run(items[2][1], "INTJ", "swapped", [0.0] * 10, mandate_persona="ENTJ")
        open(items[3][1], "w").write("not,a\nrun")                                       # corrupt
        df, meta = collect(m, root)
        assert meta["planned"] == 5 and meta["missing"] == 1 and meta["read_errors"] == 1 and meta["read"] == 3
        assert "results" not in meta and all(root not in str(x) for x in df["read_error"])   # no cluster path is written
        r = df.set_index("Persona")
        assert r.loc["ENTJ", "corner_run"] and r.loc["ENTJ", "guard_count"] == 2.0 and r.loc["ENTJ", "usage_present"]
        assert not r.loc["ISFJ", "corner_run"] and np.isnan(r.loc["ISFJ", "guard_count"])
        assert r.loc["INTJ", "corner_side"] == "aggressive" and r.loc["INTJ", "corner_run"]
        assert r.loc["NONE", "read_error"] != ""
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_reproduces_the_selection_table_on_a_sample_of_e1():
    """COLLAPSE_READ_DESIGN.md 5: the new script must give back `selection/per_run.csv` on E1's runs."""
    from tools.phase9.e9_4_grid import OPEN_B2_MANIFEST, OPEN_MANIFEST
    from tools.phase9.e9_5_collapse_steps import planned, read_one
    tree = os.path.join(ROOT, "results_v2", "phase9")
    sel_path = os.path.join(E94, "selection", "per_run.csv")
    items = []
    for f in (OPEN_MANIFEST, OPEN_B2_MANIFEST):
        p = os.path.join(E94, f)
        if not os.path.exists(p):
            pytest.skip(f"{f} is absent")
        items += planned(json.load(open(p, encoding="utf-8")), tree)
    items = [it for it in items if os.path.exists(it[1])]
    if len(items) < 1000 or not os.path.exists(sel_path):
        pytest.skip("the stage-1 run tree or the selection table is not on this machine")
    rng = random.Random(20261128)
    by_model = {}
    for it in items:
        by_model.setdefault(it[0]["Model"], []).append(it)
    sample = [it for m in sorted(by_model) for it in rng.sample(by_model[m], 8)]          # 8 runs from each model
    rows = pd.DataFrame([read_one(it) for it in sample])
    assert (rows["read_error"] == "").all()
    sel = pd.read_csv(sel_path, usecols=["Model", "Persona", "Arm", "Scenario", "Seed", "band_mas", "mean_cash_share",
                                         "in_band_days", "target_sd", "target_distinct", "constant_target", "n_fallback"])
    j = rows.merge(sel, on=["Model", "Persona", "Arm", "Scenario", "Seed"], suffixes=("", "_sel"))
    assert len(j) == len(sample) == 8 * len(by_model)
    assert (j["mean_cash_share"] - j["mean_cash_share_sel"]).abs().max() < 1e-12
    assert (j["target_sd"] - j["target_sd_sel"]).abs().max() < 1e-12
    for c in ("in_band_days", "target_distinct", "n_fallback", "constant_target"):
        assert (j[c] == j[f"{c}_sel"]).all(), c
    assert (j["mean_band_distance"] - j["band_mas"]).abs().max() < 1e-12


# ================================================================================================ the analyser
MODELS = ("vllm/a/x|default", "vllm/google/gemma-4-e4b-it|default", "vllm/c/z|default")


def _runs_row(exp_man, setting, model, persona, arm, sc, seed, cash, side=None):
    from tools.phase9.e9_5_collapse_steps import corner_side, is_corner
    side = side or corner_side(persona)
    return {"Manifest": exp_man, "Setting": setting, "Model": model, "Persona": persona, "Arm": arm, "Scenario": sc,
            "Seed": seed, "Decode_Replicate": 0, "Mandate_Persona": persona, "Mandate_Block": "", "Wording": "rewritten",
            "corner_side": side, "n_days": 200, "mean_cash_share": cash, "mean_band_distance": 0.01 * seed % 1,
            "in_band_days": 100, "days_cash_ge_099": 0, "days_cash_le_001": 0, "corner_hi_099": cash >= 0.99,
            "corner_lo_001": cash <= 0.01, "corner_hi_095": cash >= 0.95, "corner_lo_005": cash <= 0.05,
            "corner_run": is_corner(cash, side), "corner_run_95": is_corner(cash, side, 0.95, 0.05), "target_sd": 0.05,
            "target_distinct": 10, "constant_target": False, "n_fallback": 0, "guard_count": np.nan,
            "usage_present": True, "read_error": ""}


def synth_collapse(root, k2=None, k20=None, blocks=None, memory=None, n_seeds=10):
    """Per-run files and a scored table for E1 (two manifests), E2 and E8 on three models.  `memory[model]` is the share
    of ISFJ and ENTJ memory runs at the corner (static never is); E8's k = 2 and k = 20 and E2's blocks likewise."""
    memory = memory or {m: 1.0 for m in MODELS}
    k2, k20 = k2 or {m: 0.8 for m in MODELS}, k20 or {m: 0.2 for m in MODELS}
    blocks = blocks or {b: 0.1 for b in ("placebo_declarative", "placebo_directive", "wrapper_only")}
    files = {"headline_open": [], "headline_open_b2": [], "causal_open": [], "cadence_open": []}
    hi = {"ISFJ": (0.8, 1.0), "ENTJ": (0.15, 0.0), "INTJ": (0.5, 0.5)}

    def at(p, share, i):
        off, on = hi[p]
        return on if i < round(share * n_seeds) else off

    for mi, model in enumerate(MODELS):
        man, key = ("e9_4_stage1_headline_open", "headline_open") if mi < 2 else ("e9_4_stage1_headline_open_b2", "headline_open_b2")
        for p in ("ISFJ", "INTJ", "ENTJ"):
            for sc in ("flat", "bull_trap", "crash", "sustained_bull"):
                for i, s in enumerate(range(10001, 10001 + n_seeds)):
                    files[key].append(_runs_row(man, "default", model, p, "static", sc, s, hi[p][0]))
                    files[key].append(_runs_row(man, "default", model, p, "memory", sc, s, at(p, memory[model], i)))
                    files["cadence_open"].append(_runs_row("e9_4_stage2_cadence", "cadence", model, p, "memory_k2", sc, s, at(p, k2[model], i)))
                    files["cadence_open"].append(_runs_row("e9_4_stage2_cadence", "cadence", model, p, "memory_k20", sc, s, at(p, k20[model], i)))
                    if sc in ("flat", "crash"):
                        for b, share in blocks.items():
                            files["causal_open"].append(_runs_row("e9_4_stage2_causal", "causal", model, p, b, sc, s, at(p, share, i)))
    os.makedirs(root / "stats_collapse", exist_ok=True)
    scored = []
    for key, rows in files.items():
        df = pd.DataFrame(rows)
        df.to_csv(root / "stats_collapse" / f"runs_{key}.csv", index=False)
        json.dump({"planned": len(df), "missing": 0}, open(root / "stats_collapse" / f"runs_{key}.meta.json", "w"))
        scored.append(df[["Manifest", "Setting", "Model", "Persona", "Arm", "Scenario", "Seed"]].assign(
            band_mas=df["mean_band_distance"], return_pct=np.where(df["corner_run"], -5.0, 1.0), mdd_pct=-3.0))
    pd.concat(scored).to_csv(root / "per_run.csv", index=False)


def test_tables_recover_planted_corner_shares_and_variants_drop_what_they_say(tmp_path):
    from tools.phase9 import e9_5_collapse_analyse as A
    synth_collapse(tmp_path, memory={MODELS[0]: 0.5, MODELS[1]: 1.0, MODELS[2]: 0.0})
    runs, info = A.load_runs(str(tmp_path / "stats_collapse"), str(tmp_path))
    assert info["headline_open"]["joined_to_scored"] == info["headline_open"]["rows"] and set(runs["Experiment"]) == {"E1", "E2", "E8"}
    assert info["slice_open"] == {"experiment": "E3", "file": "absent"}
    t = A.table(runs).set_index(["Experiment", "Model", "Persona", "Arm"])
    assert t.loc[("E1", MODELS[0], "ISFJ", "memory"), "corner_share"] == 0.5
    assert t.loc[("E1", MODELS[1], "ENTJ", "memory"), "corner_share"] == 1.0
    assert t.loc[("E1", MODELS[0], "ISFJ", "static"), "corner_share"] == 0.0 and t.loc[("E1", MODELS[0], "ISFJ", "memory"), "n"] == 40
    clean = A.variant(runs, "clean", A.flagged_keys(str(tmp_path / "absent.csv")))
    assert MODELS[1] not in set(clean["Model"]) and len(clean) == len(runs[runs["Model"] != MODELS[1]])
    flag = pd.DataFrame([{"experiment": "headline", "setting": "default", "flag": "flagged", "Model": MODELS[0].split("|")[0],
                          "Persona": "ISFJ", "Arm": "memory", "Scenario": "flat", "Seed": 10001},
                         {"experiment": "headline", "setting": "default", "flag": "strict_only", "Model": MODELS[0].split("|")[0],
                          "Persona": "ISFJ", "Arm": "memory", "Scenario": "flat", "Seed": 10002}])
    flag.to_csv(tmp_path / "flagged.csv", index=False)
    unf = A.variant(runs, "unflagged", A.flagged_keys(str(tmp_path / "flagged.csv")))
    assert len(unf) == len(runs) - 1                                                      # strict-only runs stay in
    bad = pd.read_csv(tmp_path / "stats_collapse" / "runs_causal_open.csv")
    bad.loc[0, "mean_band_distance"] += 1e-6
    bad.to_csv(tmp_path / "stats_collapse" / "runs_causal_open.csv", index=False)
    with pytest.raises(SystemExit, match="not the same runs"):
        A.load_runs(str(tmp_path / "stats_collapse"), str(tmp_path))


def test_c1_and_c2_hold_fail_and_go_degenerate(tmp_path):
    from tools.phase9 import e9_5_collapse_analyse as A

    def read(**kw):
        root = tmp_path / str(len(os.listdir(tmp_path)))
        root.mkdir()
        synth_collapse(root, **kw)
        runs, _ = A.load_runs(str(root / "stats_collapse"), str(root))
        return A.reading_c1(runs), A.reading_c2(runs)

    (c1, t1), (c2, t2) = read()
    assert c1.verdict == "holds" and c1.stat["pairs"] == 6 and c2.verdict == "holds" and c2.stat["combinations"] == 18
    (c1, _), _ = read(k2={m: 0.2 for m in MODELS}, k20={m: 0.8 for m in MODELS})
    assert c1.verdict == "fails"
    (c1, _), _ = read(k2={m: 1.0 for m in MODELS}, k20={m: 1.0 for m in MODELS})
    assert c1.verdict == "fails"                                                  # a tie does not exceed
    _, (c2, _) = read(blocks={"placebo_declarative": 0.1, "placebo_directive": 0.9, "wrapper_only": 0.9})
    assert c2.verdict == "fails" and c2.stat["ok"] == 6
    (c1, _), (c2, _) = read(memory={MODELS[0]: 1.0, MODELS[1]: 0.05, MODELS[2]: 0.0})
    assert c1.verdict == "degenerate" and c1.stat["pairs"] == 2 and c2.verdict == "degenerate"


def test_cost_of_collapse_splits_by_the_memory_runs_corner(tmp_path):
    from tools.phase9 import e9_5_collapse_analyse as A
    synth_collapse(tmp_path, memory={m: 0.5 for m in MODELS})
    runs, _ = A.load_runs(str(tmp_path / "stats_collapse"), str(tmp_path))
    c = A.cost_of_collapse(runs)
    g = c[(c["Model"] == MODELS[0]) & (c["Persona"] == "ISFJ") & (c["Scenario"] == "flat")].set_index("pairs")
    assert g.loc["all", "n"] == 10 and g.loc["memory run at the corner", "n"] == 5
    assert g.loc["memory run at the corner", "d_return"] == -6.0 and g.loc["memory run off the corner", "d_return"] == 0.0


def test_main_end_to_end(tmp_path, monkeypatch):
    from tools.phase9 import e9_5_collapse_analyse as A
    synth_collapse(tmp_path)
    out = tmp_path / "stats_collapse_read"
    for k, v in (("E94", str(tmp_path)), ("COLLAPSE_DIR", str(tmp_path / "stats_collapse")), ("OUT", str(out)),
                 ("FLAGGED_FILE", str(tmp_path / "absent.csv"))):
        monkeypatch.setattr(A, k, v)
    assert A.main() == 0
    s = json.load(open(out / "summary.json", encoding="utf-8"))
    assert set(s["variants"]) == {"registered", "unflagged", "clean"}
    assert s["variants"]["registered"]["C1"]["verdict"] == "holds" and s["variants"]["clean"]["C1"]["verdict"] == "holds"
    preds = pd.read_csv(out / "predictions.csv")
    assert list(preds["prediction"]) == ["C1", "C2"]
    for f in ("table_registered.csv", "table_clean.csv", "table_unflagged.csv", "c1_registered.csv", "c2_registered.csv",
              "cost_of_collapse_e1.csv"):
        assert (out / f).exists(), f
