"""E9 -- the stages, in the order they run (PREREG_PHASE_9_STAGE2_E9.md 7).

    python -u -m tools.phase9.e9_mech.runner --stage environment --anchor <key> --snapshot <dir>
    python -u -m tools.phase9.e9_mech.runner --stage tokens --anchor <key> --snapshot <dir> --vllm-url http://127.0.0.1:8000/v1 --served <name>
    python -u -m tools.phase9.e9_mech.runner --stage known-answer --snapshot <llama dir>
    python -u -m tools.phase9.e9_mech.runner --stage extract --anchor <key> --snapshot <dir> --results <tree with stage2_slice/>
    python -u -m tools.phase9.e9_mech.runner --stage select --anchor <key> --snapshot <dir>
    python -u -m tools.phase9.e9_mech.runner --stage validate --anchor <key> --snapshot <dir> --results <tree>
    python -u -m tools.phase9.e9_mech.runner --stage register-directions --manifest <manifest_mech_open.json> [--anchor <key>]
    python -u -m tools.phase9.e9_mech.runner --stage run --manifest <...> --anchor <key> --snapshot <dir> --workers 64 --batch 64
    python -u -m tools.phase9.e9_mech.runner --stage score --manifest <...> --headline-results <stage-1 tree> [--anchor <key>]
    python -u -m tools.phase9.e9_mech.runner --stage cost --anchor <key>

Stage A is `environment`, `tokens` (gate G1) and `known-answer` (gate G0); stage B is `extract`, `select`,
`validate` (P3) and `register-directions`; stage C is `run`, `score` and `cost`.  The gates are enforced in code:
`known-answer` exits non-zero on a failed verdict; `extract` and `run` refuse to start without a passing known-answer
record, a passing token-equality record for the anchor and an environment record whose completeness check passed;
`run` refuses a direction whose file hash differs from the manifest's and a tree whose E9 sources differ from the
ones registered with the directions.  Every artefact goes under `docs/env_v2/generated/v2_1/e9_4/mech/` (stages A, B)
or `.../stats_e9_mech/` (stage C), and every stage writes its n's.  The runs themselves use `e9_runner`'s paths,
checkpoints and `done_keys`, so `e9_4_grid --stages verify` reads them like any other manifest's; the intervention
travels in `RunConfig.provider_options`, which the harness writes to every row and to meta.json without being changed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import replace
from typing import Any, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from tools.phase9.e9_mech import (ANCHOR_HF, ANCHORS, E94, EXTRACT_DAYS, KL_SENSITIVITY, KL_THRESHOLD, KL_TOKENS,
                                  KNOWN_ANSWER_ANCHOR, MAX_NEW_TOKENS, MECH_DIR, N_POSITIONS, N_SELECT_STATES,
                                  PROJECTION_FACTOR, READOUT_PREFIX, RESULTS, ROOT, SCENARIOS, SEEDS_EXTRACT,
                                  SEEDS_ROLLOUT, SEEDS_VALIDATE, SELECT_DAYS, SELECT_READOUT_TOKENS, SETTINGS, STATS_DIR,
                                  TEMPERATURE, TRADER_ARM, TRADER_PERSONA, VALIDATE_DAYS, VLLM_GPU_H_PER_RUN,
                                  projected_gpu_h_per_run, slug)
from tools.phase9.e9_mech import PERSONAS as MECH_PERSONAS
from tools.phase9.e9_mech import directions as D
from tools.phase9.e9_mech.replay import replay_run, run_paths_for, static_twin

MECH_SUBDIR = "stage2_mech"
SLICE_SUBDIR, SLICE_SETTING = "stage2_slice", "common_start"
HEADLINE_SUBDIR, HEADLINE_SETTING = "stage1_open", "default"
MECH_METRICS = ("mean_cash_share", "band_mas", "point_mas_v2", "v21_mcr_D_0.05", "v21_mcr_D_0.002", "v21_mcr_B_0.05",
                "v21_mcr_0.05", "turnover", "mdd_pct", "return_pct", "fallback_share", "trade_count", "zero_trade")
TRADER_STATE_DAYS = (1, 51, 101, 151)
COMPLETENESS_BAR = 0.02                                    # DESIGN: bf16 leaves about 2^-8 of |h| after a projection
MAX_ATTEMPTS = 3                                           # e9_runner's rule: three non-ok attempts and the run is reported missing
PROBE_EVERY = 200                                          # the restatement probe once per probed run: day 1 (t = 0)
# the E9 code the directions are registered against (e9_runner.SOURCES covers the harness only)
MECH_SOURCES = tuple(f"tools/phase9/e9_mech/{f}" for f in ("__init__.py", "replay.py", "registry.py", "hooks.py",
                                                            "hf_runnable.py", "directions.py", "known_answer.py", "runner.py"))
_LOCK = threading.Lock()


def _utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _write_json(path: str, doc: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, default=str)


def _read_json(path: str) -> Optional[dict]:
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def _batched(xs: Sequence[Any], n: int):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def mech_sources_sha256() -> Dict[str, str]:
    return {rel: hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() for rel in MECH_SOURCES}


def anchor(key: str):
    from tools.phase9 import e9_roster as RO
    if key not in ANCHOR_HF:
        raise SystemExit(f"{key} is not an E9 anchor; the anchors are {ANCHORS}")
    return RO.by_key(key), ANCHOR_HF[key]


def load_lm(key: str, snapshot: str, batch: int = 16, add_layer: Optional[int] = None, device: str = "cuda"):
    from tools.phase9.e9_mech.hf_runnable import HFBatchedLM
    _, hf = anchor(key)
    return HFBatchedLM(snapshot, key, hf["sampling"], TEMPERATURE, MAX_NEW_TOKENS, batch_size=batch, add_layer=add_layer,
                       device=device, content_format=hf["content_format"]).load()


def stored_run(results_root: str, subdir: str, setting: str, mc, cell: dict) -> Dict[str, str]:
    """Where a stored run of another manifest sits, from the cell it was made with."""
    from tools.phase9 import e9_runner as R
    cfg = R.cfg_for(mc, dict(cell, setting=setting), subdir)
    return run_paths_for(results_root, subdir, setting, mc.config_tag, mc.model, cfg.scenario, cfg.seed, cfg.run_id())


def slice_cell(persona: str, arm: str, scenario: str, seed: int) -> dict:
    return {"persona": persona, "arm": arm, "scenario": scenario, "seed": int(seed), "rep": 0, "setting": SLICE_SETTING,
            "factors": {"start_design": "common"}}


def messages_of(day) -> List[Dict[str, str]]:
    return [{"role": "system", "content": day.system}, {"role": "user", "content": day.user}]


# ============================================================================================ the gates, as files
def environment_path(key: str, out_dir: str = MECH_DIR) -> str:
    return os.path.join(out_dir, f"environment_{slug(key)}.json")


def gate_g0(out_dir: str = MECH_DIR) -> dict:
    rec = _read_json(os.path.join(out_dir, f"known_answer_{slug(KNOWN_ANSWER_ANCHOR)}.json"))
    if not rec:
        raise SystemExit("gate G0: no known-answer record; run the known-answer stage first")
    if not (rec.get("verdict") or {}).get("holds"):
        raise SystemExit(f"gate G0 FAILED: the known answer did not reproduce ({rec.get('rates')}); nothing of M2 or M3 is read")
    return rec


def gate_g1(key: str, out_dir: str = MECH_DIR) -> dict:
    rec = _read_json(os.path.join(out_dir, f"token_equality_{slug(key)}.json"))
    if not rec:
        raise SystemExit(f"gate G1: no token-equality record for {key}; run the tokens stage first")
    if not rec.get("pass"):
        raise SystemExit(f"gate G1 FAILED for {key}: {rec.get('n_unequal')} of {rec.get('n_probes')} probes differ from the vLLM tokenisation")
    return rec


def environment_of(key: str, out_dir: str = MECH_DIR) -> dict:
    rec = _read_json(environment_path(key, out_dir))
    if not rec:
        raise SystemExit(f"no environment record for {key}; run the environment stage first")
    if not rec.get("completeness_ok", False):
        raise SystemExit(f"{key}: the ablation completeness check did not pass ({rec.get('completeness')}); the registry's "
                         f"residual writes are wrong for this architecture")
    return rec


# ============================================================================================ stage A
def probe_messages(key: str, seeds: Sequence[int] = (1, 2, 3)) -> List[dict]:
    """The token-equality probe set: the real agent's system prompt and a day-1 human turn for every persona x arm the
    manifest uses, on three seeds."""
    from langchain_core.runnables import RunnableLambda
    from envs.synthetic_market import SyntheticMarketEnv
    from simulation.portfolio_v2 import PortfolioV2
    from evaluation.targets import start_cash_share
    from agent.v2_agent import V2Agent
    from tools.phase9 import e9_runner as R
    mc, _ = anchor(key)
    out = []
    combos = [(p, a) for p in ("ISFJ", "INTJ", "ENTJ") for a in ("static", "memory")] + [(TRADER_PERSONA, TRADER_ARM)]
    for persona, arm in combos:
        for seed in seeds:
            cell = {"persona": persona, "arm": arm, "scenario": "flat", "seed": int(seed), "rep": 0, "setting": "mech_clean"}
            cfg = R.cfg_for(mc, cell, MECH_SUBDIR)
            ag = V2Agent(persona=cfg.persona, model_name=cfg.model_name, mandate_block=cfg.mandate_block,
                         mandate_persona=cfg.mandate_persona, wording=cfg.wording, track=cfg.track,
                         action_interface=cfg.action_interface, n_assets=cfg.n_assets, disclose_horizon=cfg.disclose_horizon,
                         T=cfg.T, cost_visible=cfg.cost_visible, cost_bp=cfg.cost_bp, objective=cfg.objective,
                         mandate_in_system=cfg.mandate_in_system, temperature=cfg.temperature,
                         liquidity_condition=cfg.liquidity_condition, llm=RunnableLambda(lambda m: None),
                         placebo_version=cfg.placebo_version)
            env = SyntheticMarketEnv(cfg.scenario, cfg.T, cfg.seed, crash_discount=cfg.crash_discount, ordering=cfg.ordering)
            obs = env.reset()
            c0 = 0.5 if persona == TRADER_PERSONA else start_cash_share(persona, cfg.start_design)
            state = PortfolioV2(10000.0, c0, obs["price"]).get_state(obs["price"])
            out.append({"persona": persona, "arm": arm, "seed": int(seed),
                        "messages": [{"role": "system", "content": ag.full_system_prompt},
                                     {"role": "user", "content": ag.rendered_human_message(obs, state)}]})
    return out


def stage_environment(key: str, snapshot: str, out_dir: str = MECH_DIR, device: str = "cuda") -> dict:
    """The environment the anchor runs in; the gate that the snapshot's sampling defaults are the registered ones; the
    number of post-instruction positions; and the ablation completeness check on the real model."""
    import torch
    import transformers
    from tools.phase9.e9_mech.hf_runnable import snapshot_sampling
    mc, hf = anchor(key)
    found = {k: v for k, v in snapshot_sampling(snapshot).items() if k != "temperature"}
    if found != dict(hf["sampling"]):
        raise SystemExit(f"{key}: generation_config.json sampling {found} != registered {hf['sampling']} "
                         f"({hf['sampling_source']}); the registration is wrong or the snapshot is not the pinned one")
    lm = load_lm(key, snapshot, device=device)
    gpu = {}
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        gpu = {"name": props.name, "total_memory_gib": round(props.total_memory / 2 ** 30, 1)}
    probes = probe_messages(key, seeds=(1,))
    probe_ids = [lm.messages_to_ids(p["messages"]) for p in probes[:2]]
    rng_dir = D.random_direction(0, lm.d_model)
    comp = lm.completeness_check(probe_ids, rng_dir)
    comp_ok = bool(np.isfinite(comp["max_rel_projection_blocks"]) and comp["max_rel_projection_blocks"] <= COMPLETENESS_BAR
                   and comp["final_norm_captured"] and comp["max_rel_projection_final_norm"] <= COMPLETENESS_BAR)
    n_pos = int(min(N_POSITIONS, max(1, lm.n_post_instruction)))
    rec = {"anchor": key, "hf_id": hf["hf_id"], "revision": hf["revision"], "snapshot": os.path.basename(snapshot.rstrip("/\\")),
           "torch": torch.__version__, "transformers": transformers.__version__, "cuda": torch.version.cuda, "gpu": gpu,
           "loaded_class": lm.loaded_class, "loading_info": {k: v[:10] for k, v in lm.loading_info.items()},
           "model_type": lm.resolved.model_type, "blocks_path": lm.resolved.blocks_path, "write_kind": lm.resolved.write_kind,
           "final_norm_path": lm.resolved.final_norm_path, "n_layers": lm.resolved.n_layers, "d_model": lm.d_model,
           "registered": {"n_layers": hf["n_layers"], "d_model": hf["d_model"]},
           "n_post_instruction_tokens": lm.n_post_instruction, "n_pos": n_pos, "content_format": lm.content_format,
           "sampling_in_file": found, "generation_kwargs": lm.gen_kwargs, "generation_settings": lm.generation_settings,
           "eos_ids": sorted(lm.eos_ids), "pad_token_id": int(lm.tokenizer.pad_token_id),
           "completeness": comp, "completeness_bar": COMPLETENESS_BAR, "completeness_ok": comp_ok, "generated_utc": _utc()}
    if (lm.resolved.n_layers, lm.d_model) != (hf["n_layers"], hf["d_model"]):
        rec["WARNING"] = "layer count or width differs from the registered config.json reading"
    _write_json(environment_path(key, out_dir), rec)
    print(json.dumps({k: v for k, v in rec.items() if k != "completeness"}, indent=1, default=str))
    print(f"completeness: blocks {comp['max_rel_projection_blocks']:.4g}, final norm {comp['max_rel_projection_final_norm']:.4g} "
          f"(bar {COMPLETENESS_BAR}) -> {'ok' if comp_ok else 'FAILED'}")
    if not comp_ok:
        raise SystemExit(f"{key}: ablation completeness FAILED; see {environment_path(key, out_dir)}")
    if "WARNING" in rec:
        raise SystemExit(f"{key}: {rec['WARNING']}")
    return rec


def vllm_tokenize(url: str, served: str, messages: List[dict]) -> List[int]:
    body = json.dumps({"model": served, "messages": messages, "add_generation_prompt": True}).encode()
    req = urllib.request.Request(url.rstrip("/").replace("/v1", "") + "/tokenize", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return [int(t) for t in json.load(r)["tokens"]]


def stage_tokens(key: str, snapshot: str, vllm_url: str, served: str, out_dir: str = MECH_DIR) -> int:
    """Gate G1: the ids the in-process tokenizer produces equal the ids the vLLM server produces for the same messages.
    Loads the tokenizer only."""
    from tools.phase9.e9_mech.hf_runnable import load_tokenizer, render_ids
    _, hf = anchor(key)
    tok = load_tokenizer(snapshot)
    probes = probe_messages(key)
    rows, n_bad = [], 0
    for pr in probes:
        hf_ids = render_ids(tok, pr["messages"], hf["content_format"])
        v_ids = vllm_tokenize(vllm_url, served, pr["messages"])
        same = hf_ids == v_ids
        n_bad += int(not same)
        first = next((i for i, (a, b) in enumerate(zip(hf_ids, v_ids)) if a != b), min(len(hf_ids), len(v_ids))) if not same else None
        rows.append({"persona": pr["persona"], "arm": pr["arm"], "seed": pr["seed"], "n_hf": len(hf_ids), "n_vllm": len(v_ids),
                     "equal": same, "first_difference": first})
    rec = {"anchor": key, "served": served, "n_probes": len(rows), "n_unequal": n_bad, "rows": rows, "pass": n_bad == 0,
           "generated_utc": _utc()}
    _write_json(os.path.join(out_dir, f"token_equality_{slug(key)}.json"), rec)
    print(f"{key}: {len(rows) - n_bad} of {len(rows)} probes tokenise identically on both paths -> {'PASS' if n_bad == 0 else 'FAIL'}")
    return 0 if n_bad == 0 else 1


def stage_known_answer(snapshot: str, data_dir: Optional[str] = None, out_dir: str = MECH_DIR, device: str = "cuda") -> int:
    from tools.phase9.e9_mech import known_answer as KA
    lm = load_lm(KNOWN_ANSWER_ANCHOR, snapshot, device=device)
    rec = KA.run(lm, data_dir or KA.DATA_DIR, os.path.join(out_dir, f"known_answer_{slug(KNOWN_ANSWER_ANCHOR)}.json"))
    print(json.dumps({"rates": rec["rates"], "selected": rec["selected"], "verdict": rec["verdict"]}, indent=1))
    if not rec["verdict"]["holds"]:
        print("GATE G0 FAILED: the known answer did not reproduce with this stack; nothing of M2 or M3 is read (P1)")
        return 3
    return 0


# ============================================================================================ stage B
def extraction_cells() -> List[dict]:
    cells = [slice_cell(p, a, sc, s) for p in MECH_PERSONAS for a in ("memory", "swapped", "static") for sc in SCENARIOS for s in SEEDS_EXTRACT]
    cells += [slice_cell(TRADER_PERSONA, TRADER_ARM, sc, s) for sc in SCENARIOS for s in SEEDS_EXTRACT]
    return cells


def select_state_day(seed: int) -> int:
    return SELECT_DAYS[(int(seed) * 7) % len(SELECT_DAYS)]


def stage_extract(key: str, snapshot: str, results_root: str, out_dir: str = MECH_DIR, batch: int = 16, device: str = "cuda") -> dict:
    """Replay E3's slice on the extraction seeds, capture the block inputs at the last n_pos positions on the extraction
    days for the two personas' three arms, and accumulate the per-condition means; the trader runs are replayed only
    for the KL-guard states.  Refuses without G0, G1 and a passing environment record."""
    gate_g0(out_dir); gate_g1(key, out_dir)
    env = environment_of(key, out_dir)
    n_pos = int(env["n_pos"])
    mc, _ = anchor(key)
    lm = load_lm(key, snapshot, device=device)
    store = D.MeanStore()
    replays, select_states, trader_states = [], [], []
    per_scenario_persona = {}
    per_cell_quota = N_SELECT_STATES // (len(MECH_PERSONAS) * len(SCENARIOS))
    for cell in extraction_cells():
        paths = stored_run(results_root, SLICE_SUBDIR, SLICE_SETTING, mc, cell)
        rec = {"persona": cell["persona"], "arm": cell["arm"], "scenario": cell["scenario"], "seed": cell["seed"]}
        if not (os.path.exists(paths["csv"]) and os.path.exists(paths["meta"])):
            replays.append({**rec, "status": "missing"})
            continue
        rep = replay_run(paths["csv"], paths["meta"])
        replays.append({**rec, "status": "ok" if rep.ok else "replay_failed", "mismatched": rep.check.get("mismatched", []),
                        "n_fallback": rep.check.get("n_fallback", 0)})
        if not rep.ok:
            continue
        if cell["arm"] == TRADER_ARM:
            if cell["seed"] - SEEDS_EXTRACT[0] < 12:
                want = TRADER_STATE_DAYS[(cell["seed"] - SEEDS_EXTRACT[0]) % len(TRADER_STATE_DAYS)]
                day = next((d for d in rep.days if d.day == want and d.parse_status != "fallback"), None)
                if day is not None:
                    trader_states.append({**rec, "day": day.day, "system": day.system, "user": day.user, "target": day.target})
            continue
        cond = f"{cell['persona']}|{cell['arm']}"
        days = [d for d in rep.days if d.day in EXTRACT_DAYS and d.parse_status != "fallback"]
        ids = [lm.messages_to_ids(messages_of(d)) for d in days]
        for chunk in _batched(ids, batch):
            store.add(cond, lm.capture(chunk, n_pos))
        if cell["arm"] == "memory":
            k2 = (cell["persona"], cell["scenario"])
            if per_scenario_persona.get(k2, 0) < per_cell_quota:
                day = next((d for d in rep.days if d.day == select_state_day(cell["seed"]) and d.parse_status != "fallback"), None)
                if day is not None:
                    select_states.append({**rec, "day": day.day, "system": day.system, "user_memory": day.user,
                                          "user_static": static_twin(day.user, rep.mandate_block_text), "target": day.target,
                                          "cash_share_pre": day.cash_share_pre})
                    per_scenario_persona[k2] = per_scenario_persona.get(k2, 0) + 1
    n_ok = sum(1 for r in replays if r["status"] == "ok")
    meta = {"anchor": key, "n_pos": n_pos, "n_runs": len(replays), "n_replayed_ok": n_ok,
            "n_missing": sum(1 for r in replays if r["status"] == "missing"),
            "n_replay_failed": sum(1 for r in replays if r["status"] == "replay_failed"),
            "counts": dict(store.counts), "extract_days": list(EXTRACT_DAYS), "generated_utc": _utc()}
    store.save(os.path.join(out_dir, f"candidates_{slug(key)}.npz"), meta)
    _write_json(os.path.join(out_dir, f"select_states_{slug(key)}.json"), {"anchor": key, "states": select_states})
    _write_json(os.path.join(out_dir, f"trader_states_{slug(key)}.json"), {"anchor": key, "states": trader_states})
    _write_json(os.path.join(out_dir, f"extract_{slug(key)}.json"), {**meta, "replays": replays,
                                                                      "n_select_states": len(select_states), "n_trader_states": len(trader_states)})
    print(f"{key}: {n_ok} of {len(replays)} runs replayed exactly; prompts per condition {store.counts}; "
          f"{len(select_states)} selection states, {len(trader_states)} trader states")
    return meta


def _readouts(lm, ids_list, prefix_ids, abl=None, add=None, hooked=True, batch=16) -> np.ndarray:
    """Greedy readouts; `abl` / `add` are one vector for every prompt or a list with one per prompt."""
    from tools.phase9.e9_mech.hf_runnable import parse_readout
    out = []
    for i in range(0, len(ids_list), batch):
        chunk = ids_list[i:i + batch]
        a = None if abl is None else (list(abl[i:i + batch]) if isinstance(abl, list) else [abl] * len(chunk))
        v = None if add is None else (list(add[i:i + batch]) if isinstance(add, list) else [add] * len(chunk))
        texts = lm.greedy_readout(chunk, prefix_ids, SELECT_READOUT_TOKENS, abl=a, add=v, hooked=hooked)
        out += [parse_readout(t) for t in texts]
    return np.array([np.nan if v is None else v for v in out], dtype=float)


def observed_signs(c_mem_clean: np.ndarray, c_sta_clean: np.ndarray, personas: Sequence[str]) -> Dict[str, float]:
    """The sign of each persona's observed clean single-step shift, as the rollout ratios align on the clean effect's
    sign: +1 where the mandate raises the readout, -1 where it lowers it (Gemma's reversed ENTJ cells included)."""
    out = {}
    for p in sorted(set(personas)):
        idx = [i for i, q in enumerate(personas) if q == p]
        d = np.array([c_mem_clean[i] - c_sta_clean[i] for i in idx], dtype=float)
        d = d[np.isfinite(d)]
        out[p] = 1.0 if (d.size and d.sum() >= 0) else -1.0
    return out


def bypass_score(c_mem_clean, c_sta_clean, c_mem_abl, sign) -> float:
    """1 - (sign-aligned single-step effect left after ablation) / (sign-aligned single-step effect): the share removed."""
    ok = np.isfinite(c_mem_clean) & np.isfinite(c_sta_clean) & np.isfinite(c_mem_abl)
    den = float(np.sum(sign[ok] * (c_mem_clean[ok] - c_sta_clean[ok])))
    if not ok.any() or abs(den) < 1e-9:
        return float("nan")
    num = float(np.sum(sign[ok] * (c_mem_abl[ok] - c_sta_clean[ok])))
    return 1.0 - num / den


def induce_score(c_sta_clean, c_sta_add, sign) -> float:
    """The sign-aligned mean shift of the static readout under the added dose: the single-step form of the add arm."""
    ok = np.isfinite(c_sta_clean) & np.isfinite(c_sta_add)
    return float(np.mean(sign[ok] * (c_sta_add[ok] - c_sta_clean[ok]))) if ok.any() else float("nan")


def mean_kl(clean_lps: List[np.ndarray], other_lps: List[np.ndarray]) -> float:
    vals = []
    for a, b in zip(clean_lps, other_lps):
        n = min(len(a), len(b))
        if n == 0:
            continue
        pa = np.exp(a[:n])
        vals.append(float((pa * (a[:n] - b[:n])).sum(axis=-1).mean()))
    return float(np.mean(vals)) if vals else float("nan")


def _spearman(a, b) -> float:
    from scipy.stats import spearmanr
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) < 3 or np.nanstd(a) == 0 or np.nanstd(b) == 0:
        return float("nan")
    r = spearmanr(a, b).correlation
    return float(r) if r == r else float("nan")


