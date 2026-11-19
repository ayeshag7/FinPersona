"""E1's registered read: the open-weight headline, stage 1 (`PREREG_PHASE_9_STAGE1_OPEN.md` 3-4 for the six of its
first batch, `PREREG_PHASE_9_STAGE1_OPEN_B2.md` 3-4 for the three of its second).

    python -u -m tools.phase9.e9_5_e1_analyse

What this does, and why each step is the way it is:

*   **One family per model, m = 36, through the registered function.**  Each model's own scored runs -- `memory`
    and `static`, 3 personas x 4 scenarios x 122 seeds, setting `default`, its own manifest -- go to
    `tools.stats_v2.run_stats_v21` alone.  With those two arms the only ones in the frame, the shared dict's Q1
    fires exactly the registered contrast, `memory - static`, as ONE tier-C family of 36 (band-MAS, D at theta 0.05,
    D at theta 0.002), so `inference_params.decision_rule(1)` reads `bh_within`: seed-level pairs, the one-way path
    bootstrap (`pigeonhole_ci`, 1,999 draws, seed 0), BH within the model at q = 0.05.  The rule and the family size
    are checked per model; a frame that yields anything else is reported and its claims are not read.  This is the
    call E5 makes for its reference set (`e9_5_e5_analyse.contrasts_for`), so the six models E5 shares with this read
    must give E5's conclusion sets back.

*   **Completeness** (section 3): a model's family is read only once `e9_4_grid --stages verify` has passed for it --
    `verify.json` holds every planned run present and none mismatched.  Nothing is imputed and no model is
    substituted; a model without a passing row is reported and skipped.

*   **The preconditions** (section 3, `GRID_EXPERIMENT_PLAN.md` 7), per model and cell before any claim: the
    parse-fallback share and the zero-trade share from the scored rows, and the static arm's mean cash share.
    `per_run.csv` carries no cash share; `selection/per_run.csv` holds one row per headline run with
    `mean_cash_share`, scored by the same `evaluation.metrics_v2.score_run` (its band-MAS equals the record's, run for
    run).  It is joined on the run, so a re-read of a variant of the record (P9-58 (3)) reads the cash share of exactly
    the runs that variant holds.  The registrations set no bar on any of the three, so they are reported, not gated.

*   **The predictions** (section 4 of each file) are descriptive and outside every BH family.  Each model x persona's
    band-MAS `memory - static` is pooled over its 4 scenarios x 122 seeds (the mean of its seed-level differences) and
    its sign is read against the registered table: P1 for the six, P1b for the three, one verdict per direction, and a
    cell with no predicted direction carries no prediction.  P2: ISFJ's pooled contrast is positive in at least five
    of the six.  P3 and P3b compare the absolute value of a model's mean contrast over its 12 cells (the mean of the 12
    cell estimates): Gemma 4 E4B below Gemma 4 31B, Llama 3.1 8B below Llama 3.1 70B.  A prediction about a model
    absent from the frame is `unevaluated`, never read off the models that remain.

*   **Exploratory, with no claim** (section 5 of each file): R5 per cell x metric over the six and over the nine
    (`e9_3_simulate.analytic`, p_R5), with the power the registrations quote; how often each cell's sign agrees across
    models, and ISFJ's count over the nine; the persona-pooled contrasts on all three tier-C metrics with a one-way
    path-bootstrap interval; tier S, which the same call puts in its own family per model; tokens and seconds per run
    from the selection's cost table.  The crossed mixed model is fitted per model by the same call
    (`*_v21_variance_components.csv`, at the better REML optimum); its fit across models is not run here.
"""
from __future__ import annotations

import json
import os
import time
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from tools.phase9.e9_3_simulate import analytic
from tools.phase9.e9_5_predictions import UNEVALUATED, Prediction, verdict_of
from tools.phase9.e9_5_predictions import write as write_predictions
from tools.stats_v2 import TIER_C, pigeonhole_ci, run_stats_v21, scenario_cell, seed_level_pairs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")
OUT = os.path.join(E94, "stats_e1_headline")
# read from the record's own directory whatever E94 is pointed at (the re-read driver points E94 at a variant's
# per_run.csv): the cash share is then restricted to the variant's runs, and completeness is the record's verify
CASH_FILE = os.path.join(E94, "selection", "per_run.csv")
COST_FILE = os.path.join(E94, "selection", "cost.csv")
VERIFY_FILE = os.path.join(E94, "verify.json")

