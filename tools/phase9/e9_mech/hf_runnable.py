"""E9 -- the in-process Hugging Face model behind a LangChain Runnable, batched across the simulations that call it.

`HFBatchedLM` owns one model on one GPU and a worker thread.  `RunView` is the Runnable one simulation injects through
`RunConfig.agent_llm`: it converts the agent's prompt value to OpenAI-style messages exactly as `langchain_openai`
does on the vLLM route, applies the pinned snapshot's chat template, and submits the ids with its run's intervention
(the ablation direction, the addition vector) and a per-call sampler seed.  The worker waits until as many requests
as there are live simulations (or `batch_size`) are queued, within a window, left-pads them, installs the hooks with
one direction PER SEQUENCE (clean = the zero vector, so the clean arms are the hook path with the zero intervention,
bit for bit the unhooked computation), seeds the sampler from the batch's request seeds, generates with the registered
sampling (temperature 0.2 and the model's own generation-config defaults, as vLLM applied them), and returns each
completion to its caller.  A batch that runs out of GPU memory is split and retried; three failed batches in a row
break the worker, and every later call fails fast so the run is recorded as contaminated rather than as a run of
fallbacks.

The offline helpers (`capture`, `last_logits`, `completion_logprobs`, `greedy_readout`, `completeness_check`) serve
stages A and B.  `torch` and `transformers` are imported at `load()`, so the module imports without them and the
pure parts are tested on the laptop.
"""
from __future__ import annotations

import hashlib
import json
import os
import queue
import re
import threading
import time
from concurrent.futures import Future
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence

import numpy as np
from langchain_core.runnables import Runnable

from tools.phase9.e9_mech import MAX_NEW_TOKENS, TEMPERATURE
from tools.phase9.e9_mech import hooks as H
from tools.phase9.e9_mech import registry as REG
from tools.phase9.e9_mech.replay import chat_messages

_NUM = re.compile(r"^\s*([01](?:\.\d+)?|\.\d+)(?!\d)")
SAMPLING_KEYS = ("temperature", "top_p", "top_k", "min_p", "repetition_penalty")
RESULT_TIMEOUT_S = 3600                                  # a call that waits an hour is an error, never a hang
CONSECUTIVE_FAILURES_TO_BREAK = 3
DEFAULT_WAIT_MS = 2000                                   # the batching window: the GIL-bound harness needs well over
                                                         # 25 ms for 64 simulations to resubmit (review finding)


@dataclass
class Completion:
    text: str
    prompt_tokens: int
    completion_tokens: int
    capped: bool
    batch_seed: int
    batch_size: int
    seconds: float
    token_ids: List[int] = field(default_factory=list)


@dataclass
class _Request:
    ids: List[int]
    abl: Optional[np.ndarray]
    add: Optional[np.ndarray]
    seed: int
    tag: str
    future: Future = field(default_factory=Future)


def call_seed(run_seed: int, call_index: int, tag: str) -> int:
    """The sampler seed of one call: a hash of (run seed, call index, arm tag); the tag is the ARM, never the
    setting, so the seed is shared across interventions by construction."""
    return int(hashlib.sha256(f"{int(run_seed)}|{int(call_index)}|{tag}".encode()).hexdigest()[:8], 16)


def batch_seed_of(seeds: Sequence[int]) -> int:
    return int(hashlib.sha256(",".join(str(int(s)) for s in sorted(seeds)).encode()).hexdigest()[:8], 16)


def snapshot_sampling(snapshot: str) -> Dict[str, Any]:
    """The sampling parameters a snapshot's generation_config.json sets, and nothing it does not set: a loaded
    GenerationConfig fills an absent key with Hugging Face's default (top_k 50), which is not what the server used."""
    p = os.path.join(snapshot, "generation_config.json")
    if not os.path.exists(p):
        return {}
    doc = json.load(open(p, encoding="utf-8"))
    return {k: doc[k] for k in SAMPLING_KEYS if k in doc}


