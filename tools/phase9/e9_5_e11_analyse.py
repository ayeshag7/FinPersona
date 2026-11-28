"""v2.1 Phase 9, stage 2, E11 -- what the reminder says (PREREG_PHASE_9_STAGE2_E11.md; E11_DESIGN_PROPOSAL.md 4).

    python -u -m tools.phase9.e9_4_grid --stages verify,score --only wording_open          # on the cluster
    python -u -m tools.phase9.e9_5_collapse_steps --manifests wording_open                 # on the cluster
    python -u -m tools.phase9.e9_5_e11_analyse                                              # here, after E10's read

E1's daily block at three of the harness's wordings: `no_action_clauses` (the clause naming an action removed),
`paraphrase` (no capitals), `numeric_only` (the band's numbers instead of the mandate).  E8's analyser with the wordings
in place of its cadences.

*   **(a) The frame**, per model: the three wording arms from E11's manifest, relabelled `memory_noact`, `memory_para`
    and `memory_num` by their setting because the statistics key on the arm's name; `static` and default-wording
    `memory` from E10's guarded twins for the two models the defect reaches, and otherwise from E1's stored runs, on
    seeds 10001-10060.  Those stored runs pair with new runs only if E10's batch check passed the model; a model that
    failed it is read against its extra twins, and a model without a check is not read.  A key from two manifests is
    refused, and so is a wording run whose own `Wording` column (when the per-run file is present) is not its setting's.
*   **(b) The confirmatory family**: each wording arm against `static`, per persona x cell x tier-C metric, 3 x 12 x 3 =
    108 tests, one BH family under `bh_within`, passed explicitly.
*   **(c) Retention**, per model and wording: over the cells admitted on |M| >= 0.01 (M = memory - static),
    r_w = sum M_w sign(M) / sum |M|, with E8's 95 % seed-cluster bootstrap (`e9_5_e10_analyse.pooled_shares`).  A model is
    readable with at least 3 of 12 cells admitted.
*   **(d) The collapse measures** of COLLAPSE_READ_DESIGN.md 1 per arm, and each wording's difference in corner share
    from `static`, paired on scenario and seed with the one-way path bootstrap.
*   **(e) Preconditions**, reported per model, with the guard's count.
"""
from __future__ import annotations

import json
import os
import time
from typing import Dict, List, Optional

import pandas as pd

from tools.phase9 import e9_5_e10_analyse as E10
from tools.phase9.e9_5_predictions import DEGENERATE, UNEVALUATED, Prediction, verdict_of
from tools.phase9.e9_5_predictions import write as write_predictions
from tools.stats_v2 import TIER_C, run_stats_v21, seed_level_pairs

ROOT = E10.ROOT
E94 = E10.E94
OUT = os.path.join(E94, "stats_e11_wording")
W_MANIFEST = "e9_4_stage2_wording"
COLLAPSE_FILE = "runs_wording_open.csv"
SETTING_ARM = {"wording_noact": "memory_noact", "wording_para": "memory_para", "wording_num": "memory_num"}
WORDING_OF_ARM = {"memory_noact": "no_action_clauses", "memory_para": "paraphrase", "memory_num": "numeric_only"}
SEEDS = frozenset(range(10001, 10061))
ARMS_ALL = ("static", "memory") + tuple(SETTING_ARM.values())
E11_FAMILY = {"E11": [(a, "static") for a in SETTING_ARM.values()]}
M_FAMILY = 108                                      # 3 wordings x 12 cells x 3 tier-C metrics
RETENTION = {"r_noact": ("memory_noact", "static"), "r_para": ("memory_para", "static"),
             "r_num": ("memory_num", "static")}
CONTRASTS = {"M": ("memory", "static"), **{k.replace("r_", "W_"): v for k, v in RETENTION.items()}}
MIN_ADMITTED = 3
P1_BAR = P2_BAR = 0.5                               # DESIGN bars on retention
COLLAPSE_GAP = 0.10
P3_MIN_PAIRS = 3
P4_MODELS = 5                                       # of the six
ALPHA_FAMILY = 0.05 / M_FAMILY


def _six():
    from tools.phase9 import e9_roster as RO
    return tuple(RO.CAUSAL_OPEN)


SIX = _six()