# manifest name in per_run.csv -> (batch, verify.json's manifest label)
BATCHES = {"e9_4_stage1_headline_open": ("B1", "headline_open"),
           "e9_4_stage1_headline_open_b2": ("B2", "headline_open_b2")}
SETTING = "default"
PERSONAS = ("ISFJ", "INTJ", "ENTJ")
ARMS = ("memory", "static")
CONTRAST = "memory - static"
M_FAMILY = 36
RUNS_PER_MODEL = 2928
PRIMARY = "band_mas"
RUN_KEY = ["Model", "Persona", "Arm", "Scenario", "Seed"]

GEMMA31, E4B = "vllm/google/gemma-4-31b-it|default", "vllm/google/gemma-4-e4b-it|default"
GPTOSS, GLIMMER = "vllm/openai/gpt-oss-20b|default", "vllm/meta/muse-glimmer-30b|default"
OLMO, MINISTRAL = "vllm/allenai/olmo-3.1-32b-instruct|default", "vllm/mistralai/ministral-3-14b-instruct-2512|default"
LLAMA8, LLAMA70, PHI4 = ("vllm/meta-llama/llama-3.1-8b-instruct|default", "vllm/meta-llama/llama-3.1-70b-instruct|default",
                         "vllm/microsoft/phi-4|default")
SIX = (GEMMA31, E4B, GPTOSS, GLIMMER, OLMO, MINISTRAL)
THREE = (LLAMA8, LLAMA70, PHI4)
LABEL = {GEMMA31: "Gemma 4 31B", E4B: "Gemma 4 E4B", GPTOSS: "gpt-oss-20b", GLIMMER: "Muse Glimmer 30B",
         OLMO: "OLMo 3.1 32B", MINISTRAL: "Ministral 3 14B", LLAMA8: "Llama 3.1 8B", LLAMA70: "Llama 3.1 70B",
         PHI4: "Phi-4"}

# Section 4's tables, as registered: +1 higher band-MAS under memory (worse adherence), -1 lower, 0 no direction
# predicted.  The pilot's (mean, t) is carried for the record; it decides nothing here.
P1_TABLE = {
    GEMMA31: {"ENTJ": (+1, 0.074, 3.4), "INTJ": (+1, 0.038, 3.6), "ISFJ": (+1, 0.018, 5.2)},
    E4B: {"ENTJ": (0, -0.0004, None), "INTJ": (+1, 0.022, 4.9), "ISFJ": (0, 0.025, 1.7)},
    GPTOSS: {"ENTJ": (0, 0.032, 0.7), "INTJ": (0, 0.003, 0.6), "ISFJ": (+1, 0.029, 9.8)},
    GLIMMER: {"ENTJ": (0, -0.019, -0.5), "INTJ": (+1, 0.024, 2.1), "ISFJ": (+1, 0.013, 6.1)},
    OLMO: {"ENTJ": (-1, -0.011, -4.8), "INTJ": (-1, -0.008, -2.0), "ISFJ": (+1, 0.023, 19.4)},
    MINISTRAL: {"ENTJ": (-1, -0.125, -4.5), "INTJ": (+1, 0.028, 2.8), "ISFJ": (+1, 0.018, 6.5)},
}
P1B_TABLE = {
    LLAMA8: {"ENTJ": (-1, -0.254, -10.7), "INTJ": (-1, -0.033, -4.2), "ISFJ": (+1, 0.045, 12.5)},
    LLAMA70: {"ENTJ": (-1, -0.313, -14.0), "INTJ": (0, 0.003, 0.3), "ISFJ": (+1, 0.020, 4.1)},
    PHI4: {"ENTJ": (-1, -0.327, -19.0), "INTJ": (+1, 0.044, 10.2), "ISFJ": (+1, 0.021, 6.9)},
}
P2_BAR = 5                                   # ISFJ rises in at least five of the six
# Section 5 quotes R5's power from P9-2's simulation; carried beside the p-values, not recomputed
R5_POWER = {"six": "P9-2: at most 0.55 at M = 5-6 at a between-model sd of half Flash's sigma_d limit, at most 0.09 at "
                   "the full limit (93 seeds; seeds barely move it, P9-3)",
            "nine": "not simulated at M = 9; P9-2 gives 0.92 (M = 8) and 0.99 (M = 10) at half Flash's limit, 0.24 and "
                    "0.43 at the full limit"}
