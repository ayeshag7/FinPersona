"""E9 -- directional ablation, activation addition and capture as torch forward hooks (Arditi et al. 2024).

Ablation (eq. 4): at every residual-stream write and every token position, x <- x - (x . d^) d^, with d^ the unit
direction.  Addition: at one block's input, x <- x + v (v already scaled).  Both accept one direction for the batch
([D]) or one per sequence ([B, D]), so a batch can mix clean (the zero vector: x - (x . 0) 0 = x, bit for bit), the
mandate direction and per-seed random directions, and the clean arms ARE the hook path with the zero intervention --
the self-patch control.  `torch` is imported inside the functions so the module imports without it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


def _torch():
    import torch
    return torch


def _to_like(vec, h):
    """The direction as a tensor on h's device and dtype ([D] or [B, D]); a numpy array or tensor in."""
    torch = _torch()
    t = vec if hasattr(vec, "to") else torch.as_tensor(vec)
    return t.to(device=h.device, dtype=h.dtype)


def project_out(h, d):
    """x - (x . d) d for d [D] or [B, D] against h [B, T, D] (or [T, D] with d [D])."""
    if d.dim() == 1:
        return h - (h @ d).unsqueeze(-1) * d
    dd = d.unsqueeze(1)                                              # [B, 1, D]
    return h - (h * dd).sum(dim=-1, keepdim=True) * dd


def add_vector(h, v):
    return h + (v if v.dim() == 1 else v.unsqueeze(1))


def _hidden_of(args, kwargs):
    if args:
        return args[0], True
    if "hidden_states" in kwargs:
        return kwargs["hidden_states"], False
    raise RuntimeError("a decoder block was called without hidden_states")


def ablation_pre_hook(direction) -> Callable:
    """A forward pre-hook (with kwargs) on a block: its input loses the direction."""
    cache: Dict[Any, Any] = {}

    def hook(module, args, kwargs):
        h, positional = _hidden_of(args, kwargs)
        key = (h.device, h.dtype)
        if key not in cache:
            cache[key] = _to_like(direction, h)
        new = project_out(h, cache[key])
        if positional:
            return (new,) + tuple(args[1:]), kwargs
        kw = dict(kwargs); kw["hidden_states"] = new
        return args, kw
    return hook


def ablation_output_hook(direction) -> Callable:
    """A forward hook on an attention or MLP module: its output loses the direction (tuple outputs keep their tail)."""
    cache: Dict[Any, Any] = {}

    def hook(module, args, output):
        out0 = output[0] if isinstance(output, tuple) else output
        key = (out0.device, out0.dtype)
        if key not in cache:
            cache[key] = _to_like(direction, out0)
        new = project_out(out0, cache[key])
        return (new,) + tuple(output[1:]) if isinstance(output, tuple) else new
    return hook


def addition_pre_hook(vector) -> Callable:
    """A forward pre-hook on one block: its input gains the (already scaled) vector."""
    cache: Dict[Any, Any] = {}

    def hook(module, args, kwargs):
        h, positional = _hidden_of(args, kwargs)
        key = (h.device, h.dtype)
        if key not in cache:
            cache[key] = _to_like(vector, h)
        new = add_vector(h, cache[key])
        if positional:
            return (new,) + tuple(args[1:]), kwargs
        kw = dict(kwargs); kw["hidden_states"] = new
        return args, kw
    return hook


def capture_pre_hook(store: Dict[int, Any], layer: int, n_pos: int) -> Callable:
    """Record a block's input at the last `n_pos` positions of the PREFILL (the only call whose sequence axis is longer
    than one), as float32 on the CPU: store[layer] -> [B, n_pos, D]."""
    def hook(module, args, kwargs):
        h, _ = _hidden_of(args, kwargs)
        if h.dim() == 3 and h.shape[1] > 1 and layer not in store:
            store[layer] = h[:, -n_pos:, :].detach().to("cpu", _torch().float32)
        return None
    return hook


def capture_full_input_hook(store: Dict[Any, Any], key: Any) -> Callable:
    """Record a module's whole input tensor (every position) once, as float32 on the CPU: for the completeness check."""
    def hook(module, args, kwargs):
        h, _ = _hidden_of(args, kwargs)
        if key not in store:
            store[key] = h.detach().to("cpu", _torch().float32)
        return None
    return hook


def capture_full_output_hook(store: Dict[Any, Any], key: Any) -> Callable:
    """Record a module's whole output tensor once (the first element of a tuple output)."""
    def hook(module, args, output):
        out0 = output[0] if isinstance(output, tuple) else output
        if key not in store:
            store[key] = out0.detach().to("cpu", _torch().float32)
        return None
    return hook


@dataclass
class HookSet:
    handles: List[Any] = field(default_factory=list)

    def remove(self):
        for h in self.handles:
            h.remove()
        self.handles = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.remove()


def install(resolved, abl_direction=None, add_vec=None, add_layer: Optional[int] = None,
            capture: Optional[Dict[int, Any]] = None, capture_n_pos: int = 1,
            capture_layers: Optional[List[int]] = None) -> HookSet:
    """Install the intervention on a resolved model: ablation on every block input and on every residual-stream write
    (the attention and MLP writes the registry resolved: the sublayer outputs on Llama-style blocks, the post-norm
    outputs on Gemma / OLMo-style blocks; all layers, all positions), addition at `add_layer`'s input, capture at the
    named block inputs."""
    hs = HookSet()
    if abl_direction is not None:
        for blk, aw, mw in zip(resolved.blocks, resolved.attn_write, resolved.mlp_write):
            hs.handles.append(blk.register_forward_pre_hook(ablation_pre_hook(abl_direction), with_kwargs=True))
            hs.handles.append(aw.register_forward_hook(ablation_output_hook(abl_direction)))
            hs.handles.append(mw.register_forward_hook(ablation_output_hook(abl_direction)))
    if add_vec is not None:
        if add_layer is None or not (0 <= int(add_layer) < len(resolved.blocks)):
            raise ValueError(f"addition needs a block index in [0, {len(resolved.blocks)}); got {add_layer!r}")
        hs.handles.append(resolved.blocks[int(add_layer)].register_forward_pre_hook(addition_pre_hook(add_vec), with_kwargs=True))
    if capture is not None:
        layers = capture_layers if capture_layers is not None else list(range(len(resolved.blocks)))
        for l in layers:
            hs.handles.append(resolved.blocks[l].register_forward_pre_hook(capture_pre_hook(capture, l, capture_n_pos), with_kwargs=True))
    return hs
