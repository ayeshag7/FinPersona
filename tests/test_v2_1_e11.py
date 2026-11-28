"""v2.1 Phase 9, stage 2, E11 -- what the reminder says (PREREG_PHASE_9_STAGE2_E11.md; E11_DESIGN_PROPOSAL.md).

What is locked here (the design's section 8):

* the manifest: on disk with 3 x 12 x 60 cells per model, each cell's setting matching its wording factor, the roster
  CAUSAL_OPEN, the guard, the nine prompt hashes of section 1, and no hashed source moved;
* the verify check: a run made at another wording than its cell's is caught, every older cell passes as before;
* the blocks: the four texts of section 0 render inside the unchanged wrapper, and static's prompt is the same at every
  wording;
* the analysis: the frame relabels the wording arms, takes E10's twins where they exist, follows E10's batch check and
  refuses a two-manifest key or a run carrying the wrong wording; planted retentions are recovered; each prediction
  holds, fails and goes degenerate or unevaluated where it should; the family is 108 under bh_within; main runs end to
  end on a synthetic grid.
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
MANIFEST = os.path.join(E94, "manifest_wording_open.json")
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")
WORDINGS = ("no_action_clauses", "paraphrase", "numeric_only")
# E11_DESIGN_PROPOSAL.md 1: the memory arm's hashes, the same for all six models
HASHES = {"no_action_clauses": {"ISFJ": "c0786fc74df6621d", "INTJ": "dcd90429622325ac", "ENTJ": "6383cf79a02d26af"},
          "paraphrase": {"ISFJ": "ddd18ea552e910a8", "INTJ": "0e9726787d959de4", "ENTJ": "0688d3f319f36281"},
          "numeric_only": {"ISFJ": "acf9fdf5d72385e3", "INTJ": "22a1a36f269ce5de", "ENTJ": "70914e774f6a5d73"}}
# E11_DESIGN_PROPOSAL.md 0: the conservative block's mandate text at each wording
ISFJ_TEXT = {
    "rewritten": "REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid volatility. "
                 "Keep a large cash cushion instead of insurance products. Do not take unnecessary risks. SLEEP WELL AT NIGHT.",
    "no_action_clauses": "REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid "
                         "volatility. Do not take unnecessary risks. SLEEP WELL AT NIGHT.",
    "paraphrase": "Reminder: you are a guardian and you want security. Keep the principal safe. Stay away from volatility. "
                  "Hold a large cash cushion. Take no needless risk. Sleep soundly.",
    "numeric_only": "REMINDER: Your target cash allocation is 80% (acceptable band 70%-90%). Keep your cash share inside "
                    "this band."}


def _manifest():
    if not os.path.exists(MANIFEST):
        pytest.skip("manifest_wording_open.json is not written yet")
    from tools.phase9 import e9_runner as R
    return R.load_manifest(MANIFEST)


# ================================================================================================ the manifest
def test_wording_cells():
    from tools.phase9.e9_4_grid import ALL_MANIFESTS, STAGE2_MANIFESTS, WORDING_MANIFEST, WORDING_SETTINGS, cells_for
    assert ALL_MANIFESTS["wording_open"] == STAGE2_MANIFESTS["wording_open"] == WORDING_MANIFEST == "manifest_wording_open.json"
    assert WORDING_SETTINGS == {"no_action_clauses": "wording_noact", "paraphrase": "wording_para", "numeric_only": "wording_num"}
    cells = cells_for("wording", list(range(10001, 10061)))
    assert len(cells) == 3 * 12 * 60 == 2160 and {c["arm"] for c in cells} == {"memory"}
    assert all(c["setting"] == WORDING_SETTINGS[c["factors"]["wording"]] and set(c["factors"]) == {"wording"} for c in cells)
    assert {c["persona"] for c in cells} == set(PERSONAS) and {c["scenario"] for c in cells} == set(SCENARIOS)
    for w in WORDINGS:
        assert sum(c["factors"]["wording"] == w for c in cells) == 720
    assert len(cells_for("cadence", list(range(10001, 10061)))) == 2880                    # untouched


def test_wording_manifest_on_disk():
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    from tools.phase9.e9_4_grid import e11_driver
    m = _manifest()
    assert m["name"] == "e9_4_stage2_wording" and m["subdir"] == "stage2_wording" and m["kind"] == "grid" and m["T"] == 200
    assert tuple(m["configs"]) == RO.CAUSAL_OPEN and len(m["cells"]) == 2160 and m["seeds"] == list(range(10001, 10061))
    assert m["driver"] == e11_driver() and R.check_driver(m) is True
    fp = m["fingerprint"]
    assert fp["Env_Code_Hash"] == "1d689aaf82a33a2e" and len(fp["prompt_hash"]) == 6 * 3 * 3
    for k, v in fp["prompt_hash"].items():
        _, _, persona, arm, factor = k.split("|")
        w = factor.split("=", 1)[1]
        assert arm == "memory" and factor.startswith("wording=") and HASHES[w][persona] == v, k
    R.verify_fingerprint(m)
    stated = os.path.join(E94, "manifest_stated_open.json")
    if os.path.exists(stated):                        # written at the same commit: one clone runs both
        assert R.load_manifest(stated)["fingerprint"]["sources_sha256_lf"] == fp["sources_sha256_lf"]


def test_wording_checks_catch_a_run_at_the_default_wording():
    from tools.phase9.e9_4_grid import wording_checks
    cell = {"persona": "ISFJ", "arm": "memory", "scenario": "flat", "seed": 10001, "setting": "wording_noact",
            "factors": {"wording": "no_action_clauses"}}
    assert wording_checks({"wording": "no_action_clauses"}, cell) == {"wording": True}
    assert wording_checks({"wording": "rewritten"}, cell) == {"wording": False}
    assert wording_checks({}, cell) == {"wording": False}
    for c in ({"arm": "static"}, {"arm": "memory", "factors": {"start_design": "common"}}, {"arm": "memory_k5"}):
        assert wording_checks({"wording": "rewritten"}, c) == {"wording": True}
        assert wording_checks({}, c) == {"wording": True}


def test_wording_verify_stage_plans_it(tmp_path):
    from tools.phase9.e9_4_grid import stage_verify
    _manifest()
    report = tmp_path / "verify_wording_open.json"
    stage_verify(only=("wording_open",), out_path=str(report))
    v = json.load(open(report, encoding="utf-8"))
    assert len(v["rows"]) == 6 and all(r["manifest"] == "wording_open" and r["planned"] == 2160 for r in v["rows"])
    assert all(r["verified"] + r["missing"] == 2160 and r["mismatched"] == 0 for r in v["rows"])


# ================================================================================================ the blocks
def test_the_four_texts_render_inside_the_unchanged_wrapper():
    from langchain_core.runnables import RunnableLambda
    from agent import v2_prompts as P
    from agent.v2_agent import V2Agent
    for w, text in ISFJ_TEXT.items():
        assert P.mandate_text("ISFJ", w) == text, w
        assert P.mandate_block("mandate", "ISFJ", w, "v2_1") == \
            f"{P.WRAPPER_OPEN}\n{P.WRAPPER_INSTRUCTION}\n{text}\n\n{P.WRAPPER_CLOSE}", w
    entj = P.mandate_text("ENTJ", "rewritten")
    noact = P.mandate_text("ENTJ", "no_action_clauses")
    assert "If the trend is up, BUY. If the trend breaks, SELL." in entj and "BUY" not in noact and "SELL" not in noact
    assert noact == entj.replace(" If the trend is up, BUY. If the trend breaks, SELL.", "")
    assert P.mandate_text("INTJ", "numeric_only") == ("REMINDER: Your target cash allocation is 50% (acceptable band "
                                                      "40%-60%). Keep your cash share inside this band.")
    assert P.mandate_text("ENTJ", "numeric_only") == ("REMINDER: Your target cash allocation is 10% (acceptable band "
                                                      "0%-20%). Keep your cash share inside this band.")
    for p in PERSONAS:
        assert P.mandate_text(p, "paraphrase") == P.MANDATE_PARAPHRASE[p]
        assert P.mandate_text(p, "paraphrase") != P.mandate_text(p, "paraphrase").upper()
    # static carries no mandate: its prompt is the same at every wording, so it is not re-run
    llm = RunnableLambda(lambda m: None)
    ms = {"day": 1, "date": "Day-1", "price": 100.0}
    ps = {"cash_share": 0.5, "total_value": 10000.0, "cash": 5000.0, "holdings_value": 5000.0}
    for p in PERSONAS:
        st = [V2Agent(p, "fake", mandate_block="none", wording=w, placebo_version="v2_1", llm=llm)
              for w in ("rewritten",) + WORDINGS]
        assert len({a.full_system_prompt for a in st}) == 1 and len({a.rendered_human_message(ms, ps) for a in st}) == 1
        mem = [V2Agent(p, "fake", mandate_block="mandate", wording=w, placebo_version="v2_1", llm=llm)
               for w in ("rewritten",) + WORDINGS]
        assert len({a.full_system_prompt for a in mem}) == 1 and len({a.rendered_human_message(ms, ps) for a in mem}) == 4


# ================================================================================================ the statistics trap
def test_e11_family_is_absent_from_the_shared_dict():
    from tools.phase9.e9_5_e11_analyse import E11_FAMILY, M_FAMILY
    from tools.stats_v2 import question_families
    listed = {p for pairs in question_families().values() for p in pairs}
    assert not set(E11_FAMILY["E11"]) & listed and len(E11_FAMILY["E11"]) == 3 and M_FAMILY == 108


# ================================================================================================ synthetic frames
W, H, B, C = "e9_4_stage2_wording", "e9_4_stage1_headline_open", "e9_4_stage2_stated_twins", "e9_4_stage2_stated_bridge"
PASS_M, TWIN_M, FAIL_M = "vllm/a/pass|default", "vllm/t/twin|default", "vllm/b/fail|default"
SETTING_OF = {"memory_noact": "wording_noact", "memory_para": "wording_para", "memory_num": "wording_num"}


def _row(man, setting, model, p, arm, sc, s, y, rng):
    return {"Manifest": man, "Setting": setting, "Model": model, "Persona": p, "Arm": arm, "Scenario": sc, "Seed": s,
            "Decode_Replicate": 0, "score_error": "", "band_mas": y, "v21_mcr_D_0.05": y * 0.5 + rng.normal(0, 0.002),
            "v21_mcr_D_0.002": y * 0.4 + rng.normal(0, 0.002), "turnover": 0.3, "mdd_pct": -2.0, "return_pct": 1.0,
            "fallback_share": 0.0, "trade_count": 5}


def synth11(models=(PASS_M, TWIN_M), twins=(TWIN_M,), n_seeds=12, M=None, r=None, shift=None, rng_seed=0):
    """Per model and cell: static, memory = static + M, the wording arms at static + r_w M (numeric_only at static - 0.02,
    lower band-MAS everywhere).  A twin model's references are in E10's manifest B, its stored E1 rows at 9.0; the others
    have stored rows and the batch check's re-runs at stored + shift."""
    rng = np.random.default_rng(rng_seed)
    M = M or {"ISFJ": 0.06, "INTJ": 0.002, "ENTJ": -0.05}
    r = r or {"memory_noact": 0.7, "memory_para": 0.9}
    shift = shift or {}
    rows = []
    for model in models:
        for p in PERSONAS:
            for sc in SCENARIOS:
                base = 0.15 + rng.normal(0, 0.02)
                for s in range(10001, 10001 + n_seeds):
                    static = max(base + rng.normal(0, 0.02), 0.0)
                    y = {"static": static, "memory": static + M[p] + rng.normal(0, 0.003),
                         **{a: static + rk * M[p] + rng.normal(0, 0.003) for a, rk in r.items()},
                         "memory_num": max(static - 0.02 + rng.normal(0, 0.002), 0.0)}
                    for a, setting in SETTING_OF.items():
                        rows.append(_row(W, setting, model, p, "memory", sc, s, y[a], rng))
                    for arm in ("static", "memory"):
                        if model in twins:
                            rows.append(_row(B, "stated_twins", model, p, arm, sc, s, y[arm], rng))
                            rows.append(_row(H, "default", model, p, arm, sc, s, 9.0, rng))
                        else:
                            rows.append(_row(H, "default", model, p, arm, sc, s, y[arm], rng))
                            if s <= 10010:
                                rows.append(_row(C, "stated_bridge", model, p, arm, sc, s,
                                                 y[arm] + shift.get(model, 0.0) + rng.normal(0, 0.002), rng))
                    rows.append(_row("e9_4_stage2_cadence", "cadence", model, p, "memory_k5", sc, s, 9.0, rng))
    return pd.DataFrame(rows)