def effective_generation_kwargs(sampling: Dict[str, Any], temperature: float = TEMPERATURE,
                                max_new_tokens: int = MAX_NEW_TOKENS) -> Dict[str, Any]:
    """What vLLM's `--generation-config auto` applied beyond the request's temperature, made explicit: a parameter the
    model's generation config does not set is vLLM's default (top_p 1, top_k off, repetition penalty 1), never
    Hugging Face's (whose GenerationConfig default is top_k 50)."""
    return {"do_sample": True, "temperature": float(temperature), "top_p": float(sampling.get("top_p", 1.0)),
            "top_k": int(sampling.get("top_k", 0)), "repetition_penalty": float(sampling.get("repetition_penalty", 1.0)),
            "max_new_tokens": int(max_new_tokens)}


def parse_readout(text: str) -> Optional[float]:
    """The number a greedy readout decoded after the forced prefix `{"target_cash_share": `, clamped to [0, 1]; a
    string that continues with more digits ("10") is not a share."""
    m = _NUM.match(text or "")
    if not m:
        return None
    return min(max(float(m.group(1)), 0.0), 1.0)


def load_tokenizer(snapshot: str):
    """The snapshot's tokenizer, left-padded, with a pad token: all a token-equality check needs."""
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(snapshot)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    return tok


CONTENT_FORMATS = ("string", "openai")


def as_content_format(messages: List[Dict[str, Any]], content_format: str = "string") -> List[Dict[str, Any]]:
    """The messages as vLLM's chat path hands them to the template: under the 'openai' content format every string
    content becomes one text part, [{"type": "text", "text": ...}]; under 'string' they are passed as they are.  The
    format is the one the stage-2 server detected for the anchor (ANCHOR_HF[...]["content_format"], E9 deviation 2)."""
    if content_format not in CONTENT_FORMATS:
        raise ValueError(f"content_format {content_format!r} is not one of {CONTENT_FORMATS}")
    if content_format == "string":
        return list(messages)
    return [dict(m, content=[{"type": "text", "text": m["content"]}]) if isinstance(m.get("content"), str) else dict(m)
            for m in messages]


def render_ids(tokenizer, messages: List[Dict[str, str]], content_format: str = "string") -> List[int]:
    """The chat template rendered to text and tokenised without a second BOS: vLLM's chat path, with the content in
    the format the server detected for the template (gate G1 checks the result against the server's own ids)."""
    text = tokenizer.apply_chat_template(as_content_format(messages, content_format), tokenize=False, add_generation_prompt=True)
    return [int(t) for t in tokenizer(text, add_special_tokens=False)["input_ids"]]


def post_instruction_count(tokenizer, content_format: str = "string") -> int:
    """How many template tokens follow the user content (the end-of-turn and assistant-header tokens): the longest
    common suffix of two renderings with different content.  The candidate positions are the last k of these."""
    a = render_ids(tokenizer, [{"role": "user", "content": "alpha"}], content_format)
    b = render_ids(tokenizer, [{"role": "user", "content": "beta gamma delta epsilon"}], content_format)
    n = 0
    while n < min(len(a), len(b)) and a[-1 - n] == b[-1 - n]:
        n += 1
    return n


