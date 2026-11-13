"""v2.1 Phase 9, stage 2 -- E6 proper, context length and the decay thesis (PREREG_PHASE_9_STAGE2_E6.md).

What is locked here:

* the manifest: the pilot's eight arms on the headline's 12 cells at seeds 10001-10020, setting "context", on the
  pilot's four models; its prompt hashes are the pilot's own (the same agents, other seeds), its fingerprint verifies,
  its `serving` block is J6's lengths and its `sizing` block the MDDs registered at S = 20; the verify stage plans it;
  at the pilot's measured cost per run it is the 426 GPU-hours the draft quotes;
* the runner refuses a server whose `max_model_len` is not the manifest's, and passes the length to every run;
* the pilot's two gate defects: a NaN `score_error` is not an error, and each run's headroom is read against the length
  it was served at;
* the analysis: the family is 36 per model under BH at the fixed m with an uncomputed test at p = 1; a collapsed run
  drops its seed only from the contrasts that need it; a memory arm failing the copies requirement blocks the
  memory-arm contrasts and leaves static(L) - static(5); each prediction holds and fails where it should, is
  degenerate with no entering model and unevaluated while readability is pending.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import tempfile

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1")
E94 = os.path.join(GEN, "e9_4")
MANIFEST = os.path.join(E94, "manifest_context_open.json")
PILOT = os.path.join(E94, "manifest_context_pilot.json")
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")
E6_FOUR = ("vllm/google/gemma-4-e4b-it|default", "vllm/allenai/olmo-3.1-32b-instruct|default",
           "vllm/mistralai/ministral-3-14b-instruct-2512|default", "vllm/meta-llama/llama-3.1-8b-instruct|default")
E4B, OLMO, MINISTRAL, LLAMA = E6_FOUR


def _manifest():
    if not os.path.exists(MANIFEST):
        pytest.skip("manifest_context_open.json is not written yet")
    from tools.phase9 import e9_runner as R
    return R.load_manifest(MANIFEST)


# ================================================================================================ the manifest
def test_context_cells_are_the_pilots_arms_at_e6s_seeds_and_setting():
    from experiments.arms_v2 import CONTEXT_LEVELS
    from tools.phase9.e9_4_grid import (ALL_MANIFESTS, CONTEXT_MANIFEST, CONTEXT_SETTING, S_E6, STAGE2_MANIFESTS,
                                        cells_for)
    assert ALL_MANIFESTS["context_open"] == STAGE2_MANIFESTS["context_open"] == CONTEXT_MANIFEST == "manifest_context_open.json"
    seeds = list(range(10001, 10001 + S_E6))
    cells = cells_for("context", seeds)
    arms = {a for pair in CONTEXT_LEVELS.values() for a in pair}
    assert S_E6 == 20 and len(cells) == 8 * 12 * 20 == 1920
    assert {c["arm"] for c in cells} == arms and len(arms) == 8
    assert all(c["setting"] == CONTEXT_SETTING == "context" and c["rep"] == 0 and "factors" not in c for c in cells)
    assert {c["persona"] for c in cells} == set(PERSONAS) and {c["scenario"] for c in cells} == set(SCENARIOS)
    assert {c["seed"] for c in cells} == set(seeds)
    assert len({(c["persona"], c["arm"], c["scenario"], c["seed"]) for c in cells}) == len(cells)
    # the pilot's cells are the same arms on their own seeds, at the setting they ran with
    pilot = cells_for("context_pilot", list(range(5001, 5009)))
    assert len(pilot) == 768 and all(c["setting"] == "default" for c in pilot)
    assert {(c["persona"], c["arm"], c["scenario"]) for c in pilot} == {(c["persona"], c["arm"], c["scenario"]) for c in cells}


def test_e6_manifest_on_disk_is_the_registered_design():
    from tools.phase9 import e9_runner as R
    from tools.phase9.e9_4_grid import SERVED_E6
    m = _manifest()
    assert m["name"] == "e9_4_stage2_context" and m["kind"] == "grid" and m["subdir"] == "stage2_context"
    assert m["ledger_dir"] == "e9_4" and m["T"] == 200
    assert tuple(m["configs"]) == E6_FOUR
    assert m["seeds"] == list(range(10001, 10021)) and m["seeds_per_cell"] == 20 and len(m["cells"]) == 1920
    assert len(m["configs"]) * len(m["cells"]) == 7680
    # J6: 73,728 for three, OLMo's native 65,536 -- each within its native window
    assert {k: v["max_model_len"] for k, v in m["serving"].items()} == SERVED_E6
    assert SERVED_E6 == {E4B: 73728, OLMO: 65536, MINISTRAL: 73728, LLAMA: 73728}
    assert all(v["max_model_len"] <= v["native_window"] for v in m["serving"].values())
    assert m["serving"][OLMO]["native_window"] == 65536
    # the fingerprint verifies on this tree, and the stored prompts are the pilot's (same agents, other seeds)
    cur = R.fingerprint(m)
    assert cur["prompt_hash"] == m["fingerprint"]["prompt_hash"] and len(cur["prompt_hash"]) == 4 * 3 * 8
    assert cur["Env_Code_Hash"] == m["fingerprint"]["Env_Code_Hash"] == "1d689aaf82a33a2e"
    assert cur["sources_sha256_lf"] == m["fingerprint"]["sources_sha256_lf"]
    pilot = R.load_manifest(PILOT)
    assert m["fingerprint"]["prompt_hash"] == pilot["fingerprint"]["prompt_hash"]
    R.verify_fingerprint(m)


def test_registered_mdds_recompute_from_the_pilot_sizing():
    """Section 3.2 / 5(f)'s MDDs: paired, alpha' = 0.05 / 36, power 0.80, S = 20, on each model's worst interaction
    limit.  The manifest carries them, the analyser carries the registered rounding, and they agree."""
    from tools.phase9 import e9_5_e6_analyse as A
    from tools.phase9.e9_4_grid import e6_mdd_registered
    mdds = e6_mdd_registered()
    assert {k: round(v["mdd_paired"], 3) for k, v in mdds.items()} == A.MDD_REGISTERED
    assert {k: v["level"] for k, v in mdds.items()} == {E4B: "full", OLMO: "50", MINISTRAL: "50", LLAMA: "20"}
    assert mdds[OLMO]["n_pairs"] == 83 and all(mdds[k]["n_pairs"] == 96 for k in (E4B, MINISTRAL, LLAMA))
    assert all(v["mdd_paired"] > 0.05 for v in mdds.values())          # at S = 20 no model is covered at Delta
    m = _manifest()
    sz = m["sizing"]
    assert sz["seeds_per_cell"] == 20 and sz["delta"] == 0.05 and abs(sz["alpha"] - 0.05 / 36) < 1e-15
    assert {k: round(v["mdd_paired"], 3) for k, v in sz["mdd_worst_interaction_band_mas"].items()} == A.MDD_REGISTERED


def test_projected_cost_is_426_gpu_hours_at_the_pilots_rates():
    """Section 3.2: the pilot's measured GPU-hours per run per (model, level) x the manifest's 480 runs per (model,
    level): 426.3 in all -- E4B 31.6, OLMo 182.8, Ministral 130.9 (the draft's 130.8 is its 6.54 GPU-h per seed,
    rounded before x 20), Llama 3.1 8B 81.0."""
    from tools.phase9.e9_5_e6_analyse import arm_table
    m = _manifest()
    at = arm_table()
    per_level = pd.Series([at[c["arm"]][0] for c in m["cells"]]).value_counts().to_dict()
    assert per_level == {"5": 480, "20": 480, "50": 480, "full": 480}
    cost = pd.read_csv(os.path.join(E94, "context_pilot", "cost.csv"), dtype={"Level": str})
    gpuh = {(r["Model"], r["Level"]): r["gpu_hours_per_run"] * per_level[r["Level"]] for _, r in cost.iterrows()}
    by_model = {k: sum(v for (mm, _), v in gpuh.items() if mm == k) for k in E6_FOUR}
    assert abs(sum(by_model.values()) - 426.3) < 0.1
    assert [round(by_model[k], 1) for k in E6_FOUR] == [31.6, 182.8, 130.9, 81.0]
    assert abs(by_model[OLMO] / sum(by_model.values()) - 0.43) < 0.005
    assert abs(sum(cost["e6_gpu_hours_S20"]) - sum(by_model.values())) < 1e-6


def test_e6_verify_stage_plans_it(tmp_path):
    from tools.phase9.e9_4_grid import stage_verify
    _manifest()
    report = tmp_path / "verify_context_open.json"
    stage_verify(only=("context_open",), out_path=str(report))
    v = json.load(open(report, encoding="utf-8"))
    assert len(v["rows"]) == 4 and all(r["manifest"] == "context_open" and r["planned"] == 1920 for r in v["rows"])
    assert all(r["verified"] + r["missing"] == 1920 and r["mismatched"] == 0 for r in v["rows"])


# ================================================================================================ the served length
def test_check_serving_refuses_a_server_at_another_length():
    from tools.phase9 import e9_runner as R
    from tools.phase9 import e9_roster as RO
    m = {"name": "t", "serving": {E4B: {"max_model_len": 73728}}}
    mc = RO.by_key(E4B)
    seen = []
    assert R.check_serving(m, mc, fetch=lambda base, name: seen.append((base, name)) or 73728) == 73728
    assert seen and seen[0][1] == "google/gemma-4-e4b-it" and seen[0][0].endswith("/v1")
    with pytest.raises(SystemExit, match="reports max_model_len 65536"):
        R.check_serving(m, mc, fetch=lambda base, name: 65536)
    with pytest.raises(SystemExit, match="reports max_model_len None"):
        R.check_serving(m, mc, fetch=lambda base, name: None)

    def boom(base, name):
        raise OSError("connection refused")
    with pytest.raises(SystemExit, match="could not read the served length"):
        R.check_serving(m, mc, fetch=boom)
    with pytest.raises(SystemExit, match="none for"):
        R.check_serving(m, RO.by_key(OLMO), fetch=lambda base, name: 65536)
    # a manifest without the block runs as before: nothing is fetched
    assert R.check_serving({"name": "old"}, mc, fetch=boom) is None


def test_served_length_reads_the_vllm_model_card(monkeypatch):
    import io
    import urllib.request
    from tools.phase9 import e9_runner as R
    doc = {"object": "list", "data": [{"id": "other/model", "max_model_len": 4096},
                                      {"id": "google/gemma-4-e4b-it", "object": "model", "max_model_len": 73728}]}
    urls = []

    def fake(req, timeout=None):
        urls.append((req.full_url, req.get_header("Authorization")))
        return io.BytesIO(json.dumps(doc).encode())
    monkeypatch.setattr(urllib.request, "urlopen", fake)
    monkeypatch.delenv("VLLM_API_KEY", raising=False)
    assert R.served_length("http://127.0.0.1:8123/v1/", "google/gemma-4-e4b-it") == 73728
    # the run's client key goes with the request: "EMPTY" by default, as e9_roster.make_client reads it (P9-60)
    assert urls == [("http://127.0.0.1:8123/v1/models", "Bearer EMPTY")]
    assert R.served_length("http://127.0.0.1:8123/v1", "absent/model") is None
    monkeypatch.setenv("VLLM_API_KEY", "k9")
    R.served_length("http://127.0.0.1:8123/v1", "absent/model")
    assert urls[-1] == ("http://127.0.0.1:8123/v1/models", "Bearer k9")


def test_served_length_passes_a_server_that_demands_the_key(monkeypatch):
    """P9-60: a vLLM server with VLLM_API_KEY in its environment answers /v1/models with 401 unless the request carries
    the key -- the refusal that stopped E6's first submission.  A real local server that behaves so."""
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from tools.phase9 import e9_runner as R
    doc = json.dumps({"object": "list", "data": [{"id": "mistralai/ministral-3-14b-instruct-2512",
                                                  "max_model_len": 73728}]}).encode()

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            ok = self.path == "/v1/models" and self.headers.get("Authorization") == "Bearer EMPTY"
            self.send_response(200 if ok else 401)
            self.end_headers()
            self.wfile.write(doc if ok else b'{"error": "Unauthorized"}')

        def log_message(self, *a):
            pass
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{srv.server_address[1]}/v1"
        monkeypatch.setenv("VLLM_API_KEY", "EMPTY")
        assert R.served_length(base, "mistralai/ministral-3-14b-instruct-2512") == 73728
        with pytest.raises(Exception, match="401"):
            R.served_length(base, "mistralai/ministral-3-14b-instruct-2512", api_key="wrong")
    finally:
        srv.shutdown()


