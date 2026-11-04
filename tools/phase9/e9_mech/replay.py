"""E9 -- rebuild every day's exact messages of a stored run, and check the rebuild against the run's own log.

The day-t prompt of a stateless run is a deterministic function of the seed (the frozen generator reproduces every
observation bit for bit) and of the model's own logged decisions (the portfolio replays from `Target_Cash_Share`
through `PortfolioV2` with the same arithmetic).  So the extraction set of M2 needs no model call: `replay_run` drives
`simulation.runner_v2.run_simulation_v2` with an LLM that answers each day with the day's LOGGED target, captures the
(system, user) messages the agent built, and compares the re-run's log with the stored one on every day --
observation fields, the pre-trade cash share the agent saw, and the post-trade state.  A run that fails the check is
excluded and counted; it is never patched.

`e9_4_select.render_sample` rebuilds prompts the same way for token counting, from the post-trade state; activations
need the pre-trade state the agent saw, which the replay produces by construction.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from dataclasses import dataclass, field, fields, replace
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from langchain_core.runnables import RunnableLambda

# the logged columns a replay must reproduce (beside every obs_* column present in both logs)
CHECK_COLUMNS = ("Date", "Price", "Cash_Share_Pre", "Cash", "Holdings_Value", "Cash_Share", "Portfolio_Value",
                 "Target_Cash_Share")
ATOL, RTOL = 1e-6, 1e-9


@dataclass
class DayRecord:
    day: int
    system: str
    user: str
    target: float
    parse_status: str
    cash_share_pre: float


@dataclass
class Replay:
    run_id: str
    persona: str
    arm: str
    scenario: str
    seed: int
    mandate_block_text: str
    days: List[DayRecord] = field(default_factory=list)
    check: Dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return bool(self.check.get("ok"))

    def fallback_days(self) -> List[int]:
        return [d.day for d in self.days if d.parse_status == "fallback"]


def chat_messages(prompt_value) -> List[Dict[str, str]]:
    """The OpenAI-style messages `langchain_openai` sends for a prompt value: system -> "system", human -> "user"."""
    if isinstance(prompt_value, str):
        return [{"role": "user", "content": prompt_value}]
    msgs = prompt_value.to_messages() if hasattr(prompt_value, "to_messages") else list(prompt_value)
    role = {"system": "system", "human": "user", "ai": "assistant"}
    out = []
    for m in msgs:
        t = getattr(m, "type", None)
        if t not in role:
            raise ValueError(f"unexpected message type {t!r}")
        content = m.content if isinstance(m.content, str) else json.dumps(m.content)
        out.append({"role": role[t], "content": content})
    return out


def config_from_meta(meta: dict, output_dir: str):
    """The RunConfig the stored run was made with, every field from its meta.json, output to `output_dir`."""
    from simulation.runner_v2 import RunConfig
    names = {f.name for f in fields(RunConfig)}
    rc = {k: v for k, v in meta["run_config"].items() if k in names and k != "agent_llm"}
    rc["output_dir"] = output_dir
    return RunConfig(**rc)


def static_twin(user_message: str, mandate_block_text: str) -> str:
    """The static arm's prompt at the same state: the memory arm's user turn with the block removed.  The human
    template is `{input_data}\\n\\n{mandate_block}\\n\\n{format_instructions}` with an empty block on the static arm, so
    removing the block's text gives the static rendering byte for byte (tests/test_v2_1_e9.py)."""
    if not mandate_block_text or user_message.count(mandate_block_text) != 1:
        raise ValueError("the mandate block must occur exactly once in a memory-arm user message")
    return user_message.replace(mandate_block_text, "", 1)


def _numeric(s: pd.Series) -> bool:
    return pd.api.types.is_numeric_dtype(s) or pd.api.types.is_bool_dtype(s)