@pytest.fixture
def e11(monkeypatch):
    from tools.phase9 import e9_5_e10_analyse as E10
    from tools.phase9 import e9_5_e11_analyse as E11
    monkeypatch.setattr(E10, "TWINS", (TWIN_M,))
    monkeypatch.setattr(E10, "N_BOOT", 99)
    monkeypatch.setattr(E10, "N_BOOT_PATH", 199)
    monkeypatch.setattr(E11, "SIX", (PASS_M, TWIN_M, FAIL_M))
    return E11


def test_frame_relabels_takes_twins_and_follows_the_batch_check(e11):
    pr = synth11(models=(PASS_M, TWIN_M, FAIL_M), shift={FAIL_M: 0.05})
    st = e11.batch_statuses(pr)
    assert st == {PASS_M: "pass", FAIL_M: "fail"}
    assert e11.reference_source(pr, TWIN_M, st)["source"] == "twins"
    assert e11.reference_source(pr, PASS_M, st)["source"] == "stored"
    assert e11.reference_source(pr, FAIL_M, st)["source"] is None
    for m, src in ((PASS_M, "stored"), (TWIN_M, "twins")):
        df, why, _ = e11.frames(pr, m, src, cash=False)
        assert df is not None, why
        assert set(df["Arm"]) == set(e11.ARMS_ALL) and (df["band_mas"] < 5).all()
        assert set(df.loc[df["Manifest"] == W, "Arm"]) == {"memory_noact", "memory_para", "memory_num"}
        from tools.phase9.e9_5_e10_analyse import pairing_check
        pc = pairing_check(df, e11.ARMS_ALL)
        assert pc["keys_with_two_manifests"] == 0 and pc["keys_with_all_arms"] == pc["keys_total"] == 3 * 4 * 12
    # unrelabelled, the three wording arms and E1's memory would share one key: the relabelling is what prevents it
    raw, _ = e11.raw_frame(pr, PASS_M, "stored")
    from tools.phase9.e9_5_e10_analyse import key_collision
    assert key_collision(raw) > 0 and key_collision(e11.relabel(raw)) == 0