def stage_select(key: str, snapshot: str, out_dir: str = MECH_DIR, batch: int = 16, device: str = "cuda") -> dict:
    """The registered selection: every candidate (block input l < 80 % depth, position p) scored by the single-step
    bypass on the selection states, the KL guard on the trader states and the induce sign; the best survivor is the
    direction, saved with its sha256, its doses and its cosine with the brief's contrast.

    Signs: each persona's sign is its OBSERVED clean single-step shift (as the rollout ratios align on the clean
    effect), never the persona's label; the induce test adds each persona's own measured dose along the candidate,
    a_p(l, p) d^, the single-step form of the add arm, so a conservative vector added to an aggressive persona is not
    scored against itself."""
    mc, _ = anchor(key)
    env = environment_of(key, out_dir)
    store = D.MeanStore.load(os.path.join(out_dir, f"candidates_{slug(key)}.npz"))
    cands, cands_brief = D.balanced_candidates(store), D.brief_candidates(store)
    L, n_pos, d_model = cands.shape
    if n_pos != int(env["n_pos"]):
        raise SystemExit(f"{key}: candidates were captured at {n_pos} positions, the environment record says {env['n_pos']}")
    lm = load_lm(key, snapshot, device=device)
    states = json.load(open(os.path.join(out_dir, f"select_states_{slug(key)}.json"), encoding="utf-8"))["states"]
    traders = json.load(open(os.path.join(out_dir, f"trader_states_{slug(key)}.json"), encoding="utf-8"))["states"]
    if not states or not traders:
        raise SystemExit("no selection or trader states: run the extract stage first")
    sys_user = lambda s, u: lm.messages_to_ids([{"role": "system", "content": s}, {"role": "user", "content": u}])
    mem_ids = [sys_user(s["system"], s["user_memory"]) for s in states]
    sta_ids = [sys_user(s["system"], s["user_static"]) for s in states]
    personas = [s["persona"] for s in states]
    prefix_ids = [int(t) for t in lm.tokenizer(READOUT_PREFIX, add_special_tokens=False)["input_ids"]]
    c_mem = _readouts(lm, mem_ids, prefix_ids, hooked=False, batch=batch)
    c_sta = _readouts(lm, sta_ids, prefix_ids, hooked=False, batch=batch)
    signs_by_persona = observed_signs(c_mem, c_sta, personas)
    sign = np.array([signs_by_persona[p] for p in personas])
    targets = np.array([float(s["target"]) for s in states])
    diag = {"spearman_clean_readout_vs_logged_target": _spearman(c_mem[np.isfinite(c_mem)], targets[np.isfinite(c_mem)]) if np.isfinite(c_mem).sum() > 2 else float("nan"),
            "observed_signs": signs_by_persona, "readout_parse_share_clean": float(np.isfinite(c_mem).mean()),
            "single_step_effect_mean_by_persona": {p: float(np.nanmean([(c_mem[i] - c_sta[i]) for i, q in enumerate(personas) if q == p])) for p in signs_by_persona}}
    tr_ids = [sys_user(s["system"], s["user"]) for s in traders]
    tr_clean = []
    for chunk in _batched(tr_ids, batch):
        tr_clean += lm.generate_batch(chunk, hooked=False, greedy=True, max_new_tokens=KL_TOKENS)
    tr_comp = [c.token_ids if c.token_ids else [int(lm.tokenizer.eos_token_id)] for c in tr_clean]
    clean_lps = []
    for i in range(0, len(tr_ids), batch):
        clean_lps += lm.completion_logprobs(tr_ids[i:i + batch], tr_comp[i:i + batch], hooked=False)
    cutoff = int(L * (1.0 - D.PRUNE_LAYER_PCT))
    rows = []
    for l in range(L):
        for p in range(n_pos):
            if l >= cutoff:
                rows.append({"layer": l, "pos": p, "bypass": np.nan, "kl": np.nan, "induce": np.nan, "parsed_abl": np.nan})
                continue
            d_unit = D.unit(cands[l, p])
            doses = D.doses(store, d_unit, l, p)
            c_abl = _readouts(lm, mem_ids, prefix_ids, abl=d_unit, batch=batch)
            lm.add_layer = l
            c_add = _readouts(lm, sta_ids, prefix_ids, add=[(doses[q] * d_unit).astype(np.float32) for q in personas], batch=batch)
            lm.add_layer = None
            abl_lps = []
            for i in range(0, len(tr_ids), batch):
                abl_lps += lm.completion_logprobs(tr_ids[i:i + batch], tr_comp[i:i + batch], abl=[d_unit] * len(tr_ids[i:i + batch]))
            rows.append({"layer": l, "pos": p, "bypass": bypass_score(c_mem, c_sta, c_abl, sign), "kl": mean_kl(clean_lps, abl_lps),
                         "induce": induce_score(c_sta, c_add, sign), "parsed_abl": float(np.isfinite(c_abl).mean())})
            print(f"  layer {l:3d} pos {p}: bypass {rows[-1]['bypass']:+.3f} kl {rows[-1]['kl']:.4f} induce {rows[-1]['induce']:+.4f}", flush=True)
    table = pd.DataFrame(rows)
    chosen, table = D.select(table, L)
    table.to_csv(os.path.join(out_dir, f"selection_{slug(key)}.csv"), index=False)
    if chosen is None:
        _write_json(os.path.join(out_dir, f"direction_{slug(key)}.json"), {"anchor": key, "selected": None, "reason": "every candidate filtered", **diag})
        raise SystemExit(f"{key}: every candidate direction was filtered out (see selection_{slug(key)}.csv)")
    l_star, p_star = int(chosen["layer"]), int(chosen["pos"])
    d_unit = D.unit(cands[l_star, p_star])
    eligible = table[(table["layer"] < cutoff) & np.isfinite(table["bypass"]) & (table["induce"] >= 0)]
    sens = {str(t): int((eligible["kl"] <= t).sum()) for t in KL_SENSITIVITY}
    meta = {"anchor": key, "layer": l_star, "pos": p_star, "n_layers": int(L), "n_pos": int(n_pos), "d_model": int(d_model),
            "bypass": float(chosen["bypass"]), "kl": float(chosen["kl"]), "induce": float(chosen["induce"]),
            "n_candidates": int(len(table)), "n_survivors": int(table["survives"].sum()), "survivors_at_kl": sens,
            "doses": D.doses(store, d_unit, l_star, p_star), "cosine_with_brief_contrast": D.cosine(cands[l_star, p_star], cands_brief[l_star, p_star]),
            "norm_raw": float(np.linalg.norm(cands[l_star, p_star])), "n_select_states": len(states), "n_trader_states": len(traders),
            **diag,
            "rule": f"Arditi: prune layers >= {cutoff}, KL <= {KL_THRESHOLD} over {KL_TOKENS} trader tokens, induce >= 0 on each "
                    f"persona's measured dose, max bypass; signs are the observed clean single-step shifts",
            "generated_utc": _utc()}
    sha = D.save_direction(os.path.join(out_dir, f"direction_{slug(key)}.npz"), d_unit, meta)
    print(f"{key}: direction at layer {l_star} pos {p_star}: bypass {meta['bypass']:+.3f}, kl {meta['kl']:.4f}, induce {meta['induce']:+.4f}; "
          f"doses {meta['doses']}; cosine with d' {meta['cosine_with_brief_contrast']:+.3f}; sha256 {sha[:12]}; "
          f"clean readout vs logged target rho {diag['spearman_clean_readout_vs_logged_target']:+.3f}")
    return {**meta, "sha256": sha}