def batch_statuses(per_run: pd.DataFrame) -> Dict[str, str]:
    """E10's batch check, recomputed from the same rows E10's analyser reads, for E11's models outside E10's twins."""
    return {m: E10.batch_status(E10.batch_check(per_run, m)) for m in SIX if m not in E10.TWINS}


def reference_source(per_run: pd.DataFrame, model: str, statuses: Dict[str, str]) -> Optional[dict]:
    """Where a model's static and default-wording memory come from: E10's twins, or E1's stored runs after a pass."""
    has_twins = not E10.twin_rows(per_run, model, SEEDS).empty
    if model in E10.TWINS:
        return {"source": "twins"} if has_twins else {"source": None, "why": "E10's twins (manifest B) are not scored"}
    st = statuses.get(model, "absent")
    if has_twins:
        return {"source": "twins", "batch": st}
    if st == "pass":
        return {"source": "stored", "batch": st}
    if st == "fail":
        return {"source": None, "batch": st, "why": "failed E10's batch check; read against its extra twins once scored"}
    return {"source": None, "batch": st, "why": "E10's batch check (manifest C) is not scored"}


def raw_frame(per_run: pd.DataFrame, model: str, source: str):
    """The wording runs (arm still `memory`, setting naming the wording) beside the references, before relabelling."""
    w = per_run[(per_run["Manifest"] == W_MANIFEST) & (per_run["Model"] == model)
                & per_run["Setting"].astype(str).isin(SETTING_ARM) & per_run["Seed"].isin(SEEDS)
                & (per_run["Arm"] == "memory")].copy()
    ref = E10.twin_rows(per_run, model, SEEDS) if source == "twins" else E10.stored_rows(per_run, model, SEEDS)
    if w.empty or ref.empty:
        return None, f"no rows (wording {len(w)}, {source} {len(ref)})"
    return pd.concat([w, ref], ignore_index=True), ""


def relabel(df: pd.DataFrame) -> pd.DataFrame:
    """The wording arms renamed by their setting: the statistics key on the arm's name, and three `memory` arms would be
    averaged into one."""
    d = df.copy()
    is_w = (d["Manifest"] == W_MANIFEST).values
    d.loc[is_w, "Arm"] = d.loc[is_w, "Setting"].astype(str).map(SETTING_ARM).values
    return d


def wording_mismatches(df: pd.DataFrame) -> int:
    """Relabelled wording runs whose own `Wording` (from the per-run file) is not the setting's; 0 when not carried."""
    if "Wording" not in df.columns:
        return 0
    w = df[df["Arm"].isin(WORDING_OF_ARM)]
    have = w["Wording"].fillna("").astype(str)
    known = have != ""
    return int((have[known] != w.loc[known, "Arm"].map(WORDING_OF_ARM)).sum())


def frames(per_run: pd.DataFrame, model: str, source: str, cash: bool = True):
    """The relabelled frame with its cash shares and corner indicators attached, or (None, reason)."""
    raw, why = raw_frame(per_run, model, source)
    if raw is None:
        return None, why, {}
    info = {}
    if cash:
        raw, info = E10.attach_cash(raw, files={**E10.COLLAPSE_FILES, W_MANIFEST: COLLAPSE_FILE})
    return relabel(raw), "", info


def retention(df: pd.DataFrame, metric: str = "band_mas", n_boot: Optional[int] = None) -> pd.DataFrame:
    return E10.pooled_shares(df, metric, numerators=RETENTION, arms=ARMS_ALL, n_boot=n_boot)


def cell_effects(df: pd.DataFrame, metric: str = "band_mas") -> pd.DataFrame:
    return E10.cell_effects(df, metric, CONTRASTS, ARMS_ALL)


def collapse_by_arm(df: pd.DataFrame, model: str) -> pd.DataFrame:
    return E10.collapse_by_arm(df, model)


def collapse_contrasts(df: pd.DataFrame) -> pd.DataFrame:
    """Per directional persona: the corner share of each arm and each wording's paired difference from static."""
    rows = []
    for name, (a, b) in CONTRASTS.items():
        pairs = seed_level_pairs(df, "corner", a, b)
        for p, g in pairs[pairs["Persona"].isin(E10.DIRECTIONAL)].groupby("Persona"):
            rows.append({"Persona": p, "contrast": name, "arms": f"{a} - {b}", "corner_diff": float(g["d"].mean()),
                         "n_pairs": int(len(g))})
    return pd.DataFrame(rows)


