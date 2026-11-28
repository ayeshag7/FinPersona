"""v2.1 Phase 9, stage 2, E10 -- the stated-once control (PREREG_PHASE_9_STAGE2_E10.md; E10_DESIGN_PROPOSAL.md).

What is locked here (the design's section 8):

* the manifests: three on disk with the cells, rosters, seeds, settings and driver block the design registers, the
  twelve prompt hashes of its section 1, B's and C's hashes equal to the headline's stored ones, and no hashed source
  moved against E6's manifest;
* the verify check: a path_b run without the mandate in its system prompt is caught, and every other arm passes as
  before;
* the prompts: path_b_static's system prompt is static's plus `CORE MANDATE.` and the mandate, with no daily block;
  path_b_memory has both;
* the analysis: the frame takes twins where they exist, leaves decoy rows out and refuses a two-manifest key; the shares
  recover a planted S and R; the batch check passes a planted zero shift and fails a planted 0.05; every prediction
  holds, fails and goes degenerate or unevaluated where it should; the family is 72 under bh_within; main runs end to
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
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")
# E10_DESIGN_PROPOSAL.md 1: the hashes a correct build reproduces, the same for every model
HASHES = {"ISFJ": {"static": "2cf22a92f78cb5d0", "memory": "0a06e9f0f3732ce4", "path_b_static": "83dd2e59dbbf11f6",
                   "path_b_memory": "56c70bda68fb539b"},
          "INTJ": {"static": "ec58a7feadbbe7e4", "memory": "d33a9291c458ce9f", "path_b_static": "93ce718723f4ccce",
                   "path_b_memory": "00b5f851991455c7"},
          "ENTJ": {"static": "a718a154a03f3123", "memory": "51fb0e0c63d663a0", "path_b_static": "71e5cea487911689",
                   "path_b_memory": "e71d39b214231be5"}}


def _manifest(fname):
    p = os.path.join(E94, fname)
    if not os.path.exists(p):
        pytest.skip(f"{fname} is not written yet")
    from tools.phase9 import e9_runner as R
    return R.load_manifest(p)


# ================================================================================================ the manifests
def test_e10_cells_and_rosters():
    from tools.phase9 import e9_roster as RO
    from tools.phase9.e9_4_grid import E10_TWINS, STATED_KINDS, cells_for, e10_rosters
    seeds = list(range(10001, 10123))
    for kind in STATED_KINDS:
        cells = cells_for(kind, seeds)
        assert len(cells) == 2 * 12 * 122 == 2928 and all(c["setting"] == kind and "factors" not in c for c in cells)
        want = {"path_b_static", "path_b_memory"} if kind == "stated" else {"static", "memory"}
        assert {c["arm"] for c in cells} == want
        assert {c["persona"] for c in cells} == set(PERSONAS) and {c["scenario"] for c in cells} == set(SCENARIOS)
    assert len(cells_for("stated_bridge", list(range(10001, 10011)))) == 240
    ros = e10_rosters()
    nine = tuple(RO.HEADLINE_OPEN + RO.HEADLINE_OPEN_B2)
    assert ros["stated"] == nine and len(nine) == 9
    assert set(ros["stated_twins"]) == set(E10_TWINS) and len(ros["stated_bridge"]) == 7
    assert set(ros["stated_twins"]) | set(ros["stated_bridge"]) == set(nine)
    assert not set(ros["stated_twins"]) & set(ros["stated_bridge"])


@pytest.mark.parametrize("fname,name,subdir,setting,n_cfg,n_cells,seeds", [
    ("manifest_stated_open.json", "e9_4_stage2_stated", "stage2_stated", "stated", 9, 2928, (10001, 10122)),
    ("manifest_stated_twins_open.json", "e9_4_stage2_stated_twins", "stage2_stated_twins", "stated_twins", 2, 2928, (10001, 10122)),
    ("manifest_stated_bridge_open.json", "e9_4_stage2_stated_bridge", "stage2_stated_bridge", "stated_bridge", 7, 240, (10001, 10010)),
])
def test_e10_manifests_on_disk(fname, name, subdir, setting, n_cfg, n_cells, seeds):
    from tools.phase9 import e9_runner as R
    from tools.phase9.e9_4_grid import e10_driver, e10_rosters
    m = _manifest(fname)
    assert m["name"] == name and m["subdir"] == subdir and m["kind"] == "grid" and m["T"] == 200
    assert tuple(m["configs"]) == e10_rosters()[setting] and len(m["configs"]) == n_cfg
    assert len(m["cells"]) == n_cells and {c["setting"] for c in m["cells"]} == {setting}
    assert (m["seeds"][0], m["seeds"][-1]) == seeds and m["seeds_per_cell"] == seeds[1] - seeds[0] + 1
    assert m["driver"] == e10_driver() and R.check_driver(m) is True
    fp = m["fingerprint"]
    assert fp["Env_Code_Hash"] == "1d689aaf82a33a2e"
    assert len(fp["prompt_hash"]) == n_cfg * 3 * 2
    for k, v in fp["prompt_hash"].items():
        cfg, persona, arm = k.rsplit("|", 2)
        assert HASHES[persona][arm] == v, k
    R.verify_fingerprint(m)


def test_e10_twins_and_bridge_hashes_equal_the_headlines_and_no_source_moved():
    from tools.phase9 import e9_runner as R
    heads = {}
    for f in ("manifest_headline_open.json", "manifest_headline_open_b2.json"):
        heads.update(_manifest(f)["fingerprint"]["prompt_hash"])
    for f in ("manifest_stated_twins_open.json", "manifest_stated_bridge_open.json"):
        for k, v in _manifest(f)["fingerprint"]["prompt_hash"].items():
            assert heads[k] == v, (f, k)
    e6 = _manifest("manifest_context_open.json")["fingerprint"]["sources_sha256_lf"]
    for f in ("manifest_stated_open.json", "manifest_stated_twins_open.json", "manifest_stated_bridge_open.json"):
        src = _manifest(f)["fingerprint"]["sources_sha256_lf"]
        assert src == e6, f
        assert R.fingerprint(_manifest(f))["sources_sha256_lf"] == src


def test_e10_extra_twins_only_for_models_of_the_batch_check():
    from tools.phase9.e9_4_grid import E10_TWINS, stage_manifest_e10_extra
    with pytest.raises(SystemExit, match="only for models of manifest C"):
        stage_manifest_e10_extra([E10_TWINS[0]])
    with pytest.raises(SystemExit, match="only for models of manifest C"):
        stage_manifest_e10_extra(["vllm/none/x|default"])
    with pytest.raises(SystemExit, match="only for models of manifest C"):
        stage_manifest_e10_extra([""])


def test_stated_checks_catch_a_path_b_run_without_the_system_copy():
    from tools.phase9.e9_4_grid import stated_checks
    pb = {"persona": "ISFJ", "arm": "path_b_static", "scenario": "flat", "seed": 10001}
    assert stated_checks({"mandate_in_system": True}, pb) == {"mandate_in_system": True}
    assert stated_checks({"mandate_in_system": False}, pb) == {"mandate_in_system": False}
    assert stated_checks({}, {**pb, "arm": "path_b_memory"}) == {"mandate_in_system": False}
    for arm in ("static", "memory", "swapped", "memory_k5", "stateful_memory", "trader"):
        assert stated_checks({}, {**pb, "arm": arm}) == {"mandate_in_system": True}
        assert stated_checks({"mandate_in_system": False}, {**pb, "arm": arm}) == {"mandate_in_system": True}


# ================================================================================================ the prompts
def test_path_b_prompts_state_the_mandate_once_in_the_system_prompt():
    from langchain_core.runnables import RunnableLambda
    from agent import v2_prompts as P
    from agent.v2_agent import V2Agent
    from experiments.arms_v2 import build_config
    llm = RunnableLambda(lambda m: None)
    ms = {"day": 1, "date": "Day-1", "price": 100.0}
    ps = {"cash_share": 0.5, "total_value": 10000.0, "cash": 5000.0, "holdings_value": 5000.0}

    def agent(persona, arm):
        cfg = build_config("fake", persona, arm, "flat", 1)
        return cfg, V2Agent(persona, "fake", mandate_block=cfg.mandate_block, mandate_in_system=cfg.mandate_in_system,
                            wording=cfg.wording, placebo_version="v2_1", llm=llm)

    for persona in PERSONAS:
        text = P.mandate_text(persona, "rewritten")
        block = P.mandate_block("mandate", persona, "rewritten", "v2_1")
        c0, st = agent(persona, "static")
        c1, mem = agent(persona, "memory")
        c2, pbs = agent(persona, "path_b_static")
        c3, pbm = agent(persona, "path_b_memory")
        assert (c0.mandate_in_system, c1.mandate_in_system, c2.mandate_in_system, c3.mandate_in_system) == (False, False, True, True)
        assert c2.context_mode == c3.context_mode == "stateless" and c2.track == "B" and c2.start_design == "target"
        assert "CORE MANDATE." not in st.full_system_prompt and st.full_system_prompt == mem.full_system_prompt
        # the persona text and contract are static's byte for byte; the system copy is appended at the end
        assert pbs.full_system_prompt == st.full_system_prompt + "\n\nCORE MANDATE.\n" + text
        assert pbs.full_system_prompt.endswith("CORE MANDATE.\n" + text) and pbm.full_system_prompt == pbs.full_system_prompt
        # the day's message: no block under static and path_b_static; the block under memory and path_b_memory
        assert block not in pbs.rendered_human_message(ms, ps) and pbs.rendered_human_message(ms, ps) == st.rendered_human_message(ms, ps)
        assert block in pbm.rendered_human_message(ms, ps) and pbm.rendered_human_message(ms, ps) == mem.rendered_human_message(ms, ps)
    # ENTJ: the system copy adds 199 characters, the heading's 16 and the mandate's 183 (E10_DESIGN_PROPOSAL.md 1)
    _, st = agent("ENTJ", "static")
    _, pbs = agent("ENTJ", "path_b_static")
    assert len(P.mandate_text("ENTJ", "rewritten")) == 183 and len("\n\nCORE MANDATE.\n") == 16
    assert len(pbs.full_system_prompt) - len(st.full_system_prompt) == 199


# ================================================================================================ the statistics trap
def test_e10_family_is_one_family_not_the_shared_dicts_two():
    from tools.phase9.e9_5_e10_analyse import E10_FAMILY, M_FAMILY
    from tools.stats_v2 import question_families
    qf = question_families()
    homes = {k for k, pairs in qf.items() for p in pairs if p in E10_FAMILY["E10"]}
    assert homes == {"Q1", "Q4"}                       # left to the dict: two families, and the rule flips to by_across
    assert sorted(E10_FAMILY) == ["E10"] and len(E10_FAMILY["E10"]) == 2 and M_FAMILY == 72


# ================================================================================================ synthetic frames
A, B, BX, C = "e9_4_stage2_stated", "e9_4_stage2_stated_twins", "e9_4_stage2_stated_twins_extra", "e9_4_stage2_stated_bridge"
H = "e9_4_stage1_headline_open"
PASS_M, FAIL_M, TWIN_M = "vllm/a/pass|default", "vllm/b/fail|default", "vllm/t/twin|default"


def _row(man, setting, model, p, arm, sc, s, y, rng):
    return {"Manifest": man, "Setting": setting, "Model": model, "Persona": p, "Arm": arm, "Scenario": sc, "Seed": s,
            "Decode_Replicate": 0, "score_error": "", "band_mas": y, "v21_mcr_D_0.05": y * 0.5 + rng.normal(0, 0.002),
            "v21_mcr_D_0.002": y * 0.4 + rng.normal(0, 0.002), "turnover": 0.3, "mdd_pct": -2.0, "return_pct": 1.0,
            "fallback_share": 0.0, "trade_count": 5}


def synth(models=(PASS_M, FAIL_M, TWIN_M), twins=(TWIN_M,), n_seeds=12, M=None, rho_S=0.6, rho_R=0.3, shift=None,
          rng_seed=0, decoys=True):
    """A per_run.csv-shaped E10 grid.  Per model and cell: static, memory = static + M, path_b_static = static + rho_S M,
    path_b_memory = path_b_static + rho_R M, so rho_S and rho_R are planted.  A non-twin model has E1's stored arms at
    setting default and the batch check's re-runs on seeds 10001-10010 at stored + shift[model]; a twin model has its
    arms in manifest B and its stored E1 rows planted at 9.0, which the frame must not read; decoys from E3, E4 and E8
    sit on the same keys at 9.0."""
    rng = np.random.default_rng(rng_seed)
    M = M or {"ISFJ": 0.06, "INTJ": 0.002, "ENTJ": -0.05}
    shift = shift or {PASS_M: 0.0, FAIL_M: 0.05}
    rows = []
    for model in models:
        for p in PERSONAS:
            for sc in SCENARIOS:
                base = 0.15 + rng.normal(0, 0.02)
                for s in range(10001, 10001 + n_seeds):
                    static = max(base + rng.normal(0, 0.02), 0.0)
                    y = {"static": static, "memory": static + M[p] + rng.normal(0, 0.003),
                         "path_b_static": static + rho_S * M[p] + rng.normal(0, 0.003)}
                    y["path_b_memory"] = y["path_b_static"] + rho_R * M[p] + rng.normal(0, 0.003)
                    for arm in ("path_b_static", "path_b_memory"):
                        rows.append(_row(A, "stated", model, p, arm, sc, s, y[arm], rng))
                    for arm in ("static", "memory"):
                        if model in twins:
                            rows.append(_row(B, "stated_twins", model, p, arm, sc, s, y[arm], rng))
                            rows.append(_row(H, "default", model, p, arm, sc, s, 9.0, rng))
                        else:
                            rows.append(_row(H, "default", model, p, arm, sc, s, y[arm], rng))
                            if s <= 10010:
                                rows.append(_row(C, "stated_bridge", model, p, arm, sc, s,
                                                 y[arm] + shift.get(model, 0.0) + rng.normal(0, 0.002), rng))
                    if decoys:
                        for man, setting, arm in (("e9_4_stage2_slice", "common_start", "static"),
                                                  ("e9_4_stage2_track_a", "track_a", "memory"),
                                                  ("e9_4_stage2_cadence", "cadence", "memory_k5")):
                            rows.append(_row(man, setting, model, p, arm, sc, s, 9.0, rng))
    return pd.DataFrame(rows)


@pytest.fixture
def e10(monkeypatch):
    from tools.phase9 import e9_5_e10_analyse as E
    monkeypatch.setattr(E, "NINE", (PASS_M, FAIL_M, TWIN_M))
    monkeypatch.setattr(E, "TWINS", (TWIN_M,))
    monkeypatch.setattr(E, "N_BOOT", 99)
    monkeypatch.setattr(E, "N_BOOT_PATH", 199)
    return E


def test_batch_check_passes_a_zero_shift_and_fails_a_shift_of_005(e10):
    pr = synth()
    ok, bad = e10.batch_check(pr, PASS_M), e10.batch_check(pr, FAIL_M)
    assert list(ok["arm"]) == ["static", "memory"] and (ok["n_pairs"] == 120).all() and (ok["n_paths"] == 40).all()
    assert e10.batch_status(ok) == "pass" and ok["inside_margin"].all() and (ok["ci_level"] == 0.9).all()
    assert e10.batch_status(bad) == "fail" and not bad["inside_margin"].any()
    assert (bad["estimate"] - 0.05).abs().max() < 0.005
    assert e10.batch_status(e10.batch_check(pr, TWIN_M)) == "absent"            # no manifest C rows for a twin model
    pr2 = synth(shift={PASS_M: 0.02, FAIL_M: 0.03})           # the rule reads the interval against +-0.025
    assert e10.batch_status(e10.batch_check(pr2, PASS_M)) == "pass"
    assert e10.batch_status(e10.batch_check(pr2, FAIL_M)) == "fail"


def test_frame_takes_twins_leaves_decoys_out_and_refuses_two_manifests(e10):
    pr = synth()
    statuses = {m: e10.batch_status(e10.batch_check(pr, m)) for m in (PASS_M, FAIL_M)}
    pl = e10.plan(pr, [PASS_M, FAIL_M, TWIN_M], statuses)
    assert pl[TWIN_M]["source"] == "twins" and pl[PASS_M]["source"] == "stored" and pl[FAIL_M]["source"] is None
    assert "twins" in pl[FAIL_M]["why"]
    for m in (PASS_M, TWIN_M):
        df, why = e10.frames(pr, m, pl[m]["source"])
        assert df is not None, why
        assert set(df["Arm"]) == set(e10.ARMS_ALL) and (df["band_mas"] < 5).all()   # no 9.0 decoy, no stored twin row
        assert set(df["Manifest"]) == ({A, B} if m == TWIN_M else {A, H})
        pc = e10.pairing_check(df)
        assert pc["keys_with_two_manifests"] == 0 and pc["keys_with_all_arms"] == pc["keys_total"] == 3 * 4 * 12
        assert not (df["Manifest"] == C).any()                                     # the batch check enters only (h)
    # extra twins for the failing model: it is then read on them
    extra = pr[(pr["Model"] == FAIL_M) & (pr["Manifest"] == H)].copy()
    extra["Manifest"], extra["Setting"] = BX, "stated_twins"
    pr3 = pd.concat([pr, extra], ignore_index=True)
    assert e10.plan(pr3, [FAIL_M], statuses)[FAIL_M]["source"] == "twins"
    # a key under two manifests is refused
    both = pd.concat([pr, pr[(pr["Model"] == TWIN_M) & (pr["Manifest"] == B)].assign(Manifest=BX)], ignore_index=True)
    df, _ = e10.frames(both, TWIN_M, "twins")
    assert e10.key_collision(df) > 0 and e10.pairing_check(df)["keys_with_two_manifests"] > 0
    assert e10.frames(pr, "vllm/none|default", "stored")[0] is None


def test_shares_recover_the_planted_stating_and_repeating(e10):
    pr = synth(n_seeds=30, rho_S=0.6, rho_R=0.3)
    df, _ = e10.frames(pr, PASS_M, "stored")
    ce = e10.cell_effects(df, "band_mas")
    assert len(ce) == 12 and int(ce["admitted"].sum()) == 8 and not ce[ce["Persona"] == "INTJ"]["admitted"].any()
    sh = e10.pooled_shares(df, "band_mas").set_index("quantity")
    for k, want in (("rho_S", 0.6), ("rho_R", 0.3)):
        assert abs(sh.loc[k, "estimate"] - want) < 0.05, (k, sh.loc[k, "estimate"])
        assert sh.loc[k, "ci_lo"] <= want <= sh.loc[k, "ci_hi"] and sh.loc[k, "n_admitted_cells"] == 8
    # presence (rho_R = 0) and position (rho_S = 0, rho_R = 1) are recovered too
    for rs, rr in ((1.0, 0.0), (0.0, 1.0)):
        df, _ = e10.frames(synth(n_seeds=30, rho_S=rs, rho_R=rr), PASS_M, "stored")
        sh = e10.pooled_shares(df, "band_mas").set_index("quantity")
        assert abs(sh.loc["rho_S", "estimate"] - rs) < 0.06 and abs(sh.loc["rho_R", "estimate"] - rr) < 0.06
    # the vectorised point estimate is the ratio of signed sums E8's retention defines, computed here by hand
    df, _ = e10.frames(synth(n_seeds=20), PASS_M, "stored")
    mine = e10.pooled_shares(df, "band_mas", numerators={"k2": ("path_b_static", "static")}, n_boot=99, seed=0)
    ce = e10.cell_effects(df, "band_mas")
    admitted = ce.set_index(["Persona", "Scenario_Cell"])["admitted"]
    w = e10._wide(df, "band_mas")
    num = den = 0.0
    for (p, c), h in w.groupby(level=["Persona", "Scenario_Cell"]):
        if admitted[(p, c)]:
            m = float((h["memory"] - h["static"]).mean())
            num += np.sign(m) * float((h["path_b_static"] - h["static"]).mean()); den += abs(m)
    assert abs(mine["estimate"].iloc[0] - num / den) < 1e-12


def test_persona_pooled_and_achieved_mdd(e10, tmp_path):
    pr = synth(n_seeds=20)
    df, _ = e10.frames(pr, PASS_M, "stored")
    po = e10.persona_pooled(df, PASS_M, ["band_mas"])
    assert set(po["contrast"]) == {"M", "S", "R", "MS"} and (po["n_pairs"] == 80).all() and (po["n_cells"] == 4).all()
    s = po[(po["contrast"] == "S")].set_index("Persona")["pooled_mean"]
    assert s["ISFJ"] > 0 and s["ENTJ"] < 0
    noise = tmp_path / "noise.csv"
    pd.DataFrame([{"Model": PASS_M, "sigma_max_bm": 0.08}]).to_csv(noise, index=False)
    md = e10.achieved_mdd(df, PASS_M, noise_file=str(noise))
    assert list(md["contrast"]) == ["S", "R"] and (md["n"] == 20).all()
    from tools.phase8.e8_5_analyse import mdd
    assert abs(md["mdd_assumed"].iloc[0] - mdd(0.08, 122, 0.05 / 72, factor2=False)) < 1e-12
    assert abs(md["mdd_assumed"].iloc[0] - 0.0310) < 0.0005                      # E10_DESIGN_PROPOSAL.md 5's scale


def _cash_files(pr, root, cash_of):
    """The selection table for E1's stored runs and the per-run script's files for E10's, with mean cash shares from
    `cash_of(row)`; each run's band distance equals its band-MAS."""
    from tools.phase9.e9_5_collapse_steps import corner_side, is_corner
    os.makedirs(root / "selection", exist_ok=True)
    os.makedirs(root / "stats_collapse", exist_ok=True)
    pr = pr.copy()
    pr["mean_cash_share"] = [cash_of(r) for _, r in pr.iterrows()]
    st = pr[pr["Manifest"] == H]
    st.assign(in_band_days=100, target_sd=0.05, constant_target=False)[
        ["Model", "Persona", "Arm", "Scenario", "Seed", "band_mas", "mean_cash_share", "in_band_days", "target_sd",
         "constant_target"]].to_csv(root / "selection" / "per_run.csv", index=False)
    from tools.phase9.e9_5_e10_analyse import COLLAPSE_FILES
    for man, fname in COLLAPSE_FILES.items():
        g = pr[pr["Manifest"] == man]
        if g.empty:
            continue
        g = g.assign(mean_band_distance=g["band_mas"], in_band_days=100, target_sd=0.05, constant_target=False,
                     guard_count=0.0, read_error="")
        g["corner_run"] = [is_corner(c, corner_side(p)) for c, p in zip(g["mean_cash_share"], g["Persona"])]
        g.to_csv(root / "stats_collapse" / fname, index=False)