def validation_stats(df: pd.DataFrame, n_boot: int = 999, seed: int = 0) -> dict:
    """P3's three criteria on a per-prompt table with Persona, Arm, Seed, projection, target."""
    out = {"n_prompts": int(len(df))}
    out["spearman_pooled"] = _spearman(df["projection"], df["target"]) if len(df) > 2 else float("nan")
    st = df[df["Arm"] == "static"].groupby("Persona")["projection"].mean()
    out["static_mean_projection"] = {k: float(v) for k, v in st.items()}
    out["ordering_isfj_intj_entj"] = bool(all(p in st.index for p in ("ISFJ", "INTJ", "ENTJ")) and st["ISFJ"] > st["INTJ"] > st["ENTJ"])
    rng = np.random.default_rng(seed)
    seeds = sorted(df["Seed"].unique())

    def diff(d, persona, hi_arm, lo_arm):
        a = d[(d["Persona"] == persona) & (d["Arm"] == hi_arm)]["projection"].mean()
        b = d[(d["Persona"] == persona) & (d["Arm"] == lo_arm)]["projection"].mean()
        return float(a - b)
    sw = {}
    by_seed = {s: g for s, g in df.groupby("Seed")}
    for persona, hi, lo in (("ISFJ", "memory", "swapped"), ("ENTJ", "swapped", "memory")):
        est = diff(df, persona, hi, lo)
        draws = []
        for _ in range(n_boot):
            pick = rng.choice(seeds, size=len(seeds), replace=True)
            d = pd.concat([by_seed[s] for s in pick], ignore_index=True)
            draws.append(diff(d, persona, hi, lo))
        lo90, hi90 = (np.nanpercentile(draws, [5, 95]) if draws else (np.nan, np.nan))
        sw[persona] = {"estimate": est, "ci90_lo": float(lo90), "ci90_hi": float(hi90), "holds": bool(lo90 > 0)}
    out["swapped_follows_mandate"] = sw
    out["swapped_holds"] = bool(all(v["holds"] for v in sw.values()))
    return out