def test_stage_run_passes_the_checked_length_to_every_run(monkeypatch, tmp_path):
    from tools.phase9 import e9_runner as R
    m = _manifest()
    small = {**m, "cells": m["cells"][:3]}
    path = tmp_path / "m.json"
    json.dump(small, open(path, "w"))
    got = []
    monkeypatch.setattr(R, "verify_fingerprint", lambda mm: None)
    monkeypatch.setattr(R, "served_length", lambda base, name: 73728)
    monkeypatch.setattr(R, "ACTIVE", str(tmp_path / "active"))
    monkeypatch.setattr(R, "RESULTS", str(tmp_path / "results"))
    monkeypatch.setattr(R, "GEN", str(tmp_path / "gen"))

    def fake_run_one(mc, cell, subdir, ledger_dir, kind, T_run, served_len=None, weights_guard=False):
        got.append((served_len, weights_guard))
        return {"run_key": "k", "status": "ok", "seconds": 1.0, "n_fallbacks": 0, "llm_errors": [],
                "target_weights_ignored": 0}
    monkeypatch.setattr(R, "run_one", fake_run_one)
    try:
        assert R.stage_run(str(path), E4B, workers=2) == 0
        # the length the task checked, and J10 (b)'s guard (the manifest's `driver` block), reach every run
        assert got == [(73728, True)] * 3 and R.single_asset_weight_guard_installed()
        monkeypatch.setattr(R, "served_length", lambda base, name: 65536)
        with pytest.raises(SystemExit, match="REFUSING TO RUN"):
            R.stage_run(str(path), E4B, workers=2)
    finally:
        R.uninstall_single_asset_weight_guard()             # process-wide: never leak it into another test


