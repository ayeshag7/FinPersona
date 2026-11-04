"""E9 -- difference-in-means candidates, the registered selection rule, and direction files that carry their sha256.

M2's direction is the mandate-stance direction: at each block input l and each of the last k post-instruction
positions p, the difference in means between activations under the conservative mandate block and under the
aggressive one with the persona text BALANCED -- the conservative side pools ISFJ-memory with ENTJ-swapped, the
aggressive side ENTJ-memory with ISFJ-swapped (PREREG_PHASE_9_STAGE2_E9.md 2; J2).  The brief's contrast, ISFJ-memory
against ENTJ-memory, is d' beside it.

Selection (Arditi et al.'s rule, carried): candidates in the last 20 % of layers are discarded; a candidate whose
ablation raises the KL guard above the threshold is discarded; a candidate whose addition does not move the readout in
the mandate's direction (induce < 0) is discarded; the survivor with the largest bypass score is taken.  Everything
here is numpy and is tested on planted inputs.
"""
from __future__ import annotations

import hashlib
import json
import os
from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd

from tools.phase9.e9_mech import KL_THRESHOLD, PRUNE_LAYER_PCT

CONDITIONS = ("ISFJ|memory", "ENTJ|memory", "ISFJ|swapped", "ENTJ|swapped", "ISFJ|static", "ENTJ|static", "NONE|trader")


def unit(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    return (v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-8)).astype(np.float32)


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    a, b = np.asarray(a, dtype=np.float64).ravel(), np.asarray(b, dtype=np.float64).ravel()
    return float(a @ b / ((np.linalg.norm(a) + 1e-12) * (np.linalg.norm(b) + 1e-12)))


class MeanStore:
    """Running means of block inputs per condition: sums [L, k, D] in float64 and a count."""

    def __init__(self):
        self.sums: Dict[str, np.ndarray] = {}
        self.counts: Dict[str, int] = {}

    def add(self, condition: str, acts: np.ndarray):
        """acts: [B, L, k, D]."""
        acts = np.asarray(acts, dtype=np.float64)
        s = acts.sum(axis=0)
        if condition in self.sums:
            self.sums[condition] += s
            self.counts[condition] += int(acts.shape[0])
        else:
            self.sums[condition] = s
            self.counts[condition] = int(acts.shape[0])

    def mean(self, condition: str) -> np.ndarray:
        return self.sums[condition] / max(self.counts[condition], 1)

    def save(self, path: str, meta: Optional[dict] = None):
        np.savez(path, **{f"sum__{k}": v for k, v in self.sums.items()},
                 counts=json.dumps(self.counts), meta=json.dumps(meta or {}))

    @classmethod
    def load(cls, path: str) -> "MeanStore":
        z = np.load(path, allow_pickle=False)
        st = cls()
        st.counts = {k: int(v) for k, v in json.loads(str(z["counts"])).items()}
        for key in z.files:
            if key.startswith("sum__"):
                st.sums[key[len("sum__"):]] = z[key]
        return st


def balanced_candidates(store: MeanStore) -> np.ndarray:
    """d (unnormalised, [L, k, D]): the conservative-mandate mean minus the aggressive-mandate mean, persona text
    balanced by pooling the two (persona text, mandate) cells of each side with equal weight."""
    cons = 0.5 * (store.mean("ISFJ|memory") + store.mean("ENTJ|swapped"))
    aggr = 0.5 * (store.mean("ENTJ|memory") + store.mean("ISFJ|swapped"))
    return (cons - aggr).astype(np.float32)


def brief_candidates(store: MeanStore) -> np.ndarray:
    """d' ([L, k, D]): ISFJ-memory minus ENTJ-memory, persona text and mandate varying together."""
    return (store.mean("ISFJ|memory") - store.mean("ENTJ|memory")).astype(np.float32)


def doses(store: MeanStore, d_unit: np.ndarray, layer: int, pos: int) -> Dict[str, float]:
    """a_p = d^ . (mean memory_p - mean static_p) at (layer, pos): the mandate's own measured shift along the direction,
    per persona, signed -- the coefficient of the addition arm."""
    out = {}
    for p in ("ISFJ", "ENTJ"):
        diff = store.mean(f"{p}|memory")[layer, pos] - store.mean(f"{p}|static")[layer, pos]
        out[p] = float(np.asarray(d_unit, dtype=np.float64) @ np.asarray(diff, dtype=np.float64))
    return out


def select(table: pd.DataFrame, n_layers: int, prune: float = PRUNE_LAYER_PCT, kl_threshold: float = KL_THRESHOLD,
           induce_threshold: float = 0.0) -> Tuple[Optional[pd.Series], pd.DataFrame]:
    """Arditi's filter and ranking on a table with columns layer, pos, bypass, kl, induce.  Returns the chosen row
    (or None when every candidate is filtered) and the table with `survives` and `reason` beside every candidate."""
    t = table.copy()
    cutoff = int(n_layers * (1.0 - prune))
    reasons = []
    for _, r in t.iterrows():
        why = []
        if any(not np.isfinite(float(r[c])) for c in ("bypass", "kl", "induce")):
            why.append("nan")
        if int(r["layer"]) >= cutoff:
            why.append(f"layer>={cutoff}")
        if float(r["kl"]) > kl_threshold:
            why.append(f"kl>{kl_threshold}")
        if float(r["induce"]) < induce_threshold:
            why.append(f"induce<{induce_threshold}")
        reasons.append(";".join(why))
    t["reason"] = reasons
    t["survives"] = t["reason"] == ""
    surv = t[t["survives"]].sort_values(["bypass", "layer", "pos"], ascending=[False, True, True])
    chosen = surv.iloc[0] if len(surv) else None
    return chosen, t


def random_direction(seed: int, d_model: int, orthogonal_to: Optional[np.ndarray] = None) -> np.ndarray:
    """A unit direction from the registered RNG, orthogonal to the mandate direction: the random-donor control."""
    rng = np.random.default_rng(int(seed))
    v = rng.standard_normal(int(d_model))
    if orthogonal_to is not None:
        u = unit(orthogonal_to).astype(np.float64)
        v = v - (v @ u) * u
    return unit(v)


def direction_sha256(vec: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(np.asarray(vec, dtype=np.float32)).tobytes()).hexdigest()


def save_direction(path: str, vec: np.ndarray, meta: dict) -> str:
    """direction.npz beside direction.json; the sha256 is of the float32 bytes and travels in both."""
    vec = np.asarray(vec, dtype=np.float32)
    sha = direction_sha256(vec)
    np.savez(path, direction=vec, sha256=sha)
    doc = dict(meta); doc["sha256"] = sha; doc["d_model"] = int(vec.shape[0])
    with open(os.path.splitext(path)[0] + ".json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
    return sha


def load_direction(path: str) -> Tuple[np.ndarray, dict]:
    z = np.load(path, allow_pickle=False)
    vec = np.asarray(z["direction"], dtype=np.float32)
    sha = direction_sha256(vec)
    if str(z["sha256"]) != sha:
        raise ValueError(f"{path}: stored sha256 {str(z['sha256'])[:12]} != recomputed {sha[:12]}")
    meta_path = os.path.splitext(path)[0] + ".json"
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
    if meta and meta.get("sha256") != sha:
        raise ValueError(f"{meta_path}: sha256 does not match the array")
    return vec, meta


def projection(acts: np.ndarray, d_unit: np.ndarray) -> np.ndarray:
    """acts [N, D] onto the unit direction -> [N]."""
    return np.asarray(acts, dtype=np.float64) @ np.asarray(d_unit, dtype=np.float64)