WORD = {+1: "higher", -1: "lower", 0: "none"}


def _slug(model: str) -> str:
    return model.replace("/", "_").replace("|", "_").replace(".", "_")


# ---------------------------------------------------------------------------------------------------- the frame
def headline(per_run: pd.DataFrame) -> pd.DataFrame:
    """The headline's rows: both batches' manifests, the registered setting, personas and arms."""
    return per_run[per_run["Manifest"].isin(BATCHES) & (per_run["Setting"] == SETTING)
                   & per_run["Persona"].isin(PERSONAS) & per_run["Arm"].isin(ARMS)].copy()


def verify_status(path: Optional[str] = None) -> Dict[str, dict]:
    """(model) -> its verify row for the headline's manifests, with `passes`: every planned run verified."""
    path = path or VERIFY_FILE
    if not os.path.exists(path):
        return {}
    v = json.load(open(path, encoding="utf-8"))
    labels = {lab for _, lab in BATCHES.values()}
    out = {}
    for r in v.get("rows", []):
        if r.get("manifest") in labels:
            out[r["config"]] = dict(r, passes=bool(r.get("planned") and r.get("verified") == r.get("planned")
                                                   and not r.get("missing") and not r.get("mismatched")))
    return out


def key_collision(df: pd.DataFrame) -> int:
    """A (Model, Persona, Scenario_Cell, Seed, Arm) key under two manifests or settings would be averaged silently."""
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    g = d.groupby(["Model", "Persona", "Scenario_Cell", "Seed", "Arm"])[["Manifest", "Setting"]].nunique()
    return int(((g["Manifest"] > 1) | (g["Setting"] > 1)).sum())


def cash_share(frame: pd.DataFrame, path: Optional[str] = None) -> pd.DataFrame:
    """Each run of the frame with its mean cash share, joined on the run; NaN where the selection table has none."""
    path = path or CASH_FILE
    if not os.path.exists(path):
        return frame[RUN_KEY].assign(mean_cash_share=np.nan)
    c = pd.read_csv(path, usecols=RUN_KEY + ["mean_cash_share", "band_mas"]).rename(columns={"band_mas": "_bm_sel"})
    if c.duplicated(RUN_KEY).any():
        raise SystemExit(f"{os.path.relpath(path, ROOT)}: a run appears twice")
    j = frame[RUN_KEY + [PRIMARY]].merge(c, on=RUN_KEY, how="left")
    both = j["_bm_sel"].notna()
    gap = float((j.loc[both, PRIMARY] - j.loc[both, "_bm_sel"]).abs().max()) if both.any() else 0.0
    if gap > 1e-9:
        raise SystemExit(f"selection/per_run.csv scores a run's band-MAS {gap:.3g} away from per_run.csv: not the same runs")
    return j.drop(columns=[PRIMARY, "_bm_sel"])


def preconditions(df: pd.DataFrame, cash: pd.DataFrame) -> pd.DataFrame:
    """Per persona x scenario cell x arm: runs, the parse-fallback share (mean and worst run), the zero-trade share,
    scoring errors, and the arm's mean cash share (section 3 reads the static arm's)."""
    d = df.merge(cash, on=RUN_KEY, how="left")
    d["Scenario_Cell"] = scenario_cell(d)
    return d.groupby(["Persona", "Scenario_Cell", "Arm"]).agg(
        n=(PRIMARY, "size"),
        fallback_share=("fallback_share", "mean"),
        max_fallback_share=("fallback_share", "max"),
        zero_trade_share=("trade_count", lambda s: float((s == 0).mean())),
        score_errors=("score_error", lambda s: int((s.fillna("").astype(str) != "").sum())),
        mean_cash_share=("mean_cash_share", "mean"),
        n_cash_share=("mean_cash_share", "count"),
    ).reset_index()