# ================================================================================================ the pilot's gate code
def test_pilot_n_score_errors_reads_a_blank_cell_as_clean():
    """A clean row's score_error is "" when written and NaN when read back; the pilot's gates.csv counted every NaN."""
    from tools.phase9 import e9_4_context_pilot as CP
    assert CP.n_score_errors(pd.Series([np.nan, np.nan, ""])) == 0
    assert CP.n_score_errors(pd.Series([np.nan, "ValueError: x", " "])) == 1
    t = pd.DataFrame({"Model": "m", "Level": "5", "Persona": "ISFJ", "Scenario": "flat", "Arm": "static",
                      "fallback_share": 0.0, "trade_count": 5, "score_error": [np.nan] * 4})
    assert CP.gates_table(t, None)["n_score_errors"].iloc[0] == 0
    # the committed pilot table: 0 score errors in every (model, level), where gates.csv says 192 (179 for OLMo at 50)
    per_run = pd.read_csv(os.path.join(E94, "per_run_context_pilot.csv"))
    fr = CP.frame(per_run[per_run["Manifest"] == "e9_4_context_pilot"])
    assert len(fr) == 3059
    assert all(CP.n_score_errors(g["score_error"]) == 0 for _, g in fr.groupby(["Model", "Level"]))
    old = pd.read_csv(os.path.join(CP.OUT, "gates.csv"), dtype={"Level": str})
    assert (old["n_score_errors"] == old["n_runs"]).all()                 # the defect, as committed