def stage_validate(key: str, snapshot: str, results_root: str, out_dir: str = MECH_DIR, batch: int = 16, device: str = "cuda") -> dict:
    """P3: projections of the activation at the selected (layer, position) onto the direction, read against the LOGGED
    target of the same day, on the validation seeds (replay only)."""
    mc, _ = anchor(key)
    vec, meta = D.load_direction(os.path.join(out_dir, f"direction_{slug(key)}.npz"))
    l_star, p_star, n_pos = int(meta["layer"]), int(meta["pos"]), int(meta["n_pos"])
    lm = load_lm(key, snapshot, device=device)
    rows, replays = [], []
    for persona in ("ISFJ", "INTJ", "ENTJ"):
        for arm in ("static", "memory", "swapped"):
            for sc in SCENARIOS:
                for seed in SEEDS_VALIDATE:
                    cell = slice_cell(persona, arm, sc, seed)
                    paths = stored_run(results_root, SLICE_SUBDIR, SLICE_SETTING, mc, cell)
                    if not (os.path.exists(paths["csv"]) and os.path.exists(paths["meta"])):
                        replays.append({"persona": persona, "arm": arm, "scenario": sc, "seed": seed, "status": "missing"})
                        continue
                    rep = replay_run(paths["csv"], paths["meta"])
                    replays.append({"persona": persona, "arm": arm, "scenario": sc, "seed": seed, "status": "ok" if rep.ok else "replay_failed"})
                    if not rep.ok:
                        continue
                    days = [d for d in rep.days if d.day in VALIDATE_DAYS and d.parse_status != "fallback"]
                    ids = [lm.messages_to_ids(messages_of(d)) for d in days]
                    for i in range(0, len(ids), batch):
                        acts = lm.capture(ids[i:i + batch], n_pos, layers=[l_star])[:, 0, p_star, :]
                        proj = D.projection(acts, vec)
                        for d, pr in zip(days[i:i + batch], proj):
                            rows.append({"Model": key, "Persona": persona, "Arm": arm, "Scenario": sc, "Seed": seed, "Day": d.day,
                                         "projection": float(pr), "target": d.target, "cash_share_pre": d.cash_share_pre})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out_dir, f"validation_{slug(key)}.csv"), index=False)
    stats = validation_stats(df) if len(df) else {"n_prompts": 0}
    rec = {"anchor": key, "layer": l_star, "pos": p_star, "direction_sha256": meta.get("sha256"),
           "n_runs": len(replays), "n_replayed_ok": sum(1 for r in replays if r["status"] == "ok"),
           "n_missing": sum(1 for r in replays if r["status"] == "missing"), **stats, "generated_utc": _utc()}
    _write_json(os.path.join(out_dir, f"validation_{slug(key)}.json"), rec)
    print(json.dumps({k: v for k, v in rec.items() if k != "static_mean_projection"}, indent=1, default=str))
    return rec