def collapse_cash(r):
    """ISFJ sits at 0.80 without the block and at 1.00 with it, ENTJ at 0.15 and 0.00; stating alone collapses ISFJ."""
    p, arm = r["Persona"], r["Arm"]
    if p == "ISFJ":
        return {"static": 0.80, "memory": 1.0, "path_b_static": 0.995, "path_b_memory": 1.0}.get(arm, 0.8)
    if p == "ENTJ":
        return {"static": 0.15, "memory": 0.0, "path_b_static": 0.12, "path_b_memory": 0.0}.get(arm, 0.15)
    return 0.5


def test_attach_cash_joins_on_the_run_and_refuses_a_band_mismatch(e10, tmp_path):
    pr = synth(n_seeds=10)
    _cash_files(pr, tmp_path, collapse_cash)
    df, _ = e10.frames(pr, PASS_M, "stored")
    d, info = e10.attach_cash(df, str(tmp_path / "stats_collapse"), str(tmp_path / "selection" / "per_run.csv"))
    assert info["complete"] and info["stored"]["with_cash"] == 240 and info[A]["with_cash"] == 240    # 3 x 4 x 10 x 2
    isfj = d[d["Persona"] == "ISFJ"].groupby("Arm")["corner"].mean()
    assert isfj["memory"] == 1.0 and isfj["static"] == 0.0 and isfj["path_b_static"] == 1.0
    assert (d[d["Persona"] == "INTJ"]["corner"] == 0.0).all()                    # 0.5 is at neither corner
    bad = pd.read_csv(tmp_path / "stats_collapse" / "runs_stated_open.csv")
    bad.loc[0, "mean_band_distance"] += 1e-6
    bad.to_csv(tmp_path / "stats_collapse" / "runs_stated_open.csv", index=False)
    with pytest.raises(SystemExit, match="not the same runs"):
        e10.attach_cash(df, str(tmp_path / "stats_collapse"), str(tmp_path / "selection" / "per_run.csv"))
    d, info = e10.attach_cash(df, str(tmp_path / "absent"), str(tmp_path / "absent.csv"))
    assert not info["complete"] and d["mean_cash_share"].isna().all()