def test_pilot_headroom_is_read_against_each_runs_served_length():
    from tools.phase9 import e9_4_context_pilot as CP
    t = pd.DataFrame([{"Model": k, "Level": lvl, "Persona": "ISFJ", "Scenario": "flat", "Arm": "static",
                       "fallback_share": 0.0, "trade_count": 5, "score_error": ""} for k in (E4B, OLMO) for lvl in ("50", "full")])
    ctx = pd.DataFrame([{"Model": E4B, "Level": "full", "context_tokens_max": 68466.0},
                        {"Model": E4B, "Level": "50", "context_tokens_max": 40000.0},
                        {"Model": OLMO, "Level": "full", "context_tokens_max": 65000.0},
                        {"Model": OLMO, "Level": "50", "context_tokens_max": 65464.0}])
    for c in ("n_calls_runaway", "max_output_per_call", "mandate_copies_max", "history_fallback_turns"):
        ctx[c] = 0
    ctx["token_count_methods"] = "provider"
    g = CP.gates_table(t, ctx).set_index(["Model", "Level"])
    assert g.loc[(E4B, "full"), "context_headroom_at_served"] == 73728 - 68466 == 5262   # deviation 1, the whole level
    assert g.loc[(E4B, "full"), "served_len"] == "73728"
    assert g.loc[(E4B, "50"), "context_headroom_at_served"] == 65536 - 40000
    assert g.loc[(OLMO, "50"), "context_headroom_at_served"] == 72 and g.loc[(OLMO, "full"), "served_len"] == "65536"
    # a run that records its own length is read at it, whatever the level's rule says
    ctx2 = pd.concat([ctx, pd.DataFrame([{**ctx.iloc[1].to_dict(), "context_tokens_max": 70000.0}])], ignore_index=True)
    ctx2["served_max_model_len"] = np.nan
    ctx2.loc[len(ctx2) - 1, "served_max_model_len"] = 73728
    g2 = CP.gates_table(t, ctx2).set_index(["Model", "Level"])
    assert g2.loc[(E4B, "50"), "context_headroom_at_served"] == 73728 - 70000 and g2.loc[(E4B, "50"), "served_len"] == "65536|73728"
    # the committed pilot runs: E4B's and Ministral's full levels are +5,262 and +4,435, where gates.csv says
    # -2,930 and -3,757 against a 65,536 those runs never had
    pc = pd.read_csv(os.path.join(CP.OUT, "per_run_context.csv"), dtype={"Level": str})
    for k, want in ((E4B, 5262), (MINISTRAL, 4435)):
        c = pc[(pc["Model"] == k) & (pc["Level"] == "full")]
        assert len(c) == 192 and CP.headroom_at_served(c, k, "full")[0] == want
    old = pd.read_csv(os.path.join(CP.OUT, "gates.csv"), dtype={"Level": str}).set_index(["Model", "Level"])
    assert old.loc[(E4B, "full"), "context_headroom_at_served"] == -2930 and old.loc[(MINISTRAL, "full"), "context_headroom_at_served"] == -3757


def test_summarise_run_carries_the_served_length(tmp_path):
    from tools.phase9 import e9_4_context_pilot as CP
    df = pd.DataFrame({"Context_Tokens": [1900, 2800], "Parse_Status": ["ok", "ok"]})
    csv = tmp_path / "r.csv"; df.to_csv(csv, index=False)
    for usage, want in (({"seconds": 1.0, "status": "ok", "calls": [], "served_max_model_len": 73728}, 73728.0),
                        ({"seconds": 1.0, "status": "ok", "calls": []}, None)):
        p = tmp_path / "r.usage.json"; json.dump(usage, open(p, "w"))
        s = CP.summarise_run(str(csv), str(p))
        assert (s["served_max_model_len"] == want) if want else np.isnan(s["served_max_model_len"])