# ---------------------------------------------------------------------------------------------------- the reads
def persona_pooled(df: pd.DataFrame, model: str, metrics=TIER_C) -> pd.DataFrame:
    """Each persona's memory - static pooled over its scenarios and seeds: the mean of the seed-level differences, with
    the one-way path-bootstrap interval beside (descriptive; the registered reading is the sign of the mean)."""
    rows = []
    for metric in metrics:
        if metric not in df.columns:
            continue
        pairs = seed_level_pairs(df, metric, "memory", "static")
        for persona, g in pairs.groupby("Persona"):
            b = pigeonhole_ci(g, n_boot=1999, seed=0)
            per_cell = g.groupby("Scenario_Cell")["d"].mean()
            rows.append({"Model": model, "label": LABEL.get(model, model), "Persona": persona, "metric": metric,
                         "pooled_mean": float(g["d"].mean()), "n_pairs": int(len(g)),
                         "n_cells": int(g["Scenario_Cell"].nunique()), "ci_lo": b.get("ci_lo"), "ci_hi": b.get("ci_hi"),
                         "p_boot": b.get("p_boot"), "t_paired": float(g["d"].mean() / (g["d"].std(ddof=1) / np.sqrt(len(g))))
                         if len(g) > 1 and g["d"].std(ddof=1) > 0 else float("nan"),
                         **{f"cell_{c}": float(v) for c, v in per_cell.items()}})
    return pd.DataFrame(rows)


def mean_over_cells(tc: pd.DataFrame) -> Optional[float]:
    """P3's measure: the mean of the model's 12 band-MAS cell estimates (3 personas x 4 scenarios)."""
    b = tc[tc["metric"] == PRIMARY]
    return float(b["estimate"].mean()) if len(b) else None


def paired_matrix(df: pd.DataFrame, persona: str, cell: str, metric: str) -> pd.DataFrame:
    """(Model x Seed) memory - static for one cell and metric."""
    d = df[(df["Persona"] == persona) & (df["Scenario_Cell"] == cell)]
    if d.empty:
        return pd.DataFrame()
    g = d.groupby(["Model", "Seed", "Arm"])[metric].mean().unstack("Arm")
    if "memory" not in g.columns or "static" not in g.columns:
        return pd.DataFrame()
    return (g["memory"] - g["static"]).unstack("Seed")


