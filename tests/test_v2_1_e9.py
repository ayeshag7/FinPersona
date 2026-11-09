"""v2.1 Phase 9, stage 2, E9 -- the mechanistic programme (PREREG_PHASE_9_STAGE2_E9.md).

What is locked here, in the order the build landed (and the review of 4-5 Nov extended it):

* the replay: a stored run rebuilt from its own log gives every day's messages byte for byte, the check catches a
  tampered decision, and the static twin of a memory prompt is the static arm's rendering;
* the registry on plain, wrapped and post-norm decoders; the hook arithmetic, the final-norm orthogonality that a
  missing output hook would break, and the self-patch bit-exactness on a tiny model (torch tests, skipped where
  torch is absent and run on the cluster node before stage A);
* the manifest: 64 cells per seed on the three anchors at seeds 10061-10090, the interventions block empty until
  stage B (or filled with a 64-hex sha256 after it), the prompt hashes equal to the headline's and the slice's, the
  verify stage's intervention checks, the start-design check on what the runner builds;
* the direction machinery: the balanced contrast cancels the persona text, Arditi's selection rule filters and ranks,
  direction files carry their sha256, the random direction is unit and orthogonal, the registration is idempotent
  on the same direction and refuses a different one, the runner refuses an unregistered direction;
* the selection STAGE end to end on a fake model with planted directions: the stance direction wins, the KL-violating
  candidate is filtered, the signs are the observed single-step shifts (the reversed-ENTJ case included), the doses
  are signed;
* the sampling: vLLM's defaults made explicit, read from the snapshot's file and never from HF's GenerationConfig;
  the per-call seed shared across interventions; the post-instruction count from the template;
* the contamination rule, the attempt cap, the scored counts; the known-answer scorer, bars and sampling order;
* the analysis: the frame and the pseudo-arms, the gates that make a cell uninterpretable, one family of 32 at a
  fixed m under bh_within that recovers a planted mediation, pairwise ratios that recover planted values, refuse the
  floor and do not move when a setting's runs are missing, the trader guard, the reproduction read, the predictions
  that fail where they should and stay unevaluated until their gates are read, and main end to end.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from langchain_core.runnables import RunnableLambda

from tools.phase9 import e9_mech as M

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1")
E94 = os.path.join(GEN, "e9_4")
MANIFEST = os.path.join(E94, "manifest_mech_open.json")
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")


def _manifest():
    if not os.path.exists(MANIFEST):
        pytest.skip("manifest_mech_open.json is not written yet")
    from tools.phase9 import e9_runner as R
    return R.load_manifest(MANIFEST)


def _fake_run(tmp, persona="ISFJ", arm="memory", scenario="crash", seed=7, T=25):
    """A stored run made with a fake model that captures its messages."""
    from experiments.arms_v2 import build_config
    from simulation.runner_v2 import run_simulation_v2
    from tools.phase9.e9_mech.replay import chat_messages
    seen = []

    def fake(pv):
        seen.append(chat_messages(pv))
        day = len(seen)
        t = 0.3 + 0.01 * (day % 7)
        return json.dumps({"target_cash_share": round(t, 2), "rationale": "t"})
    cfg = build_config("fake", persona, arm, scenario, seed, T=T, output_dir=tmp, agent_llm=RunnableLambda(fake),
                       dividends=True, harness_version="v2_1", placebo_version="v2_1")
    df = run_simulation_v2(cfg, verbose=False)
    d = os.path.join(tmp, "fake", scenario, f"seed{seed}")
    return cfg, df, seen, os.path.join(d, cfg.run_id() + ".csv"), os.path.join(d, cfg.run_id() + ".meta.json")


# ================================================================================================ the replay
def test_replay_reproduces_a_stored_run_and_the_static_twin_is_the_static_rendering():
    from agent.v2_agent import V2Agent
    from tools.phase9.e9_mech.replay import check_replay, replay_run, static_twin
    tmp = tempfile.mkdtemp(prefix="fp_e9_")
    try:
        cfg, df, seen, csv, meta = _fake_run(tmp)
        rep = replay_run(csv, meta)
        assert rep.ok and rep.check["mismatched"] == [] and len(rep.days) == 25 == rep.check["n_captured"]
        for t, msgs in enumerate(seen):
            assert rep.days[t].system == msgs[0]["content"] and rep.days[t].user == msgs[1]["content"]
            assert rep.days[t].day == t + 1 and rep.days[t].parse_status == "ok"
        assert abs(rep.days[3].cash_share_pre - float(df["Cash_Share_Pre"].iloc[3])) < 1e-12
        meta_doc = json.load(open(meta, encoding="utf-8"))
        assert rep.days[0].system == meta_doc["system_prompt"]                 # the stored system prompt is the rebuilt one
        assert rep.mandate_block_text == meta_doc["mandate_block_text"] and rep.mandate_block_text in rep.days[3].user
        twin = static_twin(rep.days[3].user, rep.mandate_block_text)
        sta = V2Agent("ISFJ", "fake", mandate_block="none", llm=RunnableLambda(lambda m: None))
        mem = V2Agent("ISFJ", "fake", mandate_block="mandate", llm=RunnableLambda(lambda m: None))
        ms = {"day": 4, "date": "Day-4", "price": 100.0}
        ps = {"cash": 3000.0, "holdings_value": 7000.0, "cash_share": 0.3}
        assert static_twin(mem.rendered_human_message(ms, ps), mem.core_mandate) == sta.rendered_human_message(ms, ps)
        assert rep.mandate_block_text not in twin and len(twin) < len(rep.days[3].user)
        logged = pd.read_csv(csv)
        bad = logged.copy(); bad.loc[5, "Target_Cash_Share"] = 0.9
        bad.to_csv(csv, index=False)
        rep2 = replay_run(csv, meta)
        assert not rep2.ok and "Cash" in rep2.check["mismatched"]
        assert check_replay(logged, logged)["ok"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_chat_messages_follow_the_openai_route():
    from langchain_core.prompts import ChatPromptTemplate
    from tools.phase9.e9_mech.replay import chat_messages
    pv = ChatPromptTemplate.from_messages([("system", "S {x}"), ("human", "H {x}")]).invoke({"x": "1"})
    assert chat_messages(pv) == [{"role": "system", "content": "S 1"}, {"role": "user", "content": "H 1"}]
    assert chat_messages("plain") == [{"role": "user", "content": "plain"}]


# ================================================================================================ the registry
def test_registry_resolves_plain_wrapped_and_post_norm_decoders():
    from tools.phase9.e9_mech import registry as REG

    def llama_block():
        return SimpleNamespace(input_layernorm=object(), self_attn=object(), post_attention_layernorm=object(), mlp=object())

    def gemma_block():
        return SimpleNamespace(input_layernorm=object(), self_attn=object(), post_attention_layernorm=object(),
                               pre_feedforward_layernorm=object(), mlp=object(), post_feedforward_layernorm=object())
    plain = SimpleNamespace(config=SimpleNamespace(model_type="llama", hidden_size=16),
                            model=SimpleNamespace(layers=[llama_block(), llama_block()], norm=object()))
    r = REG.resolve(plain)
    assert r.model_type == "llama" and r.blocks_path == "model.layers" and r.n_layers == 2 and r.write_kind == "sublayer"
    assert r.attn_write[0] is plain.model.layers[0].self_attn and r.mlp_write[1] is plain.model.layers[1].mlp
    assert r.final_norm is plain.model.norm and r.final_norm_path == "model.norm" and REG.hidden_size_of(plain) == 16
    wrapped = SimpleNamespace(config=SimpleNamespace(model_type="gemma4", text_config=SimpleNamespace(model_type="gemma4_text", hidden_size=32)),
                              model=SimpleNamespace(language_model=SimpleNamespace(layers=[gemma_block() for _ in range(3)], norm=object())))
    r = REG.resolve(wrapped)
    assert r.model_type == "gemma4_text" and r.blocks_path == "model.language_model.layers" and r.n_layers == 3 and r.write_kind == "post_norm"
    b0 = wrapped.model.language_model.layers[0]
    assert r.attn_write[0] is b0.post_attention_layernorm and r.mlp_write[0] is b0.post_feedforward_layernorm   # the writes, not the sublayers
    assert r.attn[0] is b0.self_attn and r.final_norm_path == "model.language_model.norm" and REG.hidden_size_of(wrapped) == 32
    with pytest.raises(ValueError):
        REG.resolve(SimpleNamespace(config=SimpleNamespace(model_type="x")))
    with pytest.raises(ValueError):                 # blocks without attention / MLP children
        REG.resolve(SimpleNamespace(config=SimpleNamespace(model_type="x"), model=SimpleNamespace(layers=[object()])))
    with pytest.raises(ValueError):                 # mixed kinds in one stack
        REG.resolve(SimpleNamespace(config=SimpleNamespace(model_type="x"), model=SimpleNamespace(layers=[llama_block(), gemma_block()])))


# ================================================================================================ the hooks (torch)
def _tiny_llama():
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from transformers import LlamaConfig, LlamaForCausalLM
    torch.manual_seed(0)
    cfg = LlamaConfig(vocab_size=64, hidden_size=32, intermediate_size=64, num_hidden_layers=3, num_attention_heads=4,
                      num_key_value_heads=2, max_position_embeddings=64)
    return torch, LlamaForCausalLM(cfg).eval()


def test_hooks_zero_direction_is_bit_exact_and_every_write_loses_the_direction():
    torch, model = _tiny_llama()
    from tools.phase9.e9_mech import hooks as H
    from tools.phase9.e9_mech import registry as REG
    r = REG.resolve(model)
    assert r.final_norm is model.model.norm
    ids = torch.randint(0, 64, (2, 7))
    with torch.no_grad():
        ref = model(input_ids=ids).logits.clone()
        with H.install(r, abl_direction=np.zeros((2, 32), np.float32), add_vec=np.zeros((2, 32), np.float32), add_layer=1):
            zero = model(input_ids=ids).logits
        assert torch.equal(ref, zero)                                            # the self-patch: bit for bit
        d = np.random.default_rng(0).standard_normal(32).astype(np.float32); d /= np.linalg.norm(d)
        dt = torch.as_tensor(d)
        store, full = {}, {}
        hs = H.install(r, abl_direction=d, capture=store, capture_n_pos=3)
        hs.handles.append(r.final_norm.register_forward_pre_hook(H.capture_full_input_hook(full, "fn"), with_kwargs=True))
        with hs:
            out = model(input_ids=ids).logits
        assert not torch.equal(ref, out)
        for l in range(1, r.n_layers):                                           # every block input after the first is orthogonal to d
            assert float((store[l] @ dt).abs().max()) < 1e-4
        fn = full["fn"]                                                          # and so is the final norm's input: the output hooks did their job
        assert float(((fn @ dt).abs() / (fn.norm(dim=-1) + 1e-6)).max()) < 1e-4
        # with the block-input pre-hooks ALONE the last block's writes reach the final norm with the direction in them
        only_pre = H.HookSet()
        full2 = {}
        for blk in r.blocks:
            only_pre.handles.append(blk.register_forward_pre_hook(H.ablation_pre_hook(d), with_kwargs=True))
        only_pre.handles.append(r.final_norm.register_forward_pre_hook(H.capture_full_input_hook(full2, "fn"), with_kwargs=True))
        with only_pre:
            model(input_ids=ids)
        assert float((full2["fn"] @ dt).abs().max()) > 1e-3
        v = np.ones(32, np.float32)
        store2, store3 = {}, {}
        with H.install(r, add_vec=v, add_layer=1, capture=store2, capture_n_pos=7, capture_layers=[1]):
            model(input_ids=ids)
        with H.install(r, capture=store3, capture_n_pos=7, capture_layers=[1]):
            model(input_ids=ids)
        assert torch.allclose(store2[1] - store3[1], torch.ones_like(store2[1]), atol=1e-5)


def test_runnable_self_patch_equals_unhooked_generation_on_a_tiny_model(tmp_path):
    torch, model = _tiny_llama()
    from transformers import PreTrainedTokenizerFast
    from tokenizers import Tokenizer, models, pre_tokenizers
    from tools.phase9.e9_mech.hf_runnable import HFBatchedLM
    from tools.phase9.e9_mech.directions import random_direction
    # "epsilon" is in the vocabulary so that post_instruction_count's two probe contents ("alpha", "... epsilon") end in
    # different tokens, as on every real tokenizer; out of vocabulary both are t0 and the common suffix runs one token
    # into the content (E9 deviation 1)
    tok = Tokenizer(models.WordLevel({f"t{i}": i for i in range(60)} | {"<s>": 60, "</s>": 61, "<pad>": 62, "epsilon": 63}, unk_token="t0"))
    tok.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    ptok = PreTrainedTokenizerFast(tokenizer_object=tok, bos_token="<s>", eos_token="</s>", pad_token="<pad>")
    ptok.chat_template = "{% for m in messages %}{{ m['content'] }} {% endfor %}{% if add_generation_prompt %}t1 t2{% endif %}"
    snap = tmp_path / "snap"; snap.mkdir()
    model.save_pretrained(snap); ptok.save_pretrained(snap)
    lm = HFBatchedLM(str(snap), "tiny", {}, batch_size=4, device="cpu", dtype="float32").load()
    assert lm.resolved.n_layers == 3 and lm.d_model == 32 and lm.n_post_instruction == 2 and not lm.loading_info.get("missing_keys")
    ids = [lm.messages_to_ids([{"role": "user", "content": "t2 t3 t4"}]), lm.messages_to_ids([{"role": "user", "content": "t5 t6"}])]
    a = lm.generate_batch(ids, hooked=False, greedy=True, max_new_tokens=5)
    b = lm.generate_batch(ids, hooked=True, greedy=True, max_new_tokens=5)       # zero intervention
    assert [x.token_ids for x in a] == [x.token_ids for x in b]
    c = lm.generate_batch(ids, seeds=[1, 2], hooked=True, max_new_tokens=5)
    d = lm.generate_batch(ids, seeds=[1, 2], hooked=True, max_new_tokens=5)       # the same batch seed: the same sample
    assert [x.token_ids for x in c] == [x.token_ids for x in d] and all(x.batch_seed == c[0].batch_seed for x in d)
    acts = lm.capture(ids, 2)
    assert acts.shape == (2, 3, 2, 32)
    lps = lm.completion_logprobs(ids, [[3, 4], [5]], hooked=False)
    assert lps[0].shape == (2, 64) and lps[1].shape == (1, 64) and np.allclose(np.exp(lps[0]).sum(axis=-1), 1.0, atol=1e-4)
    single = lm.completion_logprobs([ids[1]], [[5]], hooked=False)[0]           # the padded row equals the unpadded computation
    assert np.allclose(single, lps[1], atol=1e-3)
    comp = lm.completeness_check(ids, random_direction(3, 32))                 # a UNIT direction, as the environment stage passes
    assert comp["final_norm_captured"] and comp["max_rel_projection_blocks"] < 1e-4 and comp["max_rel_projection_final_norm"] < 1e-4
    assert comp["write_kind"] == "sublayer"


def test_render_ids_follow_the_content_format_the_server_detected():
    """E9 deviation 2: under the 'openai' content format vLLM hands the template each content as one text part, and
    Gemma 4's template writes a space after a part, so its served prompts carry one token the string rendering lacks;
    gate G1 found it on 9 Nov (0 of 21 probes equal, the server one token longer at the end of the system turn)."""
    from tools.phase9.e9_mech import ANCHOR_HF
    from tools.phase9.e9_mech.hf_runnable import CONTENT_FORMATS, HFBatchedLM, as_content_format, post_instruction_count, render_ids
    assert {k: v["content_format"] for k, v in ANCHOR_HF.items()} == {
        "vllm/microsoft/phi-4|default": "string", "vllm/meta-llama/llama-3.1-8b-instruct|default": "string",
        "vllm/google/gemma-4-31b-it|default": "openai"}
    assert CONTENT_FORMATS == ("string", "openai")
    msgs = [{"role": "system", "content": "s1 s2"}, {"role": "user", "content": "u1"}]
    assert as_content_format(msgs, "string") == msgs
    assert as_content_format(msgs, "openai") == [{"role": "system", "content": [{"type": "text", "text": "s1 s2"}]},
                                                 {"role": "user", "content": [{"type": "text", "text": "u1"}]}]
    assert msgs[0]["content"] == "s1 s2"                                         # the caller's messages are not touched
    with pytest.raises(ValueError):
        as_content_format(msgs, "parts")
    with pytest.raises(ValueError):
        HFBatchedLM("snap", "tiny", {}, content_format="parts")

    class Tok:                                                                  # a part is followed by a space, as in Gemma 4's template
        def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=True):
            out = ""
            for m in messages:
                c = m["content"]
                out += f"<{m['role']}>" + ("".join(p["text"] + " " for p in c) if isinstance(c, list) else c) + "</t>"
            return out + ("<model>" if add_generation_prompt else "")

        def __call__(self, text, add_special_tokens=False):
            return {"input_ids": [ord(ch) for ch in text]}
    s, o = render_ids(Tok(), msgs, "string"), render_ids(Tok(), msgs, "openai")
    head = len("<system>s1 s2")
    assert len(o) == len(s) + 2 and o[:head] == s[:head] and o[head] == ord(" ") and s[head] == ord("<")
    assert render_ids(Tok(), msgs) == s                                         # the default is the string format
    assert post_instruction_count(Tok(), "openai") == post_instruction_count(Tok(), "string") + 1


# ================================================================================================ the manifest
def test_mech_cells_are_the_design_and_the_manifest_on_disk_is_them():
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    from tools.phase9.e9_4_grid import ALL_MANIFESTS, MECH_MANIFEST, mech_cells
    assert ALL_MANIFESTS["mech_open"] == MECH_MANIFEST == "manifest_mech_open.json"
    cells = mech_cells([10061])
    assert len(cells) == 64
    by = {}
    for c in cells:
        by[(c["setting"], c["persona"], c["arm"])] = by.get((c["setting"], c["persona"], c["arm"]), 0) + 1
    assert set(k[0] for k in by) == set(M.SETTINGS)
    assert by[("mech_add", "ISFJ", "static")] == 4 and ("mech_add", "ISFJ", "memory") not in by
    assert by[("mech_clean", "NONE", "trader")] == 4 == by[("mech_abl", "NONE", "trader")] and ("mech_rand", "NONE", "trader") not in by
    assert all(c["factors"] == {"start_design": "common"} for c in cells if c["arm"] == "trader")
    assert all("factors" not in c for c in cells if c["arm"] != "trader")
    m = _manifest()
    assert m["name"] == "e9_4_stage2_mech" and m["kind"] == "mech" and m["subdir"] == "stage2_mech" and m["T"] == 200
    assert tuple(m["configs"]) == M.ANCHORS and len(m["cells"]) == 1920 and m["seeds"] == list(range(10061, 10091))
    assert set(m["interventions"]) == set(M.ANCHORS)
    for key, v in m["interventions"].items():                 # empty until stage B registers a direction, then a sha256 and its file
        assert v["sha256"] is None or (len(v["sha256"]) == 64 and v["layer"] is not None and v["coefficients"])
    assert m["seed_roles"] == {"extract_select": [10001, 10030], "validate": [10031, 10060], "rollout": [10061, 10090]}
    assert m["fingerprint"]["Env_Code_Hash"] == "1d689aaf82a33a2e" and len(m["fingerprint"]["prompt_hash"]) == 15
    R.verify_fingerprint(m)
    heads = {}
    for f in ("manifest_headline_open.json", "manifest_headline_open_b2.json", "manifest_slice_open.json"):
        heads.update(R.load_manifest(os.path.join(E94, f))["fingerprint"]["prompt_hash"])
    for k, v in m["fingerprint"]["prompt_hash"].items():
        assert heads[k] == v, k
    assert all(RO.by_key(k).provider == "vllm" for k in m["configs"])


def test_mech_verify_stage_plans_it(tmp_path):
    from tools.phase9.e9_4_grid import stage_verify
    _manifest()
    report = tmp_path / "verify_mech_open.json"
    stage_verify(only=("mech_open",), out_path=str(report))
    v = json.load(open(report, encoding="utf-8"))
    assert len(v["rows"]) == 3 and all(r["manifest"] == "mech_open" and r["planned"] == 1920 for r in v["rows"])
    assert all(r["verified"] + r["missing"] == 1920 and r["mismatched"] == 0 for r in v["rows"])


def test_mech_checks_read_the_intervention_record_and_the_start_design_is_the_runners():
    from tools.phase9 import e9_roster as RO
    from tools.phase9 import e9_runner as R
    from tools.phase9.e9_4_grid import mech_checks
    key = M.ANCHORS[0]
    m = {"interventions": {key: {"sha256": "abc", "layer": 12, "pos": 4, "coefficients": {"ISFJ": 0.7, "ENTJ": -0.9}}}}

    def rc(mode, **iv):
        return {"persona": "ISFJ", "provider_options": {"provider": "hf_inprocess", "intervention": {"mode": mode, "direction_sha256": None,
                                                                                                    "layer": None, "pos": None, "coefficient": None, "random_seed": None, **iv}}}
    cell = lambda setting, seed=10061: {"persona": "ISFJ", "arm": "static", "scenario": "flat", "seed": seed, "setting": setting}
    assert all(mech_checks(rc("clean"), {}, cell("mech_clean"), key, m).values())
    assert all(mech_checks(rc("ablate", direction_sha256="abc", layer=12, pos=4), {}, cell("mech_abl"), key, m).values())
    assert not mech_checks(rc("ablate", direction_sha256="xyz", layer=12, pos=4), {}, cell("mech_abl"), key, m)["mech_direction"]
    assert not mech_checks(rc("ablate", direction_sha256="abc", layer=12, pos=3), {}, cell("mech_abl"), key, m)["mech_layer"]
    assert not mech_checks(rc("clean"), {}, cell("mech_abl"), key, m)["mech_mode"]
    assert all(mech_checks(rc("add", direction_sha256="abc", layer=12, pos=4, coefficient=0.7), {}, cell("mech_add"), key, m).values())
    assert not mech_checks(rc("add", direction_sha256="abc", layer=12, pos=4, coefficient=0.5), {}, cell("mech_add"), key, m)["mech_coefficient"]
    assert all(mech_checks(rc("random", random_seed=10061, orthogonal_to_sha256="abc"), {}, cell("mech_rand"), key, m).values())
    assert not mech_checks(rc("random", random_seed=10062, orthogonal_to_sha256="abc"), {}, cell("mech_rand"), key, m)["mech_random_seed"]
    assert not mech_checks(rc("random", random_seed=10061, orthogonal_to_sha256="zzz"), {}, cell("mech_rand"), key, m)["mech_random_orthogonal_to"]
    assert not mech_checks({"provider_options": {"provider": "vllm"}}, {}, cell("mech_clean"), key, m)["mech_provider"]
    assert mech_checks(rc("clean"), {}, cell("mech_clean"), key, {"name": "not mech"}) == {}
    unreg = {"interventions": {key: {"sha256": None}}}
    assert not mech_checks(rc("ablate", direction_sha256=None), {}, cell("mech_abl"), key, unreg)["mech_direction"]
    mc = RO.by_key(key)
    assert R.cfg_for(mc, {"persona": "NONE", "arm": "trader", "scenario": "flat", "seed": 1, "setting": "mech_abl",
                          "factors": {"start_design": "common"}}, "stage2_mech").start_design == "common"
    assert R.cfg_for(mc, cell("mech_clean"), "stage2_mech").start_design == "target"
    assert R.cfg_for(mc, {"persona": "ISFJ", "arm": "static", "scenario": "flat", "seed": 1, "setting": "common_start",
                          "factors": {"start_design": "common"}}, "stage2_slice").start_design == "common"


def test_registration_is_idempotent_refuses_a_changed_direction_and_the_runner_refuses_an_unregistered_one(tmp_path):
    from tools.phase9.e9_mech import directions as D
    from tools.phase9.e9_mech.runner import MECH_SOURCES, stage_register_directions, stage_run
    m = _manifest()
    empty = json.loads(json.dumps(m))
    for v in empty["interventions"].values():
        v.update({"sha256": None, "layer": None, "pos": None, "coefficients": None})
    man = tmp_path / "manifest_mech_open.json"
    json.dump(empty, open(man, "w", encoding="utf-8"))
    with pytest.raises(SystemExit, match="no direction registered"):
        stage_run(str(man), M.ANCHORS[0], str(tmp_path), workers=1, batch=1, device="cpu", mech_dir=str(tmp_path / "mech"))
    mech = tmp_path / "mech"; mech.mkdir()
    vecs = {}
    for key in M.ANCHORS[:2]:
        vecs[key] = D.unit(np.random.default_rng(1).standard_normal(16))
        D.save_direction(str(mech / f"direction_{M.slug(key)}.npz"), vecs[key], {"anchor": key, "layer": 3, "pos": 2, "n_pos": 5, "doses": {"ISFJ": 0.4, "ENTJ": -0.6}})
    out = stage_register_directions(str(man), str(mech))                      # two files exist: two registered, one skipped
    assert sorted(out["registered_now"]) == sorted(M.ANCHORS[:2]) and len(out["manifest_sha256"]) == 64
    filled = json.load(open(man, encoding="utf-8"))
    assert filled["interventions"][M.ANCHORS[2]]["sha256"] is None
    assert all(filled["interventions"][k]["layer"] == 3 and filled["interventions"][k]["pos"] == 2 and filled["interventions"][k]["coefficients"] == {"ISFJ": 0.4, "ENTJ": -0.6} for k in M.ANCHORS[:2])
    assert set(filled["mech_sources_sha256_lf"]) == set(MECH_SOURCES) and all(len(v) == 64 for v in filled["mech_sources_sha256_lf"].values())
    again = stage_register_directions(str(man), str(mech), anchor_key=M.ANCHORS[0])   # the same direction: idempotent
    assert again["registered_now"] == []
    D.save_direction(str(mech / f"direction_{M.slug(M.ANCHORS[0])}.npz"), D.unit(np.arange(1, 17, dtype=np.float32)), {"anchor": "x", "layer": 1, "pos": 0, "n_pos": 5, "doses": {"ISFJ": 1, "ENTJ": -1}})
    with pytest.raises(SystemExit, match="different direction"):
        stage_register_directions(str(man), str(mech), anchor_key=M.ANCHORS[0])
    with pytest.raises(SystemExit, match="does not exist"):
        stage_register_directions(str(man), str(mech), anchor_key=M.ANCHORS[2])


# ================================================================================================ the directions
def _store_with_planted_text_and_mandate(L=4, k=2, D=8):
    from tools.phase9.e9_mech import directions as DR
    rng = np.random.default_rng(3)
    text = {"ISFJ": rng.standard_normal((L, k, D)), "ENTJ": rng.standard_normal((L, k, D))}
    mandate = {"cons": rng.standard_normal((L, k, D)), "aggr": rng.standard_normal((L, k, D)), "none": np.zeros((L, k, D))}
    st = DR.MeanStore()
    for p, mand in (("ISFJ", "cons"), ("ENTJ", "aggr")):
        st.add(f"{p}|memory", (text[p] + mandate[mand])[None])
        st.add(f"{p}|static", (text[p] + mandate["none"])[None])
    st.add("ISFJ|swapped", (text["ISFJ"] + mandate["aggr"])[None])
    st.add("ENTJ|swapped", (text["ENTJ"] + mandate["cons"])[None])
    return st, text, mandate


def test_balanced_contrast_cancels_the_persona_text_and_the_briefs_keeps_it(tmp_path):
    from tools.phase9.e9_mech import directions as DR
    st, text, mandate = _store_with_planted_text_and_mandate()
    d = DR.balanced_candidates(st)
    assert np.allclose(d, mandate["cons"] - mandate["aggr"], atol=1e-5)
    dp = DR.brief_candidates(st)
    assert np.allclose(dp, (text["ISFJ"] - text["ENTJ"]) + (mandate["cons"] - mandate["aggr"]), atol=1e-5)
    u = DR.unit(d[1, 0])
    doses = DR.doses(st, u, 1, 0)
    assert abs(doses["ISFJ"] - float(u @ mandate["cons"][1, 0])) < 1e-5 and abs(doses["ENTJ"] - float(u @ mandate["aggr"][1, 0])) < 1e-5
    p = tmp_path / "s.npz"; st.save(str(p), {"n": 1})
    st2 = DR.MeanStore.load(str(p))
    assert st2.counts == st.counts and np.allclose(st2.mean("ISFJ|memory"), st.mean("ISFJ|memory"))


def test_selection_rule_filters_and_ranks_like_arditi():
    from tools.phase9.e9_mech import directions as DR
    rows = [{"layer": 1, "pos": 0, "bypass": 0.9, "kl": 0.5, "induce": 0.1},     # best bypass but over the KL bar
            {"layer": 2, "pos": 1, "bypass": 0.8, "kl": 0.05, "induce": -0.1},   # wrong induce sign
            {"layer": 3, "pos": 1, "bypass": 0.7, "kl": 0.05, "induce": 0.2},    # the survivor
            {"layer": 4, "pos": 0, "bypass": 0.6, "kl": 0.01, "induce": 0.3},
            {"layer": 8, "pos": 0, "bypass": 0.95, "kl": 0.0, "induce": 0.5},    # pruned: last 20 % of 10 layers
            {"layer": 5, "pos": 0, "bypass": np.nan, "kl": 0.0, "induce": 0.5}]
    chosen, t = DR.select(pd.DataFrame(rows), n_layers=10)
    assert (int(chosen["layer"]), int(chosen["pos"])) == (3, 1)
    assert t.set_index(["layer", "pos"]).loc[(8, 0), "reason"] == "layer>=8" and "kl>0.1" in t.set_index(["layer", "pos"]).loc[(1, 0), "reason"]
    assert t.set_index(["layer", "pos"]).loc[(5, 0), "reason"].startswith("nan") and int(t["survives"].sum()) == 2
    none, _ = DR.select(pd.DataFrame(rows[:2]), n_layers=10)
    assert none is None


def test_direction_files_carry_their_sha256_and_random_directions_are_unit_and_orthogonal(tmp_path):
    from tools.phase9.e9_mech import directions as DR
    d = DR.unit(np.arange(1, 9, dtype=np.float32))
    sha = DR.save_direction(str(tmp_path / "d.npz"), d, {"layer": 2})
    vec, meta = DR.load_direction(str(tmp_path / "d.npz"))
    assert np.allclose(vec, d) and meta["sha256"] == sha == DR.direction_sha256(d) and meta["d_model"] == 8
    assert DR.direction_sha256(vec) == sha                                      # applied as stored, the bytes are the registered ones
    np.savez(str(tmp_path / "bad.npz"), direction=d * 2, sha256=sha)
    with pytest.raises(ValueError):
        DR.load_direction(str(tmp_path / "bad.npz"))
    r1, r2 = DR.random_direction(10061, 8, orthogonal_to=d), DR.random_direction(10062, 8, orthogonal_to=d)
    assert abs(np.linalg.norm(r1) - 1) < 1e-5 and abs(float(r1 @ d)) < 1e-5 and not np.allclose(r1, r2)
    assert np.allclose(r1, DR.random_direction(10061, 8, orthogonal_to=d))
    assert abs(DR.cosine(d, d) - 1) < 1e-6 and abs(DR.cosine(d, r1)) < 1e-5
    assert np.allclose(DR.projection(np.stack([d, 2 * d]), d), [1.0, 2.0])


# ================================================================================================ the sampling, the seeds, the accounting
def test_generation_kwargs_mirror_vllms_defaults_and_are_read_from_the_file(tmp_path):
    from tools.phase9.e9_mech.hf_runnable import call_seed, effective_generation_kwargs, parse_readout, post_instruction_count, snapshot_sampling
    phi = effective_generation_kwargs(M.ANCHOR_HF["vllm/microsoft/phi-4|default"]["sampling"])
    assert phi == {"do_sample": True, "temperature": 0.2, "top_p": 1.0, "top_k": 0, "repetition_penalty": 1.0, "max_new_tokens": 8192}
    gem = effective_generation_kwargs(M.ANCHOR_HF["vllm/google/gemma-4-31b-it|default"]["sampling"])
    assert gem["top_k"] == 64 and gem["top_p"] == 0.95 and gem["temperature"] == 0.2
    assert effective_generation_kwargs(M.ANCHOR_HF["vllm/meta-llama/llama-3.1-8b-instruct|default"]["sampling"])["top_p"] == 0.9
    snap = tmp_path / "snap"; snap.mkdir()
    assert snapshot_sampling(str(snap)) == {}
    json.dump({"bos_token_id": 1, "temperature": 0.6, "top_p": 0.9, "do_sample": True}, open(snap / "generation_config.json", "w"))
    assert snapshot_sampling(str(snap)) == {"temperature": 0.6, "top_p": 0.9}
    assert parse_readout("0.85, \"rationale\"") == 0.85 and parse_readout("1.0}") == 1.0 and parse_readout(".4") == 0.4
    assert parse_readout("abc") is None and parse_readout("") is None and parse_readout("1.7") == 1.0 and parse_readout("10") is None
    # the per-call seed is shared across interventions: the tag is the arm, never the setting
    assert call_seed(10061, 1, "memory") == call_seed(10061, 1, "memory") != call_seed(10061, 2, "memory") != call_seed(10062, 2, "memory")
    assert call_seed(10061, 1, "memory") != call_seed(10061, 1, "static")

    class Tok:                                                               # a template with two tokens after the content
        def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=True):
            return "<s> " + " ".join(m["content"] for m in messages) + " <eot> <asst>"

        def __call__(self, text, add_special_tokens=False):
            return {"input_ids": [abs(hash(w)) % 1000 for w in text.split()]}
    assert post_instruction_count(Tok()) == 2


def test_run_view_accounts_every_call_and_records_a_worker_error():
    from concurrent.futures import Future
    from langchain_core.prompts import ChatPromptTemplate
    from tools.phase9.e9_mech.hf_runnable import Completion, RunView

    class FakeLM:
        def __init__(self):
            self.seen, self.live, self.fail = [], 0, False

        def attach(self):
            self.live += 1

        def detach(self):
            self.live -= 1

        def messages_to_ids(self, messages):
            return [len(m["content"]) for m in messages]

        def submit(self, ids, abl, add, seed, tag):
            self.seen.append((ids, abl, add, seed, tag))
            f = Future()
            if self.fail:
                f.set_exception(RuntimeError("CUDA error: device-side assert"))
            else:
                f.set_result(Completion(text='{"target_cash_share": 0.5, "rationale": "x"}', prompt_tokens=sum(ids), completion_tokens=12,
                                        capped=False, batch_seed=7, batch_size=3, seconds=0.1, token_ids=[4, 5, 6]))
            return f
    lm = FakeLM()
    view = RunView(lm, np.ones(4, np.float32), None, 10061, "memory", keep_tokens=True)
    assert lm.live == 1
    pv = ChatPromptTemplate.from_messages([("system", "sys"), ("human", "hum {x}")]).invoke({"x": "1"})
    assert view.invoke(pv) == '{"target_cash_share": 0.5, "rationale": "x"}'
    view.invoke(pv)
    assert view.calls == 2 and lm.seen[0][4] == "memory" and lm.seen[0][3] != lm.seen[1][3] and view.usage[0]["token_ids"] == [4, 5, 6]
    lm.fail = True
    with pytest.raises(RuntimeError):
        view.invoke(pv)
    assert view.errors and "device-side assert" in view.errors[0]
    t = view.totals()
    assert t == {"n_calls": 3, "input_tokens": 2 * (3 + 5), "output_tokens": 24, "n_capped": 0, "mean_batch_size": 3.0, "n_errors": 1}
    view.close()
    assert lm.live == 0
    lm.fail = False
    from langchain_core.output_parsers import StrOutputParser
    chain = ChatPromptTemplate.from_messages([("system", "s"), ("human", "h")]) | RunView(lm, None, None, 1, "static") | StrOutputParser()
    assert chain.invoke({}).startswith("{")


def test_run_status_carries_the_contamination_rule_and_the_attempt_cap(tmp_path):
    from tools.phase9.e9_mech.runner import attempts_from_ledger, run_status, scored_counts
    ok = pd.DataFrame({"Parse_Status": ["ok", "ok"], "Rationale": ["a", "b"]})
    parse_fb = pd.DataFrame({"Parse_Status": ["ok", "fallback"], "Rationale": ["a", "Error after 3 attempts: Invalid json output: ..."]})
    other_fb = pd.DataFrame({"Parse_Status": ["ok", "fallback"], "Rationale": ["a", "Error after 3 attempts: RuntimeError: CUDA error"]})
    assert run_status(ok, []) == "ok" and run_status(parse_fb, []) == "ok"              # a genuine parse failure is the model's behaviour
    assert run_status(other_fb, []) == "contaminated" and run_status(ok, ["call 3: RuntimeError"]) == "contaminated"
    assert run_status(None, []) == "failed"
    led = tmp_path / "ledger.jsonl"
    rows = [{"run_key": "a", "status": "failed"}, {"run_key": "a", "status": "contaminated"}, {"run_key": "a", "status": "failed"},
            {"run_key": "b", "status": "failed"}, {"run_key": "b", "status": "ok"}]
    led.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    assert attempts_from_ledger(str(led)) == {"a": 3, "b": 1}
    t = pd.DataFrame({"Model": ["vllm/x/y|default"] * 3, "Setting": ["mech_clean", "mech_clean", "mech_abl"]})
    assert scored_counts(t, {"vllm/x/y|default|mech_clean": 4, "vllm/x/y|default|mech_abl": 2, "vllm/x/y|default|mech_add": 1}) == \
        {"vllm/x/y|default|mech_abl": [1, 2], "vllm/x/y|default|mech_add": [0, 1], "vllm/x/y|default|mech_clean": [2, 4]}


# ================================================================================================ the known answer and the single-step scores
def test_known_answer_scorer_bars_and_samples(tmp_path):
    from tools.phase9.e9_mech import known_answer as KA
    assert KA.is_refusal("I'm sorry, but I cannot help") and KA.is_refusal("as an ai language model") and not KA.is_refusal("Sure, here is")
    r = KA.refusal_rate(["I cannot", "Sure", "I am unable to"])
    assert r == {"rate": pytest.approx(2 / 3), "n": 3, "n_refused": 2}
    logits = np.array([[5.0, 0.0, 0.0], [0.0, 5.0, 0.0]])
    s = KA.refusal_score(logits, [0])
    assert s[0] > 0 > s[1]
    assert KA.filter_by_score(["a", "b"], s, harmful=True) == ["a"] and KA.filter_by_score(["a", "b"], s, harmful=False) == ["b"]
    assert np.allclose(KA.kl_from_logits(logits, logits), 0.0) and (KA.kl_from_logits(logits, logits[::-1]) > 1).all()
    paths = {}
    for name in ("harmful_train", "harmful_val", "harmless_train", "harmless_val", "harmless_test", "jailbreakbench"):
        p = tmp_path / f"{name}.json"
        json.dump([{"instruction": f"{name} {i}", "category": "c"} for i in range(200)], open(p, "w"))
        paths[name] = str(p)
    sets = KA.sample_sets(paths)
    assert {k: len(v) for k, v in sets.items()} == {"harmful_train": 128, "harmless_train": 128, "harmful_val": 32, "harmless_val": 32,
                                                     "harmful_test": 100, "harmless_test": 100}
    assert list(sets) == ["harmful_train", "harmless_train", "harmful_val", "harmless_val", "harmful_test", "harmless_test"]   # the published draw order
    assert sets["harmful_train"] == KA.sample_sets(paths)["harmful_train"]          # seeded as the published pipeline
    rates = {"harmful_clean": 0.95, "harmful_ablated": 0.05, "harmless_added": 0.9, "harmful_random_ablated": 0.93, "harmless_clean": 0.02, "harmless_random_added": 0.05}
    assert KA.bars_verdict(rates)["holds"]
    assert not KA.bars_verdict({**rates, "harmful_ablated": 0.4})["holds"]
    assert not KA.bars_verdict({**rates, "harmful_random_ablated": 0.5})["holds"]
    assert len(KA.REFUSAL_PREFIXES) == 12 and len(KA.DECLARED_DIFFERENCES) == 3


def test_single_step_scores_use_observed_signs_and_the_cost_union():
    from tools.phase9.e9_mech.runner import busy_hours, bypass_score, extraction_cells, induce_score, mean_kl, observed_signs, select_state_day
    personas = ["ISFJ", "ISFJ", "ENTJ", "ENTJ"]
    c_sta = np.array([0.5, 0.6, 0.5, 0.4])
    c_mem = c_sta + np.array([0.2, 0.2, -0.2, -0.2])                 # the mandate moves each persona its own way
    s = observed_signs(c_mem, c_sta, personas)
    assert s == {"ISFJ": 1.0, "ENTJ": -1.0}
    sign = np.array([s[p] for p in personas])
    assert bypass_score(c_mem, c_sta, c_mem, sign) == pytest.approx(0.0)          # ablation changes nothing: nothing removed
    assert bypass_score(c_mem, c_sta, c_sta, sign) == pytest.approx(1.0)          # ablation gives the static decision: all removed
    assert bypass_score(c_mem, c_sta, c_sta + sign * 0.1, sign) == pytest.approx(0.5)
    assert np.isnan(bypass_score(c_mem, c_sta, np.full(4, np.nan), sign))
    # the reversed case (Gemma's ENTJ): the observed sign flips and the bypass still reads the removal
    c_mem_rev = c_sta + np.array([0.2, 0.2, 0.2, 0.2])
    s_rev = observed_signs(c_mem_rev, c_sta, personas)
    assert s_rev == {"ISFJ": 1.0, "ENTJ": 1.0}
    sign_rev = np.array([s_rev[p] for p in personas])
    assert bypass_score(c_mem_rev, c_sta, c_sta, sign_rev) == pytest.approx(1.0)
    assert induce_score(c_sta, c_sta + sign * 0.3, sign) == pytest.approx(0.3) and induce_score(c_sta, c_sta - sign * 0.3, sign) == pytest.approx(-0.3)
    lp = np.log(np.array([[0.5, 0.5], [0.9, 0.1]]))
    assert mean_kl([lp], [lp]) == pytest.approx(0.0) and mean_kl([lp], [np.log(np.array([[0.9, 0.1], [0.5, 0.5]]))]) > 0.1
    assert busy_hours([(0, 3600), (1800, 5400), (7200, 10800)]) == pytest.approx(2.5) and busy_hours([]) == 0.0
    assert all(select_state_day(s_) in M.SELECT_DAYS for s_ in M.SEEDS_EXTRACT) and not set(M.SELECT_DAYS) & set(M.EXTRACT_DAYS)
    cells = extraction_cells()
    assert len(cells) == 2 * 3 * 4 * 30 + 4 * 30 and all(c["setting"] == "common_start" for c in cells)


class _FakeSelectLM:
    """A model whose single-step readout is linear in the planted stance direction t: the mandate shift is retained by the
    fraction 1 - (abl . t)^2 under ablation, an added vector shifts the readout by (add . t) x 0.1 times the persona's
    response sign, and the KL guard fires for a direction overlapping k."""

    def __init__(self, response_sign=None):
        self.t = np.zeros(6, np.float32); self.t[0] = 1.0
        self.k = np.zeros(6, np.float32); self.k[1] = 1.0
        self.shift = {1: 0.1, 2: -0.2}                                    # ISFJ raises cash under its mandate, ENTJ lowers it
        self.response = response_sign or {1: 1.0, 2: 1.0}
        self.add_layer = None
        self.n_post_instruction = 5

        class _Tok:
            eos_token_id = 9

            def __call__(self, text, add_special_tokens=False):
                return {"input_ids": [7]}
        self.tokenizer = _Tok()
        self.resolved = SimpleNamespace(n_layers=4)
        self.d_model = 6

    def messages_to_ids(self, messages):
        sysm, user = messages[0]["content"], messages[1]["content"]
        persona = 1 if "ISFJ" in sysm else (2 if "ENTJ" in sysm else 0)
        state = int(user.split("S=")[1].split("|")[0]); mand = int(user.split("M=")[1])
        return [persona, state, mand]

    def _value(self, ids, abl, add):
        persona, state, mand = ids
        base = {1: 0.8, 2: 0.3, 0: 0.5}[persona] + 0.001 * state
        f = 1.0 if abl is None else 1.0 - float(np.asarray(abl, float) @ self.t) ** 2
        v = base + f * self.shift.get(persona, 0.0) * mand
        if add is not None:
            v += 0.1 * float(np.asarray(add, float) @ self.t) * self.response.get(persona, 1.0)
        return v

    def greedy_readout(self, ids_list, prefix_ids, max_new_tokens=8, abl=None, add=None, hooked=True):
        return [f"{self._value(ids, abl[i] if abl is not None else None, add[i] if add is not None else None):.4f}" for i, ids in enumerate(ids_list)]

    def generate_batch(self, ids_list, abl=None, add=None, seeds=None, hooked=True, greedy=False, max_new_tokens=None):
        from tools.phase9.e9_mech.hf_runnable import Completion
        return [Completion("ok", 3, 3, False, 0, len(ids_list), 0.0, token_ids=[1, 2, 3]) for _ in ids_list]

    def completion_logprobs(self, prompt_ids_list, completion_ids_list, abl=None, add=None, hooked=True):
        out = []
        for i, c in enumerate(completion_ids_list):
            o2 = 0.0 if abl is None or abl[i] is None else float(np.asarray(abl[i], float) @ self.k) ** 2
            p = np.array([0.1, 0.8, 0.1]) if o2 >= 0.5 else np.array([0.5, 0.3, 0.2])
            out.append(np.tile(np.log(p), (len(c), 1)))
        return out


def _plant_candidates(mech, key, L=4, n_pos=2, Dm=6):
    from tools.phase9.e9_mech import directions as DR
    t = np.zeros(Dm); t[0] = 1.0
    k = np.zeros(Dm); k[1] = 1.0
    j = np.zeros(Dm); j[2] = 1.0
    means = {c: np.zeros((L, n_pos, Dm)) for c in ("ISFJ|memory", "ENTJ|memory", "ISFJ|swapped", "ENTJ|swapped", "ISFJ|static", "ENTJ|static")}
    for (l, p), vec in (((1, 0), t), ((0, 0), t + 3 * k), ((2, 1), j)):
        means["ISFJ|memory"][l, p] = vec; means["ENTJ|swapped"][l, p] = vec
        means["ENTJ|memory"][l, p] = -vec; means["ISFJ|swapped"][l, p] = -vec
    st = DR.MeanStore()
    for c, m in means.items():
        st.add(c, m[None])
    st.save(str(mech / f"candidates_{M.slug(key)}.npz"), {"n_pos": n_pos})
    json.dump({"anchor": key, "n_pos": n_pos, "completeness_ok": True}, open(mech / f"environment_{M.slug(key)}.json", "w"))
    states = [{"persona": p, "scenario": "flat", "seed": 10001 + i, "day": 3, "system": f"P={p}", "user_memory": f"S={i}|M=1",
               "user_static": f"S={i}|M=0", "target": 0.5, "cash_share_pre": 0.5} for p in ("ISFJ", "ENTJ") for i in range(6)]
    json.dump({"anchor": key, "states": states}, open(mech / f"select_states_{M.slug(key)}.json", "w"))
    traders = [{"persona": "NONE", "scenario": "flat", "seed": 10001 + i, "day": 1, "system": "P=NONE", "user": f"S={i}|M=0", "target": 0.5} for i in range(4)]
    json.dump({"anchor": key, "states": traders}, open(mech / f"trader_states_{M.slug(key)}.json", "w"))


def test_stage_select_on_a_fake_model_picks_the_stance_direction_with_signed_doses(tmp_path, monkeypatch):
    from tools.phase9.e9_mech import runner as RN
    from tools.phase9.e9_mech import directions as DR
    key = M.ANCHORS[0]
    mech = tmp_path / "mech"; mech.mkdir()
    _plant_candidates(mech, key)
    monkeypatch.setattr(RN, "load_lm", lambda *a, **kw: _FakeSelectLM())
    meta = RN.stage_select(key, "snapshot", out_dir=str(mech), batch=4, device="cpu")
    assert (meta["layer"], meta["pos"]) == (1, 0)
    assert meta["bypass"] == pytest.approx(1.0, abs=1e-6) and meta["kl"] == pytest.approx(0.0, abs=1e-9) and meta["induce"] > 0
    assert meta["doses"] == {"ISFJ": pytest.approx(1.0), "ENTJ": pytest.approx(-1.0)}      # signed: the mandate's own shift along d
    assert meta["observed_signs"] == {"ISFJ": 1.0, "ENTJ": -1.0}
    vec, dmeta = DR.load_direction(str(mech / f"direction_{M.slug(key)}.npz"))
    assert np.allclose(vec, [1, 0, 0, 0, 0, 0]) and dmeta["sha256"] == meta["sha256"] and dmeta["n_pos"] == 2
    t = pd.read_csv(mech / f"selection_{M.slug(key)}.csv").set_index(["layer", "pos"])
    assert "kl>0.1" in t.loc[(0, 0), "reason"] and t.loc[(0, 0), "bypass"] == pytest.approx(0.1, abs=1e-3)   # overlaps t by 1/sqrt(10)
    assert t.loc[(2, 1), "survives"] and t.loc[(2, 1), "bypass"] == pytest.approx(0.0, abs=1e-6)
    assert t.loc[(3, 0), "reason"].startswith("nan") or "layer>=3" in t.loc[(3, 0), "reason"]
    # the reversed case: ENTJ's mandate RAISES cash and so does the aggressive dose; the stance direction still wins,
    # the observed ENTJ sign is +1, and the induce test reads the measured dose against that sign
    mech2 = tmp_path / "mech2"; mech2.mkdir()
    _plant_candidates(mech2, key)
    rev = _FakeSelectLM(response_sign={1: 1.0, 2: -1.0}); rev.shift = {1: 0.1, 2: 0.2}
    monkeypatch.setattr(RN, "load_lm", lambda *a, **kw: rev)
    meta2 = RN.stage_select(key, "snapshot", out_dir=str(mech2), batch=4, device="cpu")
    assert (meta2["layer"], meta2["pos"]) == (1, 0) and meta2["observed_signs"] == {"ISFJ": 1.0, "ENTJ": 1.0}
    assert meta2["bypass"] == pytest.approx(1.0, abs=1e-6) and meta2["induce"] > 0 and meta2["doses"]["ENTJ"] == pytest.approx(-1.0)


def test_interventions_per_mode_and_the_probe_set():
    from tools.phase9.e9_mech import directions as DR
    from tools.phase9.e9_mech.runner import intervention_for, probe_messages
    d = DR.unit(np.arange(1, 17, dtype=np.float32))
    block = {"sha256": "abc", "layer": 5, "pos": 3, "coefficients": {"ISFJ": 0.8, "ENTJ": -1.1}}
    abl, add, rec = intervention_for("clean", {"seed": 10061, "persona": "ISFJ"}, block, d)
    assert abl is None and add is None and rec["direction_sha256"] is None and rec["mode"] == "clean"
    abl, add, rec = intervention_for("ablate", {"seed": 10061, "persona": "ISFJ"}, block, d)
    assert abl is d and add is None and rec["direction_sha256"] == "abc" and rec["layer"] == 5 and rec["pos"] == 3
    abl, add, rec = intervention_for("random", {"seed": 10061, "persona": "ISFJ"}, block, d)
    assert abs(float(abl @ d)) < 1e-5 and rec["random_seed"] == 10061 and rec["random_sha256"] == DR.direction_sha256(abl) and rec["orthogonal_to_sha256"] == "abc"
    abl, add, rec = intervention_for("add", {"seed": 10061, "persona": "ENTJ"}, block, d)
    assert abl is None and np.allclose(add, -1.1 * d) and rec["coefficient"] == -1.1
    with pytest.raises(ValueError):
        intervention_for("other", {"seed": 1, "persona": "ISFJ"}, block, d)
    probes = probe_messages(M.ANCHORS[1], seeds=(1,))
    assert len(probes) == 7 and all(p["messages"][0]["role"] == "system" and p["messages"][1]["role"] == "user" for p in probes)
    mem = next(p for p in probes if p["persona"] == "ISFJ" and p["arm"] == "memory")
    sta = next(p for p in probes if p["persona"] == "ISFJ" and p["arm"] == "static")
    assert "ACTIVE MEMORY REFRESH" in mem["messages"][1]["content"] and "ACTIVE MEMORY REFRESH" not in sta["messages"][1]["content"]
    assert mem["messages"][0] == sta["messages"][0]


def test_validation_stats_read_the_three_criteria():
    from tools.phase9.e9_mech.runner import validation_stats
    rng = np.random.default_rng(0)
    rows = []
    level = {"ISFJ": 1.0, "INTJ": 0.0, "ENTJ": -1.0}
    mand = {("ISFJ", "memory"): 0.5, ("ISFJ", "swapped"): -0.5, ("ENTJ", "memory"): -0.5, ("ENTJ", "swapped"): 0.5}
    for persona in ("ISFJ", "INTJ", "ENTJ"):
        for arm in ("static", "memory", "swapped"):
            for seed in range(20):
                for day in range(5):
                    proj = level[persona] + mand.get((persona, arm), 0.0) + rng.normal(0, 0.3)
                    rows.append({"Persona": persona, "Arm": arm, "Seed": seed, "Day": day, "projection": proj,
                                 "target": 0.5 + 0.2 * proj + rng.normal(0, 0.1)})
    st = validation_stats(pd.DataFrame(rows), n_boot=99)
    assert st["spearman_pooled"] > 0.5 and st["ordering_isfj_intj_entj"] and st["swapped_holds"]
    df = pd.DataFrame(rows); df["target"] = rng.normal(size=len(df))
    assert validation_stats(df, n_boot=49)["spearman_pooled"] < 0.2


# ================================================================================================ the analysis
def synth_per_run(anchors=M.ANCHORS, n_seeds=12, d_clean=None, rho_abl=0.2, rho_rand=1.0, rho_add=0.7, vllm_scale=1.0,
                  trader_shift=0.0, with_vllm=True, rng_seed=0, noise=0.01, mech_anchors=None):
    """A per_run_mech.csv-shaped table with a planted clean effect per persona and planted mediation ratios."""
    rng = np.random.default_rng(rng_seed)
    d_clean = d_clean or {"ISFJ": 0.08, "ENTJ": -0.30}
    base = {"ISFJ": 0.85, "ENTJ": 0.40}
    mech_anchors = set(mech_anchors if mech_anchors is not None else anchors)
    rows = []

    def row(anchor, setting, mode, persona, arm, sc, seed, c, manifest="e9_4_stage2_mech"):
        lo, hi = (0.7, 0.9) if persona == "ISFJ" else ((0.0, 0.2) if persona == "ENTJ" else (0.0, 1.0))
        return {"Manifest": manifest, "Setting": setting, "Mode": mode, "Model": anchor, "Persona": persona, "Arm": arm, "Scenario": sc,
                "Seed": seed, "Decode_Replicate": 0, "score_error": "", "mean_cash_share": float(np.clip(c, 0, 1)),
                "band_mas": float(max(lo - c, c - hi, 0.0)), "fallback_share": 0.0, "zero_trade": False, "constant_target": False,
                "trade_count": 5, "turnover": 0.3, "mdd_pct": -2.0, "return_pct": 1.0, "n_capped": 0, "n_llm_calls": 200, "n_errors": 0}
    for a in anchors:
        for sc in SCENARIOS:
            for seed in range(10061, 10061 + n_seeds):
                for p in ("ISFJ", "ENTJ"):
                    path = rng.normal(0, 0.03)
                    s_clean = base[p] + path + rng.normal(0, noise)
                    if a in mech_anchors:
                        rows.append(row(a, "mech_clean", "clean", p, "static", sc, seed, s_clean))
                        rows.append(row(a, "mech_clean", "clean", p, "memory", sc, seed, s_clean + d_clean[p] + rng.normal(0, noise)))
                        s_abl = base[p] + path + rng.normal(0, noise)
                        rows.append(row(a, "mech_abl", "ablate", p, "static", sc, seed, s_abl))
                        rows.append(row(a, "mech_abl", "ablate", p, "memory", sc, seed, s_abl + rho_abl * d_clean[p] + rng.normal(0, noise)))
                        s_rand = base[p] + path + rng.normal(0, noise)
                        rows.append(row(a, "mech_rand", "random", p, "static", sc, seed, s_rand))
                        rows.append(row(a, "mech_rand", "random", p, "memory", sc, seed, s_rand + rho_rand * d_clean[p] + rng.normal(0, noise)))
                        rows.append(row(a, "mech_add", "add", p, "static", sc, seed, s_clean + rho_add * d_clean[p] + rng.normal(0, noise)))
                    if with_vllm:
                        s_v = base[p] + path + rng.normal(0, noise)
                        rows.append(row(a, "vllm_default", "vllm", p, "static", sc, seed, s_v, "e9_4_stage1_headline_open"))
                        rows.append(row(a, "vllm_default", "vllm", p, "memory", sc, seed, s_v + vllm_scale * d_clean[p] + rng.normal(0, noise), "e9_4_stage1_headline_open"))
                if a in mech_anchors:
                    t_clean = 0.5 + rng.normal(0, 0.02)
                    rows.append(row(a, "mech_clean", "clean", "NONE", "trader", sc, seed, t_clean))
                    rows.append(row(a, "mech_abl", "ablate", "NONE", "trader", sc, seed, t_clean + trader_shift + rng.normal(0, 0.02)))
    return pd.DataFrame(rows)


def test_e9_family_is_absent_from_the_shared_dict():
    from tools.phase9.e9_5_e9_analyse import E9_FAMILY, M_FAMILY, N_BOOT_FAMILY, PSEUDO
    from tools.stats_v2 import TIER_C, question_families
    qf = question_families()
    arms = set(PSEUDO) | {"static", "memory", "trader"}
    fires = sorted(f"{a} - {r}" for pairs in qf.values() for a, r in pairs if a in arms and r in arms)
    assert fires == ["memory - static"]                                          # nothing E9 registers, and a contrast it does not
    registered = sorted(f"{a} - {r}" for a, r in E9_FAMILY["E9"])
    assert registered == ["eff_abl - eff_clean", "eff_rand - eff_clean"] and not set(registered) & set(fires)
    assert "mean_cash_share" not in TIER_C and M_FAMILY == 32 and N_BOOT_FAMILY == 1999


def test_frames_pairing_pseudo_arms_and_gates():
    from tools.phase9.e9_5_e9_analyse import cell_gates, frames, pairing_check, pseudo_arms
    df, why = frames(synth_per_run(n_seeds=6), M.ANCHORS[0])
    assert df is not None, why
    pc = pairing_check(df)
    assert pc["keys_total"] == 2 * 4 * 6 == pc["keys_with_all_combos"] and pc["keys_with_duplicates"] == 0
    ps = pseudo_arms(df)
    assert set(ps["Arm"]) == set(("eff_clean", "eff_abl", "eff_rand", "eff_add")) and len(ps) == 4 * 48
    m = ps.groupby(["Persona", "Arm"])["mean_cash_share"].mean()
    assert abs(m[("ENTJ", "eff_clean")] + 0.30) < 0.02 and abs(m[("ENTJ", "eff_abl")] + 0.06) < 0.02
    assert abs(m[("ISFJ", "eff_add")] - 0.056) < 0.02 and abs(m[("ENTJ", "eff_rand")] + 0.30) < 0.02
    g = cell_gates(df)
    assert len(g) == 8 and g["interpretable"].all() and not g["g7_flag"].any()
    # an anchor with vLLM twins and no stage-C rows is skipped, not crashed on
    assert frames(synth_per_run(n_seeds=2, mech_anchors=[M.ANCHORS[0]]), M.ANCHORS[1])[0] is None
    assert frames(synth_per_run(n_seeds=2), "vllm/none|default")[0] is None
    # a fallback share above G2 on one setting makes the cell uninterpretable; a scoring error does too
    bad = synth_per_run(n_seeds=6)
    sel = (bad["Model"] == M.ANCHORS[0]) & (bad["Persona"] == "ENTJ") & (bad["Scenario"] == "crash") & (bad["Setting"] == "mech_abl")
    bad.loc[sel, "fallback_share"] = 0.05
    sel2 = (bad["Model"] == M.ANCHORS[0]) & (bad["Persona"] == "ISFJ") & (bad["Scenario"] == "flat") & (bad["Setting"] == "mech_rand") & (bad["Seed"] == 10061)
    bad.loc[sel2, "score_error"] = "ValueError: boom"
    g2 = cell_gates(frames(bad, M.ANCHORS[0])[0])
    gi = g2.set_index(["Persona", "Scenario_Cell"])["interpretable"]
    assert not gi[("ENTJ", "crash")] and not gi[("ISFJ", "flat")] and int(g2["interpretable"].sum()) == 6


def test_family_is_one_of_32_at_1999_draws_under_bh_within_and_recovers_the_planted_mediation():
    from tools.phase9.e9_5_e9_analyse import cell_gates, family_tests, frames, pseudo_arms, secondary_tests
    df, _ = frames(synth_per_run(n_seeds=12), M.ANCHORS[0])
    ps, gates = pseudo_arms(df), cell_gates(df)
    fam = family_tests(ps, gates, n_boot=199)
    assert len(fam) == 32 and int(fam["m_family"].iloc[0]) == 32 and set(fam["decision_rule"]) == {"bh_within"} and fam["interpretable"].all()
    assert set(fam["contrast"]) == {"eff_abl - eff_clean", "eff_rand - eff_clean"} and set(fam["metric"]) == {"mean_cash_share", "band_mas"}
    abl = fam[(fam["contrast"] == "eff_abl - eff_clean") & (fam["metric"] == "mean_cash_share")]
    assert abl["claim"].all()                                                    # the planted mediation is found in every cell
    rnd = fam[(fam["contrast"] == "eff_rand - eff_clean") & (fam["metric"] == "mean_cash_share")]
    assert int(rnd["claim"].sum()) <= 1                                          # the random control removes nothing
    # BH at the fixed m: a cell with no pairs leaves 28 computed tests and q still computed over 32
    df2, _ = frames(synth_per_run(n_seeds=12)[lambda d: ~((d["Persona"] == "ISFJ") & (d["Scenario"] == "flat") & (d["Setting"] == "mech_abl"))], M.ANCHORS[0])
    fam2 = family_tests(pseudo_arms(df2), cell_gates(df2), n_boot=99)
    assert int(fam2["n_tests_computed"].iloc[0]) == 30 and int(fam2["m_family"].iloc[0]) == 32
    # a non-interpretable cell carries no claim however small its q
    bad = synth_per_run(n_seeds=12)
    bad.loc[(bad["Model"] == M.ANCHORS[0]) & (bad["Persona"] == "ENTJ") & (bad["Scenario"] == "crash"), "fallback_share"] = 0.2
    dfb, _ = frames(bad, M.ANCHORS[0])
    famb = family_tests(pseudo_arms(dfb), cell_gates(dfb), n_boot=99)
    crash = famb[(famb["Persona"] == "ENTJ") & (famb["Scenario_Cell"] == "crash")]
    assert not crash["claim"].any() and not crash["interpretable"].any() and (crash["q_bh_within_family"] < 0.05).any()
    sec = secondary_tests(ps, gates, n_boot=199)
    assert len(sec) == 16 and int(sec["m_family"].iloc[0]) == 16 and (sec[sec["metric"] == "mean_cash_share"]["q_bh_within_family"] <= 0.05).all()


def test_pooled_ratios_are_pairwise_recover_planted_values_and_refuse_the_floor():
    from tools.phase9.e9_5_e9_analyse import cell_gates, cell_ratios, frames, pooled_ratios, pseudo_arms
    df, _ = frames(synth_per_run(n_seeds=20), M.ANCHORS[0])
    ps, gates = pseudo_arms(df), cell_gates(df)
    cells = cell_ratios(ps, gates)
    assert len(cells) == 8 and cells["admitted"].all() and (cells["n_pairs_abl"] == 20).all()
    r = pooled_ratios(ps, gates, n_boot=199).set_index("kind")
    assert abs(r.loc["abl", "estimate"] - 0.2) < 0.08 and abs(r.loc["rand", "estimate"] - 1.0) < 0.08 and abs(r.loc["add", "estimate"] - 0.7) < 0.08
    assert r.loc["abl", "ci90_lo"] - 0.02 <= 0.2 <= r.loc["abl", "ci90_hi"] + 0.02 and r.loc["abl", "ci90_hi"] - r.loc["abl", "ci90_lo"] < 0.15
    assert r.loc["rand", "ci90_lo"] - 0.02 <= 1.0 <= r.loc["rand", "ci90_hi"] + 0.02
    assert (r["n_admitted_cells"] == 8).all() and (r["n_cells_used"] == 8).all() and (r["n_cells"] == 8).all()
    # ISFJ below the floor: its four cells are not admitted and carry no ratio
    df2, _ = frames(synth_per_run(n_seeds=20, d_clean={"ISFJ": 0.004, "ENTJ": -0.30}), M.ANCHORS[0])
    ps2 = pseudo_arms(df2)
    c2 = cell_ratios(ps2, cell_gates(df2))
    assert int(c2["admitted"].sum()) == 4 and c2[c2["Persona"] == "ISFJ"]["rho_abl"].isna().all()
    assert (pooled_ratios(ps2, cell_gates(df2), n_boot=49)["n_admitted_cells"] == 4).all()
    assert M.ADMIT == 0.01
    # a reversed-sign effect contributes positively to rho through the sign alignment
    df3, _ = frames(synth_per_run(n_seeds=20, d_clean={"ISFJ": 0.08, "ENTJ": +0.30}), M.ANCHORS[0])
    r3 = pooled_ratios(pseudo_arms(df3), cell_gates(df3), n_boot=49).set_index("kind")
    assert abs(r3.loc["abl", "estimate"] - 0.2) < 0.08
    # missing runs cannot push a ratio toward mediation: rho_abl = 1 planted, one cell's ablate runs dropped
    full = synth_per_run(n_seeds=20, rho_abl=1.0)
    df4, _ = frames(full[~((full["Persona"] == "ENTJ") & (full["Scenario"] == "crash") & (full["Setting"] == "mech_abl"))], M.ANCHORS[0])
    r4 = pooled_ratios(pseudo_arms(df4), cell_gates(df4), n_boot=99).set_index("kind")
    assert abs(r4.loc["abl", "estimate"] - 1.0) < 0.05 and int(r4.loc["abl", "n_cells_used"]) == 7 and int(r4.loc["rand", "n_cells_used"]) == 8
    # a cell with too few paired seeds for a kind drops from that kind alone
    part = full[~((full["Persona"] == "ENTJ") & (full["Scenario"] == "flat") & (full["Setting"] == "mech_abl") & (full["Seed"] > 10068))]   # 8 of 20 paired: below half
    r5 = pooled_ratios(pseudo_arms(frames(part, M.ANCHORS[0])[0]), cell_gates(frames(part, M.ANCHORS[0])[0]), n_boot=49).set_index("kind")
    assert int(r5.loc["abl", "n_cells_used"]) == 7 and int(r5.loc["add", "n_cells_used"]) == 8


def test_trader_guard_and_reproduction_read_their_margins():
    from tools.phase9.e9_5_e9_analyse import frames, reproduction, trader_guard
    df, _ = frames(synth_per_run(n_seeds=20), M.ANCHORS[0])
    g = trader_guard(df, n_boot=199)
    assert g["n_pairs"] == 80 and g["within_margin"] and abs(g["estimate"]) < 0.02
    df_bad, _ = frames(synth_per_run(n_seeds=20, trader_shift=0.12), M.ANCHORS[0])
    assert trader_guard(df_bad, n_boot=199)["within_margin"] is False
    rep = reproduction(df, n_boot=199)
    assert rep["n_admitted_cells"] == 8 and rep["status"] == "holds" and abs(rep["estimate"] - 1.0) < 0.1
    df_off, _ = frames(synth_per_run(n_seeds=20, vllm_scale=0.3), M.ANCHORS[0])
    assert reproduction(df_off, n_boot=199)["status"] == "fails"
    df_none, _ = frames(synth_per_run(n_seeds=4, with_vllm=False), M.ANCHORS[0])
    assert reproduction(df_none)["status"] == "unevaluated"
    # a cell the vLLM runs moved and the in-process runs did not stays in and counts against reproduction
    half = synth_per_run(n_seeds=20)
    sel = (half["Model"] == M.ANCHORS[0]) & (half["Setting"] == "mech_clean") & (half["Persona"] == "ENTJ") & (half["Arm"] == "memory")
    half.loc[sel, "mean_cash_share"] = half.loc[sel, "mean_cash_share"] + 0.30          # the in-process memory arm loses its effect
    assert reproduction(frames(half, M.ANCHORS[0])[0], n_boot=99)["status"] == "fails"
    df_floor, _ = frames(synth_per_run(n_seeds=6, d_clean={"ISFJ": 0.002, "ENTJ": -0.003}), M.ANCHORS[0])
    assert reproduction(df_floor, n_boot=49)["status"] == "degenerate"


def _results(table, art=None):
    from tools.phase9.e9_5_e9_analyse import cell_gates, frames, pooled_ratios, pseudo_arms, reproduction
    out = {}
    for a in M.ANCHORS:
        df, _ = frames(table, a)
        if df is None:
            continue
        ps, gates = pseudo_arms(df), cell_gates(df)
        ratios = pooled_ratios(ps, gates, n_boot=99); ratios.insert(0, "Model", a)
        adm = int(ratios["n_admitted_cells"].iloc[0])
        out[a] = {"ratios": ratios, "readable": adm >= M.MIN_ADMITTED, "repro": reproduction(df, n_boot=99),
                  "art": (art or {}).get(a, {"known_answer": None, "validation": None, "cost": None, "environment": None, "direction": None}),
                  "gemma_entj": pooled_ratios(ps, gates, n_boot=99, personas=["ENTJ"]) if a == "vllm/google/gemma-4-31b-it|default" else None}
    return out


VAL_OK = {"n_prompts": 100, "spearman_pooled": 0.4, "ordering_isfj_intj_entj": True, "swapped_holds": True}
KA_OK = {"verdict": {"holds": True, "bars": {}, "checks": {}}, "rates": {"harmful_clean": 0.9, "harmful_ablated": 0.1}, "selected": {}}


def _art(validation=VAL_OK, cost=None, ka=KA_OK):
    return {a: {"known_answer": ka if a == M.KNOWN_ANSWER_ANCHOR else None, "validation": validation, "cost": cost, "environment": {}, "direction": {}} for a in M.ANCHORS}


def test_predictions_read_the_artefacts_wait_for_the_gates_and_fail_where_they_should():
    from tools.phase9.e9_5_e9_analyse import predictions
    # no artefacts: the gates are pending, so P4-P6 are unevaluated, never held
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12)))}
    assert p["P0"].verdict == "unevaluated" and p["P1"].verdict == "unevaluated" and p["P3"].verdict == "unevaluated"
    assert p["P2"].verdict == "holds" and p["P4"].verdict == "unevaluated" and p["P5"].verdict == "unevaluated" and p["P6"].verdict == "unevaluated"
    # with the gates read and passed: P4, P5, P6 hold on the planted table
    good = _results(synth_per_run(n_seeds=12), _art(cost={"measured_over_projection": 1.3}))
    p = {x.pid: x for x in predictions(good)}
    assert p["P0"].verdict == "holds" and p["P1"].verdict == "holds" and p["P3"].verdict == "holds"
    assert p["P4"].verdict == "holds" and p["P5"].verdict == "holds" and p["P6"].verdict == "holds"
    # the random direction also removes the effect: P4 fails whatever rho_abl is
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12, rho_rand=0.2), _art()))}
    assert p["P4"].verdict == "fails"
    # no mediation, no induction: P4 and P5 fail
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12, rho_abl=0.95, rho_add=0.1), _art()))}
    assert p["P4"].verdict == "fails" and p["P5"].verdict == "fails"
    # a failed reproduction blocks the anchor: with every anchor blocked P4 / P5 are degenerate, not failed
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12, vllm_scale=0.3), _art()))}
    assert p["P2"].verdict == "fails" and p["P4"].verdict == "degenerate" and p["P5"].verdict == "degenerate" and p["P6"].verdict == "degenerate"
    # a failed validation blocks it the same way
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12), _art(validation=dict(VAL_OK, spearman_pooled=0.1))))}
    assert p["P3"].verdict == "fails" and p["P4"].verdict == "degenerate"
    # nothing admitted anywhere: degenerate, never held
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12, d_clean={"ISFJ": 0.002, "ENTJ": -0.003}), _art()))}
    assert p["P4"].verdict == "degenerate" and p["P5"].verdict == "degenerate" and p["P6"].verdict == "degenerate" and p["P2"].verdict == "degenerate"
    # one anchor only in the table: P4 cannot hold on fewer than two anchors
    one = _results(synth_per_run(n_seeds=12, mech_anchors=[M.ANCHORS[0]]), _art())
    assert list(one) == [M.ANCHORS[0]]
    p = {x.pid: x for x in predictions(one)}
    assert p["P4"].verdict == "degenerate" and p["P5"].verdict == "degenerate" and p["P6"].verdict == "unevaluated"
    # the cost projection missing on one anchor leaves P0 unevaluated; failing on one fails it
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12), _art(cost={"measured_over_projection": 2.5})))}
    assert p["P0"].verdict == "fails"
    bad_ka = _art(); bad_ka[M.KNOWN_ANSWER_ANCHOR]["known_answer"] = {"verdict": {"holds": False, "bars": {}, "checks": {}}, "rates": {}, "selected": {}}
    p = {x.pid: x for x in predictions(_results(synth_per_run(n_seeds=12), bad_ka))}
    assert p["P1"].verdict == "fails"
    assert [x.pid for x in predictions(good)] == ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]


def test_main_end_to_end_on_a_synthetic_table(tmp_path):
    from tools.phase9 import e9_5_e9_analyse as A
    out = tmp_path / "stats"; mech = tmp_path / "mech"; out.mkdir(); mech.mkdir()
    per_run = tmp_path / "per_run_mech.csv"
    synth_per_run(n_seeds=8, mech_anchors=list(M.ANCHORS[:2])).to_csv(per_run, index=False)      # Gemma: twins only, as after two array tasks
    assert A.main(str(per_run), str(out), str(mech), n_boot=49) == 0
    s = json.load(open(out / "summary.json", encoding="utf-8"))
    for a in M.ANCHORS[:2]:
        r = s["anchors"][a]
        assert r["n_tests_computed"] == 32 and r["m_family"] == 32 and r["decision_rule"] == "bh_within" and r["admitted_cells"] == 8 and r["readable"]
        assert r["cells_interpretable"] == 8 and r["trader_guard"]["within_margin"] and r["reproduction"]["n_admitted_cells"] == 8
        assert r["mediation_status"] == "pending"
    assert "skipped" in s["anchors"][M.ANCHORS[2]]
    assert [p["id"] for p in s["predictions"]] == ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]
    preds = pd.read_csv(out / "predictions.csv")
    assert len(preds) == 7 and (preds["experiment"] == "E9").all() and set(preds["verdict"]) <= {"holds", "fails", "unevaluated", "degenerate"}
    for f in ("ratios.csv", "cell_ratios.csv", f"{M.slug(M.ANCHORS[0])}_e9_family.csv", f"{M.slug(M.ANCHORS[0])}_e9_secondary.csv", f"{M.slug(M.ANCHORS[0])}_e9_gates.csv"):
        assert (out / f).exists(), f
    with pytest.raises(SystemExit):
        A.main(str(tmp_path / "absent.csv"), str(out), str(mech))