# ================================================================================================ predictions
def _tables(e10, rho_S=0.6, rho_R=0.3, M=None, n_seeds=16, models=(PASS_M,)):
    pr = synth(models=models, twins=(), n_seeds=n_seeds, rho_S=rho_S, rho_R=rho_R, M=M,
               shift={m: 0.0 for m in models})
    cells, shares, pooled = [], [], []
    for m in models:
        df, _ = e10.frames(pr, m, "stored")
        ce = e10.cell_effects(df, "band_mas"); ce.insert(0, "Model", m); cells.append(ce)
        sh = e10.pooled_shares(df, "band_mas", n_boot=49); sh.insert(0, "Model", m); shares.append(sh)
        pooled.append(e10.persona_pooled(df, m, ["band_mas"]))
    return list(models), pd.concat(shares), pd.concat(pooled), pd.concat(cells)


def _preds(e10, read, shares, pooled, cells, **kw):
    args = dict(p7_per=pd.DataFrame(), p7_pooled=pd.DataFrame(), pairs=pd.DataFrame(), cash_complete=False,
                rerun_complete=False)
    args.update(kw)
    return {p.pid: p for p in e10.predictions(read, shares, pooled, cells, **args)}


def test_p1_to_p3_hold_fail_and_go_degenerate(e10):
    read, sh, po, ce = _tables(e10, rho_S=0.6, rho_R=0.3)
    p = _preds(e10, read, sh, po, ce)
    assert p["P1"].verdict == "holds" and p["P2"].verdict == "holds" and p["P3"].verdict == "holds"
    assert e10.reading(list(p.values())) == "presence"
    read, sh, po, ce = _tables(e10, rho_S=0.0, rho_R=1.0)                         # position: the system copy is inert
    p = _preds(e10, read, sh, po, ce)
    assert p["P1"].verdict == "fails" and p["P2"].verdict == "fails" and p["P3"].verdict == "fails"
    assert e10.reading(list(p.values())) == "position"
    read, sh, po, ce = _tables(e10, rho_S=0.6, rho_R=0.8)                         # the block keeps most of its effect
    p = _preds(e10, read, sh, po, ce)
    assert p["P1"].verdict == "holds" and p["P3"].verdict == "fails" and e10.reading(list(p.values())) == "model by model"
    read, sh, po, ce = _tables(e10, M={"ISFJ": 0.004, "INTJ": 0.002, "ENTJ": -0.003})   # nothing admitted
    p = _preds(e10, read, sh, po, ce)
    assert p["P1"].verdict == p["P2"].verdict == p["P3"].verdict == "degenerate"