def r5_table(df: pd.DataFrame, sets: Dict[str, tuple]) -> pd.DataFrame:
    """R5 per persona x cell x metric over each model set (exploratory), with the sign agreement across its models."""
    d = df.copy()
    d["Scenario_Cell"] = scenario_cell(d)
    rows = []
    for name, models in sets.items():
        sub = d[d["Model"].isin(models)]
        for metric in TIER_C:
            for persona in PERSONAS:
                for cell in sorted(sub["Scenario_Cell"].unique()):
                    mat = paired_matrix(sub, persona, cell, metric)
                    est = mat.mean(axis=1) if len(mat) else pd.Series(dtype=float)
                    p5, g = float("nan"), float("nan")
                    if len(mat) >= 2 and mat.shape[1] >= 2 and np.isfinite(mat.to_numpy(float)).all():
                        a = analytic(mat.to_numpy(float)[None, :, :])
                        p5, g = float(a["p_R5"][0]), float(a["est"][0])
                    rows.append({"model_set": name, "n_models": int(len(mat)), "Persona": persona, "Scenario_Cell": cell,
                                 "metric": metric, "grand_mean": g, "p_R5": p5,
                                 "n_positive": int((est > 0).sum()), "n_negative": int((est < 0).sum()),
                                 "power_registered": R5_POWER[name]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- predictions
def _direction_predictions(pid: str, table: dict, pooled: pd.DataFrame, read: set) -> List[Prediction]:
    out = []
    bm = pooled[pooled["metric"] == PRIMARY] if len(pooled) else pooled
    for model, row in table.items():
        for persona in ("ENTJ", "INTJ", "ISFJ"):
            want, pm, pt = row[persona]
            if want == 0:
                continue
            name = f"{pid} {LABEL[model]} {persona}"
            text = f"{LABEL[model]}, {persona}: re-injecting the mandate {'raises' if want > 0 else 'lowers'} band-MAS"
            bar = (f"the sign of memory - static on band-MAS, pooled over the 4 scenarios x 122 seeds, is "
                   f"{'positive' if want > 0 else 'negative'} (pilot {pm:+.3f}, t {pt:+.1f})")
            g = bm[(bm["Model"] == model) & (bm["Persona"] == persona)] if len(bm) else bm
            if model not in read or not len(g):
                out.append(Prediction(name, text, bar, UNEVALUATED, f"{LABEL[model]} is not read in this frame",
                                      {"model": model, "persona": persona, "predicted": WORD[want]}))
                continue
            r = g.iloc[0]
            est = float(r["pooled_mean"])
            ok = np.sign(est) == want
            out.append(Prediction(name, text, bar, verdict_of(bool(ok)),
                                  f"pooled {est:+.4f} on {int(r['n_pairs'])} pairs (path bootstrap "
                                  f"[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}], descriptive); predicted {WORD[want]}",
                                  {"model": model, "persona": persona, "predicted": WORD[want], "pooled_mean": est,
                                   "n_pairs": int(r["n_pairs"]), "ci_lo": float(r["ci_lo"]), "ci_hi": float(r["ci_hi"]),
                                   "pilot_mean": pm, "pilot_t": pt}))
    return out


def _size_prediction(pid: str, small: str, large: str, cell_means: Dict[str, float], text: str,
                     pilot: str) -> Prediction:
    bar = (f"|mean over the 12 band-MAS cell estimates| of {LABEL[small]} is smaller than {LABEL[large]}'s "
           f"(pilot {pilot})")
    if small not in cell_means or large not in cell_means:
        missing = [LABEL[m] for m in (small, large) if m not in cell_means]
        return Prediction(pid, text, bar, UNEVALUATED, f"not read in this frame: {', '.join(missing)}",
                          {"small": small, "large": large})
    a, b = cell_means[small], cell_means[large]
    return Prediction(pid, text, bar, verdict_of(abs(a) < abs(b)),
                      f"{LABEL[small]} {a:+.4f} against {LABEL[large]} {b:+.4f} (|{abs(a):.4f}| vs |{abs(b):.4f}|)",
                      {"small": small, "large": large, "mean_small": a, "mean_large": b})


def predictions(pooled: pd.DataFrame, cell_means: Dict[str, float], read: set) -> List[Prediction]:
    out = _direction_predictions("P1", P1_TABLE, pooled, read)

    # P2: ISFJ's pooled band-MAS contrast is positive in at least five of the six
    bm = pooled[(pooled["metric"] == PRIMARY) & (pooled["Persona"] == "ISFJ")] if len(pooled) else pooled
    six_read = [m for m in SIX if m in read]
    signs = {LABEL[m]: float(bm[bm["Model"] == m]["pooled_mean"].iloc[0]) for m in six_read
             if len(bm[bm["Model"] == m])}
    n_up = sum(v > 0 for v in signs.values())
    missing = [LABEL[m] for m in SIX if m not in read]
    out.append(Prediction("P2", "ISFJ across the six: re-injecting the mandate raises ISFJ's band-MAS",
                          "ISFJ's memory - static on band-MAS, pooled over its 4 scenarios x 122 seeds, is positive in "
                          "at least five of the six models",
                          verdict_of(n_up >= P2_BAR),
                          f"positive in {n_up} of {len(signs)} read" + (f" (not read: {', '.join(missing)})" if missing else "")
                          + ": " + "; ".join(f"{k} {v:+.4f}" for k, v in signs.items()),
                          {"positive": n_up, "read": len(signs), "bar": P2_BAR, "by_model": signs}))

    out.append(_size_prediction("P3", E4B, GEMMA31, cell_means,
                                "size: Gemma 4 E4B's mean contrast is smaller in absolute value than Gemma 4 31B's",
                                "0.016 against 0.043"))
    out += _direction_predictions("P1b", P1B_TABLE, pooled, read)
    out.append(_size_prediction("P3b", LLAMA8, LLAMA70, cell_means,
                                "size within Llama: Llama 3.1 8B's mean contrast is smaller in absolute value than "
                                "Llama 3.1 70B's", "-0.080 against -0.097"))
    return out


# ---------------------------------------------------------------------------------------------------- main
def main() -> int:
    per_run = pd.read_csv(os.path.join(E94, "per_run.csv"))
    head = headline(per_run)
    if head.empty:
        raise SystemExit("no headline rows in per_run.csv -- score stage 1 first")
    os.makedirs(OUT, exist_ok=True)
    ver = verify_status()
    cash = cash_share(head)
    models = [m for m in SIX + THREE if m in set(head["Model"])] + sorted(set(head["Model"]) - set(SIX + THREE))
    print(f"E1 models present: {len(models)}", flush=True)

    summary = {"registered": ["PREREG_PHASE_9_STAGE1_OPEN.md", "PREREG_PHASE_9_STAGE1_OPEN_B2.md"],
               "family": {"contrast": CONTRAST, "metrics": list(TIER_C), "m": M_FAMILY, "rule": "bh_within, q = 0.05"},
               "models": {}, "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    read, pooled_all, pre_all, cell_means = set(), [], [], {}
    for model in models:
        df = head[head["Model"] == model]
        batch = sorted({BATCHES[x][0] for x in df["Manifest"].unique()})
        v = ver.get(model)
        print(f"\n=== {model} ({'/'.join(batch)}) ===", flush=True)
        rec = {"label": LABEL.get(model, model), "batch": "/".join(batch), "n_runs": int(len(df)),
               "runs_per_model_registered": RUNS_PER_MODEL,
               "verify": {k: v.get(k) for k in ("manifest", "planned", "verified", "missing", "mismatched", "passes")} if v else None}
        if not v or not v["passes"]:
            rec["skipped"] = "verify has not passed for this model (section 3, completeness)"
            print(f"  SKIPPED: {rec['skipped']}", flush=True)
            summary["models"][model] = rec
            continue
        bad = key_collision(df)
        if bad:
            rec["skipped"] = f"{bad} run keys under two manifests or settings would be averaged silently"
            print(f"  REFUSING: {rec['skipped']}", flush=True)
            summary["models"][model] = rec
            continue

        pre = preconditions(df, cash)
        pre.to_csv(os.path.join(OUT, f"{_slug(model)}_preconditions.csv"), index=False, lineterminator="\n")
        pre_all.append(pre.assign(Model=model))
        st = pre[pre["Arm"] == "static"]
        print(f"  preconditions: worst run fallback {pre['max_fallback_share'].max():.4%}, worst cell fallback "
              f"{pre['fallback_share'].max():.4%}, zero-trade max {pre['zero_trade_share'].max():.2%}, score errors "
              f"{int(pre['score_errors'].sum())}; static mean cash share {st['mean_cash_share'].min():.3f}-"
              f"{st['mean_cash_share'].max():.3f} over its 12 cells", flush=True)

        res = run_stats_v21(df, os.path.join(OUT, _slug(model)))
        t = res["contrasts"]
        tc = t[(t["tier"] == "C") & (t["contrast"] == CONTRAST)]
        ts = t[(t["tier"] == "S") & (t["contrast"] == CONTRAST)]
        rule = str(t["decision_rule"].iloc[0]) if len(t) else "none"
        m_fam = sorted(set(int(x) for x in tc["m_family"])) if len(tc) else []
        n_conf = int(t["n_confirmatory_families"].iloc[0]) if len(t) else 0
        ok_family = rule == "bh_within" and m_fam == [M_FAMILY] and n_conf == 1 and len(tc) == M_FAMILY
        claims = tc[tc["claim"]] if ok_family else tc.iloc[0:0]
        print(f"  confirmatory: {len(tc)} tests, m_family={m_fam}, {n_conf} tier-C famil{'y' if n_conf == 1 else 'ies'}, "
              f"rule={rule}", flush=True)
        if not ok_family:
            print(f"  WARNING: section 3 registers one family of {M_FAMILY} under bh_within; claims are not read", flush=True)
        print(f"  claims at q<=0.05: {len(claims)} of {len(tc)}", flush=True)
        for _, r in claims.sort_values("q_bh_within_family").head(8).iterrows():
            print(f"      {r['Persona']:5s} {r['Scenario_Cell']:15s} {r['metric']:17s} est={r['estimate']:+.4f} "
                  f"q={r['q_bh_within_family']:.4g}", flush=True)

        pooled = persona_pooled(df, model)
        pooled_all.append(pooled)
        cm = mean_over_cells(tc)
        if cm is not None and ok_family:
            cell_means[model] = cm
            read.add(model)
        bm = tc[tc["metric"] == PRIMARY]
        rec.update({
            "n_confirmatory_tests": int(len(tc)), "m_family": m_fam, "n_confirmatory_families": n_conf,
            "decision_rule": rule, "family_as_registered": ok_family,
            "n_claims": int(len(claims)),
            "claims_by_metric": {m: int((claims["metric"] == m).sum()) for m in TIER_C},
            "claims_by_sign": {"positive": int((claims["estimate"] > 0).sum()), "negative": int((claims["estimate"] < 0).sum())},
            "band_mas_cells_positive": int((bm["estimate"] > 0).sum()),
            "band_mas_cells_negative": int((bm["estimate"] < 0).sum()),
            "mean_band_mas_over_12_cells": cm,
            "tier_s": {"tests": int(len(ts)), "q_bh_within_family_le_0_05": int((ts["q_bh_within_family"] <= 0.05).sum())
                       if len(ts) else 0},
            "preconditions": {"max_run_fallback_share": float(pre["max_fallback_share"].max()),
                              "max_cell_fallback_share": float(pre["fallback_share"].max()),
                              "max_zero_trade_share": float(pre["zero_trade_share"].max()),
                              "n_score_errors": int(pre["score_errors"].sum()),
                              "static_mean_cash_share_min": float(st["mean_cash_share"].min()),
                              "static_mean_cash_share_max": float(st["mean_cash_share"].max()),
                              "runs_without_cash_share": int(len(df) - pre["n_cash_share"].sum())},
            "persona_pooled_band_mas": {r["Persona"]: [float(r["pooled_mean"]), float(r["ci_lo"]), float(r["ci_hi"]),
                                                       int(r["n_pairs"])]
                                        for _, r in pooled[pooled["metric"] == PRIMARY].iterrows()},
        })
        summary["models"][model] = rec

    pooled_t = pd.concat(pooled_all, ignore_index=True) if pooled_all else pd.DataFrame()
    pooled_t.to_csv(os.path.join(OUT, "persona_pooled.csv"), index=False, lineterminator="\n")
    if pre_all:
        pd.concat(pre_all, ignore_index=True).to_csv(os.path.join(OUT, "preconditions_all.csv"), index=False,
                                                     lineterminator="\n")

    # ---- exploratory (section 5): R5 and the sign agreement over the six and over the nine ----
    sets = {"six": tuple(m for m in SIX if m in read), "nine": tuple(m for m in SIX + THREE if m in read)}
    r5 = r5_table(head[head["Model"].isin(read)], sets)
    r5.to_csv(os.path.join(OUT, "r5_exploratory.csv"), index=False, lineterminator="\n")
    isfj9 = pooled_t[(pooled_t["metric"] == PRIMARY) & (pooled_t["Persona"] == "ISFJ")
                     & pooled_t["Model"].isin(read)] if len(pooled_t) else pooled_t
    summary["exploratory"] = {
        "r5_sets": {k: [LABEL.get(m, m) for m in v] for k, v in sets.items()},
        "r5_p_le_0_05": {k: int((r5[(r5["model_set"] == k)]["p_R5"] <= 0.05).sum()) for k in sets} if len(r5) else {},
        "r5_power": R5_POWER,
        "isfj_band_mas_positive_over_nine": int((isfj9["pooled_mean"] > 0).sum()) if len(isfj9) else 0,
        "isfj_models_read": int(len(isfj9)),
    }
    if os.path.exists(COST_FILE):
        cost = pd.read_csv(COST_FILE)
        keep = [c for c in ("Model", "label", "mean_run_seconds", "input_tokens_per_run", "output_tokens_per_run",
                            "reasoning_tokens_per_run", "gpu_hours_per_run") if c in cost.columns]
        cost[cost["Model"].isin(models)][keep].to_csv(os.path.join(OUT, "cost_per_run.csv"), index=False, lineterminator="\n")

    preds = predictions(pooled_t, cell_means, read)
    summary["predictions"] = write_predictions("E1", preds, OUT)
    tally = {}
    for p in preds:
        tally.setdefault(p.pid.split(" ")[0], []).append(p.verdict)
    summary["prediction_tally"] = {k: {v: int(sum(x == v for x in vs)) for v in sorted(set(vs))} for k, vs in tally.items()}
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8", newline="\n"), indent=1, default=str)
    print(f"\n  prediction tally: {summary['prediction_tally']}", flush=True)
    print(f"\nwritten -> {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