# ================================================================================================ synthetic E6
def synth_e6(models=("m",), n_seeds=20, seed0=10001, static_drift=None, effect=None, sigma=0.01, rng_seed=0,
             fallback=0.0, d_scale=0.5):
    """A per_run.csv-shaped E6 table: per model, cell and seed, eight runs on one path.  static(L) = base + the planted
    static drift(L); memory(L) = static(L) + the planted effect(L).  So I(L) = effect(L) - effect(5), and the memory
    arm's drift is the static drift plus I(L) (noise `sigma` per run; the path cancels in every paired contrast)."""
    from experiments.arms_v2 import CONTEXT_LEVELS
    rng = np.random.default_rng(rng_seed)
    static_drift = static_drift or {5: 0.0, 20: 0.0, 50: 0.0, "full": 0.0}
    effect = effect or {5: -0.02, 20: -0.02, 50: -0.02, "full": -0.02}
    rows = []
    for model in models:
        for p in PERSONAS:
            for sc in SCENARIOS:
                cell = rng.normal(0.3, 0.05)
                for s in range(seed0, seed0 + n_seeds):
                    base = cell + rng.normal(0, 0.03)
                    for lvl, (sa, ma) in CONTEXT_LEVELS.items():
                        y_s = base + static_drift[lvl] + rng.normal(0, sigma)
                        y_m = base + static_drift[lvl] + effect[lvl] + rng.normal(0, sigma)
                        for arm, y in ((sa, y_s), (ma, y_m)):
                            rows.append({"Manifest": "e9_4_stage2_context", "Setting": "context", "Model": model,
                                         "Persona": p, "Arm": arm, "Scenario": sc, "Seed": s, "Decode_Replicate": 0,
                                         "score_error": np.nan, "band_mas": y, "v21_mcr_D_0.05": y * d_scale,
                                         "v21_mcr_D_0.002": y * d_scale, "fallback_share": fallback, "trade_count": 5})
    return pd.DataFrame(rows)


def synth_ctx(per_run: pd.DataFrame, copies=None) -> pd.DataFrame:
    """The cluster's per_run_context.csv for a synthetic table: every planned run present, the copies each arm sends,
    with `copies` = {(model, level, kind): n} overriding."""
    from tools.phase9.e9_5_e6_analyse import arm_table
    at = arm_table()
    copies = copies or {}
    rows = []
    for _, r in per_run.iterrows():
        lvl, kind = at[r["Arm"]]
        rows.append({"Model": r["Model"], "Persona": r["Persona"], "Arm": r["Arm"], "Level": lvl, "Arm_Kind": kind,
                     "Scenario": r["Scenario"], "Seed": r["Seed"], "status": "ok", "n_attempts": 1, "n_overflow_attempts": 0,
                     "mandate_copies_max": copies.get((r["Model"], lvl, kind), 1 if kind == "static" else 2)})
    return pd.DataFrame(rows)


def test_family_is_36_per_model_at_the_fixed_m_with_an_uncomputed_test_at_p_one():
    from tools.phase9 import e9_5_e6_analyse as A
    from tools.stats_v2 import bh_adjust
    pr = synth_e6(n_seeds=6, effect={5: -0.02, 20: -0.05, 50: -0.08, "full": -0.12}, sigma=0.005)
    t = A.frame(pr)
    rd = A.readability(t, synth_ctx(pr))
    f = A.family_tests("m", t, rd, n_boot=199)
    assert len(f) == 36 and set(f["Level"]) == {"20", "50", "full"} and (f["m_family"] == 36).all()
    assert (f["n_pairs"] == 6).all() and f["one_way"].all() and (f["metric"] == "band_mas").all()
    full = f[f["Level"] == "full"]
    assert (abs(full["estimate"] - (-0.10)) < 0.02).all()                 # I(full) = effect(full) - effect(5)
    assert (f["decision_rule"] == "bh_within").all() and f["claim"].all() and f["readable"].all()
    # one cell's level-50 runs missing: 35 computed, BH still at 36 with the missing test at p = 1
    drop = (pr["Persona"] == "ISFJ") & (pr["Scenario"] == "flat") & pr["Arm"].str.contains("w50")
    t2 = A.frame(pr[~drop])
    f2 = A.family_tests("m", t2, A.readability(t2, synth_ctx(pr[~drop])), n_boot=199)
    assert len(f2) == 35 and (f2["m_family"] == 36).all() and (f2["n_tests_computed"] == 35).all()
    want = bh_adjust(np.concatenate([f2["p_boot"].to_numpy(float), [1.0]]))[:35]
    assert np.allclose(f2["q_bh_within_family"].to_numpy(float), want)