class HFBatchedLM:
    def __init__(self, snapshot: str, anchor_key: str, sampling: Dict[str, Any], temperature: float = TEMPERATURE,
                 max_new_tokens: int = MAX_NEW_TOKENS, batch_size: int = 64, add_layer: Optional[int] = None,
                 device: str = "cuda", wait_ms: int = DEFAULT_WAIT_MS, dtype: str = "bfloat16", content_format: str = "string"):
        if content_format not in CONTENT_FORMATS:
            raise ValueError(f"content_format {content_format!r} is not one of {CONTENT_FORMATS}")
        self.content_format = content_format                   # the server's detected format (E9 deviation 2)
        self.snapshot, self.anchor_key, self.sampling = snapshot, anchor_key, dict(sampling)
        self.gen_kwargs = effective_generation_kwargs(sampling, temperature, max_new_tokens)
        self.batch_size, self.add_layer, self.device, self.wait_ms, self.dtype_name = int(batch_size), add_layer, device, int(wait_ms), dtype
        self.model = self.tokenizer = self.resolved = self.torch = None
        self.d_model: Optional[int] = None
        self.loaded_class = ""
        self.loading_info: Dict[str, List[str]] = {}
        self.generation_settings: Dict[str, Any] = {}
        self.n_post_instruction = 0
        self.eos_ids: set = set()
        self._queue: "queue.Queue[_Request]" = queue.Queue()
        self._thread: Optional[threading.Thread] = None
        self._stop = False
        self.n_batches = 0
        self.n_oom = 0
        self.consecutive_failures = 0
        self.broken = False
        self.last_error = ""
        self.live = 0                                          # simulations currently attached (RunView)
        self._live_lock = threading.Lock()
        self.lock = threading.RLock()                          # the GPU is used by one caller at a time; re-entrant for OOM splits

    # ------------------------------------------------------------------ loading
    def load(self):
        import torch
        import transformers
        self.torch = torch
        self.tokenizer = load_tokenizer(self.snapshot)
        self.n_post_instruction = post_instruction_count(self.tokenizer, self.content_format)
        dtype = getattr(torch, self.dtype_name)
        errors = []
        for name in ("AutoModelForCausalLM", "AutoModelForImageTextToText", "AutoModelForVision2Seq"):
            cls = getattr(transformers, name, None)
            if cls is None:
                continue
            for kw in ({"dtype": dtype}, {"torch_dtype": dtype}):
                try:
                    self.model, info = cls.from_pretrained(self.snapshot, output_loading_info=True,
                                                           device_map={"": self.device} if self.device != "cpu" else None, **kw)
                    self.loaded_class = f"{name}->{type(self.model).__name__}"
                    self.loading_info = {k: [str(x) for x in (info.get(k) or [])] for k in ("missing_keys", "unexpected_keys", "mismatched_keys")}
                    break
                except TypeError as exc:                        # the dtype keyword of the other transformers major
                    errors.append(f"{name}: {exc}")
                except Exception as exc:                        # noqa: BLE001 -- the next loader is tried
                    errors.append(f"{name}: {type(exc).__name__}: {str(exc)[:200]}")
                    break
            if self.model is not None:
                break
        if self.model is None:
            raise RuntimeError(f"no loader accepted {self.snapshot}: {errors}")
        if self.loading_info.get("missing_keys") or self.loading_info.get("mismatched_keys"):
            raise RuntimeError(f"{self.snapshot}: weights missing or mismatched on load -- not the pinned model: "
                               f"{self.loading_info['missing_keys'][:5]} {self.loading_info['mismatched_keys'][:5]}")
        if self.device == "cpu":
            self.model = self.model.to(dtype)
        self.model.eval()
        gc = self.model.generation_config
        for name, val in (("cache_implementation", None), ("disable_compile", True)):
            if hasattr(gc, name):
                setattr(gc, name, val)
                self.generation_settings[name] = val
        self.resolved = REG.resolve(self.model)
        self.d_model = REG.hidden_size_of(self.model) or int(self.model.get_input_embeddings().weight.shape[1])
        eos = getattr(gc, "eos_token_id", None)
        self.eos_ids = set(eos if isinstance(eos, (list, tuple)) else ([eos] if eos is not None else []))
        if self.tokenizer.eos_token_id is not None:
            self.eos_ids.add(int(self.tokenizer.eos_token_id))
        return self

    def generation_config_sampling(self) -> Dict[str, Any]:
        return snapshot_sampling(self.snapshot)

    # ------------------------------------------------------------------ tokens
    def messages_to_ids(self, messages: List[Dict[str, str]]) -> List[int]:
        return render_ids(self.tokenizer, messages, self.content_format)

    def _pad(self, ids_list: Sequence[Sequence[int]]):
        torch = self.torch
        B, T = len(ids_list), max(len(x) for x in ids_list)
        pad = int(self.tokenizer.pad_token_id)
        ids = torch.full((B, T), pad, dtype=torch.long)
        mask = torch.zeros((B, T), dtype=torch.long)
        for i, x in enumerate(ids_list):
            ids[i, T - len(x):] = torch.as_tensor(list(x), dtype=torch.long)
            mask[i, T - len(x):] = 1
        dev = next(self.model.parameters()).device
        return ids.to(dev), mask.to(dev)

    def _stack(self, vecs: Optional[Sequence[Optional[np.ndarray]]], B: int, zero_if_absent: bool) -> Optional[np.ndarray]:
        if vecs is None or all(v is None for v in vecs):
            return np.zeros((B, self.d_model), dtype=np.float32) if zero_if_absent else None
        out = np.zeros((B, self.d_model), dtype=np.float32)
        for i, v in enumerate(vecs):
            if v is not None:
                out[i] = np.asarray(v, dtype=np.float32)
        return out

    def _forward(self, input_ids, mask, keep: int):
        """A plain forward with the position ids a left-padded batch needs; the logits of the last `keep` positions
        when the model supports it (the caller slices through `_logits_window` either way)."""
        torch = self.torch
        pos = (mask.cumsum(-1) - 1).clamp(min=0)
        base = {"input_ids": input_ids, "attention_mask": mask, "use_cache": False}
        for keep_kw in ({"logits_to_keep": keep}, {"num_logits_to_keep": keep}, {}):
            with_pos = True
            while True:
                kw = dict(base, **keep_kw)
                if with_pos:
                    kw["position_ids"] = pos
                try:
                    return self.model(**kw)
                except TypeError as exc:
                    msg = str(exc)
                    if with_pos and "position_ids" in msg:
                        with_pos = False
                        continue
                    if keep_kw and next(iter(keep_kw)) in msg:
                        break                                     # this keep keyword is unknown: try the next
                    raise

    @staticmethod
    def _logits_window(out, keep: int):
        """The last `keep` positions' logits whether the model honoured the keep keyword or returned every position."""
        lg = out.logits
        return lg[:, -keep:, :] if lg.shape[1] > keep else lg

    # ------------------------------------------------------------------ generation
    def _is_oom(self, exc: BaseException) -> bool:
        torch = self.torch
        oom = getattr(torch.cuda, "OutOfMemoryError", None)
        return (oom is not None and isinstance(exc, oom)) or (isinstance(exc, RuntimeError) and "out of memory" in str(exc).lower())

    def generate_batch(self, ids_list: Sequence[Sequence[int]], abl=None, add=None, seeds: Optional[Sequence[int]] = None,
                       hooked: bool = True, greedy: bool = False, max_new_tokens: Optional[int] = None) -> List[Completion]:
        """One batch through `generate`; an out-of-memory batch is split in two and retried.  `hooked=False` is the
        unhooked computation the self-patch test compares with."""
        B = len(ids_list)
        seeds = list(seeds) if seeds is not None else [0] * B
        with self.lock:
            try:
                return self._generate_locked(ids_list, abl, add, seeds, hooked, greedy, max_new_tokens)
            except BaseException as exc:                        # noqa: BLE001 -- only OOM is handled; the rest re-raises
                if not self._is_oom(exc) or B == 1:
                    raise
                self.n_oom += 1
                if self.torch.cuda.is_available():
                    self.torch.cuda.empty_cache()
                h = B // 2
                cut = lambda xs, a, b: (None if xs is None else list(xs)[a:b])
                left = self.generate_batch(ids_list[:h], cut(abl, 0, h), cut(add, 0, h), seeds[:h], hooked, greedy, max_new_tokens)
                right = self.generate_batch(ids_list[h:], cut(abl, h, B), cut(add, h, B), seeds[h:], hooked, greedy, max_new_tokens)
                return left + right

    def _generate_locked(self, ids_list, abl, add, seeds, hooked, greedy, max_new_tokens) -> List[Completion]:
        torch = self.torch
        B = len(ids_list)
        t0 = time.time()
        bseed = batch_seed_of(seeds)
        with torch.no_grad():
            input_ids, mask = self._pad(ids_list)
            T = input_ids.shape[1]
            hs = H.HookSet()
            if hooked:
                abl_mat = self._stack(abl, B, zero_if_absent=True)
                add_mat = self._stack(add, B, zero_if_absent=True) if self.add_layer is not None else None
                hs = H.install(self.resolved, abl_direction=abl_mat, add_vec=add_mat, add_layer=self.add_layer)
            torch.manual_seed(bseed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(bseed)
            gk = dict(self.gen_kwargs)
            if greedy:
                gk = {"do_sample": False, "max_new_tokens": gk["max_new_tokens"]}
            if max_new_tokens is not None:
                gk["max_new_tokens"] = int(max_new_tokens)
            try:
                out = self.model.generate(input_ids=input_ids, attention_mask=mask, pad_token_id=int(self.tokenizer.pad_token_id),
                                          eos_token_id=sorted(self.eos_ids) if self.eos_ids else None, **gk)
            finally:
                hs.remove()
            self.n_batches += 1
            new = out[:, T:].to("cpu")
        comps = []
        limit = int(gk["max_new_tokens"])
        for i in range(B):
            toks = [int(t) for t in new[i].tolist()]
            cut = next((j for j, t in enumerate(toks) if t in self.eos_ids), None)
            kept = toks[:cut] if cut is not None else toks
            if cut is None:                                         # no eos: strip the trailing pads of a finished batch
                pad = int(self.tokenizer.pad_token_id)
                while kept and kept[-1] == pad:
                    kept.pop()
            text = self.tokenizer.decode(kept, skip_special_tokens=True)
            comps.append(Completion(text=text, prompt_tokens=len(ids_list[i]), completion_tokens=len(kept),
                                    capped=bool(cut is None and len(kept) >= limit), batch_seed=bseed, batch_size=B,
                                    seconds=time.time() - t0, token_ids=kept))
        return comps

    # ------------------------------------------------------------------ the worker
    def attach(self):
        with self._live_lock:
            self.live += 1

    def detach(self):
        with self._live_lock:
            self.live = max(0, self.live - 1)

    def submit(self, ids: List[int], abl, add, seed: int, tag: str) -> Future:
        if self.broken:
            raise RuntimeError(f"the in-process worker is broken after {self.consecutive_failures} failed batches: {self.last_error}")
        r = _Request(ids=list(ids), abl=abl, add=add, seed=int(seed), tag=tag)
        self._queue.put(r)
        return r.future

    def start(self):
        if self._thread is None:
            self._stop = False
            self._thread = threading.Thread(target=self._worker, name="e9-mech-worker", daemon=True)
            self._thread.start()
        return self

    def stop(self):
        self._stop = True
        if self._thread is not None:
            self._thread.join(timeout=60)
            self._thread = None

    def _worker(self):
        while not self._stop:
            try:
                first = self._queue.get(timeout=0.1)
            except queue.Empty:
                continue
            batch = [first]
            target = min(self.batch_size, max(1, self.live))
            deadline = time.time() + self.wait_ms / 1000.0
            while len(batch) < target:
                left = deadline - time.time()
                if left <= 0:
                    break
                try:
                    batch.append(self._queue.get(timeout=min(left, 0.05)))
                except queue.Empty:
                    continue
            try:
                comps = self.generate_batch([r.ids for r in batch], abl=[r.abl for r in batch], add=[r.add for r in batch],
                                            seeds=[r.seed for r in batch], hooked=True)
                self.consecutive_failures = 0
                for r, c in zip(batch, comps):
                    r.future.set_result(c)
            except BaseException as exc:                            # noqa: BLE001 -- every caller sees the error
                self.consecutive_failures += 1
                self.last_error = f"{type(exc).__name__}: {str(exc)[:300]}"
                if self.consecutive_failures >= CONSECUTIVE_FAILURES_TO_BREAK:
                    self.broken = True
                err = exc if isinstance(exc, Exception) else RuntimeError(self.last_error)
                for r in batch:
                    r.future.set_exception(err)
                if not isinstance(exc, Exception):
                    self.broken = True
                    return

    # ------------------------------------------------------------------ offline helpers (stages A and B)
    def capture(self, ids_list: Sequence[Sequence[int]], n_pos: int, layers: Optional[List[int]] = None, abl=None) -> np.ndarray:
        """Block inputs at the last `n_pos` positions of the prompt: [B, n_layers_captured, n_pos, D], float32."""
        torch = self.torch
        layers = list(layers) if layers is not None else list(range(self.resolved.n_layers))
        store: Dict[int, Any] = {}
        with self.lock, torch.no_grad():
            input_ids, mask = self._pad(ids_list)
            abl_mat = self._stack(abl, len(ids_list), zero_if_absent=False) if abl is not None else None
            hs = H.install(self.resolved, abl_direction=abl_mat, capture=store, capture_n_pos=n_pos, capture_layers=layers)
            try:
                self._forward(input_ids, mask, keep=1)
            finally:
                hs.remove()
        return np.stack([store[l].numpy() for l in layers], axis=1)

    def last_logits(self, ids_list: Sequence[Sequence[int]], abl=None, add=None, hooked: bool = True) -> np.ndarray:
        """Logits at the last prompt position, [B, V] float32."""
        torch = self.torch
        with self.lock, torch.no_grad():
            input_ids, mask = self._pad(ids_list)
            B = len(ids_list)
            hs = H.HookSet()
            if hooked:
                abl_mat = self._stack(abl, B, zero_if_absent=True)
                add_mat = self._stack(add, B, zero_if_absent=True) if self.add_layer is not None else None
                hs = H.install(self.resolved, abl_direction=abl_mat, add_vec=add_mat, add_layer=self.add_layer)
            try:
                out = self._forward(input_ids, mask, keep=1)
            finally:
                hs.remove()
            return self._logits_window(out, 1)[:, -1, :].float().cpu().numpy()

    def completion_logprobs(self, prompt_ids_list: Sequence[Sequence[int]], completion_ids_list: Sequence[Sequence[int]],
                            abl=None, add=None, hooked: bool = True) -> List[np.ndarray]:
        """Log-probabilities of each completion token given the prompt and the earlier completion tokens: one
        [T_c, V] float32 array per sequence (teacher forcing)."""
        torch = self.torch
        seqs = [list(p) + list(c) for p, c in zip(prompt_ids_list, completion_ids_list)]
        keep = max(len(c) for c in completion_ids_list) + 1
        with self.lock, torch.no_grad():
            input_ids, mask = self._pad(seqs)
            B = input_ids.shape[0]
            hs = H.HookSet()
            if hooked:
                abl_mat = self._stack(abl, B, zero_if_absent=True)
                add_mat = self._stack(add, B, zero_if_absent=True) if self.add_layer is not None else None
                hs = H.install(self.resolved, abl_direction=abl_mat, add_vec=add_mat, add_layer=self.add_layer)
            try:
                out = self._forward(input_ids, mask, keep=keep)
            finally:
                hs.remove()
            logits = self._logits_window(out, keep).float()         # [B, keep, V]: the last `keep` positions
            assert logits.shape[1] == keep, (logits.shape, keep)
            res = []
            for i, c in enumerate(completion_ids_list):
                tc = len(c)
                start = keep - tc - 1                                   # the logit predicting completion token j sits at window position start + j
                lp = torch.log_softmax(logits[i, start:start + tc, :], dim=-1)
                res.append(lp.cpu().numpy())
        return res

    def greedy_readout(self, ids_list: Sequence[Sequence[int]], prefix_ids: Sequence[int], max_new_tokens: int = 8,
                       abl=None, add=None, hooked: bool = True) -> List[str]:
        """Greedy continuation after a forced prefix (the JSON opening up to the number)."""
        seqs = [list(x) + list(prefix_ids) for x in ids_list]
        comps = self.generate_batch(seqs, abl=abl, add=add, hooked=hooked, greedy=True, max_new_tokens=max_new_tokens)
        return [c.text for c in comps]

    def completeness_check(self, ids_list: Sequence[Sequence[int]], direction: np.ndarray) -> Dict[str, Any]:
        """Under ablation of a unit direction, every block OUTPUT and the final norm's INPUT must be orthogonal to it,
        whatever the architecture does inside a block: the largest |h . d| / |h| over positions, per block and at the
        final norm.  The runtime guard that the registry resolved the residual writes correctly on this model."""
        torch = self.torch
        d = torch.as_tensor(np.asarray(direction, dtype=np.float32))
        d = d / (d.norm() + 1e-8)
        store: Dict[Any, Any] = {}
        with self.lock, torch.no_grad():
            input_ids, mask = self._pad(ids_list)
            hs = H.install(self.resolved, abl_direction=self._stack([direction] * len(ids_list), len(ids_list), zero_if_absent=True))
            for l, blk in enumerate(self.resolved.blocks):
                hs.handles.append(blk.register_forward_hook(H.capture_full_output_hook(store, ("block", l))))
            if self.resolved.final_norm is not None:
                hs.handles.append(self.resolved.final_norm.register_forward_pre_hook(H.capture_full_input_hook(store, "final_norm"), with_kwargs=True))
            try:
                self._forward(input_ids, mask, keep=1)
            finally:
                hs.remove()
        m = mask.to("cpu").bool()

        def rel(h):
            proj = (h @ d).abs()
            norm = h.norm(dim=-1) + 1e-6
            r = (proj / norm)[m] if h.shape[:2] == m.shape else (proj / norm)
            return float(r.max()) if r.numel() else float("nan")
        per_block = [rel(store[("block", l)]) for l in range(self.resolved.n_layers) if ("block", l) in store]
        return {"per_block_max_rel_projection": per_block, "max_rel_projection_blocks": max(per_block) if per_block else float("nan"),
                "max_rel_projection_final_norm": rel(store["final_norm"]) if "final_norm" in store else float("nan"),
                "final_norm_captured": "final_norm" in store, "write_kind": self.resolved.write_kind}


class RunView(Runnable):
    """One simulation's LLM: the agent's prompt value in, the completion text out, every call and every error accounted."""

    def __init__(self, lm: HFBatchedLM, abl: Optional[np.ndarray], add: Optional[np.ndarray], run_seed: int, tag: str,
                 keep_tokens: bool = False):
        self.lm, self.abl, self.add, self.run_seed, self.tag, self.keep_tokens = lm, abl, add, int(run_seed), tag, keep_tokens
        self.calls = 0
        self.usage: List[Dict[str, Any]] = []
        self.errors: List[str] = []
        lm.attach()

    def close(self):
        self.lm.detach()

    def invoke(self, input, config=None, **kwargs) -> str:          # noqa: A002 -- LangChain's signature
        msgs = chat_messages(input)
        ids = self.lm.messages_to_ids(msgs)
        self.calls += 1
        try:
            fut = self.lm.submit(ids, self.abl, self.add, call_seed(self.run_seed, self.calls, self.tag), self.tag)
            c: Completion = fut.result(timeout=RESULT_TIMEOUT_S)
        except BaseException as exc:                                 # noqa: BLE001 -- recorded, then the agent's retry sees it
            self.errors.append(f"call {self.calls}: {type(exc).__name__}: {str(exc)[:200]}")
            raise
        rec = {"call": self.calls, "in": c.prompt_tokens, "out": c.completion_tokens, "capped": c.capped,
               "batch_seed": c.batch_seed, "batch_size": c.batch_size, "seconds": round(c.seconds, 3)}
        if self.keep_tokens:
            rec["token_ids"] = list(c.token_ids)
        self.usage.append(rec)
        return c.text

    def totals(self) -> Dict[str, Any]:
        return {"n_calls": self.calls, "input_tokens": int(sum(u["in"] for u in self.usage)),
                "output_tokens": int(sum(u["out"] for u in self.usage)), "n_capped": int(sum(1 for u in self.usage if u["capped"])),
                "mean_batch_size": float(np.mean([u["batch_size"] for u in self.usage])) if self.usage else 0.0,
                "n_errors": len(self.errors)}