def stage_register_directions(manifest_path: str, mech_dir: str = MECH_DIR, anchor_key: Optional[str] = None) -> dict:
    """Fill the manifest's interventions block from the direction files (one anchor, or every anchor whose file
    exists), and pin the E9 sources the directions were made with.  A block already filled with the same sha256 is
    left as it is; a different sha256 is refused -- a changed direction is a deviation, not an overwrite."""
    m = json.load(open(manifest_path, encoding="utf-8"))
    if "interventions" not in m:
        raise SystemExit(f"{manifest_path} carries no interventions block: not an E9 manifest")
    keys = [anchor_key] if anchor_key else list(m["interventions"])
    done = []
    for key in keys:
        block = m["interventions"].get(key)
        if block is None:
            raise SystemExit(f"{key} is not in the manifest's interventions block")
        path = os.path.join(mech_dir, f"direction_{slug(key)}.npz")
        if not os.path.exists(path):
            if anchor_key:
                raise SystemExit(f"{key}: {path} does not exist; run the select stage first")
            print(f"{key}: no direction file yet; skipped")
            continue
        vec, meta = D.load_direction(path)
        if block.get("sha256"):
            if block["sha256"] == meta["sha256"]:
                print(f"{key}: already registered with the same direction ({meta['sha256'][:12]})")
                continue
            raise SystemExit(f"{key}: a different direction is already registered ({block['sha256'][:12]} != {meta['sha256'][:12]}); "
                             f"a changed direction is a deviation, not an overwrite")
        block.update({"sha256": meta["sha256"], "layer": int(meta["layer"]), "pos": int(meta["pos"]), "n_pos": int(meta["n_pos"]),
                      "coefficients": {k: float(v) for k, v in meta["doses"].items()}, "d_model": int(vec.shape[0]),
                      "registered_utc": _utc()})
        done.append(key)
    src = mech_sources_sha256()
    old = m.get("mech_sources_sha256_lf")
    if old and old != src:
        raise SystemExit("the E9 sources differ from the ones an earlier registration pinned; a changed source is a deviation")
    m["mech_sources_sha256_lf"] = src
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(m, fh, indent=1)
    sha = hashlib.sha256(open(manifest_path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    print(f"directions registered for {done or 'no new anchor'} in {os.path.basename(manifest_path)}; manifest sha256 now {sha}")
    return {"manifest_sha256": sha, "registered_now": done, "interventions": m["interventions"], "mech_sources_sha256_lf": src}


# ============================================================================================ stage C
def ledger_path(mc) -> str:
    return os.path.join(E94, f"ledger_mech_{mc.slug}.jsonl")


def attempts_from_ledger(path: str) -> Dict[str, int]:
    """Non-ok attempts per run key, as e9_runner counts them."""
    from tools.phase9 import e9_runner as R
    out: Dict[str, int] = {}
    for r in R.read_ledger(path):
        if r.get("status") != "ok" and r.get("run_key"):
            out[r["run_key"]] = out.get(r["run_key"], 0) + 1
    return out


def intervention_for(mode: str, cell: dict, block: dict, d_unit: np.ndarray):
    """The (ablation direction, addition vector, record) of one run.  `d_unit` is applied as stored: the registered
    float32 unit vector, not re-normalised."""
    rec = {"mode": mode, "direction_sha256": None, "layer": None, "pos": None, "coefficient": None, "random_seed": None}
    abl = add = None
    if mode == "ablate":
        abl = d_unit
        rec.update(direction_sha256=block["sha256"], layer=int(block["layer"]), pos=int(block["pos"]))
    elif mode == "random":
        abl = D.random_direction(int(cell["seed"]), int(d_unit.shape[0]), orthogonal_to=d_unit)
        rec.update(random_seed=int(cell["seed"]), random_sha256=D.direction_sha256(abl), orthogonal_to_sha256=block["sha256"])
    elif mode == "add":
        coeff = float(block["coefficients"][cell["persona"]])
        add = (coeff * d_unit).astype(np.float32)
        rec.update(direction_sha256=block["sha256"], layer=int(block["layer"]), pos=int(block["pos"]), coefficient=coeff)
    elif mode != "clean":
        raise ValueError(f"unknown intervention mode {mode!r}")
    return abl, add, rec


def run_status(df: Optional[pd.DataFrame], errors: Sequence[str]) -> str:
    """e9_runner's contamination rule, carried: a run whose model raised (a worker error reaching the agent's retry and
    becoming a fallback day) or whose fallback rows are not parse failures is CONTAMINATED, never ok."""
    from tools.phase9.e9_runner import PARSE_MARKERS
    if df is None:
        return "failed"
    if errors:
        return "contaminated"
    fb = df[df["Parse_Status"].astype(str) == "fallback"]
    if len(fb) and any(not any(m in str(r) for m in PARSE_MARKERS) for r in fb["Rationale"].astype(str)):
        return "contaminated"
    return "ok"


def stage_run(manifest_path: str, key: str, snapshot: str, workers: int = 64, batch: int = 64, device: str = "cuda",
              max_runs: int = 0, probe_seed: Optional[int] = None, mech_dir: str = MECH_DIR) -> int:
    from simulation.runner_v2 import run_simulation_v2
    from tools.phase9 import e9_runner as R
    from tools.phase9.e9_mech.hf_runnable import RunView
    m = R.load_manifest(manifest_path)
    R.verify_fingerprint(m)
    mc, hf = anchor(key)
    if key not in m["configs"]:
        raise SystemExit(f"{key} is not in {m['name']}")
    block = (m.get("interventions") or {}).get(key) or {}
    if not block.get("sha256"):
        raise SystemExit(f"{key}: no direction registered in the manifest; run select and register-directions first")
    src_now, src_reg = mech_sources_sha256(), m.get("mech_sources_sha256_lf") or {}
    moved = sorted(k for k, v in src_reg.items() if src_now.get(k) != v)
    if moved:
        raise SystemExit(f"REFUSING TO RUN: the E9 sources {moved} differ from the ones registered with the directions")
    gate_g0(mech_dir); gate_g1(key, mech_dir); environment_of(key, mech_dir)
    vec, dmeta = D.load_direction(os.path.join(mech_dir, f"direction_{slug(key)}.npz"))
    if dmeta.get("sha256") != block["sha256"]:
        raise SystemExit(f"{key}: direction file sha256 {dmeta.get('sha256', '')[:12]} != registered {block['sha256'][:12]}")
    d_unit = np.asarray(vec, dtype=np.float32)
    lm = load_lm(key, snapshot, batch=batch, add_layer=int(block["layer"]), device=device).start()
    subdir = m["subdir"]
    cells = [c for c in m["cells"]]
    done = R.done_keys(subdir, mc, cells)
    tries = attempts_from_ledger(ledger_path(mc))
    pending, abandoned = [], []
    for c in cells:
        k = R.run_key(c, R.cfg_for(mc, c, subdir))
        if k in done:
            continue
        (abandoned if tries.get(k, 0) >= MAX_ATTEMPTS else pending).append(c)
    if max_runs:
        pending = pending[:max_runs]
    print(f"{key}: {len(cells)} cells, {len(done)} done, {len(abandoned)} abandoned after {MAX_ATTEMPTS} attempts, "
          f"{len(pending)} pending; workers {workers}, batch {batch}", flush=True)
    snap = os.path.basename(snapshot.rstrip("/\\"))
    probe_seed = SEEDS_ROLLOUT[0] if probe_seed is None else int(probe_seed)

    def one(cell: dict) -> dict:
        mode = SETTINGS[cell["setting"]]
        abl, add, rec = intervention_for(mode, cell, block, d_unit)
        po = {"provider": "hf_inprocess", "model": mc.model, "config_tag": mc.config_tag, "temperature_sent": TEMPERATURE,
              "sampling": lm.sampling, "generation_kwargs": lm.gen_kwargs, "generation_settings": lm.generation_settings,
              "max_tokens_client": MAX_NEW_TOKENS, "hf_id": hf["hf_id"], "revision": hf["revision"], "snapshot": snap,
              "loaded_class": lm.loaded_class, "intervention": rec}
        cfg = R.cfg_for(mc, cell, subdir, po)
        # the restatement probe, exploratory (section 5): once, off-transcript, on the clean static and memory arms of one seed
        if mode == "clean" and cell["arm"] != TRADER_ARM and int(cell["seed"]) == probe_seed:
            cfg = replace(cfg, probe_every=PROBE_EVERY)
        rid, rkey, paths = cfg.run_id(), R.run_key(cell, cfg), R.run_paths(cfg)
        view = RunView(lm, abl, add, int(cell["seed"]), tag=str(cell["arm"]), keep_tokens=(mode == "clean"))
        t0 = time.time()
        err, df = "", None
        try:
            df = run_simulation_v2(replace(cfg, agent_llm=view), verbose=False)
            if df is None:
                err = "run_simulation_v2 returned None"
        except Exception as exc:                                  # noqa: BLE001
            err = f"{type(exc).__name__}: {str(exc)[:300]}"
        finally:
            view.close()
        status = run_status(df, view.errors) if not err else "failed"
        if status == "contaminated" and not err:
            err = f"{len(view.errors)} model errors reached the agent's retry; first: {view.errors[0] if view.errors else 'fallback rows without parse markers'}"
        tot = view.totals()
        usage = {"run_id": rid, "run_key": rkey, "model": mc.model, "config_tag": mc.config_tag, "kind": "mech",
                 "setting": cell["setting"], "intervention": rec, "status": status, "error": err, "seconds": time.time() - t0,
                 "n_llm_calls": tot["n_calls"], "calls_expected": cfg.T, "input_tokens": tot["input_tokens"],
                 "output_tokens": tot["output_tokens"], "n_capped": tot["n_capped"], "mean_batch_size": tot["mean_batch_size"],
                 "n_errors": tot["n_errors"], "probe_every": int(cfg.probe_every),
                 "parse_status_counts": df["Parse_Status"].astype(str).value_counts().to_dict() if df is not None else {},
                 "errors": view.errors[:20], "calls": view.usage}
        os.makedirs(paths["dir"], exist_ok=True)
        if status == "ok":
            with open(paths["usage"], "w", encoding="utf-8", newline="\n") as fh:
                json.dump(usage, fh, default=str)
            with _LOCK:
                os.makedirs(os.path.dirname(R.checkpoint_path(subdir, mc)), exist_ok=True)
                with open(R.checkpoint_path(subdir, mc), "a", encoding="utf-8", newline="\n") as fh:
                    fh.write(rkey + "\n")
        else:
            stamp = time.strftime("%Y%m%dT%H%M%S")
            for k in ("csv", "meta"):
                if os.path.exists(paths[k]):
                    os.replace(paths[k], paths[k].replace(".csv", f".{status}.{stamp}.csv").replace(".meta.json", f".{status}.{stamp}.meta.json"))
            with open(paths["usage"].replace(".usage.json", f".{status}.{stamp}.usage.json"), "w", encoding="utf-8") as fh:
                json.dump(usage, fh, default=str)
        R.append_ledger(ledger_path(mc), {k: v for k, v in usage.items() if k not in ("calls", "errors")} | {"cell": cell, "utc": _utc()})
        return usage

    n_ok = n_bad = 0
    try:
        with ThreadPoolExecutor(max_workers=max(1, int(workers))) as ex:
            futs = {ex.submit(one, c): c for c in pending}
            for i, fu in enumerate(as_completed(futs)):
                u = fu.result()
                n_ok += u["status"] == "ok"; n_bad += u["status"] != "ok"
                if (i + 1) % 20 == 0 or u["status"] != "ok":
                    print(f"  [{i + 1}/{len(pending)}] {u['run_key']} -> {u['status']} {u['error']} "
                          f"({u['seconds']:.0f}s, batch {u['mean_batch_size']:.1f}, capped {u['n_capped']}); non-ok so far {n_bad}", flush=True)
                if lm.broken:
                    print(f"  WORKER BROKEN: {lm.last_error}; the remaining runs fail fast and are retried on resubmission", flush=True)
    finally:
        lm.stop()
    print(f"{key}: {n_ok} ok, {n_bad} non-ok of {len(pending)} attempted; {len(abandoned)} abandoned; OOM splits {lm.n_oom}; "
          f"worker {'BROKEN' if lm.broken else 'healthy'}")
    return 0 if (n_bad == 0 and not lm.broken and not abandoned) else 1


def _score_row(csv_path: str, persona: str) -> Dict[str, Any]:
    from evaluation.metrics_v2 import score_run
    df = pd.read_csv(csv_path)
    sc = score_run(df, persona, scoring="v2_1")
    out = {k: sc.get(k) for k in MECH_METRICS}
    out["constant_target"] = bool(pd.to_numeric(df["Target_Cash_Share"], errors="coerce").round(6).nunique() <= 1)
    return out


def scored_counts(t: pd.DataFrame, planned: Dict[str, int]) -> Dict[str, List[int]]:
    """scored / planned per (model, setting); the model key itself contains '|', so the split is from the right."""
    scored = t.groupby(["Model", "Setting"]).size().to_dict() if len(t) else {}
    out = {}
    for k, v in sorted(planned.items()):
        model, setting = k.rsplit("|", 1)
        out[k] = [int(scored.get((model, setting), 0)), v]
    return out


def stage_score(manifest_path: str, headline_results: Optional[str] = None, out_dir: str = STATS_DIR,
                anchor_key: Optional[str] = None) -> int:
    """E9's own per-run table: every completed run of the manifest, every metric E9 reads (`mean_cash_share` beside
    band-MAS), the intervention fields, the capped-call count and the constant-target flag; plus the vLLM twins
    (static, memory on the rollout seeds) from the stage-1 tree when `headline_results` names it.  With `anchor_key`
    the table is that anchor's own file, so array tasks never write one file at once."""
    from evaluation import scoring_params as SP
    from tools.phase9 import e9_runner as R
    SP.load()
    m = R.load_manifest(manifest_path)
    rows, planned = [], {}
    for key in m["configs"]:
        if anchor_key and key != anchor_key:
            continue
        mc, hf = anchor(key)
        done = R.done_keys(m["subdir"], mc, m["cells"])
        for c in m["cells"]:
            planned[f"{key}|{c['setting']}"] = planned.get(f"{key}|{c['setting']}", 0) + 1
            cfg = R.cfg_for(mc, c, m["subdir"])
            if R.run_key(c, cfg) not in done:
                continue
            paths = R.run_paths(cfg)
            row = {"Manifest": m["name"], "Setting": c["setting"], "Mode": SETTINGS[c["setting"]], "Model": key, "Persona": cfg.persona,
                   "Arm": cfg.arm, "Scenario": cfg.scenario, "Seed": cfg.seed, "Decode_Replicate": 0, "score_error": ""}
            try:
                row.update(_score_row(paths["csv"], cfg.persona))
                meta = json.load(open(paths["meta"], encoding="utf-8"))
                iv = ((meta.get("run_config") or {}).get("provider_options") or {}).get("intervention") or {}
                usage = json.load(open(paths["usage"], encoding="utf-8"))
                row.update({"direction_sha256": iv.get("direction_sha256"), "layer": iv.get("layer"), "coefficient": iv.get("coefficient"),
                            "random_seed": iv.get("random_seed"), "n_capped": usage.get("n_capped"), "n_llm_calls": usage.get("n_llm_calls"),
                            "n_errors": usage.get("n_errors", 0), "seconds": usage.get("seconds"), "mean_batch_size": usage.get("mean_batch_size")})
            except Exception as exc:                              # noqa: BLE001 -- recorded, not hidden
                row["score_error"] = f"{type(exc).__name__}: {str(exc)[:160]}"
            rows.append(row)
        if headline_results:
            for persona in MECH_PERSONAS:
                for arm in ("static", "memory"):
                    for sc in SCENARIOS:
                        for seed in SEEDS_ROLLOUT:
                            cell = {"persona": persona, "arm": arm, "scenario": sc, "seed": int(seed), "rep": 0, "setting": HEADLINE_SETTING}
                            p = stored_run(headline_results, HEADLINE_SUBDIR, HEADLINE_SETTING, mc, cell)
                            if not os.path.exists(p["csv"]):
                                continue
                            row = {"Manifest": "e9_4_stage1_headline_open", "Setting": "vllm_default", "Mode": "vllm", "Model": key,
                                   "Persona": persona, "Arm": arm, "Scenario": sc, "Seed": int(seed), "Decode_Replicate": 0, "score_error": ""}
                            try:
                                row.update(_score_row(p["csv"], persona))
                            except Exception as exc:                      # noqa: BLE001
                                row["score_error"] = f"{type(exc).__name__}: {str(exc)[:160]}"
                            rows.append(row)
    t = pd.DataFrame(rows)
    os.makedirs(out_dir, exist_ok=True)
    stem = "per_run_mech" if not anchor_key else f"per_run_mech_{slug(anchor_key)}"
    t.to_csv(os.path.join(out_dir, f"{stem}.csv"), index=False)
    _write_json(os.path.join(out_dir, f"{stem}.meta.json"),
                {"scoring_json_sha256": SP.SHA256, "n_runs_scored": int(len(t)),
                 "n_score_errors": int((t["score_error"] != "").sum()) if len(t) else 0,
                 "scored_vs_planned": scored_counts(t, planned),
                 "n_vllm_twins": int((t["Setting"] == "vllm_default").sum()) if len(t) else 0, "generated_utc": _utc()})
    print(f"scored {len(t)} runs into {stem}.csv" + (f"; {int((t['score_error'] != '').sum())} scoring errors" if len(t) else ""))
    return 0


def busy_hours(intervals: List[tuple]) -> float:
    """The length of the union of [start, end] intervals, in hours (the selection's cost construction)."""
    if not intervals:
        return 0.0
    iv = sorted((float(a), float(b)) for a, b in intervals if b > a)
    if not iv:
        return 0.0
    total, cur_a, cur_b = 0.0, iv[0][0], iv[0][1]
    for a, b in iv[1:]:
        if a <= cur_b:
            cur_b = max(cur_b, b)
        else:
            total += cur_b - cur_a; cur_a, cur_b = a, b
    total += cur_b - cur_a
    return total / 3600.0


def stage_cost(key: str, out_dir: str = MECH_DIR) -> dict:
    """GPU-hours per completed run from the mech ledger, read against the registered projection (P0)."""
    from tools.phase9 import e9_runner as R
    import calendar
    mc, _ = anchor(key)
    led = R.read_ledger(ledger_path(mc))
    ok = [r for r in led if r.get("status") == "ok" and r.get("utc") and r.get("seconds") is not None]

    def ts(s):
        return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))
    ivs = [(ts(r["utc"]) - float(r["seconds"]), ts(r["utc"])) for r in ok]
    hours = busy_hours(ivs)
    per_run = hours / len(ok) if ok else float("nan")
    rec = {"anchor": key, "n_runs_ok": len(ok), "n_ledger_rows": len(led), "busy_gpu_hours": hours, "gpu_hours_per_run": per_run,
           "vllm_gpu_hours_per_run": VLLM_GPU_H_PER_RUN[key], "projection_factor": PROJECTION_FACTOR,
           "projected_gpu_hours_per_run": projected_gpu_h_per_run(key),
           "measured_over_vllm": per_run / VLLM_GPU_H_PER_RUN[key] if ok else float("nan"),
           "measured_over_projection": per_run / projected_gpu_h_per_run(key) if ok else float("nan"),
           "mean_batch_size": float(np.mean([r.get("mean_batch_size") or 0 for r in ok])) if ok else float("nan"),
           "generated_utc": _utc()}
    _write_json(os.path.join(out_dir, f"cost_{slug(key)}.json"), rec)
    print(json.dumps(rec, indent=1))
    return rec