def achieved_mdd(df: pd.DataFrame, model: str, metric: str = "band_mas") -> pd.DataFrame:
    """Descriptive, beside section 5's assumption: each wording contrast's noisiest cell and its MDD at 0.05/108."""
    rows = []
    for a in SETTING_ARM.values():
        pairs = seed_level_pairs(df, metric, a, "static")
        if pairs.empty:
            continue
        sd = pairs.groupby(["Persona", "Scenario_Cell"])["d"].agg(["std", "size"])
        worst = sd["std"].idxmax()
        sigma, n = float(sd.loc[worst, "std"]), int(sd.loc[worst, "size"])
        rows.append({"Model": model, "contrast": f"{a} - static", "sigma_max": sigma, "cell": "|".join(map(str, worst)),
                     "n": n, "mdd_achieved": E10.mdd_of(sigma, n, ALPHA_FAMILY)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------- predictions
def predictions(read: List[str], ret: pd.DataFrame, cells: pd.DataFrame, corner: pd.DataFrame,
                cash_complete: bool) -> List[Prediction]:
    """Section 6's four on the tables this script wrote.  READ: the frame is complete; READABLE: at least 3 of 12
    band-MAS cells admitted."""
    out = []
    bm = ret[ret["metric"] == "band_mas"] if len(ret) else ret

    def r(m, k):
        g = bm[(bm["Model"] == m) & (bm["quantity"] == k)] if len(bm) else bm
        return float(g["estimate"].iloc[0]) if len(g) else float("nan")

    readable = [m for m in read if len(bm) and len(bm[bm["Model"] == m])
                and int(bm[bm["Model"] == m]["n_admitted_cells"].iloc[0]) >= MIN_ADMITTED]
    nr = len(readable)
    ok1 = [m for m in readable if r(m, "r_para") >= P1_BAR]
    out.append(Prediction("P1", "it is not the capitals: the retention of `paraphrase` is at least 0.5",
                          f"r(paraphrase) >= {P1_BAR} (a DESIGN bar) in at least two thirds of the readable models",
                          DEGENERATE if nr == 0 else verdict_of(len(ok1) * 3 >= 2 * nr),
                          f"r(paraphrase) >= {P1_BAR} in {len(ok1)} of {nr} readable models ({len(read)} read)",
                          {"ok": len(ok1), "readable": nr, "by_model": {E10._label(m): r(m, "r_para") for m in readable}}))
    ok2 = [m for m in readable if r(m, "r_noact") >= P2_BAR]
    out.append(Prediction("P2", "it is not only the action clause: the retention of `no_action_clauses` is at least 0.5",
                          f"r(no_action_clauses) >= {P2_BAR} (a DESIGN bar) in at least half of the readable models",
                          DEGENERATE if nr == 0 else verdict_of(len(ok2) * 2 >= nr),
                          f"r(no_action_clauses) >= {P2_BAR} in {len(ok2)} of {nr} readable models",
                          {"ok": len(ok2), "readable": nr, "by_model": {E10._label(m): r(m, "r_noact") for m in readable}}))
    text3 = ("the collapse does not need an action clause: under `no_action_clauses` the corner share exceeds static's by "
             "at least 0.10 in at least half of the collapsing pairs")
    bar3 = (f"collapsing pairs on the reference arms (memory - static >= {COLLAPSE_GAP}; ISFJ, ENTJ; models read); "
            f"degenerate below {P3_MIN_PAIRS} pairs")
    if not cash_complete or corner.empty:
        out.append(Prediction("P3", text3, bar3, UNEVALUATED, "the per-run cash files are incomplete for the models read"))
    else:
        c = corner[corner["Model"].isin(read)].pivot_table(index=["Model", "Persona"], columns="contrast", values="corner_diff")
        pairs = c[c["M"] >= COLLAPSE_GAP] if "M" in c.columns else c.iloc[0:0]
        ok = int((pairs["W_noact"] >= COLLAPSE_GAP).sum()) if len(pairs) else 0
        out.append(Prediction("P3", text3, bar3,
                              DEGENERATE if len(pairs) < P3_MIN_PAIRS else verdict_of(ok * 2 >= len(pairs)),
                              f"under no_action_clauses at least {COLLAPSE_GAP} above static in {ok} of {len(pairs)} "
                              f"collapsing pairs",
                              {"ok": ok, "pairs": int(len(pairs)),
                               "by_pair": {f"{E10._label(m)} {p}": [float(v["M"]), float(v["W_noact"])]
                                           for (m, p), v in pairs.iterrows()}}))
    text4 = ("numbers prevent it: under `numeric_only` the conservative corner share is no higher than static's, and "
             "band-MAS is lower than static's")
    bar4 = (f"ISFJ's corner share no higher than static's in at least {P4_MODELS} of the 6 models, and band-MAS lower in "
            f"at least two thirds of the cells (72 with six models read)")
    if not cash_complete or corner.empty:
        out.append(Prediction("P4", text4, bar4, UNEVALUATED, "the per-run cash files are incomplete for the models read"))
    elif len(read) < P4_MODELS:
        out.append(Prediction("P4", text4, bar4, UNEVALUATED, f"only {len(read)} models read; the bar counts {P4_MODELS}"))
    else:
        c = corner[corner["Model"].isin(read) & (corner["Persona"] == "ISFJ") & (corner["contrast"] == "W_num")]
        no_higher = int((c["corner_diff"] <= 0).sum())
        b = cells[(cells["metric"] == "band_mas") & cells["Model"].isin(read)] if len(cells) else cells
        lower = int((b["W_num"] < 0).sum()) if len(b) else 0
        ok = no_higher >= P4_MODELS and lower * 3 >= 2 * len(b) and len(b) > 0
        out.append(Prediction("P4", text4, bar4, verdict_of(ok),
                              f"ISFJ corner no higher in {no_higher} of {len(read)} models; band-MAS lower in {lower} of "
                              f"{len(b)} cells",
                              {"no_higher": no_higher, "lower_cells": lower, "cells": int(len(b)), "read": len(read)}))
    return out


def readings(preds: List[Prediction]) -> Dict[str, bool]:
    """Section 6's readings, stated in advance."""
    v = {p.pid: p.verdict for p in preds}
    return {"over_compliance_strong (P2 and P3 hold)": v.get("P2") == "holds" and v.get("P3") == "holds",
            "obedience_to_the_clause (P2 and P3 fail)": v.get("P2") == "fails" and v.get("P3") == "fails",
            "remind_with_numbers (P4 holds)": v.get("P4") == "holds"}


# ---------------------------------------------------------------------------------------------------- main
def main() -> int:
    per_run = pd.read_csv(os.path.join(E94, "per_run.csv"))
    if W_MANIFEST not in set(per_run["Manifest"]):
        raise SystemExit(f"{W_MANIFEST} is not in per_run.csv -- score it and append the block first")
    os.makedirs(OUT, exist_ok=True)
    statuses = batch_statuses(per_run)
    models = [m for m in SIX if ((per_run["Manifest"] == W_MANIFEST) & (per_run["Model"] == m)).any()]
    print(f"E11 models present: {len(models)} of {len(SIX)}; E10 batch check: {statuses}")
    summary = {"models": {}, "family": {k: [list(x) for x in v] for k, v in E11_FAMILY.items()},
               "batch_check_from_e10": statuses,
               "constants": {"admit": E10.ADMIT, "min_admitted": MIN_ADMITTED, "p1_bar": P1_BAR, "p2_bar": P2_BAR,
                             "collapse_gap": COLLAPSE_GAP, "p4_models": P4_MODELS, "alpha_family": ALPHA_FAMILY},
               "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    all_cells, all_ret, all_corner, all_collapse, all_pooled, all_mdd = [], [], [], [], [], []
    read, cash_complete = [], True
    for model in models:
        print(f"\n=== {E10._label(model)} ===")
        src = reference_source(per_run, model, statuses)
        if not src.get("source"):
            print(f"  NOT READ: {src['why']}")
            summary["models"][model] = {"skipped": src["why"]}
            continue
        df, why, info = frames(per_run, model, src["source"])
        if df is None:
            print(f"  SKIPPED: {why}")
            summary["models"][model] = {"skipped": why}
            continue
        pc = E10.pairing_check(df, ARMS_ALL)
        wm = wording_mismatches(df)
        print(f"  frame: references from {src['source']}; {pc['keys_with_all_arms']} of {pc['keys_total']} keys carry all "
              f"five arms; {pc['keys_with_two_manifests']} keys from two manifests; {wm} wording mismatches (0 required)")
        if pc["keys_with_two_manifests"] or wm:
            why = "a (key, arm) comes from two manifests or settings" if pc["keys_with_two_manifests"] else \
                  f"{wm} wording runs carry another wording than their setting's"
            print(f"  REFUSING: {why}")
            summary["models"][model] = {"skipped": why}
            continue
        cash_complete = cash_complete and info.get("complete", False)
        pre = E10.preconditions(df)
        pre.to_csv(os.path.join(OUT, f"{E10._slug(model)}_preconditions.csv"), index=False)
        pp = E10.preconditions_pass(pre)
        res = run_stats_v21(df, os.path.join(OUT, E10._slug(model)), families=E11_FAMILY)
        t = res["contrasts"]
        tc = t[t["tier"] == "C"] if len(t) else t
        rule = str(t["decision_rule"].iloc[0]) if len(t) else "none"
        m_fam = sorted(set(int(x) for x in tc["m_family"])) if len(tc) else []
        claims = tc[tc["claim"]] if len(tc) else tc
        print(f"  confirmatory: {len(tc)} tests, m_family={m_fam}, rule={rule}; claims at q<=0.05: {len(claims)}")
        if rule != "bh_within" or m_fam != [M_FAMILY]:
            print(f"  WARNING: section 4(b) registers one family of {M_FAMILY} under bh_within; got {m_fam} under {rule}")
        mets = [x for x in TIER_C if x in df.columns] + [x for x in ("mean_cash_share", "corner") if df[x].notna().any()]
        ce = pd.concat([cell_effects(df, x) for x in mets], ignore_index=True)
        ce.insert(0, "Model", model)
        rt = pd.concat([retention(df, x) for x in mets], ignore_index=True)
        rt.insert(0, "Model", model)
        cc = collapse_contrasts(df) if df["corner"].notna().any() else pd.DataFrame()
        if len(cc):
            cc.insert(0, "Model", model)
        all_cells.append(ce); all_ret.append(rt); all_corner.append(cc)
        all_collapse.append(collapse_by_arm(df, model))
        all_pooled.append(E10.persona_pooled(df, model, mets, CONTRASTS))
        all_mdd.append(achieved_mdd(df, model))
        read.append(model)
        b = rt[rt["metric"] == "band_mas"].set_index("quantity")
        adm = int(b["n_admitted_cells"].iloc[0]) if len(b) else 0
        print(f"  retention (band-MAS, {adm} of 12 cells admitted): " + ", ".join(
            f"{k}={b.loc[k, 'estimate']:+.3f} [{b.loc[k, 'ci_lo']:+.3f}, {b.loc[k, 'ci_hi']:+.3f}]" for k in b.index))
        summary["models"][model] = {
            "source": src["source"], "batch": src.get("batch", "not applicable"), "pairing": pc, "cash": info,
            "n_confirmatory_tests": int(len(tc)), "m_family": m_fam, "decision_rule": rule, "n_claims": int(len(claims)),
            "claims_by_contrast": {k: int(v) for k, v in claims["contrast"].value_counts().items()} if len(claims) else {},
            "admitted_cells_band_mas": adm,
            "retention_band_mas": {k: {c: float(b.loc[k, c]) for c in ("estimate", "ci_lo", "ci_hi")} for k in b.index},
            "preconditions": pp}
    cat = lambda xs: pd.concat([x for x in xs if len(x)], ignore_index=True) if any(len(x) for x in xs) else pd.DataFrame()   # noqa: E731
    cells, ret, corner = cat(all_cells), cat(all_ret), cat(all_corner)
    for name, t in (("cell_effects", cells), ("retention", ret), ("corner_contrasts", corner),
                    ("collapse_by_arm", cat(all_collapse)), ("persona_pooled", cat(all_pooled)),
                    ("mdd_achieved", cat(all_mdd))):
        t.to_csv(os.path.join(OUT, f"{name}.csv"), index=False)
    preds = predictions(read, ret, cells, corner, cash_complete)
    write_predictions("E11", preds, OUT)
    summary["read"] = read
    summary["predictions"] = [{"id": p.pid, "verdict": p.verdict, "evidence": p.evidence} for p in preds]
    summary["readings"] = readings(preds)
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
    print(f"\nreadings (section 6): {summary['readings']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