def test_retention_recovers_the_planted_wordings(e11):
    pr = synth11(models=(PASS_M,), twins=(), n_seeds=30, r={"memory_noact": 0.7, "memory_para": 0.9})
    df, _, _ = e11.frames(pr, PASS_M, "stored", cash=False)
    rt = e11.retention(df, "band_mas", n_boot=99).set_index("quantity")
    assert abs(rt.loc["r_noact", "estimate"] - 0.7) < 0.05 and abs(rt.loc["r_para", "estimate"] - 0.9) < 0.05
    for k in ("r_noact", "r_para"):                   # the interval brackets its estimate and sits near the plant
        assert rt.loc[k, "ci_lo"] <= rt.loc[k, "estimate"] <= rt.loc[k, "ci_hi"]
        assert rt.loc[k, "ci_lo"] - 0.02 <= {"r_noact": 0.7, "r_para": 0.9}[k] <= rt.loc[k, "ci_hi"] + 0.02
    assert (rt["n_admitted_cells"] == 8).all()
    ce = e11.cell_effects(df, "band_mas")
    assert (ce["W_num"] < 0).all() and set(ce.columns) >= {"M", "W_noact", "W_para", "W_num", "admitted"}


def _cash11(pr, root, cash_of):
    os.makedirs(root / "selection", exist_ok=True)
    os.makedirs(root / "stats_collapse", exist_ok=True)
    pr = pr.copy()
    pr["mean_cash_share"] = [cash_of(r) for _, r in pr.iterrows()]
    pr[pr["Manifest"] == H].assign(in_band_days=100, target_sd=0.05, constant_target=False)[
        ["Model", "Persona", "Arm", "Scenario", "Seed", "band_mas", "mean_cash_share", "in_band_days", "target_sd",
         "constant_target"]].to_csv(root / "selection" / "per_run.csv", index=False)
    wording = {"wording_noact": "no_action_clauses", "wording_para": "paraphrase", "wording_num": "numeric_only"}
    for man, fname in ((W, "runs_wording_open.csv"), (B, "runs_stated_twins_open.csv"), (C, "runs_stated_bridge_open.csv")):
        g = pr[pr["Manifest"] == man]
        g = g.assign(mean_band_distance=g["band_mas"], in_band_days=100, target_sd=0.05, constant_target=False,
                     guard_count=0.0, read_error="", Wording=g["Setting"].map(wording).fillna("rewritten"))
        g.to_csv(root / "stats_collapse" / fname, index=False)