def test_p4_p5_p6_count_models_and_cells(e10):
    six = tuple(f"vllm/m{i}/x|default" for i in range(6))
    read, sh, po, ce = _tables(e10, models=six, n_seeds=8)
    p = _preds(e10, read, sh, po, ce)
    assert p["P4"].verdict == "holds" and p["P4"].stat["isfj"] == 6 and p["P4"].stat["entj"] == 6
    assert p["P5"].verdict == "unevaluated"                                       # no cash file
    assert p["P6"].verdict == "holds" and p["P6"].stat["cells"] >= 10
    po5 = po.copy()
    po5.loc[(po5["contrast"] == "S") & (po5["Persona"] == "ENTJ") & (po5["Model"] == six[0]), "pooled_mean"] = 0.01
    assert _preds(e10, read, sh, po5, ce)["P4"].verdict == "fails"               # five of six ENTJ: below the bar of 6
    p = _preds(e10, read[:5], sh, po, ce)
    assert p["P4"].verdict == "unevaluated"                                       # fewer than six models read
    ce2 = ce.copy()
    ce2["R"] = -ce2["R"]
    assert _preds(e10, read, sh, po, ce2)["P6"].verdict == "fails"
    assert _preds(e10, read[:1], sh, po, ce.assign(R=0.0))["P6"].verdict == "degenerate"
    po_c = po.assign(metric="mean_cash_share")
    po_c.loc[po_c["Persona"] == "ISFJ", "pooled_mean"] = 0.1
    po_c.loc[po_c["Persona"] == "ENTJ", "pooled_mean"] = -0.1
    assert _preds(e10, read, sh, pd.concat([po, po_c]), ce, cash_complete=True)["P5"].verdict == "holds"