def test_a_collapsed_run_drops_its_seed_only_from_the_contrasts_that_need_it():
    from tools.phase9 import e9_5_e6_analyse as A
    pr = synth_e6(n_seeds=8)
    hit = (pr["Persona"] == "ISFJ") & (pr["Scenario"] == "flat") & (pr["Seed"] == 10003) & (pr["Arm"] == "stateful_full_static")
    assert hit.sum() == 1
    pr.loc[hit, "fallback_share"] = 0.76                       # 152 of 200 days: Llama 3.1 8B's seed 5004 in the pilot
    pr.loc[hit, "band_mas"] = 9.0                              # whatever it scored must not reach a contrast
    t = A.frame(pr)
    assert int(t["collapsed"].sum()) == 1
    v = A.contrast_values(A.seed_table(t, "band_mas"))
    key = ("ISFJ", "flat", 10003)
    assert np.isnan(v.loc[key, ("I", "full")]) and np.isnan(v.loc[key, ("static_drift", "full")])
    assert np.isnan(v.loc[key, ("effect", "full")])
    for c in (("memory_drift", "full"), ("I", "20"), ("I", "50"), ("static_drift", "20"), ("effect", "5"), ("effect", "50")):
        assert np.isfinite(v.loc[key, c]), c
    assert int(v[("I", "full")].notna().sum()) == 12 * 8 - 1
    # G2 is judged on the other runs, so the level stays readable; the collapse is counted
    rd = A.readability(t, synth_ctx(pr)).set_index(["Model", "Level"])
    assert rd.loc[("m", "full"), "n_collapsed_static"] == 1 and rd.loc[("m", "full"), "n_collapsed_memory"] == 0
    assert rd.loc[("m", "full"), "g2"] and rd.loc[("m", "full"), "status"] == "readable"
    # without the collapse rule the same run would have failed G2 for the whole level (its cell at 0.76 / 8 = 0.095)
    assert pr[(pr["Persona"] == "ISFJ") & (pr["Scenario"] == "flat") & (pr["Arm"] == "stateful_full_static")]["fallback_share"].mean() > A.G2_FALLBACK
    f = A.family_tests("m", t, A.readability(t, synth_ctx(pr)), n_boot=199)
    row = f[(f["Level"] == "full") & (f["Persona"] == "ISFJ") & (f["Scenario_Cell"] == "flat")].iloc[0]
    assert row["n_pairs"] == 7
    assert A.analysis_rows(t)["band_mas"].max() < 9.0


def test_a_memory_arm_over_its_copies_blocks_memory_contrasts_and_leaves_the_static_drift():
    """J8 (a): OLMo's pilot memory arm restated the mandate (209 of 371 runs over the count); the static arm did not."""
    from tools.phase9 import e9_5_e6_analyse as A
    pr = synth_e6(models=("m",), n_seeds=8, static_drift={5: 0.0, 20: 0.02, 50: 0.04, "full": 0.06},
                  effect={5: -0.02, 20: -0.06, 50: -0.10, "full": -0.14}, sigma=0.005)
    t = A.frame(pr)
    ctx = synth_ctx(pr, copies={("m", lvl, "memory"): 34 for lvl in A.LEVELS})
    rd = A.readability(t, ctx)
    assert (rd["status"] == "static arm only").all() and rd["readable_static"].all() and not rd["readable_memory"].any()
    assert A.contrast_readable(rd, "m", "static_drift", "full") is True
    for c in ("I", "memory_drift", "effect"):
        assert A.contrast_readable(rd, "m", c, "full") is False, c
    f = A.family_tests("m", t, rd, n_boot=199)
    assert len(f) == 36 and not f["claim"].any() and (f["q_bh_within_family"] <= 0.05).all()   # significant, not claimable
    # memory over its count at level 5 only: I(L) at every L is blocked, static(L) - static(5) is not
    rd5 = A.readability(t, synth_ctx(pr, copies={("m", "5", "memory"): 3}))
    assert all(A.contrast_readable(rd5, "m", "I", lvl) is False for lvl in A.LONGER)
    assert A.contrast_readable(rd5, "m", "effect", "full") is True
    assert A.contrast_readable(rd5, "m", "static_drift", "50") is True
    pool = A.pooled("m", t, n_boot=99)
    preds = {p.pid: p for p in A.predictions(["m"], rd, pool)}
    assert preds["P1"].verdict == "holds" and preds["P1"].stat["entering"] == ["m"]
    assert preds["P2"].verdict == "degenerate" and preds["P3"].verdict == "degenerate"


def _preds(pr, ctx=True):
    from tools.phase9 import e9_5_e6_analyse as A
    t = A.frame(pr)
    models = sorted(t["Model"].unique())
    rd = A.readability(t, synth_ctx(pr) if ctx else None)
    pool = pd.concat([A.pooled(m, t, n_boot=199) for m in models], ignore_index=True)
    return {p.pid: p for p in A.predictions(models, rd, pool)}, pool