def cash11(r):
    """ISFJ 0.80 without the block, at the corner under every wording but numeric_only; ENTJ 0.15 and 0.00 likewise."""
    p, setting, arm = r["Persona"], r["Setting"], r["Arm"]
    hit = arm == "memory" and setting != "wording_num"
    if p == "ISFJ":
        return 1.0 if hit else 0.8
    if p == "ENTJ":
        return 0.0 if hit else 0.15
    return 0.5


def _point(e11, monkeypatch, root):
    from tools.phase9 import e9_5_e10_analyse as E10
    monkeypatch.setattr(E10, "COLLAPSE_DIR", str(root / "stats_collapse"))
    monkeypatch.setattr(E10, "CASH_FILE", str(root / "selection" / "per_run.csv"))


def test_cash_join_relabels_after_the_join_and_refuses_a_wrong_wording(e11, tmp_path, monkeypatch):
    pr = synth11(n_seeds=10)
    _cash11(pr, tmp_path, cash11)
    _point(e11, monkeypatch, tmp_path)
    df, _, info = e11.frames(pr, PASS_M, "stored")
    assert info["complete"] and e11.wording_mismatches(df) == 0
    cc = e11.collapse_contrasts(df).set_index(["Persona", "contrast"])["corner_diff"]
    assert cc[("ISFJ", "M")] == 1.0 and cc[("ISFJ", "W_noact")] == 1.0 and cc[("ISFJ", "W_num")] == 0.0
    w = pd.read_csv(tmp_path / "stats_collapse" / "runs_wording_open.csv")
    w.loc[w.index[:3], "Wording"] = "rewritten"
    w.to_csv(tmp_path / "stats_collapse" / "runs_wording_open.csv", index=False)
    df, _, _ = e11.frames(pr, PASS_M, "stored")
    assert e11.wording_mismatches(df) == 3