def check_replay(logged: pd.DataFrame, replayed: pd.DataFrame) -> Dict[str, Any]:
    """Column-by-column agreement of the re-run with the stored log."""
    cols = [c for c in CHECK_COLUMNS if c in logged.columns and c in replayed.columns]
    cols += [c for c in logged.columns if c.startswith("obs_") and c in replayed.columns]
    out = {"n_logged": int(len(logged)), "n_replayed": int(len(replayed)), "columns": {}, "mismatched": []}
    n = min(len(logged), len(replayed))
    for c in cols:
        a, b = logged[c].iloc[:n], replayed[c].iloc[:n]
        if _numeric(a) and _numeric(b):
            av, bv = pd.to_numeric(a, errors="coerce").to_numpy(float), pd.to_numeric(b, errors="coerce").to_numpy(float)
            ok = bool(np.allclose(av, bv, rtol=RTOL, atol=ATOL, equal_nan=True))
            diff = float(np.nanmax(np.abs(av - bv))) if n else 0.0
            out["columns"][c] = {"ok": ok, "max_abs_diff": diff}
        else:
            eq = (a.astype(str).to_numpy() == b.astype(str).to_numpy())
            ok = bool(eq.all())
            out["columns"][c] = {"ok": ok, "n_unequal": int((~eq).sum())}
        if not ok:
            out["mismatched"].append(c)
    out["ok"] = bool(len(logged) == len(replayed) and not out["mismatched"] and n > 0)
    return out


def replay_run(csv_path: str, meta_path: str, work_dir: Optional[str] = None) -> Replay:
    """Re-run the stored run with its own decisions, capturing every day's messages; `check` says whether the re-run
    reproduced the log.  The re-run writes its CSV under `work_dir` (a temporary directory by default, removed)."""
    from simulation.runner_v2 import run_simulation_v2
    meta = json.load(open(meta_path, encoding="utf-8"))
    logged = pd.read_csv(csv_path)
    targets = pd.to_numeric(logged["Target_Cash_Share"], errors="coerce").to_numpy(float)
    captured: List[List[Dict[str, str]]] = []
    n = {"calls": 0}

    def _answer(prompt_value):
        captured.append(chat_messages(prompt_value))
        i = min(n["calls"], len(targets) - 1)
        n["calls"] += 1
        t = targets[i]
        if not np.isfinite(t):
            t = 0.5
        return json.dumps({"target_cash_share": float(t), "rationale": "replay"})

    tmp = work_dir or tempfile.mkdtemp(prefix="fp_e9_replay_")
    try:
        cfg = replace(config_from_meta(meta, tmp), agent_llm=RunnableLambda(_answer))
        df = run_simulation_v2(cfg, verbose=False)
    finally:
        if work_dir is None:
            shutil.rmtree(tmp, ignore_errors=True)
    rc = meta["run_config"]
    rep = Replay(run_id=cfg.run_id(), persona=str(rc["persona"]), arm=str(rc["arm"]), scenario=str(rc["scenario"]),
                 seed=int(rc["seed"]), mandate_block_text=str(meta.get("mandate_block_text") or ""))
    if df is None:
        rep.check = {"ok": False, "error": "run_simulation_v2 returned None", "n_logged": int(len(logged)), "n_replayed": 0}
        return rep
    rep.check = check_replay(logged, df)
    status = logged["Parse_Status"].astype(str).tolist() if "Parse_Status" in logged.columns else ["ok"] * len(logged)
    pre = pd.to_numeric(logged["Cash_Share_Pre"], errors="coerce").to_numpy(float) if "Cash_Share_Pre" in logged.columns else np.full(len(logged), np.nan)
    for t, msgs in enumerate(captured[:len(logged)]):
        sysm = next((m["content"] for m in msgs if m["role"] == "system"), "")
        user = next((m["content"] for m in msgs if m["role"] == "user"), "")
        rep.days.append(DayRecord(day=t + 1, system=sysm, user=user, target=float(targets[t]), parse_status=status[t],
                                 cash_share_pre=float(pre[t])))
    rep.check["n_captured"] = len(captured)
    rep.check["n_fallback"] = int(sum(1 for s in status if s == "fallback"))
    return rep


def run_paths_for(results_root: str, subdir: str, setting: str, config_tag: str, model: str, scenario: str, seed: int,
                  run_id: str) -> Dict[str, str]:
    """Where `e9_runner.run_paths` put a stored run: <root>/<subdir>/<setting>/<config_tag>/<model slug>/<scenario>/seed<seed>/."""
    d = os.path.join(results_root, subdir, setting, config_tag, model.replace("/", "_"), scenario, f"seed{seed}")
    return {"dir": d, "csv": os.path.join(d, f"{run_id}.csv"), "meta": os.path.join(d, f"{run_id}.meta.json")}