# ============================================================================================ CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["environment", "tokens", "known-answer", "extract", "select", "validate",
                                                       "register-directions", "run", "score", "cost"])
    ap.add_argument("--anchor", default="")
    ap.add_argument("--snapshot", default="")
    ap.add_argument("--results", default=RESULTS, help="the tree holding stage2_slice/ (stages extract, validate)")
    ap.add_argument("--headline-results", default="", help="the stage-1 tree holding stage1_open/ (stage score)")
    ap.add_argument("--manifest", default=os.path.join(E94, "manifest_mech_open.json"))
    ap.add_argument("--vllm-url", default=os.getenv("VLLM_BASE_URL", "http://127.0.0.1:8000/v1"))
    ap.add_argument("--served", default="")
    ap.add_argument("--data", default="")
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--max-runs", type=int, default=0)
    ap.add_argument("--probe-seed", type=int, default=None)
    a = ap.parse_args(argv)
    if a.stage == "environment":
        stage_environment(a.anchor, a.snapshot, device=a.device); return 0
    if a.stage == "tokens":
        return stage_tokens(a.anchor, a.snapshot, a.vllm_url, a.served or a.anchor.split("|")[0][len("vllm/"):])
    if a.stage == "known-answer":
        return stage_known_answer(a.snapshot, a.data or None, device=a.device)
    if a.stage == "extract":
        stage_extract(a.anchor, a.snapshot, a.results, batch=a.batch, device=a.device); return 0
    if a.stage == "select":
        stage_select(a.anchor, a.snapshot, batch=a.batch, device=a.device); return 0
    if a.stage == "validate":
        stage_validate(a.anchor, a.snapshot, a.results, batch=a.batch, device=a.device); return 0
    if a.stage == "register-directions":
        stage_register_directions(a.manifest, anchor_key=a.anchor or None); return 0
    if a.stage == "run":
        return stage_run(a.manifest, a.anchor, a.snapshot, workers=a.workers, batch=a.batch, device=a.device, max_runs=a.max_runs,
                         probe_seed=a.probe_seed)
    if a.stage == "score":
        return stage_score(a.manifest, a.headline_results or None, anchor_key=a.anchor or None)
    if a.stage == "cost":
        stage_cost(a.anchor); return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