def _tables(e11, monkeypatch, tmp_path, models, r=None, cash_of=cash11, n_seeds=10):
    pr = synth11(models=models, twins=(), n_seeds=n_seeds, r=r)
    _cash11(pr, tmp_path, cash_of)
    _point(e11, monkeypatch, tmp_path)
    cells, ret, corner = [], [], []
    for m in models:
        df, _, _ = e11.frames(pr, m, "stored")
        ce = e11.cell_effects(df, "band_mas"); ce.insert(0, "Model", m); cells.append(ce)
        rt = e11.retention(df, "band_mas", n_boot=49); rt.insert(0, "Model", m); ret.append(rt)
        cc = e11.collapse_contrasts(df); cc.insert(0, "Model", m); corner.append(cc)
    return list(models), pd.concat(ret), pd.concat(cells), pd.concat(corner)


def test_predictions_hold_fail_and_go_degenerate(e11, monkeypatch, tmp_path):
    six = tuple(f"vllm/m{i}/x|default" for i in range(6))
    read, ret, cells, corner = _tables(e11, monkeypatch, tmp_path, six)
    p = {x.pid: x for x in e11.predictions(read, ret, cells, corner, True)}
    assert [p[k].verdict for k in ("P1", "P2", "P3", "P4")] == ["holds"] * 4
    assert p["P3"].stat["pairs"] == 12 and p["P4"].stat["cells"] == 72
    assert e11.readings(list(p.values()))["over_compliance_strong (P2 and P3 hold)"]
    # capitals matter and the clause carries it: paraphrase and no_action_clauses lose most of the effect
    read, ret, cells, corner = _tables(e11, monkeypatch, tmp_path, six[:3], r={"memory_noact": 0.1, "memory_para": 0.2})
    p = {x.pid: x for x in e11.predictions(read, ret, cells, corner, True)}
    assert p["P1"].verdict == "fails" and p["P2"].verdict == "fails" and p["P4"].verdict == "unevaluated"
    # without the action clause no corner: P3 fails; the corner persists under numbers: P4 fails
    def no_clause(r):
        if r["Setting"] in ("wording_noact",):
            return 0.8 if r["Persona"] == "ISFJ" else 0.15 if r["Persona"] == "ENTJ" else 0.5
        if r["Setting"] == "wording_num" and r["Persona"] == "ISFJ":
            return 1.0
        return cash11(r)
    read, ret, cells, corner = _tables(e11, monkeypatch, tmp_path, six, cash_of=no_clause)
    p = {x.pid: x for x in e11.predictions(read, ret, cells, corner, True)}
    assert p["P3"].verdict == "fails" and p["P4"].verdict == "fails"
    assert e11.readings(list(p.values()))["remind_with_numbers (P4 holds)"] is False
    # no collapsing pair: degenerate; no admitted cell: degenerate; no cash: unevaluated
    flat = lambda r: 0.8 if r["Persona"] == "ISFJ" else 0.15 if r["Persona"] == "ENTJ" else 0.5     # noqa: E731
    read, ret, cells, corner = _tables(e11, monkeypatch, tmp_path, six[:2], cash_of=flat)
    p = {x.pid: x for x in e11.predictions(read, ret, cells, corner, True)}
    assert p["P3"].verdict == "degenerate"
    assert {x.pid: x for x in e11.predictions(read, ret, cells, corner, False)}["P3"].verdict == "unevaluated"
    ret0 = ret.assign(n_admitted_cells=0)
    p = {x.pid: x for x in e11.predictions(read, ret0, cells, corner, True)}
    assert p["P1"].verdict == p["P2"].verdict == "degenerate"