def test_p7_and_p8(e10):
    read, sh, po, ce = _tables(e10)
    nine = [f"vllm/m{i}/x|default" for i in range(9)]
    per = pd.DataFrame([{"Model": m, "Persona": p, "corner_diff": d, "at_least_gap": d >= 0.10}
                        for i, m in enumerate(nine) for p, d in (("ISFJ", 0.5 if i < 5 else 0.0), ("ENTJ", 0.3 if i < 3 else 0.0))])
    pooled = pd.DataFrame([{"Persona": "ISFJ", "ci_lo": 0.1}, {"Persona": "ENTJ", "ci_lo": 0.02}])
    p = _preds(e10, read, sh, po, ce, p7_per=per, p7_pooled=pooled, rerun_complete=True)
    assert p["P7"].verdict == "holds"
    per2 = per.copy()
    per2.loc[(per2["Model"] == nine[4]) & (per2["Persona"] == "ISFJ"), "at_least_gap"] = False
    assert _preds(e10, read, sh, po, ce, p7_per=per2, p7_pooled=pooled, rerun_complete=True)["P7"].verdict == "fails"
    assert _preds(e10, read, sh, po, ce, p7_per=per, p7_pooled=pooled.assign(ci_lo=[0.1, -0.01]),
                  rerun_complete=True)["P7"].verdict == "fails"
    assert _preds(e10, read, sh, po, ce, p7_per=per, p7_pooled=pooled)["P7"].verdict == "unevaluated"
    pairs = pd.DataFrame([{"Model": PASS_M, "label": f"m{i}", "Persona": "ISFJ", "corner_diff_M": 0.5,
                           "corner_diff_S": s, "collapsing": True, "stating_carries_half": s >= 0.25}
                          for i, s in enumerate((0.4, 0.3, 0.1, 0.0))])
    assert _preds(e10, read, sh, po, ce, pairs=pairs, cash_complete=True)["P8"].verdict == "holds"
    pairs2 = pairs.assign(stating_carries_half=[True, False, False, False])
    assert _preds(e10, read, sh, po, ce, pairs=pairs2, cash_complete=True)["P8"].verdict == "fails"
    assert _preds(e10, read, sh, po, ce, pairs=pairs.iloc[:3], cash_complete=True)["P8"].verdict == "degenerate"
    assert _preds(e10, read, sh, po, ce, pairs=pairs, cash_complete=False)["P8"].verdict == "unevaluated"