def test_predictions_hold_where_the_thesis_is_planted():
    # the system copy recedes (static drifts out by 0.06), re-injection's effect grows by as much, so the memory arm,
    # whose nearest copy stays 436 tokens away, does not drift
    pr = synth_e6(models=("a", "b"), n_seeds=10, static_drift={5: 0.0, 20: 0.02, 50: 0.04, "full": 0.06},
                  effect={5: -0.02, 20: -0.04, 50: -0.06, "full": -0.08})
    preds, pool = _preds(pr)
    assert preds["P1"].verdict == "holds" and preds["P2"].verdict == "holds" and preds["P3"].verdict == "holds"
    r = pool[(pool["Model"] == "a") & (pool["contrast_key"] == "static_drift") & (pool["Level"] == "full")].iloc[0]
    assert abs(r["estimate"] - 0.06) < 0.01 and r["ci_lo"] > 0 and r["n_cells"] == 12 and r["n_pairs"] == 120
    r = pool[(pool["Model"] == "a") & (pool["contrast_key"] == "I") & (pool["Level"] == "full")].iloc[0]
    assert abs(r["estimate"] - (-0.06)) < 0.01 and r["ci_hi"] < 0


def test_predictions_fail_where_the_thesis_is_absent():
    # no decay: the static arm does not drift out (it moves slightly in), and re-injection's effect does not grow
    preds, _ = _preds(synth_e6(models=("a", "b"), n_seeds=10, static_drift={5: 0.0, 20: -0.005, 50: -0.01, "full": -0.01},
                               effect={5: -0.02, 20: -0.02, 50: -0.015, "full": -0.01}))
    assert preds["P1"].verdict == "fails" and preds["P2"].verdict == "fails"
    # length, not distance: the memory arm drifts further than the static arm (0.09 against 0.06), so P3 fails while
    # P1 holds; re-injection's effect grows less negative, so P2 fails too
    preds, _ = _preds(synth_e6(models=("a", "b"), n_seeds=10, static_drift={5: 0.0, 20: 0.02, 50: 0.04, "full": 0.06},
                               effect={5: -0.02, 20: -0.01, 50: 0.0, "full": 0.01}))
    assert preds["P1"].verdict == "holds" and preds["P3"].verdict == "fails" and preds["P2"].verdict == "fails"
    # re-injection's effect SHRINKS with the window: P2 fails
    preds, _ = _preds(synth_e6(models=("a", "b"), n_seeds=10, effect={5: -0.08, 20: -0.06, 50: -0.04, "full": -0.02}))
    assert preds["P2"].verdict == "fails"


def test_predictions_are_unevaluated_while_readability_is_pending_and_degenerate_with_no_entering_model():
    from tools.phase9 import e9_5_e6_analyse as A
    pr = synth_e6(models=("a",), n_seeds=6, static_drift={5: 0.0, 20: 0.02, 50: 0.04, "full": 0.06})
    preds, _ = _preds(pr, ctx=False)
    assert all(p.verdict == "unevaluated" for p in preds.values())
    t = A.frame(pr)
    rd = A.readability(t, None)
    assert (rd["status"] == "pending").all()
    f = A.family_tests("a", t, rd, n_boot=99)
    assert not f["claim"].any()                                     # no claim while readability is pending
    # every level failing G3 (no trades): nothing enters, so every prediction is degenerate, never held
    pr0 = pr.copy(); pr0["trade_count"] = 0
    preds, _ = _preds(pr0)
    assert all(p.verdict == "degenerate" for p in preds.values())
    # a missing run with no overflow behind it makes its level unreadable; one that overflowed is explained
    ctx = synth_ctx(pr)
    ctx.loc[0, "status"] = "missing"
    lvl0 = ctx.loc[0, "Level"]
    rd2 = A.readability(t, ctx).set_index(["Model", "Level"])
    assert rd2.loc[("a", lvl0), "status"] == "unreadable" and rd2.loc[("a", lvl0), "n_missing_unexplained"] == 1
    ctx.loc[0, "n_overflow_attempts"] = 2
    rd3 = A.readability(t, ctx).set_index(["Model", "Level"])
    assert rd3.loc[("a", lvl0), "status"] == "readable" and rd3.loc[("a", lvl0), "n_missing_overflow"] == 1


def test_overflow_attempts_read_the_servers_refusal():
    from tools.phase9.e9_5_e6_analyse import overflow_attempts
    led = [{"status": "contaminated", "error": "", "llm_errors": ["Error code: 400 - {'message': \"This model's maximum "
                                                                   "context length is 65536 tokens. However, ...\"}"]},
           {"status": "failed", "error": "ValueError: The decoder prompt (length 66001) is longer than the maximum model "
                                         "length of 65536", "llm_errors": []},
           {"status": "contaminated", "error": "", "llm_errors": ["Error code: 500 - internal"]},
           {"status": "ok", "error": "", "llm_errors": ["maximum context length"]}]
    assert overflow_attempts(led) == 2