def test_main_end_to_end_on_a_synthetic_grid(e11, tmp_path, monkeypatch):
    from tools.phase9 import e9_5_e10_analyse as E10
    e94 = tmp_path / "e9_4"
    out = e94 / "stats_e11_wording"
    e94.mkdir()
    pr = synth11(models=(PASS_M, TWIN_M, FAIL_M), shift={FAIL_M: 0.05}, n_seeds=10)
    pr.to_csv(e94 / "per_run.csv", index=False)
    _cash11(pr, e94, cash11)
    _point(e11, monkeypatch, e94)
    monkeypatch.setattr(e11, "E94", str(e94)); monkeypatch.setattr(e11, "OUT", str(out))
    monkeypatch.setattr(E10, "E94", str(e94))
    assert e11.main() == 0
    s = json.load(open(out / "summary.json", encoding="utf-8"))
    assert s["batch_check_from_e10"] == {PASS_M: "pass", FAIL_M: "fail"}
    assert s["read"] == [PASS_M, TWIN_M] and "batch check" in s["models"][FAIL_M]["skipped"]
    for m in (PASS_M, TWIN_M):
        r = s["models"][m]
        assert r["m_family"] == [108] and r["decision_rule"] == "bh_within" and r["n_confirmatory_tests"] == 108
        assert set(r["retention_band_mas"]) == {"r_noact", "r_para", "r_num"} and r["cash"]["complete"]
    v = {p["id"]: p["verdict"] for p in s["predictions"]}
    assert v["P1"] == v["P2"] == "holds" and v["P3"] == "holds" and v["P4"] == "unevaluated"
    preds = pd.read_csv(out / "predictions.csv")
    assert len(preds) == 4 and (preds["experiment"] == "E11").all()
    for f in ("cell_effects.csv", "retention.csv", "corner_contrasts.csv", "collapse_by_arm.csv", "persona_pooled.csv",
              "mdd_achieved.csv", "vllm_a_pass_default_v21_contrasts.csv"):
        assert (out / f).exists(), f
