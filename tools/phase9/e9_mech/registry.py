"""E9 -- where a decoder's residual-stream writes live, per architecture.

Arditi et al.'s hooks sit on three module sets: every decoder block's INPUT (a forward pre-hook; block 0's input is
the embedding output, so with the two sets below every write to the residual stream is covered), and the two
sublayer WRITES of every block.  Which module performs the write differs by architecture, and getting it wrong
leaves a component of the direction in the stream:

* Llama, Phi-3, Mistral: the block adds `self_attn(...)` and `mlp(...)` straight onto the residual, so the writes
  are those modules' outputs (`post_attention_layernorm` is the pre-MLP norm there, a read, not a write).
* Gemma 2/3/4 and OLMo 2/3: the block adds `post_attention_layernorm(self_attn(...))` and
  `post_feedforward_layernorm(mlp(...))`.  Projecting the direction out of the sublayer output BEFORE that norm does
  not keep the write orthogonal to it (the norm's per-dimension weights put a component back), so the writes are the
  post-norms' outputs.  The rule: a block carrying `post_feedforward_layernorm` is of this kind.

`resolve` finds the modules by structure, not by class name, so a multimodal wrapper (Gemma 4's and Mistral 3's
`...ForConditionalGeneration`, whose text decoder is under `model.language_model`) resolves like a plain decoder, and
`final_norm` is what the runtime completeness check of the `environment` stage reads: under ablation of any unit
direction the final norm's input must be orthogonal to it, whatever the architecture does inside a block.  No torch:
a test resolves the registry on dummy object trees.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional

# tried in order; the first path that is a non-empty sequence of modules wins
BLOCK_PATHS = ("model.language_model.layers", "model.layers", "language_model.model.layers", "model.text_model.layers",
               "transformer.h", "layers")
FINAL_NORM_PATHS = ("model.language_model.norm", "model.norm", "language_model.model.norm", "model.text_model.norm",
                    "transformer.ln_f", "norm")
ATTN_NAMES = ("self_attn", "attn", "attention")
MLP_NAMES = ("mlp", "feed_forward", "ffn")
POST_NORM_ATTN, POST_NORM_MLP = "post_attention_layernorm", "post_feedforward_layernorm"
SUPPORTED = ("llama", "phi3", "gemma4", "gemma4_text", "olmo3", "mistral3")


@dataclass
class Resolved:
    model_type: str
    blocks_path: str
    blocks: List[Any]
    attn: List[Any]                 # the attention modules (reads of the stream)
    mlp: List[Any]                  # the MLP modules
    attn_write: List[Any]           # the modules whose OUTPUT is added to the residual stream after attention
    mlp_write: List[Any]            # ... and after the MLP
    write_kind: str                 # "sublayer" (Llama-style) or "post_norm" (Gemma / OLMo-style)
    final_norm: Optional[Any] = None
    final_norm_path: str = ""

    @property
    def n_layers(self) -> int:
        return len(self.blocks)


def _get(obj: Any, path: str) -> Any:
    for part in path.split("."):
        obj = getattr(obj, part)
    return obj


def model_type_of(model: Any) -> str:
    cfg = getattr(model, "config", None)
    tc = getattr(cfg, "text_config", None)
    mt = getattr(tc, "model_type", None) or getattr(cfg, "model_type", None) or "unknown"
    return str(mt)


def write_modules(block: Any):
    """(attention write, MLP write, kind) for one block, by the rule in the module docstring."""
    attn_name = next((a for a in ATTN_NAMES if hasattr(block, a)), None)
    mlp_name = next((m for m in MLP_NAMES if hasattr(block, m)), None)
    if attn_name is None or mlp_name is None:
        raise ValueError(f"a block carries no attention ({ATTN_NAMES}) or MLP ({MLP_NAMES}) child")
    if hasattr(block, POST_NORM_MLP) and hasattr(block, POST_NORM_ATTN):
        return getattr(block, POST_NORM_ATTN), getattr(block, POST_NORM_MLP), "post_norm"
    return getattr(block, attn_name), getattr(block, mlp_name), "sublayer"


def resolve(model: Any) -> Resolved:
    """The blocks, their attention / MLP children and their residual writes, or a ValueError naming what was not found."""
    tried = []
    for path in BLOCK_PATHS:
        try:
            blocks = _get(model, path)
            n = len(blocks)
        except (AttributeError, TypeError):
            tried.append(path)
            continue
        if n == 0:
            tried.append(path)
            continue
        blocks = [blocks[i] for i in range(n)]
        attn_name = next((a for a in ATTN_NAMES if hasattr(blocks[0], a)), None)
        mlp_name = next((m for m in MLP_NAMES if hasattr(blocks[0], m)), None)
        if attn_name is None or mlp_name is None:
            raise ValueError(f"blocks at {path!r} carry no attention ({ATTN_NAMES}) or MLP ({MLP_NAMES}) child")
        writes = [write_modules(b) for b in blocks]
        kinds = {w[2] for w in writes}
        if len(kinds) != 1:
            raise ValueError(f"blocks at {path!r} mix write kinds {sorted(kinds)}")
        final_norm, final_path = None, ""
        for fp in FINAL_NORM_PATHS:
            try:
                final_norm, final_path = _get(model, fp), fp
                break
            except AttributeError:
                continue
        return Resolved(model_type=model_type_of(model), blocks_path=path, blocks=blocks,
                        attn=[getattr(b, attn_name) for b in blocks], mlp=[getattr(b, mlp_name) for b in blocks],
                        attn_write=[w[0] for w in writes], mlp_write=[w[1] for w in writes], write_kind=kinds.pop(),
                        final_norm=final_norm, final_norm_path=final_path)
    raise ValueError(f"no decoder blocks found; tried {tried}")


def hidden_size_of(model: Any) -> Optional[int]:
    cfg = getattr(model, "config", None)
    tc = getattr(cfg, "text_config", None)
    hs = getattr(tc, "hidden_size", None) or getattr(cfg, "hidden_size", None)
    return int(hs) if hs else None