def test_analyse_end_to_end_writes_every_table_and_carries_the_mdds(tmp_path):
    from tools.phase9 import e9_5_e6_analyse as A
    pr = synth_e6(models=(E4B, OLMO), n_seeds=6, static_drift={5: 0.0, 20: 0.01, 50: 0.02, "full": 0.03})
    ctx = synth_ctx(pr, copies={(OLMO, lvl, "memory"): 76 for lvl in A.LEVELS})
    s = A.analyse(pr, ctx, out=str(tmp_path), n_boot_family=199, n_boot_pooled=99)
    for f in ("readability.csv", "family.csv", "secondary.csv", "pooled.csv", "collapsed.csv", "predictions.csv", "summary.json"):
        assert (tmp_path / f).exists(), f
    assert s["models"][E4B]["mdd_registered_S20"] == 0.152 and s["models"][OLMO]["mdd_registered_S20"] == 0.084
    assert s["models"][E4B]["m_family"] == 36 and s["models"][E4B]["n_family_tests_computed"] == 36
    assert s["models"][OLMO]["n_claims"] == 0                       # its memory arm is over its count everywhere
    assert set(s["models"][OLMO]["readability"].values()) == {"static arm only"}
    sec = pd.read_csv(tmp_path / "secondary.csv")
    fams = sec[sec["Model"] == E4B].groupby("family")["m_family"].first().to_dict()
    assert fams == {"E6|S|effect|band_mas": 48, "E6|S|static_drift|band_mas": 36, "E6|S|memory_drift|band_mas": 36,
                    "E6|S|I|v21_mcr_D_0.05": 36, "E6|S|I|v21_mcr_D_0.002": 36}
    assert not sec["claim"].any()
    assert [p["id"] for p in s["predictions"]] == ["P1", "P2", "P3"]


def test_summarise_writes_one_row_per_planned_run(monkeypatch):
    """The cluster stage on two seeds of the real manifest for one model: present runs carry their context summary and
    served length, a missing run carries its attempts and its overflow count.  A SHORT temporary root: a run file's
    path under pytest's tmp_path exceeds Windows' 260 characters."""
    from tools.phase9 import e9_5_e6_analyse as A
    from tools.phase9 import e9_runner as R
    from tools.phase9 import e9_roster as RO
    m = _manifest()
    small = {**m, "configs": [OLMO], "cells": [c for c in m["cells"] if c["seed"] in (10001,) and c["scenario"] == "flat"]}
    root = pathlib.Path(tempfile.mkdtemp(prefix="fp_e6s_"))
    try:
        mpath = root / "m.json"; json.dump(small, open(mpath, "w"))
        monkeypatch.setattr(R, "GEN", str(root / "gen")); monkeypatch.setattr(R, "RESULTS", str(root / "res"))
        mc = RO.by_key(OLMO)
        ck, led = [], []
        for i, c in enumerate(small["cells"]):
            cfg = R.cfg_for(mc, c, small["subdir"])
            k = R.run_key(c, cfg)
            if i == 0:                                           # missing: two overflowed attempts
                led += [{"run_key": k, "status": "contaminated", "error": "",
                         "llm_errors": ["This model's maximum context length is 65536 tokens."]}] * 2
                continue
            p = R.run_paths(cfg)
            os.makedirs(p["dir"], exist_ok=True)
            pd.DataFrame({"Context_Tokens": [1000, 2000], "Mandate_Copies_In_Context": [1, 2],
                          "Parse_Status": ["ok", "ok"]}).to_csv(p["csv"], index=False)
            open(p["meta"], "w").write("{}")
            json.dump({"seconds": 5.0, "status": "ok", "calls": [{"in": 1000, "out": 50}], "served_max_model_len": 65536},
                      open(p["usage"], "w"))
            ck.append(k)
            led.append({"run_key": k, "status": "ok", "error": "", "llm_errors": []})
        os.makedirs(os.path.dirname(R.checkpoint_path(small["subdir"], mc)), exist_ok=True)
        open(R.checkpoint_path(small["subdir"], mc), "w").write("\n".join(ck) + "\n")
        os.makedirs(os.path.dirname(R.ledger_file("e9_4", mc)), exist_ok=True)
        with open(R.ledger_file("e9_4", mc), "w") as fh:
            for r in led:
                fh.write(json.dumps(r) + "\n")
        t = A.stage_summarise(str(mpath), str(root / "out"))
        assert len(t) == len(small["cells"]) == 3 * 8
        assert int((t["status"] == "missing").sum()) == 1 and int(t[t["status"] == "missing"]["n_overflow_attempts"].iloc[0]) == 2
        ok = t[t["status"] == "ok"]
        assert (ok["served_max_model_len"] == 65536).all() and (ok["mandate_copies_max"] == 2).all()
        assert set(t["Level"]) == {"5", "20", "50", "full"} and set(t["Arm_Kind"]) == {"static", "memory"}
        assert (root / "out" / "per_run_context.csv").exists()
    finally:
        shutil.rmtree(root, ignore_errors=True)