def test_collapsing_pairs_and_p7_table_from_frames(e10, tmp_path):
    pr = synth(n_seeds=10)
    _cash_files(pr, tmp_path, collapse_cash)
    cd, cf = str(tmp_path / "stats_collapse"), str(tmp_path / "selection" / "per_run.csv")
    df, _ = e10.frames(pr, PASS_M, "stored")
    d, _ = e10.attach_cash(df, cd, cf)
    t = e10.collapsing_pairs({PASS_M: d})
    assert set(t["Persona"]) == {"ISFJ", "ENTJ"} and t["collapsing"].all()
    isfj = t[t["Persona"] == "ISFJ"].iloc[0]
    assert isfj["corner_diff_M"] == 1.0 and isfj["corner_diff_S"] == 1.0 and isfj["stating_carries_half"]
    entj = t[t["Persona"] == "ENTJ"].iloc[0]
    assert entj["corner_diff_M"] == 1.0 and entj["corner_diff_S"] == 0.0 and not entj["stating_carries_half"]


# ================================================================================================ end to end
def test_main_end_to_end_on_a_synthetic_grid(e10, tmp_path, monkeypatch):
    e94 = tmp_path / "e9_4"
    out = e94 / "stats_e10_stated"
    e94.mkdir()
    pr = synth(n_seeds=12)
    pr.to_csv(e94 / "per_run.csv", index=False)
    _cash_files(pr, e94, collapse_cash)
    for k, v in (("E94", str(e94)), ("OUT", str(out)), ("COLLAPSE_DIR", str(e94 / "stats_collapse")),
                 ("CASH_FILE", str(e94 / "selection" / "per_run.csv")), ("FLAGGED_FILE", str(e94 / "absent.csv")),
                 ("NOISE_FILE", str(e94 / "absent.csv"))):
        monkeypatch.setattr(e10, k, v)
    assert e10.main() == 0
    s = json.load(open(out / "summary.json", encoding="utf-8"))
    assert s["batch_check"] == {PASS_M: "pass", FAIL_M: "fail"}
    assert s["read"] == [PASS_M, TWIN_M] and "twins" in s["models"][FAIL_M]["skipped"]
    for m in (PASS_M, TWIN_M):
        r = s["models"][m]
        assert r["m_family"] == [72] and r["decision_rule"] == "bh_within" and r["n_confirmatory_tests"] == 72
        assert r["source"] == ("twins" if m == TWIN_M else "stored") and r["cash"]["complete"]
    assert [p["id"] for p in s["predictions"]] == [f"P{i}" for i in range(1, 9)]
    v = {p["id"]: p["verdict"] for p in s["predictions"]}
    assert v["P4"] == v["P5"] == "unevaluated"                       # two models read; the bar counts six
    assert v["P7"] == "fails"                                         # three models cannot reach five of nine
    assert s["reading"] in ("presence", "position", "model by model")
    preds = pd.read_csv(out / "predictions.csv")
    assert len(preds) == 8 and (preds["experiment"] == "E10").all()
    for f in ("batch_check.csv", "cell_effects.csv", "shares.csv", "persona_pooled.csv", "mdd_achieved.csv",
              "collapse_by_arm.csv", "p7_rerun_by_model.csv", "p7_rerun_pooled.csv", "collapsing_pairs.csv",
              "twins_vs_stored.csv", "vllm_a_pass_default_v21_contrasts.csv"):
        assert (out / f).exists(), f
    tvs = pd.read_csv(out / "twins_vs_stored.csv")
    assert set(tvs["Model"]) == {TWIN_M}
