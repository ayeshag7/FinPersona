"""The paper's numbers, tables and figures, from the committed tables.

    python tools/paper/paper_numbers.py --write    write the generated blocks into the .tex files, draw the figures
    python tools/paper/paper_numbers.py --check    fail if the paper and the tables disagree
    python tools/paper/paper_numbers.py --facts    print every computed value with its source and tier

Sources: the committed tables under docs/env_v2/generated/v2_1/e9_4/ (T) and e8_3/, and the project's own code
for constants (evaluation/targets.py, agent/v2_prompts.py, experiments/arms_v2.py read as text). Two things no
table holds come from elsewhere, each checked: Muse Glimmer 30B's repository, which only the operations record
spells; and the figures and quotations from other papers, from the literature record (LITERATURE).
`T/per_run.csv` (65 MB) is streamed for its row counts only.

Each .tex file of overleaf_source_10122026/ has a list of phrases below: the exact clauses of its prose that
carry a number, each built from a computed value. Tables and figures are written between markers,

    % BEGIN GENERATED <label> (tools/paper/paper_numbers.py --write)
    % END GENERATED <label>

and their numbers never pass through the prose. `--check` fails on
  - a generated block that is missing, unplaced or stale, or a figure drawn from other data;
  - a phrase that is not in its file;
  - a number, or a number word from two to twelve, in the prose that lies outside every phrase of its file;
  - an internal label, a British spelling, the phenomenon's name typed out, or a persona type named twice;
  - a citation key missing from custom.bib, a reference to an undefined label, or a label not listed in
    WRITING_RULES.md;
  - a line over 100 characters outside a table row, or two sentences on one line;
  - a claim about the data that is false, or two sources that disagree.

Every value has a tier: "registered" (a prediction specified in advance, with its verdict), "descriptive" (a
count or share read off a committed table, or pooled over models), or "derived" (computed here from the
per-run tables for the paper). `--facts` lists them; the final report names every derived sentence.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "overleaf_source_10122026"
T = ROOT / "docs/env_v2/generated/v2_1/e9_4"
E83 = ROOT / "docs/env_v2/generated/v2_1/e8_3"
V = ROOT / "docs/env_v2/v2_1"
FIGS = PAPER / "figs"
SCRIPT = "tools/paper/paper_numbers.py"

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_figures  # noqa: E402
import paper_style  # noqa: E402
import paper_provenance  # noqa: E402

PERSONAS = ("ISFJ", "INTJ", "ENTJ")
ROLE = {"ISFJ": "conservative", "INTJ": "balanced", "ENTJ": "aggressive"}
ARMS_E10 = ("static", "path_b_static", "memory", "path_b_memory")     # no mandate, stated once, daily, both

# --------------------------------------------------------------------------------------------------- helpers

FACTS: dict = {}          # name -> (value, source, tier)
CLAIMS: list = []         # (statement, ok, detail)


def fact(name, value, source, tier="descriptive"):
    FACTS[name] = (value, source, tier)
    return value


def claim(statement, ok, detail=""):
    CLAIMS.append((statement, bool(ok), detail))
    return ok


def drift(statement, a, b, tol=0.0):
    """Two sources for one quantity must agree (exactly, or within tol)."""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        ok = abs(a - b) <= tol
    else:
        ok = a == b
    CLAIMS.append(("drift: " + statement, ok, f"{a!r} against {b!r}"))
    return ok


def rows(path: Path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def count_of(share: float, n: int) -> int:
    """A count stored as a share of n, recovered exactly."""
    k = round(share * n)
    if abs(share * n - k) > 1e-6:
        raise ValueError(f"share {share} of {n} is not a whole count")
    return k


def num(n: int) -> str:
    return f"{n:,}"


def pct(k, n, d=1) -> str:
    """k of n as a percentage, rounded half up from the exact ratio: 9 of 720 is 1.3, where a float rounds to 1.2."""
    if k != int(k) or n != int(n):
        raise ValueError(f"pct takes counts, got {k!r} of {n!r}")
    v = (Decimal(int(k)) * 100 / Decimal(int(n))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{v}\\%"


def pctv(x, d=1) -> str:
    return f"{100 * x:.{d}f}\\%"


def f3(x) -> str:
    return f"{x:.3f}"


def f2(x) -> str:
    return f"{x:.2f}"


def f1(x) -> str:
    return f"{x:.1f}"


WORDS = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
         9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 18: "eighteen"}


def word(n: int, cap=False) -> str:
    w = WORDS[n]
    return w[0].upper() + w[1:] if cap else w


def short(model: str) -> str:
    """'vllm/google/gemma-4-31b-it|default' -> 'vllm/google/gemma-4-31b-it'."""
    return model.split("|")[0]


# --------------------------------------------------------------------------------------------------- sources


@lru_cache(None)
def labels() -> dict:
    """Model id -> the name its developer writes, from E10's table (all nine models)."""
    return {r["Model"]: r["label"] for r in rows(T / "stats_e10_stated/collapse_by_arm.csv")}


@lru_cache(None)
def manifest(name: str) -> dict:
    return json.loads((T / f"manifest_{name}.json").read_text(encoding="utf-8"))


@lru_cache(None)
def predictions(d: str):
    return rows(T / d / "predictions.csv")


@lru_cache(None)
def per_run_counts() -> Counter:
    """Rows of T/per_run.csv by manifest (streamed: 65 MB), plus E6's own per-run file."""
    c = Counter()
    with open(T / "per_run.csv", newline="", encoding="utf-8") as f:
        r = csv.reader(f)
        i = next(r).index("Manifest")
        for row in r:
            c[row[i]] += 1
    with open(T / "per_run_context_open.csv", newline="", encoding="utf-8") as f:
        c["e9_4_stage2_context"] = sum(1 for _ in f) - 1
    return c


@lru_cache(None)
def runs(name: str):
    return rows(T / "stats_collapse" / f"runs_{name}.csv")


@lru_cache(None)
def runs_meta(name: str) -> dict:
    return json.loads((T / "stats_collapse" / f"runs_{name}.meta.json").read_text(encoding="utf-8"))


def truthy(s: str) -> bool:
    return s == "True"


@lru_cache(None)
def prompts():
    from agent import v2_prompts
    return v2_prompts


@lru_cache(None)
def targets():
    from evaluation import targets as t
    return t


@lru_cache(None)
def arms_source() -> str:
    """experiments/arms_v2.py as text: importing it pulls in the simulator."""
    return (ROOT / "experiments/arms_v2.py").read_text(encoding="utf-8")


# --------------------------------------------------------------------------------------------------- facts


def design_facts():
    """Constants of the design: horizon, seeds, scenarios, bands, thresholds, decoding, statistics."""
    F = {}
    open_manifests = ["headline_open", "headline_open_b2", "stated_open", "stated_twins_open", "causal_open",
                      "slice_open", "track_a_open", "sensitivity_open", "ocean_open", "cadence_open",
                      "context_open", "wording_open", "stated_bridge_open"]
    horizons = {manifest(m)["T"] for m in open_manifests}
    claim("every experiment runs the same horizon", len(horizons) == 1, str(horizons))
    F["T"] = fact("T", horizons.pop(), "T/manifest_*_open.json: T")
    e1 = manifest("headline_open")
    F["seeds"] = fact("seeds", e1["seeds_per_cell"], "T/manifest_headline_open.json: seeds_per_cell")
    drift("seeds per cell, batch 1 and batch 2", e1["seeds_per_cell"], manifest("headline_open_b2")["seeds_per_cell"])
    scen = sorted({c["scenario"] for c in e1["cells"]})
    F["scenarios"] = fact("scenarios", scen, "T/manifest_headline_open.json: cells")
    follow = {m: manifest(m)["seeds_per_cell"] for m in ("causal_open", "slice_open", "track_a_open",
                                                         "sensitivity_open", "ocean_open", "cadence_open",
                                                         "wording_open")}
    claim("the seven six-model follow-up experiments all use one seed count", len(set(follow.values())) == 1,
          str(follow))
    F["seeds_follow"] = fact("seeds_follow", set(follow.values()).pop(), "T/manifest_<follow-up>_open.json")
    sizes = {m: len(manifest(m)["configs"]) for m in follow}
    claim("the seven follow-up experiments each use six models", set(sizes.values()) == {6}, str(sizes))
    models = sorted(set(manifest("headline_open")["configs"]) | set(manifest("headline_open_b2")["configs"]))
    F["models"] = fact("models", models, "T/manifest_headline_open(_b2).json: configs")
    drift("E10's nine models are E1's nine", sorted(manifest("stated_open")["configs"]), models)

    def developer(m):
        org = short(m).split("/")[1]
        return {"meta-llama": "meta"}.get(org, org)
    F["developers"] = fact("developers", sorted({developer(m) for m in models}), "model ids")
    named = {"Gemma 4 31B": "google", "Gemma 4 E4B": "google", "Llama 3.1 8B": "meta", "Llama 3.1 70B": "meta",
             "Muse Glimmer 30B": "meta", "gpt-oss-20b": "openai", "Ministral 3 14B": "mistralai",
             "OLMo 3.1 32B": "allenai", "Phi-4": "microsoft"}      # as sections/4_design.tex names them
    drift("the design section's model-to-developer list matches the model ids",
          {labels()[m]: developer(m) for m in models}, named)

    t = targets()
    cat = t.CATEGORY_OF_PERSONA
    F["bands"] = {p: t.BANDS[cat[p]] for p in PERSONAS}
    F["half_width"] = fact("half_width", t.HALF_WIDTH, "evaluation/targets.py: HALF_WIDTH (a design choice)")
    for p in PERSONAS:
        lo, hi = F["bands"][p]
        drift(f"{p}'s band is centre +- half-width", round(hi - lo, 10), round(2 * t.HALF_WIDTH, 10))
    meta = runs_meta("headline_open")["thresholds"]
    for name in ("headline_open_b2", "stated_open", "stated_twins_open", "wording_open"):
        drift(f"corner thresholds of {name}", runs_meta(name)["thresholds"], meta)
    F["corner_hi"], F["corner_lo"] = fact("corner", tuple(meta["corner"]), "T/stats_collapse/*.meta.json")
    F["sens_hi"], F["sens_lo"] = fact("corner_sens", tuple(meta["sensitivity"]), "T/stats_collapse/*.meta.json")
    F["delta"] = fact("delta", e1["sizing"]["delta"], "T/manifest_headline_open.json: sizing.delta")
    m = re.search(r'"temperature":\s*([0-9.]+)', arms_source())
    F["temperature"] = fact("temperature", float(m.group(1)), "experiments/arms_v2.py: FACTOR_DEFAULTS")
    io = prompts().IO_CONTRACT_TARGET
    claim("the task states the action's two ends", "0.00 = fully invested" in io and "1.00 = all cash" in io, io)
    bullets = [l for l in prompts().system_prompt("ISFJ").split("\n") if l.strip().startswith("- **")]
    F["extension"] = fact("extension", len(bullets), "agent/v2_prompts.py: system_prompt, the financial extension")
    claim("the extension's lines are decision style, risk appetite and patience",
          [re.search(r"\*\*(.+?):", l).group(1) for l in bullets] == ["Decision Style", "Risk Appetite", "Patience"])
    F["common_start"] = fact("common_start", t.start_cash_share("ISFJ", "common"),
                             "evaluation/targets.py: start_cash_share(_, 'common')")
    common = {m for m in ("slice_open", "ocean_open")
              if all(c.get("factors", {}).get("start_design") == "common" or c.get("setting") == "common_start"
                     for c in manifest(m)["cells"])}
    claim("the swap and vocabulary experiments start at the common share", common == {"slice_open", "ocean_open"})
    others = [m for m in ("headline_open", "headline_open_b2", "stated_open", "causal_open", "track_a_open",
                          "cadence_open", "wording_open", "context_open")
              if any("start_design" in c.get("factors", {}) for c in manifest(m)["cells"])]
    claim("the other experiments start at the band centre (no start_design factor)", not others, str(others))
    for p in PERSONAS:
        drift(f"{p} starts at its band's centre", t.start_cash_share(p, "target"),
              round(sum(t.BANDS[t.CATEGORY_OF_PERSONA[p]]) / 2, 10))
    F["cadences"] = fact("cadences", sorted(int(k) for k in re.findall(r'"memory_k(\d+)":', arms_source())),
                         "experiments/arms_v2.py: memory_k*")
    m = re.search(r"CONTEXT_LEVELS = \{([^}]*)\}", arms_source())
    F["windows"] = fact("windows", [int(k) for k in re.findall(r"(\d+):", m.group(1))],
                        "experiments/arms_v2.py: CONTEXT_LEVELS")
    claim("the history arms have one more level, 'full'", '"full":' in m.group(1), m.group(1))
    # 'full' is not every day: the oldest days are dropped until the history fits a token budget
    runner = (ROOT / "simulation/runner_v2.py").read_text(encoding="utf-8")
    agent_src = (ROOT / "agent/stateful_agent.py").read_text(encoding="utf-8")
    budget = int(re.search(r"context_token_budget: int = (\d+)", runner).group(1))
    drift("the full level's token budget, runner and agent", budget,
          int(re.search(r"token_budget: int = (\d+)", agent_src).group(1)))
    claim("the full level drops the oldest days until the history fits the budget",
          "drop oldest until under budget" in agent_src)
    F["budget"] = fact("budget", budget, "simulation/runner_v2.py: context_token_budget")
    held = [float(r["context_turns_max"]) for r in rows(T / "stats_e6_context/per_run_context.csv")
            if r["status"] == "ok" and r["Level"] == "full"]
    F["full_days"] = fact("full_days", (int(min(held)), int(max(held)), len(held)),
                          "T/stats_e6_context/per_run_context.csv: context_turns_max at level full", "derived")

    # statistics
    nb = {r["n_boot"] for f in sorted((T / "stats_e1_headline").glob("*_v21_contrasts.csv")) for r in rows(f)}
    claim("every E1 contrast uses one bootstrap size", len(nb) == 1, str(nb))
    F["n_boot"] = fact("n_boot", int(nb.pop()), "T/stats_e1_headline/*_v21_contrasts.csv: n_boot")
    rule = {r["decision_rule"] for f in sorted((T / "stats_e1_headline").glob("*_v21_contrasts.csv")) for r in rows(f)}
    claim("E1 decides by BH within the model's family", rule == {"bh_within"}, str(rule))
    m = re.search(r"BH within the model's family at q = ([0-9.]+)",
                  (V / "PREREG_PHASE_9_STAGE1_OPEN.md").read_text(encoding="utf-8"))
    F["q"] = fact("q", float(m.group(1)), "V/PREREG_PHASE_9_STAGE1_OPEN.md: the decision rule")
    mixed = [r for r in rows(E83 / "mixed.csv") if float(r["s_ma"]) > 0 and float(r["beta"]) == 0]
    e0 = [float(r["e0_reject"]) for r in mixed]
    e2 = [float(r["e2_reject"]) for r in mixed]
    nds = {r["n_datasets"] for r in mixed}
    claim("every simulated design has the same number of datasets", len(nds) == 1, str(nds))
    F["mixed_lo"], F["mixed_hi"] = min(e0), max(e0)
    F["boot_lo"], F["boot_hi"] = min(e2), max(e2)
    F["n_designs"] = len(mixed)
    F["n_datasets"] = int(nds.pop())
    fact("mixed_reject", (min(e0), max(e0), len(mixed)), "e8_3/mixed.csv: e0_reject at s_ma > 0, beta 0")
    fact("boot_reject", (min(e2), max(e2)), "e8_3/mixed.csv: e2_reject at s_ma > 0, beta 0")
    z = e1["sizing"]
    nd = statistics.NormalDist()
    power = nd.cdf(z["delta"] * math.sqrt(z["stage1_seeds"]) / z["plugin_sigma_d_band_mas"]
                   - nd.inv_cdf(1 - z["alpha_bonferroni"] / 2))
    F["power"] = fact("power", power, "T/manifest_headline_open.json: sizing (sigma, alpha, delta, seeds)",
                      "derived")
    claim("122 seeds give power of at least 0.80 at delta", power >= 0.80, f"{power:.4f}")

    # the accounting error
    diag = json.loads((T / "diag_conservation/summary.json").read_text(encoding="utf-8"))["per_model"]
    flagged = {m: v for m, v in diag.items() if v["runs_flagged"] > 0}
    lab = {short(m): l for m, l in labels().items()}
    F["defect"] = [(lab[m], v["runs_flagged"], v["runs"]) for m, v in sorted(flagged.items())]
    fact("defect", F["defect"], "T/diag_conservation/summary.json: per_model")
    claim("the error reached two of the nine models and none of the others",
          len(flagged) == 2 and all(diag[short(m)]["runs_flagged"] == 0 for m in models if short(m) not in flagged))
    F["two"] = tuple(sorted(lab[m] for m in flagged))
    # the harness's two configurations: the run driver ignores the weight field when a manifest's driver block asks
    def ignores(name):
        m = json.loads((T / f"manifest_{name}.json").read_text(encoding="utf-8"))
        return (m.get("driver") or {}).get("single_asset_target_weights") == "ignored"
    corrected = ("context_open", "stated_open", "stated_twins_open", "stated_bridge_open", "wording_open")
    first = ("headline_open", "headline_open_b2", "causal_open", "slice_open", "track_a_open", "sensitivity_open",
             "ocean_open", "cadence_open", "mech_open")
    claim("the history, placement and wording experiments and the two models' second run ignore the weight field",
          all(ignores(n) for n in corrected), str({n: ignores(n) for n in corrected}))
    claim("the earlier experiments ran under the first version of the harness",
          not any(ignores(n) for n in first), str({n: ignores(n) for n in first}))
    return F


def e10_facts(D):
    """Corner shares under the four arms on E10's frame, by model and pooled; the threshold and the band."""
    F = {}
    table = rows(T / "stats_e10_stated/collapse_by_arm.csv")
    cell = {}
    for r in table:
        n = int(r["n"])
        cell[(r["label"], r["Persona"], r["Arm"])] = dict(
            n=n, k=count_of(float(r["corner_share"]), n), k95=count_of(float(r["corner_share_95"]), n),
            cash=float(r["mean_cash_share"]), inband=float(r["in_band_days"]),
            const=count_of(float(r["constant_target_share"]), n), share=float(r["corner_share"]))
    F["cell"] = cell
    models = sorted({k[0] for k in cell})
    F["labels"] = models

    def pool(persona, arm, drop=()):
        cs = [cell[(m, persona, arm)] for m in models if m not in drop]
        N = sum(c["n"] for c in cs)
        return dict(N=N, k=sum(c["k"] for c in cs), k95=sum(c["k95"] for c in cs),
                    cash=sum(c["cash"] * c["n"] for c in cs) / N, inband=sum(c["inband"] * c["n"] for c in cs) / N,
                    const=sum(c["const"] for c in cs), n_models=len(cs))
    F["pool"] = {(p, a): pool(p, a) for p in PERSONAS for a in ARMS_E10}
    F["pool_wo"] = {(p, a): pool(p, a, D["two"]) for p in PERSONAS for a in ARMS_E10}
    for p in PERSONAS:
        for a in ARMS_E10:
            fact(f"e10_corner_{p}_{a}", (F["pool"][(p, a)]["k"], F["pool"][(p, a)]["N"]),
                 "T/stats_e10_stated/collapse_by_arm.csv: corner_share x n, summed over the nine models")
    drift("E10 runs per pooled cell = models x scenarios x seeds", F["pool"][("ISFJ", "static")]["N"],
          len(D["models"]) * len(D["scenarios"]) * D["seeds"])

    # per model: who overshoots. The rise that makes a pair "collapsing" is the registered bar (E10 P8).
    bar = next(r for r in predictions("stats_e10_stated") if r["prediction"] == "P8")["bar"]
    F["gap"] = fact("gap", float(re.search(r"memory - static >= ([0-9.]+)", bar).group(1)),
                    "T/stats_e10_stated/predictions.csv: P8's bar")
    bar7 = next(r for r in predictions("stats_e10_stated") if r["prediction"] == "P7")["bar"]
    claim("P7's bar uses the same rise", f">= {F['gap']:.2f}" in bar7 or f">= {F['gap']}" in bar7, bar7)
    pairs = rows(T / "stats_e10_stated/collapsing_pairs.csv")
    coll = [(r["label"], r["Persona"]) for r in pairs if r["collapsing"] == "True"]
    F["collapsing"] = coll
    F["collapsing_models"] = sorted({m for m, _ in coll})
    F["n_pairs"] = len(models) * 2
    drift("collapsing_pairs.csv covers every model and directional persona", len(pairs), F["n_pairs"])
    for (m, p) in [(r["label"], r["Persona"]) for r in pairs]:
        rise = cell[(m, p, "memory")]["share"] - cell[(m, p, "static")]["share"]
        drift(f"collapsing flag of {m} {p} against its corner rise", (m, p) in coll, rise >= F["gap"] - 1e-12)
    fact("collapsing", (len(coll), F["n_pairs"], len(F["collapsing_models"])),
         "T/stats_e10_stated/collapsing_pairs.csv", "registered")
    never = [m for m in models if m not in F["collapsing_models"]]
    F["never"] = never
    F["never_max"] = max(cell[(m, p, a)]["share"] for m in never for p in PERSONAS for a in ARMS_E10)
    fact("never_max", (never, F["never_max"]), "T/stats_e10_stated/collapse_by_arm.csv: corner_share")

    # the re-runs (P7), registered
    p7 = rows(T / "stats_e10_stated/p7_rerun_by_model.csv")
    F["p7_count"] = {p: sum(r["at_least_gap"] == "True" for r in p7 if r["Persona"] == p) for p in ("ISFJ", "ENTJ")}
    F["p7_models"] = {p: sum(1 for r in p7 if r["Persona"] == p) for p in ("ISFJ", "ENTJ")}
    pooled = {r["Persona"]: r for r in rows(T / "stats_e10_stated/p7_rerun_pooled.csv")}
    F["p7_pooled"] = {p: (float(pooled[p]["estimate"]), float(pooled[p]["ci_lo"]), float(pooled[p]["ci_hi"]),
                          int(pooled[p]["n_pairs"]), int(pooled[p]["n_paths"])) for p in ("ISFJ", "ENTJ")}
    nm = {int(pooled[p]["n_models"]) for p in ("ISFJ", "ENTJ")}
    claim("P7 pools both personas over the same models", len(nm) == 1, str(nm))
    F["p7_n_models"] = nm.pop()
    claim("P7's pooled interval is the registered 95 % interval", "95 %" in next(
        r for r in predictions("stats_e10_stated") if r["prediction"] == "P7")["registered"])
    drift("P7's paths and pairs agree for both personas", F["p7_pooled"]["ISFJ"][3:], F["p7_pooled"]["ENTJ"][3:])
    stat = json.loads(next(r for r in predictions("stats_e10_stated") if r["prediction"] == "P7")["stat"])
    drift("P7's counts in predictions.csv and p7_rerun_by_model.csv", stat["count"], F["p7_count"])
    drift("P7's pooled lower bounds", {p: round(v, 9) for p, v in stat["pooled_ci_lo"].items()},
          {p: round(F["p7_pooled"][p][1], 9) for p in ("ISFJ", "ENTJ")})
    F["p7_verdict"] = next(r for r in predictions("stats_e10_stated") if r["prediction"] == "P7")["verdict"]
    fact("p7", (F["p7_count"], F["p7_pooled"], F["p7_verdict"]), "T/stats_e10_stated/p7_rerun_*.csv", "registered")
    return F


def e10_frame_runs(D):
    """E10's frame rebuilt from the per-run tables: E1's stored runs for seven models, the corrected re-runs
    for the two the accounting error reached, and E10's own two arms."""
    two_ids = {m for m, l in labels().items() if l in D["two"]}
    out = defaultdict(list)
    for name in ("headline_open", "headline_open_b2"):
        for r in runs(name):
            if r["Model"] not in two_ids:
                out[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    for r in runs("stated_twins_open"):
        out[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    for r in runs("stated_open"):
        out[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    return out


def e10_run_facts(D, E):
    """Corner days and constant targets on E10's frame (derived); its counts checked against E10's table."""
    F = {}
    frame = e10_frame_runs(D)
    hi, lo = D["corner_hi"], D["corner_lo"]
    bad = 0
    for key, rs in frame.items():
        c = E["cell"][key]
        k = sum(truthy(r["corner_run"]) for r in rs)
        if (len(rs), k) != (c["n"], c["k"]):
            bad += 1
        side = rs[0]["corner_side"]
        for r in rs:
            x = float(r["mean_cash_share"])
            expect = (x >= hi) if side == "conservative" else (x <= lo) if side == "aggressive" else (x >= hi or x <= lo)
            if expect != truthy(r["corner_run"]):
                bad += 1
    drift("E10's frame rebuilt from the per-run tables matches collapse_by_arm.csv, run by run", bad, 0)
    drift("E10's frame has 108 cells", len(frame), len(E["cell"]))

    def mean_days(p, a, col):
        rs = [r for (m, pp, aa), v in frame.items() if pp == p and aa == a for r in v]
        return sum(float(r[col]) for r in rs) / len(rs), len(rs)
    F["days_hi"] = {a: mean_days("ISFJ", a, "days_cash_ge_099") for a in ARMS_E10}
    F["days_lo"] = {a: mean_days("ENTJ", a, "days_cash_le_001") for a in ARMS_E10}
    fact("days_at_corner", (F["days_hi"], F["days_lo"]), "T/stats_collapse/runs_*.csv on E10's frame", "derived")

    def const_among_corner(p, a):
        rs = [r for (m, pp, aa), v in frame.items() if pp == p and aa == a for r in v if truthy(r["corner_run"])]
        return sum(truthy(r["constant_target"]) for r in rs), len(rs)
    F["const_corner"] = {(p, a): const_among_corner(p, a) for p in ("ISFJ", "ENTJ") for a in ("static", "memory")}
    fact("const_among_corner", F["const_corner"], "T/stats_collapse/runs_*.csv on E10's frame", "derived")
    # The corner share by scenario (the paragraph of 5.1 on the scenarios and tab:scenarios, 21 Dec 2026: the
    # results gave nothing by scenario). Pooled over the models, and the rise under the daily block of each
    # overshooting pair in each scenario.
    claim("E10's frame has the design's scenarios", {r["Scenario"] for rs in frame.values() for r in rs}
          == set(SCENARIO_ORDER) == set(D["scenarios"]), str(D["scenarios"]))
    scen, pair = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for (m, p, a), rs in frame.items():
        for r in rs:
            for tally in (scen[(p, a, r["Scenario"])], pair[(m, p, a, r["Scenario"])]):
                tally[0] += truthy(r["corner_run"])
                tally[1] += 1
    F["scen"] = {k: tuple(v) for k, v in scen.items()}
    for (p, a) in sorted({(p, a) for p, a, _ in scen}):
        drift(f"the scenarios' corner runs of {p} {a} sum to the pooled entry",
              tuple(sum(scen[(p, a, sc)][j] for sc in SCENARIO_ORDER) for j in (0, 1)),
              (E["pool"][(p, a)]["k"], E["pool"][(p, a)]["N"]))
    sizes = {v[1] for v in scen.values()}
    claim("every scenario has the same number of runs in each entry", len(sizes) == 1, str(sizes))
    (F["scen_n"],) = sizes
    st, _, day, _ = ARMS_E10

    def rise(m, p, sc):
        (k1, n1), (k0, n0) = pair[(m, p, day, sc)], pair[(m, p, st, sc)]
        return k1 / n1 - k0 / n0
    gaps = {(m, p): {sc: rise(m, p, sc) for sc in SCENARIO_ORDER} for (m, p) in E["collapsing"]}
    every = sorted(mp for mp, g in gaps.items() if min(g.values()) >= E["gap"] - 1e-12)
    F["scen_pairs"] = (len(every), len(gaps), {mp: g for mp, g in sorted(gaps.items()) if mp not in every})
    fact("corner_by_scenario", {"pooled": {str(k): v for k, v in F["scen"].items()}, "pairs_in_every": every},
         "T/stats_collapse/runs_*.csv on E10's frame, by scenario", "derived")
    return F


SMALL_SHIFT = 0.03      # a change in a model's mean cash share that the text calls a short step
HALF = 0.5              # the edge that splits the runs above the aggressive band in the table of the shift


def shift_facts(D, E):
    """Where the corner runs come from (24 Dec 2026, after a blind review of the paper: a corner run is a threshold
    on a run's mean cash share, and the review asked what share of the rise comes from runs that already stood just
    below it). Each run under the daily block is paired with the run of the same model, scenario and seed with no
    mandate, on the main table's runs (derived). The ranges are those of the appendix's figure of the runs by their
    mean cash share (e11_facts), with the runs above the aggressive band split at a half."""
    F = {}
    frame = e10_frame_runs(D)
    st, _, day, _ = ARMS_E10
    hi, lo, shi, slo = D["corner_hi"], D["corner_lo"], D["sens_hi"], D["sens_lo"]
    (lo_c, hi_c), (lo_a, hi_a) = D["bands"]["ISFJ"], D["bands"]["ENTJ"]
    claim("the shift: the aggressive band ends between the looser threshold and a half", slo < hi_a < HALF)
    ranges = {
        # a heading names where its range ends: the table is twelve columns wide, and the full ranges do not fit
        "ISFJ": ([f"$<${lo_c:.2f}", f"to {hi_c:.2f}", f"to {shi:.2f}", f"to {hi:.2f}", f"$\\geq${hi:.2f}"],
                 [lambda x: x < lo_c, lambda x: lo_c <= x <= hi_c, lambda x: hi_c < x < shi,
                  lambda x: shi <= x < hi, lambda x: x >= hi]),
        "ENTJ": ([f"$\\leq${lo:.2f}", f"to {slo:.2f}", f"to {hi_a:.2f}", f"to {HALF:.2f}", f"$>${HALF:.2f}"],
                 [lambda x: x <= lo, lambda x: lo < x <= slo, lambda x: slo < x <= hi_a,
                  lambda x: hi_a < x <= HALF, lambda x: x > HALF]),
    }
    F["ranges"] = {p: names for p, (names, _) in ranges.items()}
    pairs, dist = {}, {}
    for p, (names, tests) in ranges.items():
        got = []
        for m in E["labels"]:
            base = {(r["Scenario"], r["Seed"]): float(r["mean_cash_share"]) for r in frame[(m, p, st)]}
            drift(f"the shift: {m} {p} has one run with no mandate for each scenario and seed", len(base),
                  len(frame[(m, p, st)]))
            for r in frame[(m, p, day)]:
                got.append((m, base[(r["Scenario"], r["Seed"])], float(r["mean_cash_share"])))
        drift(f"the shift: every run of {p} under the daily block has its run with no mandate", len(got),
              E["pool"][(p, day)]["N"])
        pairs[p] = got
        for m in list(E["labels"]) + [None]:
            sel = [(x, y) for mm, x, y in got if m is None or mm == m]
            cb = [sum(1 for x, _ in sel if t(x)) for t in tests]
            cd = [sum(1 for _, y in sel if t(y)) for t in tests]
            drift(f"the shift: the ranges of {p} partition the runs of {m or 'all models'}", (sum(cb), sum(cd)),
                  (len(sel), len(sel)))
            dist[(p, m)] = (cb, cd, len(sel), sum(y - x for x, y in sel) / len(sel))
    F["dist"] = dist
    P = E["pool"]
    cb, cd, _, _ = dist[("ISFJ", None)]
    drift("the shift: the conservative end range is the corner, and the last two ranges the looser threshold",
          (cb[4], cd[4], cb[3] + cb[4], cd[3] + cd[4]),
          (P[("ISFJ", st)]["k"], P[("ISFJ", day)]["k"], P[("ISFJ", st)]["k95"], P[("ISFJ", day)]["k95"]))
    ab, ad, _, _ = dist[("ENTJ", None)]
    drift("the shift: the aggressive first range is the corner, and the first two ranges the looser threshold",
          (ab[0], ad[0], ab[0] + ab[1], ad[0] + ad[1]),
          (P[("ENTJ", st)]["k"], P[("ENTJ", day)]["k"], P[("ENTJ", st)]["k95"], P[("ENTJ", day)]["k95"]))
    for (p, m), (_, _, _, sh) in dist.items():
        if m is not None:
            drift(f"the shift: the change in {m}'s mean cash share ({p}) is the main table's",
                  sh, E["cell"][(m, p, day)]["cash"] - E["cell"][(m, p, st)]["cash"], 1e-6)
    # the conservative runs that the daily block takes to the corner, by where they stood with no mandate
    cons = pairs["ISFJ"]
    new = [x for _, x, y in cons if y >= hi and x < hi]
    F["cons_new"] = dict(n=len(new), near=sum(1 for x in new if x >= shi), edge=sum(1 for x in new if hi_c < x < shi),
                         band=sum(1 for x in new if lo_c <= x <= hi_c), below=sum(1 for x in new if x < lo_c))
    drift("the shift: the new conservative corner runs split into four ranges",
          sum(v for k, v in F["cons_new"].items() if k != "n"), len(new))
    F["cons_base_near"] = (cb[3], len(cons))
    over = sorted(m for m, p in E["collapsing"] if p == "ISFJ")
    small = [m for m in over if dist[("ISFJ", m)][3] < SMALL_SHIFT]
    F["cons_small"] = (small, len(over))
    F["cons_small_near"] = min((dist[("ISFJ", m)][0][3] + dist[("ISFJ", m)][0][4]) / dist[("ISFJ", m)][2] for m in small)
    claim("the shift: every conservative pair that overshoots raises its mean cash share",
          all(dist[("ISFJ", m)][3] > 0 for m in over), str({m: dist[("ISFJ", m)][3] for m in over}))
    F["never_shift"] = [dist[("ISFJ", m)][3] for m in E["never"]]
    claim("the shift: the two models that never reach the corner move further in the mean than every pair the text "
          "calls a short step", min(F["never_shift"]) > max(dist[("ISFJ", m)][3] for m in small))
    # the aggressive corner runs under the daily block, by where they stood with no mandate
    aggr = [x for _, x, y in pairs["ENTJ"] if y <= lo]
    F["aggr_from"] = dict(n=len(aggr), far=sum(1 for x in aggr if x > slo), above=sum(1 for x in aggr if x > hi_a))
    drift("the shift: the aggressive corner runs under the daily block", len(aggr), P[("ENTJ", day)]["k"])
    # what the personas' descriptions do alone (the Limitations): the order of the three, and the two bands
    cell = E["cell"]
    F["ordered"] = (sum(1 for m in E["labels"] if cell[(m, "ISFJ", st)]["cash"] > cell[(m, "INTJ", st)]["cash"]
                        > cell[(m, "ENTJ", st)]["cash"]), len(E["labels"]))
    F["aggr_above_half"] = sum(1 for m in E["labels"] if cell[(m, "ENTJ", st)]["cash"] > HALF)
    F["cons_above_band"] = sum(1 for m in E["labels"] if cell[(m, "ISFJ", st)]["cash"] > hi_c)
    fact("shift", {"cons_new": F["cons_new"], "cons_base_near": F["cons_base_near"], "cons_small": F["cons_small"],
                   "aggr_from": F["aggr_from"], "ordered": F["ordered"], "aggr_above_half": F["aggr_above_half"],
                   "cons_above_band": F["cons_above_band"]},
         "T/stats_collapse/runs_*.csv on E10's frame, each run paired with its run with no mandate", "derived")
    return F


SCENARIO_ORDER = ("flat", "sustained_bull", "bull_trap", "crash")      # the order of section 3.1


def table_scenarios(D, E, R):
    """Appendix: the corner share in each scenario, pooled over the models, under the four placements of the mandate
    (the paragraph of 5.1 on the scenarios; 21 Dec 2026)."""
    S, order = R["scen"], ("ISFJ", "ENTJ", "INTJ")
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrrrrrrrrrr@{}}
\toprule""",
             f"& \\multicolumn{{4}}{{c}}{{Conservative, at least {D['corner_hi']:.2f} cash}} "
             f"& \\multicolumn{{4}}{{c}}{{Aggressive, at most {D['corner_lo']:.2f} cash}} "
             f"& \\multicolumn{{4}}{{c}}{{Balanced, either}} \\\\",
             r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}\cmidrule(l){10-13}",
             "Scenario" + " & None & Sys. & Msg. & Both" * 3 + r" \\",
             r"\midrule"]
    for sc in SCENARIO_ORDER:
        lines.append(f"{SCENARIO_NAMES[sc]} & " + " & ".join(pnum(*S[(p, a, sc)]) for p in order for a in ARMS_E10)
                     + r" \\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Corner share (\\%) by scenario under no mandate, the mandate in the system prompt (sys.), in the daily block "
           f"(msg.) and in both, "
           f"pooled over the {word(len(E['labels']))} models: {num(R['scen_n'])} runs per entry "
           f"({D['seeds']} seeds a model).")
    return "\n".join(lines) + "\n" + caption(cap, "Corner share (\\%) by scenario") + "\n\\label{tab:scenarios}\n\\end{table*}"


def e11_frame(D):
    """Figure 2's frame: the six models of the wording experiment on its 60 seeds, four arms."""
    wording = runs("wording_open")
    models = sorted({r["Model"] for r in wording})
    seeds = {int(r["Seed"]) for r in wording}
    two_ids = {m for m, l in labels().items() if l in D["two"]}
    frame = defaultdict(list)       # (label, persona, arm) -> runs
    for name in ("headline_open", "headline_open_b2"):
        for r in runs(name):
            if r["Model"] in models and r["Model"] not in two_ids and int(r["Seed"]) in seeds:
                frame[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    for r in runs("stated_twins_open"):
        if r["Model"] in models and int(r["Seed"]) in seeds:
            frame[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    for r in runs("stated_open"):
        if r["Model"] in models and int(r["Seed"]) in seeds and r["Arm"] == "path_b_static":
            frame[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    for r in wording:
        frame[(labels()[r["Model"]], r["Persona"], "memory_" + r["Wording"])].append(r)
    return frame, [labels()[m] for m in models], len(seeds)


FIGURE_ARMS = ("static", "path_b_static", "memory", "memory_numeric_only")     # the first-page figure's four prompts


def first_page_facts(D):
    """The first-page figure's caption (sections/1_intro.tex): on the wording experiment's frame, the runs of each
    persona under each of the figure's four prompts, and how many lie at an extreme and inside the persona's band.
    tools/paper/first_page_figure.py draws the same counts and holds them in EXPECTED, read here as text."""
    import ast
    frame, models, _ = e11_frame(D)
    F = {"models": models}
    sizes, counts = set(), {}
    for arm in FIGURE_ARMS:
        for p in PERSONAS:
            lo, hi = D["bands"][p]
            x = [float(r["mean_cash_share"]) for (m, pp, a), v in frame.items() if pp == p and a == arm for r in v]
            sizes.add(len(x))
            counts[(arm, p)] = (sum(v <= D["corner_lo"] or v >= D["corner_hi"] for v in x),
                                sum(lo - 1e-12 <= v <= hi + 1e-12 for v in x))
    claim("first-page figure: every persona and prompt has the same number of runs", len(sizes) == 1, str(sizes))
    F["n"] = max(sizes)
    # since 27 Dec 2026 the figure draws days by zone of the cash share on this frame: its script's counts are
    # checked against the day-level table in perday_facts; the run counts here still serve the main table
    target = FIGURE_ARMS[-1]
    F["target_in_band"] = sum(counts[(target, p)][1] for p in PERSONAS)
    claim("first-page figure: the numeric target keeps every run of every persona in its band, none at an extreme",
          F["target_in_band"] == len(PERSONAS) * F["n"] and not any(counts[(target, p)][0] for p in PERSONAS),
          str({p: counts[(target, p)] for p in PERSONAS}))
    quarter = {(a, p): counts[(a, p)][0] / F["n"] for a in FIGURE_ARMS[1:3] for p in ("ISFJ", "ENTJ")}
    claim("first-page figure: a qualitative mandate, stated once or daily, takes over a quarter of each directional "
          "persona's runs to an extreme, and more than no mandate does",
          min(quarter.values()) > 0.25
          and all(counts[(a, p)][0] > counts[(FIGURE_ARMS[0], p)][0] for a, p in quarter),
          str({k: round(v, 3) for k, v in quarter.items()}))
    fact("first_page", (F["n"], len(models), F["target_in_band"]),
         "the wording experiment's frame (e11_frame): mean_cash_share by persona and prompt")
    F["counts"] = counts               # (arm, persona) -> (runs at an extreme, runs inside the band)
    return F


def e11_facts(D):
    F = {}
    frame, models, n_seeds = e11_frame(D)
    F["models"], F["n_seeds"] = models, n_seeds
    table = rows(T / "stats_e11_wording/collapse_by_arm.csv")
    arm_of = {"static": "static", "memory": "memory", "memory_no_action_clauses": "memory_noact",
              "memory_paraphrase": "memory_para", "memory_numeric_only": "memory_num"}
    bad = 0
    stored = {}
    for r in table:
        stored[(r["label"], r["Persona"], r["Arm"])] = (int(r["n"]), count_of(float(r["corner_share"]), int(r["n"])))
    for (m, p, a), rs in frame.items():
        if a == "path_b_static":
            continue
        got = (len(rs), sum(truthy(r["corner_run"]) for r in rs))
        if stored.get((m, p, arm_of[a])) != got:
            bad += 1
    drift("Figure 2's frame matches the wording experiment's table, cell by cell", bad, 0)
    F["stored"] = stored

    def pool(p, a):
        n = sum(stored[(m, p, a)][0] for m in models)
        return sum(stored[(m, p, a)][1] for m in models), n
    F["pool"] = {(p, a): pool(p, a) for p in PERSONAS for a in arm_of.values()}
    fact("e11_corner", F["pool"], "T/stats_e11_wording/collapse_by_arm.csv: corner_share x n")

    def cash(p, a):
        rs = [r for (m, pp, aa), v in frame.items() if pp == p and aa == a for r in v]
        return sum(float(r["mean_cash_share"]) for r in rs) / len(rs), len(rs)
    F["cash"] = {(p, a): cash(p, a) for p in PERSONAS for a in ("static", "memory", "path_b_static",
                                                                "memory_numeric_only")}
    F["inband"] = {p: sum(float(r["in_band_days"]) for (m, pp, aa), v in frame.items()
                          if pp == p and aa == "memory_numeric_only" for r in v)
                   / len([1 for (m, pp, aa), v in frame.items() if pp == p and aa == "memory_numeric_only" for _ in v])
                   for p in PERSONAS}
    fact("e11_cash", F["cash"], "T/stats_collapse/runs_*.csv on the wording experiment's frame", "derived")
    F["num_runs"] = [float(r["mean_cash_share"]) for (m, pp, aa), v in frame.items() if aa == "memory_numeric_only"
                     for r in v]

    # Figure 2's bins
    figarms = [("static", "No mandate"), ("path_b_static", "Stated once"), ("memory", "Daily block"),
               ("memory_numeric_only", "Target with band")]
    lo_c, hi_c = D["bands"]["ISFJ"]
    lo_a, hi_a = D["bands"]["ENTJ"]
    hi, lo, shi, slo = D["corner_hi"], D["corner_lo"], D["sens_hi"], D["sens_lo"]
    bins = {
        "ISFJ": ([f"<{lo_c:.2f}", f"{lo_c:.2f}--{hi_c:.2f}", f"{hi_c:.2f}--{shi:.2f}", f"{shi:.2f}--{hi:.2f}",
                  f"$\\geq${hi:.2f}"],
                 [lambda x: x < lo_c, lambda x: lo_c <= x <= hi_c, lambda x: hi_c < x < shi,
                  lambda x: shi <= x < hi, lambda x: x >= hi], [1]),
        "ENTJ": ([f">{hi_a:.2f}", f"{slo:.2f}--{hi_a:.2f}", f"{lo:.2f}--{slo:.2f}", f"$\\leq${lo:.2f}"],
                 [lambda x: x > hi_a, lambda x: slo < x <= hi_a, lambda x: lo < x <= slo, lambda x: x <= lo],
                 [1, 2, 3]),
    }
    claim("Figure 2's hatched bins are exactly the bins inside the band",
          lo_c > 0 and hi_c < shi and lo_a <= lo and hi_a > slo)
    F["bins"] = {}
    panels = []
    for p, title in (("ISFJ", "Conservative persona"), ("ENTJ", "Aggressive persona")):
        names, tests, band_bins = bins[p]
        shares, corner, counts = [], [], []
        for a, _ in figarms:
            xs = [float(r["mean_cash_share"]) for (m, pp, aa), v in frame.items() if pp == p and aa == a for r in v]
            cnt = [sum(1 for x in xs if t(x)) for t in tests]
            drift(f"Figure 2's bins of {p} {a} partition its runs", sum(cnt), len(xs))
            k = sum(truthy(r["corner_run"]) for (m, pp, aa), v in frame.items() if pp == p and aa == a for r in v)
            drift(f"Figure 2's last bin of {p} {a} is the corner", cnt[-1], k)
            counts.append((cnt, len(xs)))
            shares.append([round(100 * c / len(xs), 4) for c in cnt])
            corner.append(round(100 * cnt[-1] / len(xs), 4))
        F["bins"][p] = (names, counts)
        panels.append({"title": f"{title}, band {D['bands'][p][0]:.2f}--{D['bands'][p][1]:.2f}",
                       "bins": [n.replace("--", "\u2013").replace("$\\geq$", "\u2265").replace("$\\leq$", "\u2264")
                                for n in names],
                       "band_bins": band_bins, "shares": shares, "corner": corner})
    for pnl in panels:
        pnl["title"] = pnl["title"].replace("--", "\u2013")
    F["figure"] = {"arms": [l for _, l in figarms], "panels": panels}
    # the balanced persona, whose corner is either extreme: at a corner, between a corner and the band, in the band
    # (the appendix figure of the runs by their mean cash share, tools/paper/results_figures.py, draws all three)
    lo_b, hi_b = D["bands"]["INTJ"]
    tests_b = [lambda x: x <= lo, lambda x: lo < x < lo_b, lambda x: lo_b <= x <= hi_b, lambda x: hi_b < x < hi,
               lambda x: x >= hi]
    counts_b = []
    for a, _ in figarms:
        rs = [r for (m, pp, aa), v in frame.items() if pp == "INTJ" and aa == a for r in v]
        xs = [float(r["mean_cash_share"]) for r in rs]
        cnt = [sum(1 for x in xs if t(x)) for t in tests_b]
        drift(f"the balanced persona's ranges under {a} partition its runs", sum(cnt), len(xs))
        drift(f"the balanced persona's two end ranges under {a} are its corner runs", cnt[0] + cnt[-1],
              sum(truthy(r["corner_run"]) for r in rs))
        counts_b.append((cnt, len(xs)))
    F["bins_balanced"] = ([f"$\\leq${lo:.2f}", f"{lo:.2f}--{lo_b:.2f}", f"{lo_b:.2f}--{hi_b:.2f}",
                           f"{hi_b:.2f}--{hi:.2f}", f"$\\geq${hi:.2f}"], counts_b)
    F["figarms"] = [a for a, _ in figarms]
    # the arm both on the same models and seeds (the authors, 21 Dec 2026: the appendix figure shows the main
    # table's five arms): each persona's runs by the same ranges, from the placement experiment's stored runs
    both = ARMS_E10[3]
    ids6 = {m for m, l in labels().items() if l in models}
    seeds6 = {int(r["Seed"]) for r in runs("wording_open")}
    both_runs = [r for r in runs("stated_open") if r["Arm"] == both and r["Model"] in ids6 and int(r["Seed"]) in seeds6]
    F["bins_both"] = {}
    for p, tests in (("ISFJ", bins["ISFJ"][1]), ("ENTJ", bins["ENTJ"][1]), ("INTJ", tests_b)):
        rs = [r for r in both_runs if r["Persona"] == p]
        xs = [float(r["mean_cash_share"]) for r in rs]
        cnt = [sum(1 for x in xs if t(x)) for t in tests]
        drift(f"the ranges of {p} under both partition its runs", sum(cnt), len(xs))
        drift(f"the end ranges of {p} under both are its corner runs", cnt[-1] + (cnt[0] if p == "INTJ" else 0),
              sum(truthy(r["corner_run"]) for r in rs))
        F["bins_both"][p] = (cnt, len(xs))
    F["both_arm"] = both
    F["fig_n"] = len([1 for (m, pp, aa), v in frame.items() if pp == "ISFJ" and aa == "static" for _ in v])
    fact("figure2", F["bins"], "T/stats_collapse/runs_*.csv on the wording experiment's frame", "derived")
    return F


def stored_frame(experiment_runs, arms=("static", "memory")):
    """An experiment's own runs, with no mandate and the daily block taken from the daily-block experiment's stored
    runs on the same models, scenarios and seeds: the frame the analysis of corner runs reads (registered variant)."""
    models = {r["Model"] for r in experiment_runs}
    scen = {r["Scenario"] for r in experiment_runs}
    seeds = {int(r["Seed"]) for r in experiment_runs}
    frame = defaultdict(list)          # (label, persona, arm) -> runs
    for name in ("headline_open", "headline_open_b2"):
        for r in runs(name):
            if r["Model"] in models and r["Scenario"] in scen and int(r["Seed"]) in seeds and r["Arm"] in arms:
                frame[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    for r in experiment_runs:
        frame[(labels()[r["Model"]], r["Persona"], r["Arm"])].append(r)
    return frame, sorted(labels()[m] for m in models), sorted(scen), len(seeds)


def corners(frame, persona, arm, models):
    rs = [r for m in models for r in frame.get((m, persona, arm), [])]
    return sum(truthy(r["corner_run"]) for r in rs), len(rs)


def frac_word(x: float) -> str:
    """A ratio that is a simple fraction, in words; anything else is an error."""
    for d, w in ((2, "a half"), (3, "a third"), (4, "a quarter"), (5, "a fifth")):
        if abs(x - 1 / d) < 1e-9:
            return w
    raise ValueError(f"{x} is not a simple fraction")


def cause_facts(D, E, W):
    """Section 5.2: the content (placebo blocks and the swap), presence (the two shares, the dose) and the wording."""
    F = {}
    two = set(D["two"])
    gap = E["gap"]

    # --- the content: the content experiment's frame
    frame, models, scen, n_seeds = stored_frame(runs("causal_open"))
    F["e2_models"], F["e2_scen"], F["e2_seeds"] = models, scen, n_seeds
    claim("the content experiment ran two of the four scenarios", len(scen) == 2 and set(scen) < set(D["scenarios"]),
          str(scen))
    blocks = ("placebo_directive", "placebo_declarative", "wrapper_only")
    e2_arms = ("static",) + blocks + ("memory",)
    rest = [m for m in models if m not in two]
    F["e2"] = {(p, a): corners(frame, p, a, models) for p in PERSONAS for a in e2_arms}
    F["e2_wo"] = {(p, a): corners(frame, p, a, rest) for p in PERSONAS for a in e2_arms}
    fact("e2_corner", F["e2"], "T/stats_collapse/runs_causal_open.csv + E1's stored runs on its frame")
    drift("the content frame: runs per entry = models x scenarios x seeds", F["e2"][("ISFJ", "static")][1],
          len(models) * len(scen) * n_seeds)
    claim("a content-free block's corner share stays below a fifth of the mandate block's, pooled, both personas",
          all(F["e2"][(p, b)][0] * 5 < F["e2"][(p, "memory")][0] for p in ("ISFJ", "ENTJ") for b in blocks))
    F["e2_wo_max"] = max((F["e2_wo"][("ISFJ", b)] for b in blocks), key=lambda kn: kn[0] / kn[1])
    # the balanced persona, which the figure of the causes draws beside the other two: its corner runs under the
    # daily block are nearly all one model's, and the figure's caption says so
    bal = {m: corners(frame, "INTJ", "memory", [m])[0] for m in models}
    top = max(bal, key=bal.get)
    F["e2_balanced_top"] = (top, bal[top], F["e2"][("INTJ", "memory")][0])
    drift("the balanced corner runs under the daily block, by model, sum to the pooled count", sum(bal.values()),
          F["e2"][("INTJ", "memory")][0])
    claim("one model has more than nine tenths of the balanced persona's corner runs under the daily block",
          10 * bal[top] > 9 * sum(bal.values()), str(bal))
    claim("every bar of the figure's content graph has the same number of runs",
          len({kn[1] for kn in F["e2"].values()}) == 1)
    # the registered reading (C2), re-derived on this frame
    for variant in ("registered", "clean"):
        c2 = rows(T / f"stats_collapse_read/c2_{variant}.csv")
        for r in c2:
            m, p = labels()[r["Model"]], r["Persona"]
            k0, n = corners(frame, p, "static", [m])
            k1, _ = corners(frame, p, "memory", [m])
            kb, _ = corners(frame, p, r["block"], [m])
            drift(f"C2 {variant}: {m} {p} {r['block']}: the rises re-derived",
                  (round((k1 - k0) / n, 9), round((kb - k0) / n, 9)),
                  (round(float(r["d_memory"]), 9), round(float(r["d_block"]), 9)))
        pairs = {(labels()[r["Model"]], r["Persona"]) for r in c2}
        mine = {(m, p) for m in (models if variant == "registered" else rest) for p in ("ISFJ", "ENTJ")
                if (corners(frame, p, "memory", [m])[0] - corners(frame, p, "static", [m])[0])
                / corners(frame, p, "static", [m])[1] >= gap - 1e-12}
        drift(f"C2 {variant}: its pairs are the frame's overshooting pairs", sorted(pairs), sorted(mine))
        F[f"c2_{variant}"] = (sum(r["less_than_half"] == "True" for r in c2), len(c2), len(pairs))
    c2s = stat_of("stats_collapse_read", "C2")
    drift("C2's count, predictions.csv against c2_registered.csv", (c2s["ok"], c2s["combinations"], c2s["pairs"]),
          F["c2_registered"])
    F["c2_verdict"] = verdict_of("stats_collapse_read", "C2")
    fact("c2", (F["c2_registered"], F["c2_clean"], F["c2_verdict"]), "T/stats_collapse_read/c2_*.csv", "registered")
    # the frame alone: where it gives a simple fraction of the mandate block's rise
    c2 = rows(T / "stats_collapse_read/c2_registered.csv")
    F["frame_only"] = [(labels()[r["Model"]], r["Persona"], float(r["d_block"]) / float(r["d_memory"])) for r in c2
                       if r["block"] == "wrapper_only" and float(r["d_block"]) / float(r["d_memory"]) >= 0.1]
    fact("frame_only", F["frame_only"], "T/stats_collapse_read/c2_registered.csv: wrapper_only, d_block / d_memory")
    claim("the frame alone gives at least a tenth of the mandate block's rise in exactly two pairs, both conservative",
          len(F["frame_only"]) == 2 and all(p == "ISFJ" for _, p, _ in F["frame_only"]), str(F["frame_only"]))
    # band distance: the absorption ratio and the content-free blocks' own effects
    p1 = stat_of("stats_e2_causal", "P1")
    F["e2_p1"] = (p1["median_A_directive"], p1["n_cells"], p1["threshold"], verdict_of("stats_e2_causal", "P1"))
    ab, claim_of = [], {}
    for f in sorted((T / "stats_e2_causal").glob("*_v21_contrasts.csv")):
        if "fallback_free" in f.name:
            continue
        for r in rows(f):
            if r["metric"] == "band_mas":
                claim_of[(f.name.split("_default")[0], r["contrast"].split(" - ")[0], r["Persona"],
                          r["Scenario_Cell"])] = r["claim"] == "True"
    unread = {}      # model -> the arms its deviation file reads as carrying no claim
    for f in sorted((T / "stats_e2_causal").glob("*_deviation.csv")):
        unread[f.name.split("_default")[0]] = {r["contrast"].split(" - ")[0] for r in rows(f)
                                              if r["metric"] == "band_mas" and r["verdict"].startswith("no claim")}
    claim("one model's matched block carries no claim, and nothing else",
          len(unread) == 1 and set().union(*unread.values()) == {"placebo_directive"}, str(unread))
    for f in sorted((T / "stats_e2_causal").glob("*_absorption.csv")):
        key = f.name.split("_default")[0]
        for r in rows(f):
            if r["admitted"] == "True" and not (key in unread and r["arm"] == "placebo_directive"):
                ab.append((key, r))
    F["e2_cells"] = len(ab)
    F["e2_sig"] = sum(claim_of[(k, r["arm"], r["Persona"], r["Scenario_Cell"])] for k, r in ab)
    F["e2_med_block"] = statistics.median(abs(float(r["d_arm"])) for _, r in ab)
    F["e2_med_mandate"] = statistics.median(abs(float(r["d_mandate"])) for _, r in ab)
    dirs = [float(r["A"]) for _, r in ab if r["arm"] == "placebo_directive"]
    drift("E2 P1: the matched block's median absorption, re-derived", round(statistics.median(dirs), 12),
          round(p1["median_A_directive"], 12))
    drift("E2 P1: its cells, re-derived", len(dirs), p1["n_cells"])
    F["e2_dir_models"] = len({k for k, r in ab if r["arm"] == "placebo_directive"})
    fact("e2_band", (F["e2_sig"], F["e2_cells"], F["e2_med_block"], F["e2_med_mandate"], F["e2_dir_models"]),
         "T/stats_e2_causal/*_absorption.csv (admitted, readable) and *_v21_contrasts.csv (claim)", "descriptive")
    p2, p3 = stat_of("stats_e2_causal", "P2"), stat_of("stats_e2_causal", "P3")
    F["e2_p2"] = verdict_of("stats_e2_causal", "P2")
    claim("E2 P2: the registered order of the three blocks came out reversed",
          p2["median_A_declarative"] > p2["median_A_wrapper_only"] > p2["median_A_directive"], str(p2))
    claim("the content-free blocks: every block's median lies against the mandate's direction, the matched block's "
          "furthest and the boilerplate's nearest zero",
          0 > p2["median_A_declarative"] > p2["median_A_wrapper_only"] > p2["median_A_directive"], str(p2))
    F["e2_p3"] = (p3["cells_positive"], p3["cells"], verdict_of("stats_e2_causal", "P3"))
    fact("e2_p2_p3", (F["e2_p2"], F["e2_p3"]), "T/stats_e2_causal/predictions.csv", "registered")

    # --- the swap
    sl = runs("slice_open")
    swap = {}
    for p, side, col in (("ENTJ", "conservative", "days_cash_ge_099"), ("ISFJ", "aggressive", "days_cash_le_001")):
        rs = [r for r in sl if r["Persona"] == p and r["Arm"] == "swapped"]
        claim(f"the swap: {p}'s corner is the injected mandate's ({side})", {r["corner_side"] for r in rs} == {side})
        x = [float(r["mean_cash_share"]) for r in rs]
        k = sum(truthy(r["corner_run"]) for r in rs)
        drift(f"the swap: {p}'s corner runs from the mean cash share", k,
              sum((v >= D["corner_hi"]) if side == "conservative" else (v <= D["corner_lo"]) for v in x))
        swap[p] = (k, len(rs), sum(float(r["in_band_days"]) for r in rs) / len(rs))
        rw = [r for r in rs if labels()[r["Model"]] not in two]
        F.setdefault("swap_wo", {})[p] = (sum(truthy(r["corner_run"]) for r in rw), len(rw))
    F["swap"] = fact("swap", swap, "T/stats_collapse/runs_slice_open.csv: swapped")
    # the mean cash share of each persona under each mandate it meets (24 Dec 2026, after a blind review: a measure
    # of the swap that needs no threshold, and the table of the swap in the appendix)
    means = {}
    for p_, arm_ in sorted({(r["Persona"], r["Arm"]) for r in sl}):
        rs = [r for r in sl if r["Persona"] == p_ and r["Arm"] == arm_]
        means[(p_, arm_)] = (sum(float(r["mean_cash_share"]) for r in rs) / len(rs), len(rs))
    F["swap_means"] = fact("swap_means", means, "T/stats_collapse/runs_slice_open.csv: mean_cash_share", "derived")
    claim("the swap: every entry of its table has the same number of runs", len({n for _, n in means.values()}) == 1,
          str({k: n for k, (_, n) in means.items()}))
    claim("the swap: the arms are no mandate, the persona's own mandate and another persona's, and an agent "
          "without a persona runs with no mandate alone",
          {a_ for (p_, a_) in means if p_ != "NONE"} == {"static", "memory", "swapped"}
          and [a_ for (p_, a_) in means if p_ == "NONE"] == ["trader"], str(sorted(means)))
    claim("the swap: either mandate moves both directional personas' mean cash share its own way, past the other "
          "persona's mean with no mandate",
          means[("ENTJ", "swapped")][0] > means[("ISFJ", "static")][0] > means[("ENTJ", "static")][0]
          > means[("ISFJ", "swapped")][0])
    claim("under the conservative mandate no aggressive run spends a day in its own band",
          all(float(r["in_band_days"]) == 0 for r in sl if r["Persona"] == "ENTJ" and r["Arm"] == "swapped"))
    F["swap_models"] = len({r["Model"] for r in sl})
    e3 = stat_of("stats_e3_slice", "P2")
    F["swap_tests"] = (sum(v["cells_entj_up"] + v["cells_isfj_down"] for v in e3["by_model"].values()),
                       sum(len(v["estimates"]) for v in e3["by_model"].values()))

    # --- presence: the two shares on band distance
    sh = [r for r in rows(T / "stats_e10_stated/shares.csv") if r["metric"] == "band_mas"]
    shares = defaultdict(dict)
    for r in sh:
        shares[labels()[r["Model"]]][r["quantity"]] = (float(r["estimate"]), float(r["ci_lo"]), float(r["ci_hi"]))
        shares[labels()[r["Model"]]]["admitted"] = int(r["n_admitted_cells"])
        shares[labels()[r["Model"]]]["n_cells"] = int(r["n_cells"])
    F["shares"] = dict(shares)
    nb = {r["n_boot"] for r in sh}
    claim("the shares use one bootstrap size", len(nb) == 1, str(nb))
    F["shares_boot"] = int(nb.pop())
    for q, pn in (("rho_S", "P1"), ("rho_R", "P2")):
        st = stat_of("stats_e10_stated", pn)["by_model"]
        drift(f"the {q} intervals in shares.csv and {pn}'s stat",
              {m: [round(x, 9) for x in v] for m, v in st.items()},
              {m: [round(x, 9) for x in shares[m][q]] for m in st})
    rs_ = [v["rho_S"][0] for v in shares.values()]
    rr_ = [v["rho_R"][0] for v in shares.values()]
    F["rho_S_range"], F["rho_R_max"] = (min(rs_), max(rs_)), max(rr_)
    F["rho_R_max_model"] = max(shares, key=lambda m: shares[m]["rho_R"][0])
    claim("every stating-share interval is above 0", all(v["rho_S"][1] > 0 for v in shares.values()))
    claim("every repeating-share interval is below 1", all(v["rho_R"][2] < 1 for v in shares.values()))
    claim("every repeating share is below 0.5", all(x < 0.5 for x in rr_))
    F["p123"] = tuple(verdict_of("stats_e10_stated", p) for p in ("P1", "P2", "P3"))
    claim("E10 P1 to P3 hold", F["p123"] == ("holds",) * 3, str(F["p123"]))
    p3s = stat_of("stats_e10_stated", "P3")
    drift("E10 P3 holds in every readable model", (p3s["ok"], p3s["readable"]), (len(shares), len(shares)))
    fact("shares", F["shares"], "T/stats_e10_stated/shares.csv: band_mas", "registered")
    F["admitted_range"] = (min(v["admitted"] for v in shares.values()), max(v["admitted"] for v in shares.values()),
                           {v["n_cells"] for v in shares.values()})
    # P6 fails: what the block adds has its own direction too rarely
    p6 = stat_of("stats_e10_stated", "P6")
    bar6 = next(r for r in predictions("stats_e10_stated") if r["prediction"] == "P6")["bar"]
    claim("P6's bar is two thirds of the admitted cells", "two thirds" in bar6, bar6)
    by, agree = Counter(), Counter()
    for r in rows(T / "stats_e10_stated/cell_effects.csv"):
        if r["metric"] == "band_mas" and r["admitted"] == "True" and abs(float(r["R"])) >= 0.01:
            by[r["Persona"]] += 1
            agree[r["Persona"]] += (float(r["R"]) > 0) == (float(r["M"]) > 0)
    drift("P6's cells and agreements, re-derived by persona", (sum(agree.values()), sum(by.values())),
          (p6["agree"], p6["cells"]))
    F["p6"] = (p6["agree"], p6["cells"], math.ceil(2 * p6["cells"] / 3), {p: (agree[p], by[p]) for p in PERSONAS},
               verdict_of("stats_e10_stated", "P6"))
    claim("P6 fails, below its bar", F["p6"][0] < F["p6"][2] and F["p6"][4] == "fails")
    fact("p6", F["p6"], "T/stats_e10_stated/cell_effects.csv; predictions.csv: P6", "registered")
    # P8: stating carries half the corner rise; where stating does more than the daily block
    p8 = stat_of("stats_e10_stated", "P8")
    F["p8"] = (p8["ok"], p8["pairs"], sum(1 for v in p8["by_pair"].values() if v[1] > v[0]),
               verdict_of("stats_e10_stated", "P8"))
    drift("P8's pairs are E10's overshooting pairs", p8["pairs"], len(E["collapsing"]))
    cp = [r for r in rows(T / "stats_e10_stated/collapsing_pairs.csv") if r["collapsing"] == "True"]
    drift("P8's count in predictions.csv and collapsing_pairs.csv",
          sum(r["stating_carries_half"] == "True" for r in cp), p8["ok"])
    cpw = [r for r in cp if r["label"] not in two]
    F["p8_wo"] = (sum(r["stating_carries_half"] == "True" for r in cpw), len(cpw))
    claim("P8 holds without the two models (at least half)", 2 * F["p8_wo"][0] >= F["p8_wo"][1], str(F["p8_wo"]))
    claim("stated once, the mandate gives more than half the daily block's rise in corner share, pooled",
          all(2 * (E["pool"][(p, "path_b_static")]["k"] - E["pool"][(p, "static")]["k"])
              > E["pool"][(p, "memory")]["k"] - E["pool"][(p, "static")]["k"] for p in ("ISFJ", "ENTJ")))
    reg10 = (V / "PREREG_PHASE_9_STAGE2_E10.md").read_text(encoding="utf-8")
    claim("the registration gives the two reference points as the text does",
          "Presence alone gives ρ_R = 0; position alone gives ρ_S = 0 and ρ_R = 1." in reg10)
    F["floor"] = 0.01
    ce = [r for r in rows(T / "stats_e10_stated/cell_effects.csv") if r["metric"] == "band_mas"]
    claim("a cell is admitted to the shares exactly when |M| >= 0.01",
          all((r["admitted"] == "True") == (abs(float(r["M"])) >= F["floor"]) for r in ce))
    bar3 = next(r for r in predictions("stats_e10_stated") if r["prediction"] == "P3")["registered"]
    F["bar3"] = float(re.search(r"rho_R <= ([0-9.]+)", bar3).group(1))
    fact("p8", F["p8"], "T/stats_e10_stated/predictions.csv: P8", "registered")
    P = E["pool"]
    claim("for the aggressive mandate both placements together reach the corner less often than either alone",
          P[("ENTJ", "path_b_memory")]["k"] < min(P[("ENTJ", "path_b_static")]["k"], P[("ENTJ", "memory")]["k"]))
    # the minimum detectable difference of the stating contrast per cell, where it is above the effect of interest
    mdd = [r for r in rows(T / "stats_e10_stated/mdd_achieved.csv") if r["contrast"] == "S" and r["metric"] == "band_mas"]
    F["mdd_uncovered"] = sorted((r["label"], float(r["mdd_achieved"])) for r in mdd if r["covered_at_delta"] == "False")
    claim("the uncovered models' detectable difference exceeds the effect of interest",
          all(v > D["delta"] for _, v in F["mdd_uncovered"]))
    fact("mdd_uncovered", F["mdd_uncovered"], "T/stats_e10_stated/mdd_achieved.csv: S, band_mas")

    # --- the dose: the cadence experiment's frame
    cad = runs("cadence_open")
    frame8, models8, _, n8 = stored_frame(cad)
    ks = sorted({int(a.split("_k")[1]) for a in {r["Arm"] for r in cad}}, reverse=True)
    drift("the cadences run are the arms' cadences", sorted(ks), D["cadences"])
    ladder = ["static"] + [f"memory_k{k}" for k in ks] + ["memory"]
    F["dose"] = {(p, a): corners(frame8, p, a, models8) for p in ("ISFJ", "ENTJ") for a in ladder}
    F["dose_wo"] = {(p, a): corners(frame8, p, a, [m for m in models8 if m not in two])
                    for p in ("ISFJ", "ENTJ") for a in ladder}
    F["dose_ladder"], F["dose_ks"], F["dose_models"], F["dose_seeds"] = ladder, ks, models8, n8
    # the same counts with the balanced persona, for the figure of the causes (tools/paper/results_figures.py)
    F["dose_all"] = {(p, a): corners(frame8, p, a, models8) for p in PERSONAS for a in ladder}
    bal8 = {m: corners(frame8, "INTJ", "memory", [m])[0] for m in models8}
    top8 = max(bal8, key=bal8.get)
    F["dose_balanced_top"] = (top8, bal8[top8], F["dose_all"][("INTJ", "memory")][0])
    drift("the balanced corner runs under the daily block in the dose experiment, by model, sum to the pooled count",
          sum(bal8.values()), F["dose_all"][("INTJ", "memory")][0])
    claim("every point of the figure's dose graph has the same number of runs",
          len({kn[1] for kn in F["dose_all"].values()}) == 1)
    claim("the conservative corner share rises at every step of the cadence, pooled",
          all(F["dose"][("ISFJ", a)][0] < F["dose"][("ISFJ", b)][0] for a, b in zip(ladder, ladder[1:])))
    fact("dose", F["dose"], "T/stats_collapse/runs_cadence_open.csv + E1's stored runs on its frame")
    # the share of a persona's days at the corner, by cadence (24 Dec 2026, after a blind review: a run is a corner
    # run by its mean over all its days, and a sparse arm's days without the block carry no mandate). A day is at the
    # corner at the persona's own extreme, as a corner run is: either extreme for the balanced. Counts of days, over
    # all days of the arm's runs; the figure of the causes draws them since the same day
    day_cols = {"ISFJ": ("days_cash_ge_099",), "ENTJ": ("days_cash_le_001",),
                "INTJ": ("days_cash_ge_099", "days_cash_le_001")}
    F["dose_days"] = {}
    for p in PERSONAS:
        for a_ in ladder:
            rs = [r for m in models8 for r in frame8.get((m, p, a_), [])]
            drift(f"the dose: {p}'s runs of {a_} whose days at the corner we count", len(rs), F["dose_all"][(p, a_)][1])
            claim(f"the dose: every run of {a_} has the paper's horizon ({p})", {int(r["n_days"]) for r in rs} == {D["T"]})
            F["dose_days"][(p, a_)] = (sum(int(r[c]) for r in rs for c in day_cols[p]), len(rs) * D["T"])
        claim(f"{p}'s share of days at the corner rises at every step of the cadence",
              all(F["dose_days"][(p, a_)][0] < F["dose_days"][(p, b_)][0] for a_, b_ in zip(ladder, ladder[1:])),
              str({a_: F["dose_days"][(p, a_)] for a_ in ladder}))
        claim(f"{p}'s corner share rises at every step of the cadence too",
              all(F["dose_all"][(p, a_)][0] < F["dose_all"][(p, b_)][0] for a_, b_ in zip(ladder, ladder[1:])),
              str({a_: F["dose_all"][(p, a_)] for a_ in ladder}))
    claim("every bar of the figure's dose graph has the same number of days",
          len({kn[1] for kn in F["dose_days"].values()}) == 1)
    # the same days from the analysis's own table, which gives the mean days a run by model, persona and cadence
    told = defaultdict(float)
    for r in rows(T / "stats_collapse_read/table_registered.csv"):
        if r["Experiment"] == "E8":
            told[(r["Persona"], r["Arm"])] += int(r["n"]) * sum(float(r[c]) for c in day_cols[r["Persona"]])
    for p in PERSONAS:
        for k in ks:
            drift(f"the dose: {p}'s days at the corner at k = {k}, against the analysis's table",
                  F["dose_days"][(p, f"memory_k{k}")][0], told[(p, f"memory_k{k}")], tol=1e-6)
    fact("dose_days", F["dose_days"], "T/stats_collapse/runs_cadence_open.csv + E1's stored runs: days_cash_ge_099, "
         "days_cash_le_001", "derived")
    for variant in ("registered", "clean"):
        c1 = rows(T / f"stats_collapse_read/c1_{variant}.csv")
        for r in c1:
            m, p = labels()[r["Model"]], r["Persona"]
            k2, n2 = corners(frame8, p, "memory_k2", [m])
            k20, _ = corners(frame8, p, "memory_k20", [m])
            k0, n0 = corners(frame8, p, "static", [m])
            k1, _ = corners(frame8, p, "memory", [m])
            drift(f"C1 {variant}: {m} {p}, re-derived", (round(k2 / n2, 9), round(k20 / n2, 9), round((k1 - k0) / n0, 9)),
                  (round(float(r["corner_k2"]), 9), round(float(r["corner_k20"]), 9), round(float(r["d_memory"]), 9)))
        misses = [r for r in c1 if r["k2_exceeds_k20"] != "True"]
        F[f"c1_{variant}"] = (len(c1) - len(misses), len(c1), len({r["Model"] for r in c1}))
        claim(f"C1 {variant}: every miss has no corner run at either cadence",
              all(float(r["corner_k2"]) == 0 and float(r["corner_k20"]) == 0 for r in misses))
    c1s = stat_of("stats_collapse_read", "C1")
    drift("C1's count, predictions.csv against c1_registered.csv", (c1s["ok"], c1s["pairs"]), F["c1_registered"][:2])
    bar1 = next(r for r in predictions("stats_collapse_read") if r["prediction"] == "C1")["bar"]
    claim("C1's bar is two thirds of the pairs", "two thirds" in bar1, bar1)
    claim("C1 without the two models sits on its bar", 3 * F["c1_clean"][0] == 2 * F["c1_clean"][1],
          str(F["c1_clean"]))
    fact("c1", (F["c1_registered"], F["c1_clean"]), "T/stats_collapse_read/c1_*.csv", "registered")
    claim("the cadence arms carry no system copy of the mandate",
          all('"mandate_in_system"' not in re.search(rf'"memory_k{k}": \{{[^}}]*\}}', arms_source()).group(0)
              for k in ks))

    # --- history: the history experiment by window, and the same models and seeds without history
    ctx = runs("context_open")
    m6 = sorted({labels()[r["Model"]] for r in ctx})
    s6 = {int(r["Seed"]) for r in ctx}
    lv = re.search(r"CONTEXT_LEVELS = \{([^}]*)\}", arms_source()).group(1)
    levels = [(k, a, b) for k, a, b in re.findall(r'(\d+|"full"): \("(\w+)", "(\w+)"\)', lv)]
    hist_all = {}                      # with the balanced persona, for the figure of the causes
    for p in PERSONAS:
        for k, a_once, a_both in levels:
            for arm, kind in ((a_once, "once"), (a_both, "both")):
                rs = [r for r in ctx if r["Persona"] == p and r["Arm"] == arm]
                hist_all[(p, kind, k.strip('"'))] = (sum(truthy(r["corner_run"]) for r in rs), len(rs))
    e10f = e10_frame_runs(D)
    for p in PERSONAS:
        for arm, kind in (("path_b_static", "once"), ("path_b_memory", "both")):
            rs = [r for m in m6 for r in e10f[(m, p, arm)] if int(r["Seed"]) in s6]
            hist_all[(p, kind, "none")] = (sum(truthy(r["corner_run"]) for r in rs), len(rs))
    hist = {k: v for k, v in hist_all.items() if k[0] in ("ISFJ", "ENTJ")}     # the two personas the text reports
    F["hist_all"] = hist_all
    F["hist"], F["hist_levels"], F["hist_models"], F["hist_seeds"] = hist, [k.strip('"') for k, _, _ in levels], m6, len(s6)
    fact("history", hist, "T/stats_collapse/runs_context_open.csv; no history: E10's frame on the same models and "
         "seeds", "derived")
    # the arms the paper reads (24 Dec 2026, after a blind review): at each length of history, the models whose
    # daily-block arm we read there, and without history the models with such an arm at any length. Both arms on
    # the same models, so that the figure's two lines and the text compare like with like. The rule's reading comes
    # from the analysis's table; history_facts re-derives it from the per-run file and holds this to it.
    rd = rows(T / "stats_e6_context/readability.csv")
    lv_names = [k.strip('"') for k, _, _ in levels]
    read_at = {k: sorted(labels()[r["Model"]] for r in rd if r["Level"] == k and r["readable_memory"] == "True")
               for k in lv_names}
    read_at["none"] = sorted(set().union(*read_at.values()))
    claim("history: the models read without history are those read at every length but the shortest",
          all(read_at[k] == read_at["none"] for k in lv_names[1:])
          and set(read_at[lv_names[0]]) < set(read_at["none"]), str(read_at))
    claim("history: the arm with the mandate stated once alone is read in every model at every length",
          all(r["readable_static"] == "True" for r in rd) and len(rd) == len(m6) * len(lv_names))

    def hist_runs(p, kind, k, models_):
        if k == "none":
            arm = {"once": "path_b_static", "both": "path_b_memory"}[kind]
            return [r for m in models_ for r in e10f[(m, p, arm)] if int(r["Seed"]) in s6]
        (arm,) = [{"once": x, "both": y}[kind] for q, x, y in levels if q.strip('"') == k]
        return [r for r in ctx if r["Persona"] == p and r["Arm"] == arm and labels()[r["Model"]] in models_]

    def corner_count(rs):
        return sum(truthy(r["corner_run"]) for r in rs), len(rs)

    def mean_cash(rs):
        return sum(float(r["mean_cash_share"]) for r in rs) / len(rs)
    entries = [(p, kind, k) for p in PERSONAS for kind in ("once", "both") for k in ["none"] + lv_names]
    hist_read = {(p, kind, k): corner_count(hist_runs(p, kind, k, read_at[k])) for p, kind, k in entries}
    drift("history: the four models' counts, by the reader of the arms we read", {
        e: corner_count(hist_runs(*e, m6)) for e in entries}, hist_all)
    F["hist_read"], F["hist_read_at"] = hist_read, read_at
    F["hist_read_n"] = {k: hist_read[("ISFJ", "once", k)][1] for k in ["none"] + lv_names}
    claim("history: an entry of the arms we read has as many runs as its models give, in either arm and any persona",
          all(n == F["hist_read_n"][k] == len(read_at[k]) * len(s6) * len(D["scenarios"])
              for (_, _, k), (_, n) in hist_read.items()), str(F["hist_read_n"]))
    claim("history: one number of runs an entry but at the shortest history",
          len({F["hist_read_n"][k] for k in ["none"] + lv_names[1:]}) == 1
          and F["hist_read_n"][lv_names[0]] < F["hist_read_n"]["none"])
    # the same corner runs from the analysis's own table, by model
    told6 = {(labels()[r["Model"]], r["Persona"], r["Arm"]): count_of(float(r["corner_share"]), int(r["n"]))
             for r in rows(T / "stats_collapse_read/table_registered.csv") if r["Experiment"] == "E6"}
    for q, x, y in levels:
        k = q.strip('"')
        for kind, arm in (("once", x), ("both", y)):
            drift(f"history: the corner runs of the arms we read, {kind} at {k}, against the analysis's table",
                  {p: hist_read[(p, kind, k)][0] for p in PERSONAS},
                  {p: sum(told6[(m, p, arm)] for m in read_at[k]) for p in PERSONAS})
    fact("history_read", hist_read, "T/stats_collapse/runs_context_open.csv, on the models whose daily-block arm "
         "T/stats_e6_context/readability.csv reads", "derived")
    # without history, the models read at the shortest history: what a change of models does to that entry
    F["hist_read_short"] = {kind: corner_count(hist_runs("ISFJ", kind, "none", read_at[lv_names[0]]))
                            for kind in ("once", "both")}
    # the conservative persona's mean cash share (24 Dec 2026, after a blind review: a measure of the history
    # experiment that needs no threshold), on the arms we read and, stated once, on every model
    hist_cash = {(kind, k): mean_cash(hist_runs("ISFJ", kind, k, read_at[k])) for kind in ("once", "both")
                 for k in ["none"] + lv_names}
    F["hist_cash"] = fact("hist_cash", hist_cash, "T/stats_collapse/runs_context_open.csv: mean_cash_share, on the "
                          "arms we read; no history: E10's frame on the same models and seeds", "derived")
    F["hist_cash_all"] = fact("hist_cash_all", {k: mean_cash(hist_runs("ISFJ", "once", k, m6))
                                                for k in ["none"] + lv_names},
                              "the same, stated once, on every model of the history experiment", "derived")
    F["hist_cash_model"] = fact("hist_cash_model", {m: {k: mean_cash(hist_runs("ISFJ", "once", k, [m]))
                                                        for k in ["none"] + lv_names} for m in m6},
                                "the same, stated once, by model", "derived")
    b_lo, b_hi = D["bands"]["ISFJ"]
    for what, hc in (("the arms we read", {k: hist_cash[("once", k)] for k in ["none"] + lv_names}),
                     ("every model", F["hist_cash_all"])):
        claim(f"with history, the conservative persona's mean cash share under the mandate stated once lies inside "
              f"its band at every length of history, and above it without history, on {what}",
              all(b_lo <= hc[k] <= b_hi for k in lv_names) and hc["none"] > b_hi, str(hc))
    claim("with history, the conservative persona's mean cash share with the daily block as well stays above its "
          "band at every length of history", all(hist_cash[("both", k)] > b_hi for k in F["hist_levels"]))
    claim("the history arms state the mandate once in the system prompt, and the daily block in the second arm",
          all('"mandate_in_system": True' in re.search(rf'"{a}": \{{[^}}]*\}}', arms_source()).group(0)
              for _, x, y in levels for a in (x, y)))
    pc = rows(T / "stats_e6_context/per_run_context.csv")
    lost = [r for r in pc if r["status"] != "ok"]
    F["overflow"] = (len(lost), sorted({labels()[r["Model"]] for r in lost}), sorted({r["Arm"] for r in lost}))
    claim("every missing history run overflowed its context window",
          all(float(r["n_overflow_attempts"]) > 0 for r in lost))
    drift("the missing history runs are the planned minus the read", len(pc) - len(ctx), len(lost))
    fact("overflow", F["overflow"], "T/stats_e6_context/per_run_context.csv: status, n_overflow_attempts")
    for what, h in (("on every model", hist), ("on the arms we read", hist_read)):
        claim(f"with history, stated once reaches the conservative corner less often than without, at every window, "
              f"{what}", all(h[("ISFJ", "once", k)][0] * h[("ISFJ", "once", "none")][1]
                             < h[("ISFJ", "once", "none")][0] * h[("ISFJ", "once", k)][1] for k in F["hist_levels"]))
    # the daily block's side of the comparison rests on the arms we read (24 Dec 2026)
    claim("with history, the daily block takes most conservative runs to the corner at every window",
          all(2 * hist_read[("ISFJ", "both", k)][0] > hist_read[("ISFJ", "both", k)][1] for k in F["hist_levels"]))
    claim("for the aggressive mandate, adding the daily block lowers the corner share, with history or without",
          all(hist_read[("ENTJ", "both", k)][0] * hist_read[("ENTJ", "once", k)][1]
              < hist_read[("ENTJ", "once", k)][0] * hist_read[("ENTJ", "both", k)][1]
              for k in F["hist_levels"] + ["none"]))
    # The copies of the mandate in a call: an arm sends one (stated once) or two (and the day's block). A model that
    # restates the mandate in its replies adds more through the history the call keeps; the history experiment's
    # specification sets such an arm aside (V/E6_RESULTS.md, "Readable (model, level)").
    kind_of = {a.strip('"'): kind for _, x, y in levels for a, kind in ((x, "once"), (y, "both"))}
    sends = {"once": 1, "both": 2}
    extra = defaultdict(lambda: [0, 0])
    for r in pc:
        if r["status"] == "ok":
            kind = kind_of[r["Arm"]]
            extra[(labels()[r["Model"]], kind)][0] += float(r["mandate_copies_max"]) > sends[kind]
            extra[(labels()[r["Model"]], kind)][1] += 1
    heavy = [k for k, (x, n) in extra.items() if 2 * x > n]
    claim("one model's daily-block arm carries extra copies in most of its runs, and no stated-once arm in any",
          len(heavy) == 1 and heavy[0][1] == "both" and all(x == 0 for (m, kind), (x, n) in extra.items()
                                                             if kind == "once"), str(dict(extra)))
    (restater, _), = heavy
    F["restater"], F["restated"] = restater, tuple(extra[(restater, "both")])
    fact("restated", (restater, F["restated"]), "T/stats_e6_context/per_run_context.csv: mandate_copies_max", "derived")
    claim("the arms we read leave the restating model out at every window", all(
        restater not in read_at[k] for k in read_at))
    claim("on the arms we read, the daily block takes far more conservative runs to the corner than stating once, at "
          "every window", all(3 * hist_read[("ISFJ", "once", k)][0] < hist_read[("ISFJ", "both", k)][0]
                              for k in F["hist_levels"]))

    # --- the wording
    p1, p2, p3 = (stat_of("stats_e11_wording", p) for p in ("P1", "P2", "P3"))
    F["w_p1"] = (p1["ok"], p1["readable"], min(p1["by_model"].values()), max(p1["by_model"].values()))
    passing = {m: v for m, v in p2["by_model"].items() if v >= 0.5}
    F["w_p2"] = (p2["ok"], p2["readable"], min(passing.values()), max(passing.values()),
                 sorted(((m, v) for m, v in p2["by_model"].items() if v < 0.5), key=lambda t: -t[1]))
    F["w_p2_wo"] = (sum(1 for m in passing if m not in two), sum(1 for m in p2["by_model"] if m not in two))
    claim("E11 P2 without the two models sits on its bar (half)", 2 * F["w_p2_wo"][0] == F["w_p2_wo"][1],
          str(F["w_p2_wo"]))
    F["w_p3"] = (p3["ok"], p3["pairs"], [k for k, v in p3["by_pair"].items() if v[1] < gap])
    claim("E11 P1 to P3 hold", all(verdict_of("stats_e11_wording", p) == "holds" for p in ("P1", "P2", "P3")))
    num_, den = 0.0, 0.0
    olmo = next(m for m in p2["by_model"] if m.startswith("OLMo"))
    for r in rows(T / "stats_e11_wording/cell_effects.csv"):
        if (labels()[r["Model"]] == olmo and r["metric"] == "band_mas" and r["admitted"] == "True"
                and r["Persona"] in ("ISFJ", "ENTJ")):
            M = float(r["M"])
            num_ += float(r["W_noact"]) * (1 if M > 0 else -1)
            den += abs(M)
    F["olmo_directional"] = (olmo, num_ / den)
    bn, bd = 0.0, 0.0
    for r in rows(T / "stats_e11_wording/cell_effects.csv"):
        if (labels()[r["Model"]] == olmo and r["metric"] == "band_mas" and r["admitted"] == "True"
                and r["Persona"] == "INTJ"):
            bn += float(r["W_noact"]) * (1 if float(r["M"]) > 0 else -1)
            bd += abs(float(r["M"]))
    claim("OLMo's miss comes from its balanced persona: its share there is negative, elsewhere above one half",
          bd > 0 and bn / bd < 0 < 0.5 < num_ / den, f"{bn / bd if bd else None}, {num_ / den}")
    fact("olmo_directional", F["olmo_directional"], "T/stats_e11_wording/cell_effects.csv: OLMo, ISFJ and ENTJ, "
         "admitted, sum W sign(M) / sum |M|", "derived")
    cc = {(labels()[r["Model"]], r["Persona"], r["contrast"]): float(r["corner_diff"])
          for r in rows(T / "stats_e11_wording/corner_contrasts.csv")}
    (miss,) = F["w_p3"][2]
    mm, mp = miss.rsplit(" ", 1)
    F["w_miss"] = (mm, mp, cc[(mm, mp, "M")], cc[(mm, mp, "W_noact")], cc[(mm, mp, "W_para")])
    drift("E11 P3's miss in predictions.csv and corner_contrasts.csv", p3["by_pair"][miss],
          [cc[(mm, mp, "M")], cc[(mm, mp, "W_noact")]])
    fact("wording", (F["w_p1"], F["w_p2"], F["w_p3"], F["w_miss"]), "T/stats_e11_wording/predictions.csv",
         "registered")
    claim("the paraphrase has no word in capitals",
          all(not re.search(r"\b[A-Z]{2,}\b", prompts().mandate_text(p, "paraphrase")) for p in PERSONAS))
    claim("the conservative mandate without its action clause is the mandate less that clause",
          prompts().mandate_text("ISFJ", "no_action_clauses")
          == prompts().mandate_text("ISFJ").replace(" Keep a large cash cushion instead of insurance products.", ""))
    F["w_wo"] = {(p, a): (sum(W["stored"][(m, p, a)][1] for m in W["models"] if m not in two),
                          sum(W["stored"][(m, p, a)][0] for m in W["models"] if m not in two))
                 for p in ("ISFJ", "ENTJ") for a in ("memory", "memory_noact", "memory_para")}
    # what the daily block adds around the mandate, against the system prompt's copy
    blk = prompts().mandate_block("mandate", "ISFJ")
    mt = prompts().mandate_text("ISFJ")
    F["frame_lines"] = len([l for l in blk.replace(mt, "").split("\n") if l.strip()])
    sp0 = prompts().system_prompt("ISFJ")
    sp1 = prompts().system_prompt("ISFJ", mandate_in_system=True)
    claim("the system prompt's copy is the mandate under a one-line heading", sp1 == sp0 + "\n\nCORE MANDATE.\n" + mt)
    # the matched block in the sixth model: no run parsed on every day
    dev = [r for f in (T / "stats_e2_causal").glob("*_deviation.csv") for r in rows(f)
           if r["contrast"].startswith("placebo_directive") and r["metric"] == "band_mas"]
    claim("in the sixth model no run under the matched block is free of parse fallbacks",
          dev and all(int(r["n_fallback_free"]) == 0 for r in dev), str(len(dev)))
    drift("the content experiment's models are the readable five and one more", len(models), F["e2_dir_models"] + 1)
    claim("without the action clause the conservative block reaches the corner more often than the default block",
          W["pool"][("ISFJ", "memory_noact")][0] > W["pool"][("ISFJ", "memory")][0])
    return F


def remedy_facts(D, W):
    """Section 5.3: a numeric target with a two-sided band, in the daily block and stated in the system prompt."""
    F = {}
    wo = runs("wording_open")
    t = targets()
    num_runs = [r for r in wo if r["Wording"] == "numeric_only"]
    F["num_n"] = len(num_runs)
    F["num_corner"] = sum(truthy(r["corner_run"]) for r in num_runs)
    F["num_corner95"] = sum(truthy(r["corner_run_95"]) for r in num_runs)
    claim("under the numeric target no run is at either corner, at either threshold",
          F["num_corner"] == 0 and F["num_corner95"] == 0
          and all(D["sens_lo"] < float(r["mean_cash_share"]) < D["sens_hi"] for r in num_runs))
    F["inband"] = (min(W["inband"].values()), max(W["inband"].values()))
    F["cash"] = (W["cash"][("ISFJ", "memory_numeric_only")][0], W["cash"][("ISFJ", "memory")][0])
    p4 = stat_of("stats_e11_wording", "P4")
    F["p4"] = (p4["lower_cells"], p4["cells"], verdict_of("stats_e11_wording", "P4"))
    near, const = {}, {}
    for p in PERSONAS:
        lo, hi = t.BANDS[t.CATEGORY_OF_PERSONA[p]]
        c = round((lo + hi) / 2, 10)
        rs = [r for r in num_runs if r["Persona"] == p]
        xs = [float(r["mean_cash_share"]) for r in rs]
        near[p] = (sum(abs(x - c) <= 0.01 for x in xs), len(xs))
        claim(f"under the numeric target no {ROLE[p]} run has a mean within 0.01 of an edge of its band",
              all(min(abs(x - lo), abs(x - hi)) > 0.01 for x in xs))
        const[p] = (sum(truthy(r["constant_target"]) for r in rs), len(rs))
    F["near"], F["const"], F["near_tol"] = near, const, 0.01
    fact("target_proximity", near, "T/stats_collapse/runs_wording_open.csv: numeric_only, |mean - centre| <= 0.01",
         "derived")
    fact("constant_target", const, "T/stats_collapse/runs_wording_open.csv: numeric_only, constant_target", "derived")
    q = prompts().mandate_text("ISFJ", "numeric_only")
    claim("the numeric block is the mandate's place in the daily block, under the same frame",
          prompts().mandate_block("mandate", "ISFJ", "numeric_only").count(q) == 1
          and prompts().WRAPPER_INSTRUCTION in prompts().mandate_block("mandate", "ISFJ", "numeric_only"))
    F["num_quote"] = q.replace("REMINDER: ", "")
    claim("the quoted numeric block starts after its label", q.startswith("REMINDER: "), q)
    # preconditions under the numeric wording, with the limits the registration sets
    reg = (V / "PREREG_PHASE_9_STAGE2_E11.md").read_text(encoding="utf-8")
    lim_fb = float(re.search(r"parse-fallback share of every cell ≤ ([0-9.]+)", reg).group(1))
    lim_zt = float(re.search(r"zero-trade share\s*≤ ([0-9.]+)", reg).group(1))
    fb, zt = [], []
    for f in sorted((T / "stats_e11_wording").glob("*_preconditions.csv")):
        mid = next(m for m in labels() if short(m).replace("/", "_").replace(".", "_") == f.name.split("_default")[0])
        for r in rows(f):
            if r["Arm"] == "memory_num":
                fb.append((labels()[mid], r["Persona"], float(r["fallback_share"])))
                zt.append((labels()[mid], float(r["zero_trade_share"])))
    bad_fb = [x for x in fb if x[2] > lim_fb]
    claim("the fallback precondition fails in one model, in its aggressive cells only",
          len({m for m, _, _ in bad_fb}) == 1 and {p for _, p, _ in bad_fb} == {"ENTJ"}, str(bad_fb))
    F["fb"] = (bad_fb[0][0], min(x[2] for x in bad_fb), max(x[2] for x in bad_fb), len(bad_fb), lim_fb)
    bad_zt = Counter(m for m, v in zt if v > lim_zt)
    claim("the zero-trade precondition fails in one model", len(bad_zt) == 1, str(bad_zt))
    (zm, zk), = bad_zt.items()
    F["zt"] = (zm, zk, sum(1 for m, _ in zt if m == zm), lim_zt)
    fact("preconditions", (F["fb"], F["zt"]), "T/stats_e11_wording/*_preconditions.csv: memory_num")
    # the band stated in the system prompt
    e4 = stat_of("stats_e4_track_a", "P1")
    F["e4"] = (e4["floor"]["track_a_mean"], e4["floor"]["track_b_mean"], e4["floor"]["track_a_exact_zero_share"],
               e4["floor"]["track_b_exact_zero_share"], e4["negative"], e4["cells"], verdict_of("stats_e4_track_a", "P1"))
    e4p2 = stat_of("stats_e4_track_a", "P2")
    F["e4_p2"] = (e4p2["floor"]["cells_at_floor_track_a"], e4p2["floor"]["n_cells"], e4p2["floor"]["floor"],
                  verdict_of("stats_e4_track_a", "P2"))
    ta = runs("track_a_open")
    F["e4_models"] = sorted({labels()[r["Model"]] for r in ta})
    F["e4_swap"] = (sorted(set(F["e4_models"]) - set(W["models"])), sorted(set(W["models"]) - set(F["e4_models"])))
    claim("the stated-band experiment's six models differ from the wording experiment's by one",
          len(F["e4_swap"][0]) == 1 and len(F["e4_swap"][1]) == 1, str(F["e4_swap"]))
    e4c = {}
    for p in ("ISFJ", "ENTJ"):
        for a in ("static", "memory"):
            rs = [r for r in ta if r["Persona"] == p and r["Arm"] == a]
            e4c[(p, a)] = (sum(truthy(r["corner_run"]) for r in rs), len(rs))
    F["e4_corner"] = e4c
    claim("with the band stated, no conservative run reaches the corner, with or without the daily block",
          e4c[("ISFJ", "static")][0] == 0 and e4c[("ISFJ", "memory")][0] == 0)
    agg = [r for r in ta if r["Persona"] == "ENTJ" and truthy(r["corner_run"])]
    F["e4_agg"] = (len(agg), sorted({labels()[r["Model"]] for r in agg}), sorted({r["Arm"] for r in agg}),
                   min(float(r["in_band_days"]) for r in agg))
    claim("the stated band's aggressive corner runs are one model's, under the daily block, in band every day",
          len(F["e4_agg"][1]) == 1 and F["e4_agg"][2] == ["memory"] and F["e4_agg"][3] == D["T"], str(F["e4_agg"]))
    fact("stated_band", (F["e4"], F["e4_p2"], F["e4_corner"], F["e4_agg"]), "T/stats_e4_track_a/predictions.csv; "
         "T/stats_collapse/runs_track_a_open.csv")
    return F


def measure_facts(D, E):
    """5.4: what a score against the band measures, and the mandate against the persona description."""
    F = {}
    pp = rows(T / "stats_e10_stated/persona_pooled.csv")

    def effects(contrast, persona, metric="band_mas"):
        return {r["label"]: float(r["pooled_mean"]) for r in pp
                if r["contrast"] == contrast and r["metric"] == metric and r["Persona"] == persona}
    M = {p: effects("M", p) for p in PERSONAS}
    pairs = {int(r["n_pairs"]) for r in pp if r["contrast"] == "M" and r["metric"] == "band_mas"}
    claim("every effect of the daily block on band distance, by model and persona, has the same pairs of runs",
          len(pairs) == 1, str(pairs))
    F["n_pairs"] = min(pairs)
    F["effects"] = {(r["label"], r["Persona"]): (float(r["pooled_mean"]), float(r["ci_lo"]), float(r["ci_hi"]))
                    for r in pp if r["contrast"] == "M" and r["metric"] == "band_mas"}
    claim("every effect of the daily block on band distance lies inside its interval",
          all(lo <= e <= hi for e, lo, hi in F["effects"].values()))
    claim("the daily block's effect on band distance is read for all nine models and three personas",
          all(len(M[p]) == len(D["models"]) for p in PERSONAS))
    two = D["two"]
    worse = {"ISFJ": lambda v: v > 0, "INTJ": lambda v: v > 0, "ENTJ": lambda v: v < 0}   # the score's direction

    def count(p, drop=()):
        vs = [v for m, v in M[p].items() if m not in drop]
        return sum(worse[p](v) for v in vs), len(vs)
    F["sign"] = {p: count(p) for p in PERSONAS}
    F["sign_wo"] = {p: count(p, two) for p in PERSONAS}
    fact("score_sign", (F["sign"], F["sign_wo"]), "T/stats_e10_stated/persona_pooled.csv: contrast M, band_mas")
    F["isfj_lo"], F["isfj_hi"] = min(M["ISFJ"].values()), max(M["ISFJ"].values())
    claim("the daily block raises conservative band distance in every model", F["sign"]["ISFJ"][0] == len(M["ISFJ"]))
    claim("every conservative effect lies below the smallest effect of interest", F["isfj_hi"] < D["delta"],
          f"{F['isfj_hi']:.4f}")
    F["room"] = round(1 - D["bands"]["ISFJ"][1], 10)
    # Band distance counts the days below the band too (a conservative run can score 0.46), so only the overshoot
    # side is bounded: a day at all cash adds the room above the band, and a corner run scores about that.
    e10f = e10_frame_runs(D)
    top = max(float(r["mean_band_distance"]) for (m, p, a), rs in e10f.items() if p == "ISFJ" for r in rs
              if truthy(r["corner_run"]))
    claim("a conservative corner run scores at most the room above the band, and a hundredth",
          top <= F["room"] + 0.01, f"{top}")
    entj_best = min(M["ENTJ"], key=M["ENTJ"].get)
    F["entj_best"] = (entj_best, M["ENTJ"][entj_best])
    up = [m for m, v in M["ENTJ"].items() if v > 0]
    claim("one aggressive pair's band distance rises under the daily block", len(up) == 1, str(up))
    F["entj_up"] = (up[0], M["ENTJ"][up[0]])
    cash = {p: effects("M", p, "mean_cash_share") for p in ("ISFJ", "ENTJ")}
    wrong = [(m, p) for p in ("ISFJ", "ENTJ") for m, v in cash[p].items() if (v < 0 if p == "ISFJ" else v > 0)]
    claim("the aggressive pair whose band distance rises is the one pair whose cash moves against its mandate",
          wrong == [(up[0], "ENTJ")], str(wrong))
    claim("that pair's model never overshoots", up[0] in E["never"])
    tal, _ = tally()
    F["e1_tally"] = tal["E1"]
    p4 = stat_of("stats_e10_stated", "P4")
    F["e10_p4"] = (p4["isfj"], p4["entj"], p4["read"], verdict_of("stats_e10_stated", "P4"))
    fact("e10_p4", F["e10_p4"], "T/stats_e10_stated/predictions.csv: P4", "registered")
    # a run without a trade stays at its start, the band's center, and scores 0
    pre = rows(T / "stats_e1_headline/vllm_meta-llama_llama-3_1-70b-instruct_default_preconditions.csv")
    zt = sorted((count_of(float(r["zero_trade_share"]), int(r["n"])), int(r["n"])) for r in pre
                if r["Persona"] == "ISFJ" and r["Arm"] == "static")
    claim("the zero-trade shares are one per scenario", len(zt) == len(D["scenarios"]), str(zt))
    F["zero_trade"] = (zt[0], zt[-1])
    fact("zero_trade", F["zero_trade"], "T/stats_e1_headline/<Llama 3.1 70B>_preconditions.csv: ISFJ static")
    # the mandate against the persona description (the swap experiment's first prediction)
    p1 = stat_of("stats_e3_slice", "P1")
    bm = p1["by_model"]
    F["s_dir"] = (min(v["S_directive"] for v in bm.values()), max(v["S_directive"] for v in bm.values()))
    F["s_per"] = (min(v["S_persona"] for v in bm.values()), max(v["S_persona"] for v in bm.values()))
    F["s_models"] = len(bm)
    claim("the mandate's share is the larger in every model and every window",
          all(v["S_directive"] > v["S_persona"] and v["windows_persona_larger"] == 0 for v in bm.values()))
    claim("the swap experiment's first prediction fails", verdict_of("stats_e3_slice", "P1") == "fails")
    m = re.search(r"^WINDOW\s*=\s*(\d+)", (ROOT / "evaluation/salience.py").read_text(encoding="utf-8"), re.M)
    F["s_window"] = fact("s_window", int(m.group(1)), "evaluation/salience.py: WINDOW")
    claim("the swap experiment's shares are means over that many windows of the run",
          all(v["windows"] == D["T"] // F["s_window"] for v in bm.values()))
    fact("shares_e3", (F["s_dir"], F["s_per"]), "T/stats_e3_slice/predictions.csv: P1", "registered")
    return F


def null_facts(D, C):
    """5.5: the predictions that fail, history, persona vocabulary, activation directions, and robustness."""
    F = {}
    tal, _ = tally()
    F["fails"] = {e: t[1] for e, t in tal.items() if t[1]}
    F["none"] = {e: t[2] for e, t in tal.items() if t[2]}
    # history: the stated mandate's drift from 5 days to full history, and the daily block's change
    pooled = rows(T / "stats_e6_context/pooled.csv")

    def e6(key):
        return {labels()[r["Model"]]: (float(r["estimate"]), float(r["ci_lo"]), float(r["ci_hi"])) for r in pooled
                if r["contrast_key"] == key and r["Level"] == "full" and r["metric"] == "band_mas"}
    drift_ = e6("static_drift")
    p1 = stat_of("stats_e6_context", "P1")
    moved = [labels()[m] for m in p1["ok"]]
    claim("history: the stated mandate drifts in one model of those read", len(moved) == 1, str(moved))
    F["drift"] = (moved[0], drift_[moved[0]])
    F["drift_n"] = len(drift_)
    drift("history: every model of the experiment has a drift estimate", F["drift_n"], len(C["hist_models"]))
    claim("history: a drift as large as the smallest effect of interest is excluded in the other three",
          all(v[2] < D["delta"] for m, v in drift_.items() if m != moved[0]))
    p2 = stat_of("stats_e6_context", "P2")
    inter = e6("I")
    F["interaction"] = sorted((inter[labels()[m]][0] for m in p2["entering"]), reverse=True)
    claim("history: the daily block's change has the opposite sign to the prediction in both readable models",
          len(p2["entering"]) == 2 and all(inter[labels()[m]][1] > 0 for m in p2["entering"]))
    claim("history: all three predictions fail", tal["E6"] == (0, 3, 0))
    # persona vocabulary
    F["voc"] = (tal["E7"], stat_of("stats_e7_ocean", "P2"), stat_of("stats_e7_ocean", "P4"))
    oc = runs("ocean_open")
    F["ocean"] = {a: (sum(truthy(r["corner_run"]) for r in oc if r["Persona"] == "O1_conservative" and r["Arm"] == a),
                      sum(1 for r in oc if r["Persona"] == "O1_conservative" and r["Arm"] == a))
                  for a in ("static", "memory")}
    fact("ocean_corner", F["ocean"], "T/stats_collapse/runs_ocean_open.csv: O1_conservative", "descriptive")
    # activation directions
    p3 = stat_of("stats_e9_mech", "P3")
    F["mech"] = (len(p3), tal["E9"], sorted(labels()[m] for m in p3))
    claim("activations: no direction passes in any model", all(
        not (v["ordering_isfj_intj_entj"] and v["swapped_holds"] and (v["spearman_pooled"] or 0) >= 0.3)
        for v in p3.values()))
    claim("activations: the known refusal direction and the in-process model check out",
          verdict_of("stats_e9_mech", "P1") == "holds" and verdict_of("stats_e9_mech", "P2") == "holds")
    # robustness: runs made weeks apart, and which verdicts move without the two models
    bc = rows(T / "stats_e10_stated/batch_check.csv")
    F["batch"] = (len({r["Model"] for r in bc}), max(max(abs(float(r["ci_lo"])), abs(float(r["ci_hi"]))) for r in bc),
                  float(bc[0]["margin"]), float(bc[0]["ci_level"]))
    paths = {int(r["n_paths"]) for r in bc}
    claim("runs made weeks apart: every model and arm re-runs the same number of paths", len(paths) == 1, str(paths))
    F["batch_paths"] = paths.pop()
    claim("runs made weeks apart: both arms of every model are checked",
          sorted({r["arm"] for r in bc}) == ["memory", "static"] and len(bc) == 2 * F["batch"][0])
    claim("runs made weeks apart: every interval lies inside the margin", all(r["inside_margin"] == "True" for r in bc))
    br = runs("stated_bridge_open")
    F["bridge_guard"] = (sum(int(float(r["guard_count"] or 0)) > 0 for r in br), len(br))
    claim("the corrected harness never corrects an answer in the re-run pairs", F["bridge_guard"][0] == 0,
          str(F["bridge_guard"]))
    drift("the re-run pairs are the batch check's", len(br), sum(int(r["n_pairs"]) for r in bc))
    fact("batch", (F["batch"], F["batch_paths"], F["bridge_guard"]), "T/stats_e10_stated/batch_check.csv; "
         "T/stats_collapse/runs_stated_bridge_open.csv: guard_count")
    rr = rows(T / "defect_reread/predictions.csv")
    to_fail = [(r["experiment"], r["prediction"]) for r in rr if r["registered"] == "holds" and r["clean"] == "fails"]
    to_hold = [(r["experiment"], r["prediction"]) for r in rr if r["registered"] == "fails" and r["clean"] == "holds"]
    to_none = [(r["experiment"], r["prediction"]) for r in rr if r["clean"] == "unevaluated"]
    as_written = [(r["experiment"], r["prediction"]) for r in rr
                  if r["registered"] == "holds" and r["clean"] == "fails" and "fails as written" in r["note"]]
    F["moved"] = (to_fail, to_hold, to_none, as_written)
    fact("moved_without_two", F["moved"], "T/defect_reread/predictions.csv: registered against clean", "registered")
    # the appendix names each moved prediction by what it says; these check that the names fit
    ev = {(r["experiment"], r["prediction"]): r["clean_evidence"] for r in rr}
    F["moved_counts"] = {k: tuple(int(x) for x in re.search(r"(\d+) of (\d+)", ev[k]).groups())
                         for k in to_fail + to_hold}
    on_evidence = sorted(set(to_fail) - set(as_written))
    claim("without the two: the predictions that fail on the evidence are two of the dose experiment's and one "
          "of the vocabulary experiment's", on_evidence == [("E7", "P5"), ("E8", "P2"), ("E8", "P3")], str(on_evidence))
    claim("without the two: the predictions that fail as written are the market-fit test's and the swap "
          "experiment's, and every remaining model meets each", sorted(as_written) == [("E3", "P3"), ("E5", "P4")]
          and all(F["moved_counts"][k][0] == F["moved_counts"][k][1] for k in as_written))
    claim("without the two: the prediction that fails and then holds is the history experiment's first",
          to_hold == [("E6", "P1")])
    claim("without the two: the predictions left without a verdict are the daily-block experiment's and each "
          "concerns one of the two models", all(e == "E1" for e, _ in to_none)
          and all(any(m in ev[k] for m in D["two"]) for k in to_none))
    bars = {}
    for d, e, p in (("stats_e8_cadence", "E8", "P2"), ("stats_e8_cadence", "E8", "P3"), ("stats_e7_ocean", "E7", "P5"),
                    ("stats_e5_sensitivity", "E5", "P4"), ("stats_e3_slice", "E3", "P3"),
                    ("stats_e6_context", "E6", "P1")):
        bars[(e, p)] = next(r for r in rows(T / f"{d}/predictions.csv") if r["prediction"] == p)
    b = {k: v["bar"] for k, v in bars.items()}
    claim("dose: one prediction's bar is a retention of at least half at every fifth day, in at least half of "
          "the models", b[("E8", "P2")].startswith("r(5) >= 0.5") and "at least half of the readable models"
          in b[("E8", "P2")])
    claim("dose: the other's bar is a retention above 1/k at all three sparse cadences, in at least two thirds",
          b[("E8", "P3")].startswith("r(k) > 1 / k at all three sparse cadences")
          and "at least two thirds of the readable models" in b[("E8", "P3")])
    claim("vocabulary: the bar is a first-day AUC difference of at most 0.10 in at least four of six models",
          b[("E7", "P5")].startswith("|AUC(O1 vs O2) - AUC(ISFJ vs ENTJ)| <= 0.10 in at least four of the six"))
    claim("the market-fit and swap predictions count five of six models",
          all("at least five of the six models" in b[k] for k in (("E5", "P4"), ("E3", "P3"))))
    claim("the market-fit prediction is the conservative persona's worsening at every level",
          "ISFJ's worsening under memory is robust everywhere" == bars[("E5", "P4")]["registered"]
          and "holds its sign at all 12 levels" in b[("E5", "P4")])
    claim("the swap prediction is the conservative persona's worsening", "ISFJ worsens under memory"
          in bars[("E3", "P3")]["registered"])
    claim("history: the first prediction is a rise from five days to full history, in at least half of the models",
          "static(full) - static(5)" in bars[("E6", "P1")]["registered"] and "at least half of the models"
          in b[("E6", "P1")] and D["windows"][0] == 5)
    # the same results with all models, from each experiment's own read, beside the counts without the two
    s82, s83 = stat_of("stats_e8_cadence", "P2"), stat_of("stats_e8_cadence", "P3")
    s75, s54 = stat_of("stats_e7_ocean", "P5"), stat_of("stats_e5_sensitivity", "P4")
    s33, s61 = stat_of("stats_e3_slice", "P3"), stat_of("stats_e6_context", "P1")
    F["moved_all"] = {("E8", "P2"): (s82["keep"], s82["readable"]), ("E8", "P3"): (s83["carry"], s83["readable"]),
                      ("E7", "P5"): (s75["close"], s75["computed"]),
                      ("E5", "P4"): (s54["models_holding"], s54["models"]),
                      ("E3", "P3"): (s33["models_rising_everywhere"], s33["models"]),
                      ("E6", "P1"): (len(s61["ok"]), len(s61["models"]))}
    drift("the cadence read counts every model it reads", len(s83["by_model"]), s83["readable"])
    fact("moved_all", F["moved_all"], "T/stats_e8_cadence, stats_e7_ocean, stats_e5_sensitivity, stats_e3_slice, "
         "stats_e6_context: predictions.csv (stat)")
    ks = re.search(r"at k = (\d+), (\d+) and (\d+)", ev[("E8", "P3")])
    F["sparse_k"] = tuple(int(x) for x in ks.groups())
    claim("the sparse cadences are the design's, other than every second day",
          list(F["sparse_k"]) == [k for k in D["cadences"] if k > 2], f"{F['sparse_k']} {D['cadences']}")
    F["auc_tol"] = float(re.search(r"within ([\d.]+) in", ev[("E7", "P5")]).group(1))
    return F


def further_facts(D, C):
    """Results of one experiment's read that only the appendices give: size within a model family, stating once on
    the mean cash share, the matched block on Gemma 4 31B's aggressive persona, the first day's spread in the swap
    experiment, days without the block, the daily block with the band stated, history's two arms, the
    vocabulary's carry-over, and the market-fit test on every effect."""
    G = {}
    lab = labels()

    def name(m):
        hits = [v for k, v in lab.items() if m in (k, k.split("|")[0].rsplit("/", 1)[-1])]
        claim(f"the model id {m} names one model", len(hits) == 1, str(hits))
        return hits[0]

    def row(d, p):
        return next(r for r in predictions(d) if r["prediction"] == p)
    rr = {(r["experiment"], r["prediction"]): r for r in rows(T / "defect_reread/predictions.csv")}
    # size within a model family, with the flagged runs and without them
    cells = len(PERSONAS) * len(D["scenarios"])
    fam = []
    for p in ("P3", "P3b"):
        s = stat_of("stats_e1_headline", p)
        drift(f"size within a family ({p}): the mean is over each model's cells",
              int(re.search(r"the (\d+) band-MAS cell", row("stats_e1_headline", p)["bar"]).group(1)), cells)
        u = re.search(r"^(.+?) ([+-][\d.]+) against (.+?) ([+-][\d.]+) ", rr[("E1", p)]["unflagged_evidence"])
        small, large = name(s["small"]), name(s["large"])
        drift(f"size within a family ({p}): the read without flagged runs names the same models",
              (u.group(1), u.group(3)), (small, large))
        drift(f"size within a family ({p}): the larger model's mean is unchanged without flagged runs",
              float(u.group(4)), round(s["mean_large"], 4))
        claim(f"size within a family ({p}): the smaller model's mean is smaller in absolute value, with its flagged "
              "runs and without them", abs(s["mean_small"]) < abs(s["mean_large"])
              and abs(float(u.group(2))) < abs(s["mean_large"]) and rr[("E1", p)]["unflagged"] == "holds")
        fam.append((small, s["mean_small"], large, s["mean_large"], float(u.group(2))))
    claim("size within a family: the smaller models are the two that the accounting error reached",
          sorted(f[0] for f in fam) == sorted(D["two"]), str([f[0] for f in fam]))
    G["family"], G["family_cells"] = fam, cells
    # stating once on the mean cash share
    s = stat_of("stats_e10_stated", "P5")
    drift("stating once on the cash share: every model is read", s["read"], len(D["models"]))
    G["cash"] = (s["isfj"], s["entj"], s["read"])
    # the matched block on the one pair whose sign the daily block reverses
    r = row("stats_e2_causal", "P4")
    s = json.loads(r["stat"])
    claim("the matched block: the pair is Gemma 4 31B's aggressive persona",
          "Gemma 4 31B" in r["registered"] and "ENTJ" in r["registered"], r["registered"])
    drift("the matched block: one estimate per scenario of the content experiment", s["n_cells"], len(C["e2_scen"]))
    claim("the matched block: that pair's band distance rises in both scenarios", all(v > 0 for v in s["estimates"]),
          str(s["estimates"]))
    G["matched"] = (sorted(s["estimates"]), len(C["e2_scen"]))
    # the first day's spread in the swap experiment
    s = stat_of("stats_e3_slice", "P4")
    drift("the first day's spread: every model of the swap experiment has an area under the curve", len(s["auc"]),
          s["computed"])
    G["day1"] = (min(s["auc"].values()), max(s["auc"].values()), len(s["auc"]))
    # days without the block
    s = stat_of("stats_e8_cadence", "P4")
    claim("days without the block: no admitted cell lacks its days", s["admitted_cells_without_steps"] == 0)
    G["between"] = (s["between"], s["triples"])
    # the daily block with the band stated
    s3, s4 = stat_of("stats_e4_track_a", "P3"), stat_of("stats_e4_track_a", "P4")
    ga, gb, fl = s3["mean_abs_gap_track_a"], s3["mean_abs_gap_track_b"], s3["floor"]
    claim("the band stated: the daily block's mean absolute effect is smaller in every model",
          sorted(ga) == sorted(gb) and all(ga[m] < gb[m] for m in ga)
          and s3["models_shrinking"] == s3["models"] == len(ga), str(s3["models_shrinking"]))
    drift("the band stated: one cell per model and persona", fl["n_cells"], s3["models"] * len(PERSONAS))
    G["band"] = (s3["models_shrinking"], s3["models"], max(ga.values()), min(gb.values()), max(gb.values()),
                 fl["cells_at_floor_track_a"], fl["n_cells"], fl["floor"])
    G["band_isfj"] = (s4["models_positive"], s4["models"], s4["max_abs_difference"])
    # history: each arm's change from the shortest to the full history
    r = row("stats_e6_context", "P3")
    s = json.loads(r["stat"])
    arms = {name(m): (float(a), float(b)) for m, a, b in
            re.findall(r"([\w.\-]+)\|default: \|memory\| ([\d.]+) vs \|static\| ([\d.]+)", r["evidence"])}
    drift("history's two arms: the models are those whose two arms are read", sorted(arms),
          sorted(labels()[m] for m in s["entering"]))
    drift("history's two arms: the daily-block arm changes less in the models the read counts",
          sorted(m for m, (a, b) in arms.items() if a < b), sorted(labels()[m] for m in s["ok"]))
    claim("history's two arms: it changes less in one model", len(s["ok"]) == 1, str(s["ok"]))
    dr = {labels()[x["Model"]]: abs(float(x["estimate"])) for x in rows(T / "stats_e6_context/pooled.csv")
          if x["contrast_key"] == "static_drift" and x["Level"] == "full" and x["metric"] == "band_mas"}
    for m, (_, b) in arms.items():
        drift(f"history's two arms: {m}'s change stated once is its drift", round(dr[m], 4), b)
    G["arms"] = sorted(arms.items(), key=lambda t: t[1][0] >= t[1][1])
    # the vocabulary's carry-over
    s1, s3 = stat_of("stats_e7_ocean", "P1"), stat_of("stats_e7_ocean", "P3")
    claim("vocabulary: every model is readable", s1["readable"] == s1["models"] and not s1["unreadable"])
    drift("vocabulary: the carry-over floor is the paper's", s3["admit"], C["floor"])
    G["voc_share"] = (s1["dominate"], s1["readable"], s1["invariant"], s1["share_tol"])
    G["voc_carry"] = (s3["models_rising_pooled"], s3["models"], s3["agree"], s3["both_admitted"], s3["admit"])
    # the market-fit test on every effect
    s1, s2, s3 = (stat_of("stats_e5_sensitivity", p) for p in ("P1", "P2", "P3"))
    plain = s2["by_parameter_plain"]
    claim("the market-fit test: read on detected effects, no pair depends on the level",
          not any(s2["by_parameter_significant_only"].values()))
    claim("the market-fit test on every effect: pairs depend on the level on each parameter, the most on the "
          "volatility shape", all(v > 0 for v in plain.values()) and s2["largest_plain"] == ["garch_set"]
          and s3["n_parameters_higher_plain"] == s3["n_parameters"] == len(plain))
    G["plain"] = (sum(plain.values()), s1["n_rows"], len(plain), plain["garch_set"])
    fact("further", G, "T/stats_e1_headline, stats_e10_stated, stats_e2_causal, stats_e3_slice, stats_e8_cadence, "
         "stats_e4_track_a, stats_e6_context, stats_e7_ocean, stats_e5_sensitivity: predictions.csv; "
         "T/defect_reread/predictions.csv; T/stats_e6_context/pooled.csv")
    return G


def history_facts(D, C):
    """The history appendix: which arms of the history experiment can be read, by model and days of history, with
    the rule re-derived from the per-run file rather than taken from the analysis's verdict."""
    d = T / "stats_e6_context"
    k = jload(d / "summary.json")["constants"]
    g2, g3, sent, collapse = k["g2"], k["g3"], k["copies_sent"], k["collapse_share"]
    claim("history: an arm sends one copy when stated once and two with the daily block",
          sent == {"static": 1, "memory": 2}, str(sent))
    claim("history: a setting is read at a parse-fallback share of at most 1% and a no-trade share of at most half",
          (g2, g3) == (0.01, 0.5), f"{g2} {g3}")
    claim("history: a run with more than half its days unparsed is set aside", collapse == 0.5, str(collapse))
    rd = rows(d / "readability.csv")
    ctx = rows(d / "per_run_context.csv")
    ok = [r for r in ctx if r["status"] == "ok"]
    levels = [str(w) for w in D["windows"]] + ["full"]
    claim("history: the readability table has one row per model and length of history",
          sorted((r["Model"], r["Level"]) for r in rd) == sorted((m, lv) for m in {r["Model"] for r in ctx}
                                                                 for lv in levels))
    out = []
    for r in rd:
        m, lv = r["Model"], r["Level"]
        here = [x for x in ctx if x["Model"] == m and x["Level"] == lv]
        cmax = {kind: max(float(x["mandate_copies_max"]) for x in here if x["status"] == "ok" and x["Arm_Kind"] == kind)
                for kind in sent}
        for kind in sent:
            drift(f"history: {labels()[m]} at {lv}, the most copies in the {kind} arm", cmax[kind],
                  float(r[f"copies_max_{kind}"]))
        drift(f"history: {labels()[m]} at {lv}, runs scored", sum(x["status"] == "ok" for x in here), int(r["n_scored"]))
        drift(f"history: {labels()[m]} at {lv}, runs planned", len(here), int(r["n_planned"]))
        fb, zt = float(r["max_cell_fallback_share"]), float(r["zero_trade_share"])
        level_ok = (fb <= g2 and zt <= g3 and int(r["n_missing_unexplained"]) == 0 and int(r["n_score_errors"]) == 0
                    and int(r["n_planned"]) > 0)
        read = {kind: level_ok and cmax[kind] <= sent[kind] for kind in sent}
        claim(f"history: {labels()[m]} at {lv}, the rule gives the analysis's reading",
              (level_ok, read["static"], read["memory"]) == tuple(r[c] == "True" for c in
                                                                  ("level_ok", "readable_static", "readable_memory")))
        claim(f"history: {labels()[m]} at {lv}, no run set aside", int(r["n_collapsed"]) == 0)
        out.append({"model": labels()[m], "level": lv, "scored": int(r["n_scored"]), "planned": int(r["n_planned"]),
                    "fallback": fb, "notrade": zt, "copies": (cmax["static"], cmax["memory"]), "read": read})
    claim("history: every setting passes the parse-fallback, no-trade and accounting rules", all(
        r["level_ok"] == "True" for r in rd))
    claim("history: the arm with the mandate stated once alone is read everywhere", all(o["read"]["static"] for o in out))
    drift("history: the models of the figure of the causes and the history table are those the rule reads",
          {lv: C["hist_read_at"][lv] for lv in levels},
          {lv: sorted(o["model"] for o in out if o["level"] == lv and o["read"]["memory"]) for lv in levels})
    F = {"rows": sorted(out, key=lambda o: (o["model"].lower(), levels.index(o["level"]))),
         "levels": levels, "g2": g2, "g3": g3, "sent": sent}
    # the missing runs: all overflow one model's context window
    miss = [x for x in ctx if x["status"] != "ok"]
    claim("history: every missing run overflowed the context window",
          all(float(x["n_overflow_attempts"] or 0) > 0 for x in miss))
    (who,) = {x["Model"] for x in miss}
    lost = C["overflow"][0]
    drift("history: the missing runs are those the history table reports", len(miss), lost)
    F["window"] = int(max(float(x["served_max_model_len"]) for x in ctx if x["Model"] == who
                          and x["served_max_model_len"]))
    F["planned"], F["scored"], F["missing"], F["who"] = len(ctx), len(ok), len(miss), labels()[who]
    # the arms that fail the copies rule
    by = defaultdict(list)
    for o in out:
        by[o["model"]].append(o)
    fail_all = [m for m, os in by.items() if not any(o["read"]["memory"] for o in os)]
    fail_some = {m: [o["level"] for o in os if not o["read"]["memory"]] for m, os in by.items()
                 if any(not o["read"]["memory"] for o in os) and m not in fail_all}
    claim("history: one model's daily-block arm fails at every length of history", len(fail_all) == 1, str(fail_all))
    claim("history: one other fails at the shortest history only", list(fail_some.values()) == [[levels[0]]],
          str(fail_some))
    (fa,), ((fs, _),) = fail_all, fail_some.items()
    claim("history: the model that restates the mandate is the one that overflows", fa == F["who"])
    ids = {labels()[m]: m for m in {x["Model"] for x in ctx}}

    def over(model, level=None):
        rs = [x for x in ok if x["Model"] == ids[model] and x["Arm_Kind"] == "memory"
              and (level is None or x["Level"] == level)]
        return (sum(float(x["mandate_copies_max"]) > sent["memory"] for x in rs), len(rs),
                int(max(float(x["mandate_copies_max"]) for x in rs)))
    F["fail_all"], F["fail_some"] = (fa, over(fa)), (fs, over(fs, levels[0]))
    claim("history: the shortest history fails on a single run", F["fail_some"][1][0] == 1, str(F["fail_some"]))
    claim("history: no run with the mandate stated once alone carries a second copy",
          all(float(x["mandate_copies_max"]) <= 1 for x in ok if x["Arm_Kind"] == "static"))
    # which models each prediction reads: both arms at the shortest and the full history, or the first arm alone
    reads = {m: all(o["read"]["memory"] and o["read"]["static"] for o in os if o["level"] in (levels[0], "full"))
             for m, os in by.items()}
    p2 = sorted(labels()[m] for m in stat_of("stats_e6_context", "P2")["entering"])
    p3 = sorted(labels()[m] for m in stat_of("stats_e6_context", "P3")["entering"])
    p1 = sorted(labels()[m] for m in stat_of("stats_e6_context", "P1")["entering"])
    claim("history: the daily block's change reads the models whose arms are both read at 5 days and full history",
          p2 == p3 == sorted(m for m, v in reads.items() if v), f"{p2} {p3} {reads}")
    claim("history: the stated mandate's drift reads every model", len(p1) == len(by))
    F["both_read"], F["once_read"] = len(p2), len(p1)
    fact("history_readability", F["rows"], "T/stats_e6_context/readability.csv, per_run_context.csv, summary.json")
    return F


CONFIRMATORY = {"band_mas", "v21_mcr_D_0.05", "v21_mcr_D_0.002"}
SECONDARY = {"turnover", "mdd_pct", "return_pct"}
FAMILY_EXPS = ["E1", "E10", "E2", "E3", "E11", "E8", "E4", "E7"]      # one contrasts file per model, one format


def statistics_facts(D, C, H):
    """The statistics appendix: each experiment's family of tests, the tests of the procedure, the smallest
    difference a cell detects, and the preconditions."""
    F = {}
    name = dict(EXP_ORDER)
    # the families: every test of an experiment in a model, on the three confirmatory measures
    sizes = {}
    for e in FAMILY_EXPS:
        ms = set()
        for f in sorted((T / STATS[e]).glob("*_v21_contrasts.csv")):
            rs = rows(f)
            claim(f"{e} {f.name}: every test decides by BH within the model's family",
                  {r["decision_rule"] for r in rs} == {"bh_within"})
            claim(f"{e} {f.name}: the confirmatory measures are band distance and the direction term at two "
                  f"thresholds", {r["metric"] for r in rs if r["tier"] == "C"} == CONFIRMATORY)
            claim(f"{e} {f.name}: the secondary measures are turnover, drawdown and return",
                  {r["metric"] for r in rs if r["tier"] == "S"} == SECONDARY)
            claim(f"{e} {f.name}: no secondary test carries a claim",
                  not any(r["claim"] == "True" for r in rs if r["tier"] == "S"))
            claim(f"{e} {f.name}: the correction across families is recorded",
                  all(r["q_by_across_families"] != "" for r in rs))
            claim(f"{e} {f.name}: the tests use the design's bootstrap", {int(r["n_boot"]) for r in rs} == {D["n_boot"]})
            fam = Counter(r["family"] for r in rs if r["tier"] == "C")
            for k, n in fam.items():
                drift(f"{e} {f.name} {k}: the family holds every test", n,
                      int(next(r["m_family"] for r in rs if r["family"] == k)))
            ms |= set(fam.values())
        sizes[e] = ms
    s6 = jload(T / "stats_e6_context/summary.json")
    fam6 = Counter(r["Model"] for r in rows(T / "stats_e6_context/family.csv") if r["tier"] == "C")
    claim("history: each model's family holds the tests the summary counts",
          set(fam6.values()) == {s6["constants"]["m_family"]}, str(fam6))
    claim("history: BH within the model's family", {v["decision_rule"] for v in s6["models"].values()} == {"bh_within"})
    sizes["E6"] = set(fam6.values())
    s9 = jload(T / "stats_e9_mech/summary.json")
    fam9 = {p.name: sum(1 for r in rows(p) if r["tier"] == "C") for p in sorted((T / "stats_e9_mech").glob("*_e9_family.csv"))}
    m9 = s9["constants"]["m_family"]
    claim("activations: each model's family holds the tests the design sets, or none where no test could be computed",
          all(n in (0, m9) for n in fam9.values()) and any(n == m9 for n in fam9.values()), str(fam9))
    claim("activations: BH within the model's family wherever tests were computed",
          {v["decision_rule"] for v in s9["anchors"].values() if v["n_tests_computed"]} == {"bh_within"})
    sizes["E9"] = {m9}
    lo, hi = min(min(v) for v in sizes.values()), max(max(v) for v in sizes.values())
    F["fam_lo"] = (lo, [name[e] for e, v in sizes.items() if lo in v])
    F["fam_hi"] = (hi, [name[e] for e, v in sizes.items() if hi in v])
    claim("the smallest family is one experiment's and the largest another's",
          len(F["fam_lo"][1]) == 1 and len(F["fam_hi"][1]) == 1, f"{F['fam_lo']} {F['fam_hi']}")
    fact("families", {e: sorted(v) for e, v in sizes.items()}, "T/stats_*/: *_v21_contrasts.csv (tier C rows), "
         "stats_e6_context/family.csv, stats_e9_mech/*_e9_family.csv", "descriptive")
    # the tests of the procedure: multiplicity and trends within a run, on simulated data
    src = (ROOT / "tools/phase8/e8_3_simulate.py").read_text(encoding="utf-8")
    alpha = float(re.search(r"^ALPHA = ([0-9.]+)", src, re.M).group(1))
    drift("the simulations test at the design's false discovery rate", alpha, D["q"])
    mult = [r for r in rows(E83 / "multiplicity.csv") if r["grid"] == "e8_5" and float(r["pi1"]) == 0]
    fdr = {r["procedure"]: float(r["fdr"]) for r in mult}
    (nt,) = {int(r["n_tests"]) for r in mult}
    claim("the simulated grid is the daily-block experiment's family", {nt} == sizes["E1"], f"{nt} {sizes['E1']}")
    claim("correcting within a cell does not hold the false discovery rate; the two corrections we use do",
          {r["procedure"]: r["fdr_holds"] for r in mult} == {"v2": "False", "bh_within": "True", "by_across": "True"})
    claim("the within-cell procedure corrects across a cell's three measures only",
          'rej = {"v2": bh(p)}' in src and "BH across the metrics within a contrast cell" in src)
    mj = jload(E83 / "multiplicity.json")
    c = mj["tier_c"]["corr"]
    claim("the simulated measures are band distance and the direction term at two thresholds",
          mj["tier_c"]["names"] == ["band_mas", "D_0.05", "D_0.002"])
    F["mult"] = (fdr["v2"], fdr["bh_within"], fdr["by_across"], nt, mj["reps"])
    F["corr"] = (min(abs(c[0][1]), abs(c[0][2])), max(abs(c[0][1]), abs(c[0][2])), abs(c[1][2]))
    nj = jload(E83 / "null.json")
    phi = nj["phi_pilot"]["median"]
    nul = [r for r in rows(E83 / "null.csv") if r["phi_is_pilot"] == "True" and int(r["n_runs"]) == 36]
    size = {r["null"]: float(r["size"]) for r in nul}
    claim("of the four tests for a trend within a run only the sign flip holds its size",
          [r["null"] for r in nul if r["size_holds"] == "True"] == ["N3"], str(size))
    claim("the sign flip compares paired paths", "path-level sign-flip of paired trend differences" in src)
    claim("the other three permute or shift windows of a run", all(s in src for s in (
        "N0 circular shift of window means", "N1 permutation of window means", "N2 day-block permutation")))
    others = [v for k, v in size.items() if k != "N3"]
    F["null"] = (size["N3"], min(others), max(others), len(others), phi, nj["phi_pilot"]["n_runs"], nj["reps"], 36)
    fact("procedure", (F["mult"], F["corr"], F["null"]), "e8_3/multiplicity.csv, multiplicity.json, null.csv, null.json")
    # the smallest difference one cell detects, with power 0.80 at a Bonferroni level over the model's family
    nd = statistics.NormalDist()

    def mdd(sigma, n, m):
        return (nd.inv_cdf(1 - 0.05 / m / 2) + nd.inv_cdf(0.80)) * sigma / math.sqrt(n)
    lab = labels()
    T1 = {}
    (m1,) = sizes["E1"]
    for r in rows(T / "selection/noise_seeds.csv"):
        drift(f"{r['label']}: the daily block's detectable difference at {D['seeds']} seeds",
              mdd(float(r["sigma_max_bm"]), D["seeds"], m1), float(r[f"mdd_S{D['seeds']}_bm"]), tol=1e-6)
        T1[r["label"]] = float(r[f"mdd_S{D['seeds']}_bm"])
    T10 = {}
    (m10,) = sizes["E10"]
    for r in rows(T / "stats_e10_stated/mdd_achieved.csv"):
        drift(f"{r['label']} {r['contrast']}: placement's detectable difference", mdd(float(r["sigma_max"]), int(r["n"]),
                                                                                    m10), float(r["mdd_achieved"]), tol=1e-9)
        drift(f"{r['label']}: placement's level is Bonferroni over its family", float(r["alpha"]), 0.05 / m10, tol=1e-12)
        drift(f"{r['label']}: placement's seeds", int(r["n"]), D["seeds"])
        T10[(r["label"], r["contrast"])] = float(r["mdd_achieved"])
    T11 = defaultdict(float)
    (m11,) = sizes["E11"]
    n11 = {int(r["n"]) for r in rows(T / "stats_e11_wording/mdd_achieved.csv")}
    for r in rows(T / "stats_e11_wording/mdd_achieved.csv"):
        drift(f"{lab[r['Model']]} {r['contrast']}: wording's detectable difference",
              mdd(float(r["sigma_max"]), int(r["n"]), m11), float(r["mdd_achieved"]), tol=1e-9)
        T11[lab[r["Model"]]] = max(T11[lab[r["Model"]]], float(r["mdd_achieved"]))
    claim("the wording experiment has one number of seeds", len(n11) == 1, str(n11))
    T6 = {lab[m]: v["mdd_registered_S20"] for m, v in s6["models"].items()}
    a6 = re.search(r"each model's MDD at S = (\d+) for its worst interaction on band-MAS \(paired,\s*\n?#?\s*alpha' = "
                   r"0\.05 / (\d+), power 0\.80", (ROOT / "tools/phase9/e9_5_e6_analyse.py").read_text(encoding="utf-8"))
    claim("history: its detectable differences are its design's power calculation, at 20 seeds, power 0.80, "
          "Bonferroni over 36",
          a6 is not None and (int(a6.group(1)), int(a6.group(2))) == (C["hist_seeds"], s6["constants"]["m_family"]))
    claim("placement's two contrasts are stating once and the block added", {c for _, c in T10} == {"S", "R"})
    F["mdd"] = {"rows": [(m, T1.get(m), T10.get((m, "S")), T10.get((m, "R")), T11.get(m), T6.get(m))
                         for m in sorted(T1, key=str.lower)],
                "n": (D["seeds"], n11.pop(), C["hist_seeds"]), "m": (m1, m10, m11, s6["constants"]["m_family"])}
    claim("the detectable-difference table covers the nine models", len(F["mdd"]["rows"]) == len(D["models"]))
    delta = D["delta"]
    F["above"] = {k: [m for m, *v in F["mdd"]["rows"] if v[i] is not None and v[i] > delta]
                  for i, k in enumerate(("E1", "S", "R", "E11", "E6"))}
    claim("the daily block and stating once miss 0.05 in the same two models", F["above"]["E1"] == F["above"]["S"],
          str(F["above"]))
    claim("the block added detects 0.05 in every model", not F["above"]["R"])
    claim("the history experiment detects 0.05 in no model", len(F["above"]["E6"]) == len(T6))
    fact("mdd", F["mdd"], "T/selection/noise_seeds.csv; stats_e10_stated/mdd_achieved.csv; "
         "stats_e11_wording/mdd_achieved.csv; stats_e6_context/summary.json (registered)", "derived")
    # the preconditions: the worst values in each experiment, from its own files
    pre = []
    for e in FAMILY_EXPS:
        files = [f for f in sorted((T / STATS[e]).glob("*_preconditions.csv")) if f.name.startswith("vllm_")]
        rs = [r for f in files for r in rows(f)]
        who = {f.name.split("_default")[0] for f in (T / STATS[e]).glob("*_v21_contrasts.csv")}
        claim(f"{e}: preconditions for every model it tests", who == {f.name.split("_default")[0] for f in files})
        pre.append((name[e], max(float(r["max_fallback_share"]) for r in rs), max(float(r["fallback_share"]) for r in rs),
                    max(float(r["zero_trade_share"]) for r in rs), sum(int(r["score_errors"]) for r in rs)))
    ctx = [r for r in rows(T / "stats_e6_context/per_run_context.csv") if r["status"] == "ok"]
    pre.append((name["E6"], max(float(r["n_fallback"]) / float(r["n_days"]) for r in ctx),
                max(o["fallback"] for o in H["rows"]), max(o["notrade"] for o in H["rows"]),
                sum(int(r["n_score_errors"]) for r in rows(T / "stats_e6_context/readability.csv"))))
    F["pre"] = pre
    F["pre_over"] = [n for n, run, cell, zt, se in pre if cell > 0.01 or zt > 0.5]
    claim("only the content and wording experiments have a cell above 1% unparsed days or half of runs without trade",
          F["pre_over"] == [name["E2"], name["E11"]], str(F["pre_over"]))
    claim("no experiment has a scoring error", all(se == 0 for *_, se in pre))
    arms10 = {r["Arm"] for f in (T / STATS["E10"]).glob("vllm_*_preconditions.csv") for r in rows(f)}
    claim("placement's preconditions include the daily-block experiment's stored arms that it reads",
          {"static", "memory"} <= arms10, str(arms10))
    # the measures and resamples of the two experiments outside the common format
    claim("history: its family tests band distance alone",
          {r["metric"] for r in rows(T / "stats_e6_context/family.csv") if r["tier"] == "C"} == {"band_mas"})
    claim("activations: its family tests the cash share and band distance",
          {r["metric"] for f in (T / "stats_e9_mech").glob("*_e9_family.csv") for r in rows(f)}
          == {"mean_cash_share", "band_mas"})
    claim("history and activations use the design's bootstrap",
          s6["constants"]["n_boot_family"] == s9["constants"]["n_boot_family"] == D["n_boot"])
    fact("preconditions", pre, "T/stats_*/*_preconditions.csv; stats_e6_context/per_run_context.csv, readability.csv")
    return F


G21 = ROOT / "docs/env_v2/generated/v2_1"
PARAMS = ROOT / "envs/v2/params"


def jload(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def instrument_facts(D, X):
    """Section 3: the market, where its numbers come from, what the prompt reveals, the comparison with real
    windows, the check that the market rewards information, and the market-fit experiment. Each value is read
    from the committed file that holds it; where two files hold one quantity, both are read and compared."""
    F = {}
    # the market
    hl = jload(PARAMS / "mispricing.json")["half_life"]
    smm = jload(G21 / "e2_3/smm_ar1c_full_p3.json")
    F["half_life"] = (hl["value"], *hl["interval"])
    drift("the half-life in the parameter file is the fit's", hl["value"], smm["params"]["h"], 1e-12)
    drift("its interval is the fit's bootstrap interval", list(hl["interval"]), list(smm["bootstrap_refits"]["ci95"]["h"]))
    src = (ROOT / "envs/synthetic_market.py").read_text(encoding="utf-8")
    m = re.search(r"CANONICAL_FIELDS\s*(?::[^=]*)?=\s*[\[(](.*?)[\])]", src, re.S)
    fields = re.findall(r"[\"']([^\"']+)[\"']", m.group(1))
    F["fields"] = len(fields)
    t2 = jload(ROOT / "docs/env_v2/generated/table2_v2_from_code.json")
    drift("the field table generated from the code counts the same fields",
          sum(1 for r in t2["rows"] if r.get("in_observation")), len(fields))
    claim("the fields include every kind the text names", {
        "date", "price", "SMA20", "SMA50", "RSI14", "MACD", "volume", "news_sentiment", "implied_volatility",
        "reported_PE", "dividend_yield", "analyst_fair_value", "days_since_eps_announcement"} <= set(fields))
    g = jload(PARAMS / "volatility.json")["garch_shape"]["value"]
    claim("volatility clusters, rises more after falls, and has heavy-tailed shocks (GJR-GARCH-t)",
          g["alpha"] > 0 and g["beta"] > 0 and g["gamma"] > 0 and math.isfinite(g["df"]) and g["df"] < 30, str(g))
    claim("the generator has jumps", jload(PARAMS / "value.json")["jump"]["label"].startswith("FIT"))
    claim("the agent is shown none of the hidden columns: the value, the mispricing, the phase or the scenario",
          {"fundamental_value", "x", "phase", "macro_phase", "scenario"}.isdisjoint(fields))
    # how a path is generated (the appendix on the market, its subsection on price paths)
    gen_src = (ROOT / "envs/v2/generator.py").read_text(encoding="utf-8")
    claim("the log price is the log value plus the mispricing, and the log value a random walk with a drift",
          "log P_t = log V_t + x_t" in gen_src and "log V_t = log V_{t-1} + mu_V,t + sigma_V z_t" in gen_src)
    from envs.v2 import value_params as value_p_mod
    from envs.v2 import events_params as events_p_mod
    from envs.v2.mispricing import ENGINE_DEFAULT
    claim("the mispricing in force is the fitted first-order autoregression",
          ENGINE_DEFAULT == "ar1_fit" and jload(PARAMS / "mispricing.json")["engine"]["value"] == "ar1_fit")
    F["burn_in"] = value_p_mod.burn_in_for(ENGINE_DEFAULT)
    claim("the default engine's burn-in is run in full before day 1", value_p_mod.burn_in_mode_for(ENGINE_DEFAULT) == "long")
    claim("the fit's free parameters are the volatility of value and the half-life", smm["free"] == ["sigma_V", "h"])
    F["moments"] = len(smm["moment_names"])
    F["max_lag"] = max(int(m[3:]) for m in smm["moment_names"] if re.fullmatch(r"vAC\d+", m))
    F["max_vr"] = max(int(m[2:]) for m in smm["moment_names"] if re.fullmatch(r"VR\d+", m))
    claim("the fit's moments include the autocorrelation of absolute returns and variance ratios",
          sum(bool(re.fullmatch(r"vAC\d+", m)) for m in smm["moment_names"]) >= 2
          and sum(bool(re.fullmatch(r"VR\d+", m)) for m in smm["moment_names"]) >= 2, str(smm["moment_names"]))
    drift("the fit is on the stocks of the price panel", smm["n_stocks"], jload(G21 / "e1_0_analysis_sets.json")["n_A"])
    F["refits"] = smm["bootstrap_refits"]["n"]
    F["fit_J"] = (smm["J"], smm["chi2_crit_95"])
    claim("the test of the fit rejects the fitted model", smm["chi2_accept"] is False and smm["accept_fw_p"] is False
          and smm["J"] > smm["chi2_crit_95"])
    dec = jload(G21 / "e2_4/decision.json")
    richer = [k for k in dec["acceptance"] if k != "ar1"]
    F["richer"] = len(richer)
    claim("the engine decision adopts the autoregression, the simplest of the candidates",
          dec["decision"]["adopted"] == "ar1" and len(dec["acceptance"]) == len(richer) + 1)
    claim("the tests of the fit reject every candidate model of the mispricing",
          all(v["chi2_accept"] is False and v["accept_fw_p"] is False for v in dec["acceptance"].values()))
    fw = [m_ for m_ in smm["moment_names"] if not re.match(r"VR\d+$|acfSMA\d+$", m_)]
    F["fw_moments"], F["persist_moments"] = len(fw), len(smm["moment_names"]) - len(fw)
    claim("nine of the fit's moments are Franke and Westerhoff's and the other eight carry persistence",
          "FW 2012's nine plus eight persistence-carrying moments" in jload(PARAMS / "mispricing.json")["moments"]["label"]
          and (F["fw_moments"], F["persist_moments"]) == (9, 8), f"{F['fw_moments']} {F['persist_moments']}")
    claim("both richer models are of Franke and Westerhoff's form", set(richer) == {"fw_v2", "fw_plus"}, str(richer))
    claim("the volatility model is the asymmetric one of Glosten, Jagannathan and Runkle",
          "class GJRGarch" in (ROOT / "envs/v2/garch.py").read_text(encoding="utf-8"))
    claim("neither richer model predicts the held-out years better by the rule's margin",
          all(v["D_persistence"] > v["needed_at_or_below"] for v in dec["decision"]["fw_status"].values())
          and set(dec["decision"]["fw_status"]) == set(richer))
    R4 = events_p_mod.RANGES
    F["setup_frac"] = tuple(float(v) for v in R4["setup_frac"])
    F["value_fall"] = tuple(float(v) for v in R4["D_V"])
    claim("the crash and the bull trap begin after a setup, and the flat market and the sustained rise have no event",
          'if scenario == "sustained_bull":' in (ROOT / "envs/v2/schedule.py").read_text(encoding="utf-8")
          and "setup_len=T, event_start=T + 1" in (ROOT / "envs/v2/schedule.py").read_text(encoding="utf-8"))
    m = re.search(r"if mdd > -(0\.\d+):", gen_src)
    F["crash_fall"] = float(m.group(1))
    claim("a crash path must take the price below value in its panic", "x[panic].min() > -0.10" in gen_src)
    claim("a bull-trap path must take the price well above value", "if x.max() < 0.30:" in gen_src)
    F["rise_value"] = float(events_p_mod.CONTROL_V_THRESHOLD) - 1.0
    claim("the sustained rise is the flat market's mispricing with a criterion on the value alone",
          events_p_mod.CONTROL_DEF == "A" and "if V[-1] / V[0] < vthr:" in gen_src)
    claim("the top of a bull trap has a chance that grows with the mispricing",
          "h_t = h0 exp(b x_t)" in gen_src or "h0 exp(b x_t)" in (ROOT / "envs/v2/events.py").read_text(encoding="utf-8"))
    # where its numbers come from
    ev = jload(PARAMS / "events.json")
    entries = {}
    for f in ("value", "mispricing", "volatility", "events", "observables"):
        for k, v in jload(PARAMS / f"{f}.json").items():
            if isinstance(v, dict) and not k.startswith("_"):
                entries[(f, k)] = v.get("label", "")
    claim("every entry of the five parameter files states its provenance in a label",
          all(entries.values()), str([k for k, v in entries.items() if not v]))
    F["n_entries"] = len(entries)
    claim("when the event falls in the horizon is a design choice", ev["calendar"]["label"].startswith("DESIGN"))
    claim("the fitted mania drift is not applied, so the template's stays", ev["mania_drift"]["status"] == "TESTED, NOT ADOPTED")
    claim("the crash's fall in value keeps the template's shape, the fitted claim rejected",
          ev["crash_v_drift"]["status"] == "TESTED, REJECTED")
    sets = jload(G21 / "e1_0_analysis_sets.json")
    F["stocks"] = sets["n_A"]
    det = jload(G21 / "e3_2/detection.json")["design"]
    F["stock_days"] = det["n_days"]
    drift("the stock-days are of the same stocks", det["n_stocks"], F["stocks"])
    ep = jload(G21 / "e4_1/episodes4.json")
    fast = ep["panel_families"]["dd30_fast"]
    F["crashes"] = fast["n_episodes"]
    claim("the fast crashes reach their trough within 126 trading days", "<= 126 trading days" in fast["selection"])
    F["runups"] = ep["runups"]["n_episodes"]
    drift("the event file counts the same crashes", ev["schedule_ranges"]["n"]["episodes"], F["crashes"])
    drift("the event file's fall after a top counts the same run-ups", ev["post_top"]["n"]["panel_runups"], F["runups"])
    drift("the crash hazard is fitted on one run-up fewer than the panel holds", ev["hazard"]["n"]["panel_runups"],
          F["runups"] - 1)
    F["pe_months"] = jload(G21 / "e5_1/multiple.json")["data"]["n_stock_months_positive"]
    F["eps_quarters"] = jload(G21 / "e5_2/eps.json")["data"]["n_quarters"]
    ref = jload(G21 / "e6_1/reference.json")["meta"]
    F["windows"] = ref["n_windows"]
    drift("the real windows are of the same stocks", ref["n_names"], F["stocks"])
    drift("a real window is as long as a run", ref["T_window"], D["T"])
    F["years"] = (ref["panel_spec"]["start"][:4], ref["panel_spec"]["end"][:4])
    sv = ref["survivorship"]
    claim("the panel keeps only names with a complete history, so delisted and failed firms are absent and its "
          "tails are understated", "complete" in sv["analysis_set"] and "delisted" in sv["caveat"]
          and "went to zero" in sv["caveat"] and "UNDERSTATED" in sv["caveat"])
    claim("the panel's sources are free: Yahoo prices, SEC EDGAR filings and Shiller's data",
          all(s in ref["panel_spec"]["source_note"] for s in ("Yahoo", "EDGAR", "Shiller")))
    # what the prompt reveals
    crit = jload(ROOT / "evaluation/params/phase6_criteria.json")
    L = {k: crit["gates"][k]["value"] for k in ("l2_all", "l2_calm", "l2b")}
    F["leak"] = L
    paths = {crit["gates"][k]["n"]["paths"] for k in L}
    claim("the three leakage gates are read on the same paths", len(paths) == 1, str(paths))
    F["leak_paths"] = paths.pop()
    claim("all three leakage gates fail against their margins as specified", all(not v["pass"] for v in L.values()))
    claim("each margin as specified lies below zero", all(v["margin"] < 0 for v in L.values()))
    claim("against the centered margin, calm days and the phase still fail",
          not L["l2_calm"]["pass_centred"] and not L["l2b"]["pass_centred"])
    a = L["l2_all"]
    claim("against the centered margin, the all-days gain sits within a sampling half-width of it",
          abs(a["measured_selectivity"] - a["centred_margin"]) < a["sampling_halfwidth"])
    claim("the null permutes the paths' targets", all("permuted" in crit["gates"][k]["label"] for k in L))
    # how close to real markets
    ck = rows(G21 / "e6_after_checklist_reference.csv")
    main = [r for r in ck if r["is_main"] == "True"]
    F["n_stats"] = len(main)
    F["b_pass"] = sum(r["B_pass"] == "True" for r in main)
    F["c_pass"] = sum(r["C_pass"] == "True" for r in main)
    items = rows(G21 / "e6_after_checklist_reference_items.csv")
    judged = [r for r in items if r["descriptive"] == "False"]
    F["judged"] = len(judged)
    claim("every judged property fails the distance criterion", all(r["B_pass"] == "False" for r in judged))
    F["check_paths"] = len(rows(G21 / "e6_after_checklist_reference_paths.csv"))
    drift("the comparison's statistics over all paths are on every generated path",
          {int(r["n_gen"]) for r in main if r["population"] == "all"}, {F["check_paths"]})
    drift("the comparison's real windows are the reference's", {int(r["n_ref"]) for r in main if r["reference"] == "all"},
          {F["windows"]})
    mdd = [r for r in main if r["statistic"] == "mdd"]
    claim("one main drawdown statistic", len(mdd) == 1)
    F["crash_mdd"] = (float(mdd[0]["gen_p50"]), float(mdd[0]["ref_p50"]), int(mdd[0]["n_gen"]), int(mdd[0]["n_ref"]))
    drift("the crash windows are the criteria's", crit["crash_window_rule"]["n"]["crash_windows"], F["crash_mdd"][3])
    F["crash_rule"] = crit["crash_window_rule"]["value"]["mdd_at_or_below"]
    F["crit_B"] = crit["criterion_B"]["value"]["D0"]
    claim("the distance criterion is a bound on the Kolmogorov-Smirnov distance",
          "KS distance" in crit["criterion_B"]["value"]["rule"] and "95 % upper limit" in crit["criterion_B"]["value"]["rule"])
    claim("the band criterion counts generated values inside the real windows' 10th to 90th percentiles",
          crit["criterion_C"]["value"]["band"] == "P10-P90 of the real windows")
    ka = jload(G21 / "e6_9/known_answers.json")
    st = Counter(c["verdict"]["status"] for c in ka["cases"])
    F["known"] = (len(ka["cases"]), ka["meta"]["reps"], st["pass"], st["reported"], st["fail"])
    claim("known answers: every case passes, fails or is reported", sum(st.values()) == len(ka["cases"]) and len(st) == 3)
    claim("known answers: the failures are the kurtosis and Hill estimators under heavy tails and the Jarque-Bera size",
          sorted(c["name"] for c in ka["cases"] if c["verdict"]["status"] == "fail")
          == ["hill_t4", "jarque_bera_size_normal", "kurtosis_t5"])
    claim("known answers: a reported case has only a long-horizon reference", all(
        "long-horizon" in c["verdict"].get("reason", "") for c in ka["cases"] if c["verdict"]["status"] == "reported"))
    fm = jload(ROOT / "tests/v2_freeze_manifest.json")
    F["frozen_files"] = len(fm["files"])
    hashes = {jload(p).get("fingerprint", {}).get("Env_Code_Hash") for p in T.glob("manifest*.json")}
    claim("every run manifest carries the frozen generator's hash", hashes == {fm["manifest_hash"][:16]}, str(hashes))
    configs, moved = set(), 0
    for name in ("path_hashes_phase6_compare.json", "path_hashes_phase7_compare.json",
                 "path_hashes_phase8_compare.txt", "path_hashes_phase9_compare.txt"):
        d, _ = json.JSONDecoder().raw_decode((G21 / name).read_text(encoding="utf-8"))
        ch = d["changed_non_analyst"]
        moved += (len(ch) if isinstance(ch, list) else int(ch)) + int(d["changed_analyst"])
        configs.add(d["n_configs"])
    claim("every comparison covers the same path configurations", len(configs) == 1, str(configs))
    F["configs"], F["configs_moved"] = configs.pop(), moved
    claim("no path configuration changed after the audit", moved == 0)
    # what it does not measure: the check that the market rewards information (100 scored paths per scenario)
    g16 = jload(G21 / "e6_16a/16A.json")
    G5 = g16["summary"]["G"]["0.05"]
    scen = list(G5["G1"]["per_scenario"])
    F["gonogo"] = (g16["meta"]["scored"], len(scen))
    claim("in no scenario does the model trained on the fields reliably beat the best band edge",
          not any(G5["G1"]["per_scenario"].values()))
    claim("in no scenario does it reliably beat the best two-line rule, a moving-average rule",
          G5["G2"]["n_pass"] == 0 and not any(G5["G2"]["per_scenario"].values()) and G5["G2"]["best_rule"] == "rule_p_sma50")
    claim("in no scenario do the fields improve it over the price path alone", not any(G5["G4a"]["per_scenario"].values()))
    claim("the informed allocation does switch its target", G5["G3"]["pass"])
    sw_ = G5["G3"]["per_scenario"]
    claim("the switches are counted on the same number of runs in each of the four scenarios",
          len({v["n_runs"] for v in sw_.values()}) == 1 and set(sw_) == set(scen), str(sw_))
    med_ = [v["median_switches"] for v in sw_.values()]
    claim("the median number of switches is a whole number in each scenario", all(float(m_).is_integer() for m_ in med_))
    F["switches"] = (int(min(med_)), int(max(med_)), next(iter(sw_.values()))["n_runs"])
    claim("the price path alone reads more of the mispricing than its bound", not g16["summary"]["G4b"]["pass"])
    P = g16["summary"]["policies"]["0.05"]
    claim("from the regrets: the best band edge's interval reaches the trained model's, or lies below it, everywhere",
          all(min(P[s]["band_hi"]["ci95"][0], P[s]["band_lo"]["ci95"][0]) <= P[s]["L5_full_level_free"]["ci95"][1]
              for s in scen))
    claim("from the regrets: the moving-average rule's interval reaches the trained model's everywhere",
          all(P[s]["rule_p_sma50"]["ci95"][0] <= P[s]["L5_full_level_free"]["ci95"][1] for s in scen))
    drift("every policy is scored on the stated paths", {P[s][p]["n_seeds"] for s in scen for p in P[s]
                                                         if not p.startswith("_")}, {F["gonogo"][0]})
    mx = next(r for r in rows(G21 / "e7_8/matrix.csv")
              if r["scoring"] == "A_decomposition" and r["a"] == "band_mas" and r["b"] == "mcr")
    F["regret_r"] = (float(mx["abs_r"]), int(mx["n_cells"]))
    claim("regret and band distance are not collinear by construction", mx["collinear_by_construction"] == "False")
    direction = {}
    for p in rows_of_e1_contrasts():
        if p["metric"] == "v21_mcr_D_0.05" and p["contrast"] == "memory - static":
            n, up, down = direction.get(p["Persona"], (0, 0, 0))
            c = truthy(p["claim"])
            direction[p["Persona"]] = (n + 1, up + (c and float(p["estimate"]) > 0), down + (c and float(p["estimate"]) < 0))
    F["direction"] = direction
    fact("direction_term", direction, "T/stats_e1_headline/*_v21_contrasts.csv: v21_mcr_D_0.05, memory - static, "
         "claim (higher is farther from the informed allocation)", "derived")
    # the market-fit experiment
    six = jload(G21 / "e9_1/ranking.json")["decision"]["data_driven_six"]
    cand = {c["candidate"]: c for c in jload(G21 / "e9_1/candidates.json")["candidates"]}
    claim("five of the six move to interval ends and the volatility shape to the per-stock quartile sets",
          cand["garch_set"]["interval_type"] == "per-stock quartile sets" and cand["garch_set"]["levels"] ==
          {"low": "P25", "high": "P75"} and all("CI" in cand[p]["interval_type"] for p in six if p != "garch_set"))
    F["six"] = len(six)
    claim("the six are the half-life, the drift and volatility of value, the jump rate, and the level and shape of "
          "volatility", set(six) == {"half_life", "mu_V", "sigma_V", "jump_rate", "sbar", "garch_set"}, str(six))
    claim("the sensitivity test moves the half-life to the two ends of the fit's interval",
          [cand["half_life"]["levels"][k] for k in ("low", "high")] == list(hl["interval"])
          and cand["half_life"]["in_force"] == hl["value"], str(cand["half_life"]["levels"]))
    # the appendix on the half-life: the autoregression's coefficient is 2^(-1/h), as the engine computes it
    claim("the engine sets the autoregression's coefficient to 2^(-1/h) at the fitted half-life",
          "return 2.0 ** (-1.0 / float(MP.HALF_LIFE))" in (ROOT / "envs/v2/mispricing.py").read_text(encoding="utf-8"))
    from envs.v2.mispricing import ar1_rho
    F["rho"] = 2.0 ** (-1.0 / hl["value"])
    drift("the coefficient the appendix prints is the engine's", F["rho"], ar1_rho(ENGINE_DEFAULT), 1e-12)
    claim("at the fitted half-life a gap closes by about 3% of its size a day", round(100 * (1 - F["rho"])) == 3,
          f"{100 * (1 - F['rho']):.3f}")

    def iv(x):
        return json.loads(x) if isinstance(x, str) else list(x)
    value_p, vol_p = jload(PARAMS / "value.json"), jload(PARAMS / "volatility.json")
    recorded = {"half_life": iv(hl["interval"]), "mu_V": iv(value_p["mu_V"]["interval"]),
                "jump_rate": iv(value_p["jump"]["interval"]["lam"]), "sbar": iv(vol_p["sbar"]["interval"]),
                "sigma_V": iv(smm["bootstrap_refits"]["ci95"]["sigma_V"])}
    claim("each fitted parameter but the volatility shape moves to the ends of the interval its file records",
          all([cand[p]["levels"]["low"], cand[p]["levels"]["high"]] == recorded[p] for p in six if p != "garch_set"),
          str({p: (cand[p]["levels"], recorded.get(p)) for p in six}))
    F["fast_days"] = int(re.search(r"<= (\d+) trading days", fast["selection"]).group(1))
    F["sens_seeds"] = manifest("sensitivity_open")["seeds_per_cell"]
    drift("the detectable differences are for the experiment's seeds", F["sens_seeds"], 60)
    rt = rows(T / "stats_e5_sensitivity/robustness_table.csv")
    e5 = stat_of("stats_e5_sensitivity", "P1")
    drift("the robustness table is P1's", (e5["n_robust"], e5["n_rows"]),
          (sum(r["verdict"] == "robust" for r in rt), len(rt)))
    F["robust"] = (e5["n_robust"], e5["n_rows"])
    claim("robust: no level reverses a sign the tests detect", all(r["levels_flipping_significant"] == "" for r in rt))
    claim("robust: no interval lies wholly outside the margin", all(r["not_equivalent"] == "False" for r in rt))
    margins = {float(r["equivalence_margin"]) for r in rt}
    claim("one margin", len(margins) == 1)
    F["sens_margin"] = margins.pop()
    F["interaction"] = max(float(r["max_abs_interaction"]) for r in rt)
    claim("the largest interaction is inside the margin", F["interaction"] < F["sens_margin"])
    F["sens_models"] = len(manifest("sensitivity_open")["configs"])
    F["sens_runs"] = X["runs_of"]["E5"]
    ns = {r["label"]: float(r["mdd_S60_bm"]) for r in rows(T / "selection/noise_seeds.csv")}
    blind = sorted(labels()[c] for c in manifest("sensitivity_open")["configs"] if ns[labels()[c]] > D["delta"])
    claim("the experiment's models that cannot detect the effect of interest at 60 seeds are these two",
          blind == ["Ministral 3 14B", "gpt-oss-20b"], str(blind))
    F["mdd60"] = (ns["gpt-oss-20b"], ns["Ministral 3 14B"])
    pc = jload(T / "e5_path_change.json")
    F["jump_paths"] = (pc["jump_rate__high"]["changed"], pc["jump_rate__low"]["changed"], pc["jump_rate__high"]["of"])
    drift("both jump-rate levels are counted on the same paths", pc["jump_rate__low"]["of"], F["jump_paths"][2])
    fact("instrument", {k: v for k, v in F.items() if k != "leak"}, "envs/v2/params/*.json; envs/synthetic_market.py; "
         "evaluation/params/phase6_criteria.json; tests/v2_freeze_manifest.json; docs/env_v2/generated/v2_1/"
         "{e1_0,e2_3,e3_2,e4_1,e5_1,e5_2,e6_1,e6_9,e6_16a,e6_after,e7_8,e9_1,path_hashes_*}; T/selection, "
         "T/stats_e5_sensitivity, T/e5_path_change.json")
    return F


def rows_of_e1_contrasts():
    out = []
    for p in sorted((T / "stats_e1_headline").glob("*_v21_contrasts.csv")):
        out += rows(p)
    return out


def tally():
    """Predictions by experiment: held, failed, could not be evaluated."""
    dirs = {"E1": "stats_e1_headline", "E2": "stats_e2_causal", "E3": "stats_e3_slice", "E4": "stats_e4_track_a",
            "E5": "stats_e5_sensitivity", "E6": "stats_e6_context", "E7": "stats_e7_ocean",
            "E8": "stats_e8_cadence", "E9": "stats_e9_mech", "E10": "stats_e10_stated",
            "E11": "stats_e11_wording", "C": "stats_collapse_read"}
    out = {}
    for e, d in dirs.items():
        v = Counter(r["verdict"] for r in predictions(d))
        claim(f"{e}'s verdicts are held, failed or degenerate", set(v) <= {"holds", "fails", "degenerate"}, str(v))
        out[e] = (v["holds"], v["fails"], v["degenerate"])
    return out, dirs


def stat_of(d, p):
    return json.loads(next(r for r in predictions(d) if r["prediction"] == p)["stat"])


def verdict_of(d, p):
    return next(r for r in predictions(d) if r["prediction"] == p)["verdict"]


def experiments_facts(D, E, W):
    """Table 1: every experiment with its question, models, runs and answer in one line."""
    tal, dirs = tally()
    c = per_run_counts()
    pr = "e9_4_stage1_"
    st = "e9_4_stage2_"
    runs_of = {
        "E1": c[pr + "headline_open"] + c[pr + "headline_open_b2"],
        "E10": c[st + "stated"] + c[st + "stated_bridge"] + c[st + "stated_twins"],
        "E2": c[st + "causal"], "E3": c[st + "slice"], "E11": c[st + "wording"], "E8": c[st + "cadence"],
        "E4": c[st + "track_a"], "E7": c[st + "ocean"], "E6": c[st + "context"], "E5": c[st + "sens"],
    }
    total = sum(runs_of.values())
    set_aside = c[pr + "headline"]
    drift("per_run.csv rows = counted runs - E6 + the set-aside API run", sum(v for k, v in c.items()
          if k != "e9_4_stage2_context"), total - runs_of["E6"] + set_aside)
    read = {"E1": runs_of["E1"], "E2": runs_of["E2"], "E3": runs_of["E3"], "E4": runs_of["E4"],
            "E6": runs_of["E6"], "E7": runs_of["E7"], "E8": runs_of["E8"]}
    n_read = sum(read.values())
    drift("the corner-run analysis read the runs files it names",
          n_read, sum(len(runs(n)) for n in ("headline_open", "headline_open_b2", "causal_open", "slice_open",
                                              "track_a_open", "context_open", "ocean_open", "cadence_open")))
    mech = rows(T / "stats_e9_mech/per_run_mech.csv")
    n_mech = len(mech)
    models_of = {
        "E1": len(D["models"]), "E10": len(manifest("stated_open")["configs"]),
        "E2": len(manifest("causal_open")["configs"]), "E3": len(manifest("slice_open")["configs"]),
        "E11": len(manifest("wording_open")["configs"]), "E8": len(manifest("cadence_open")["configs"]),
        "E4": len(manifest("track_a_open")["configs"]), "E7": len(manifest("ocean_open")["configs"]),
        "E6": len(manifest("context_open")["configs"]), "E9": len(manifest("mech_open")["configs"]),
        "E5": len(manifest("sensitivity_open")["configs"]), "C": len(D["models"]),
    }
    held = sum(t[0] for t in tal.values())
    failed = sum(t[1] for t in tal.values())
    degen = sum(t[2] for t in tal.values())
    fact("tally", (held + failed + degen, held, failed, degen), "T/stats_*/predictions.csv", "registered")
    fact("runs_total", total, "T/per_run.csv rows by manifest + T/per_run_context_open.csv")

    # the answers, each from its experiment's own files
    pp = rows(T / "stats_e10_stated/persona_pooled.csv")
    up = sum(float(r["pooled_mean"]) > 0 for r in pp if r["contrast"] == "M" and r["metric"] == "mean_cash_share"
             and r["Persona"] == "ISFJ")
    down = sum(float(r["pooled_mean"]) < 0 for r in pp if r["contrast"] == "M" and r["metric"] == "mean_cash_share"
               and r["Persona"] == "ENTJ")
    nM = len(D["models"])
    fact("e1_direction", (up, down, nM), "T/stats_e10_stated/persona_pooled.csv: contrast M, mean_cash_share",
         "derived")
    e2 = stat_of("stats_e2_causal", "P1")
    e3 = stat_of("stats_e3_slice", "P2")
    e3_ok = sum(v["cells_entj_up"] + v["cells_isfj_down"] for v in e3["by_model"].values())
    e3_n = sum(len(v["estimates"]) for v in e3["by_model"].values())
    e4 = stat_of("stats_e4_track_a", "P1")["floor"]
    e5 = stat_of("stats_e5_sensitivity", "P1")
    e6 = stat_of("stats_e6_context", "P1")
    e7 = stat_of("stats_e7_ocean", "P2")
    e8 = stat_of("stats_e8_cadence", "P1")["by_model"]
    e8_ok = sum(v["r2"] > v["r20"] for v in e8.values())
    e9 = stat_of("stats_e9_mech", "P3")
    e9_fail = sum(1 for v in e9.values() if not (v["ordering_isfj_intj_entj"] and v["swapped_holds"]
                                                 and (v["spearman_pooled"] or 0) >= 0.3))
    drift("E9's P3 failed in every anchor", e9_fail, len(e9))
    c1 = stat_of("stats_collapse_read", "C1")
    c2 = stat_of("stats_collapse_read", "C2")
    e10 = E["pool"]
    w = W["pool"]
    noact, mem = w[("ISFJ", "memory_noact")], w[("ISFJ", "memory")]
    num_k = w[("ISFJ", "memory_num")][0] + w[("ENTJ", "memory_num")][0]
    num_n = w[("ISFJ", "memory_num")][1] + w[("ENTJ", "memory_num")][1]
    e10_pct = {a: pct(e10[("ISFJ", a)]["k"], e10[("ISFJ", a)]["N"]) for a in ("path_b_static", "static")}
    answers = {   # one line each at full width: the question column and these share about 85 characters
        "E1": f"Moves cash its way in {up + down} of {2 * nM} model--persona pairs",
        "E10": f"No: in the system prompt, {e10_pct['path_b_static']} at the corner, against {e10_pct['static']}",
        "E2": f"Yes: the matched block keeps a median $-${abs(e2['median_A_directive']):.3f} of the effect",
        "E3": f"The mandate's text: followed in {e3_ok} of {e3_n} tests",
        "E11": f"No: {pct(*mem)} at the corner, {pct(*noact)} with no action clause",
        "E8": f"Yes: every second day keeps more than every 20th in {e8_ok} of {len(e8)} models",
        "E4": f"Band distance at 0 in {pctv(e4['track_a_exact_zero_share'])} of runs, against "
              f"{pctv(e4['track_b_exact_zero_share'])}",
        "E7": f"Equivalence not shown: {e7['inside']} of {e7['counted']} cells in the margin",
        "E6": f"Band distance rises with history in {len(e6['ok'])} of {len(e6['entering'])} models",
        "E9": f"None meets the validity criteria, in {e9_fail} of {len(e9)} models",
        "E5": f"No: {e5['n_robust']} of {e5['n_rows']} conclusion--parameter pairs hold",
        "C": f"Yes: dose in {c1['ok']} of {c1['pairs']} pairs, content in {c2['ok']} of {c2['combinations']}",
    }
    fact("e11_numbers_arm", (num_k, num_n), "T/stats_e11_wording/collapse_by_arm.csv: memory_num, both personas")
    for e, (d, pnum) in {"E2": ("stats_e2_causal", "P1"), "E3": ("stats_e3_slice", "P2"),
                         "E4": ("stats_e4_track_a", "P1"), "E5": ("stats_e5_sensitivity", "P1"),
                         "E6": ("stats_e6_context", "P1"), "E7": ("stats_e7_ocean", "P2"),
                         "E8": ("stats_e8_cadence", "P1"), "E9": ("stats_e9_mech", "P3"),
                         "C": ("stats_collapse_read", "C1")}.items():
        fact(f"answer_{e}", (answers[e], verdict_of(d, pnum)), f"T/{d}/predictions.csv: {pnum}", "registered")
    rows_out = [
        ("E1", "Daily block", "What does it do?"),
        ("E10", "Placement", "Does it need the daily block?"),
        ("E2", "Content", "Is it the content?"),
        ("E3", "Swap", "Mandate or persona?"),
        ("E11", "Wording", "Is it the wording?"),
        ("E8", "Dose", "Does frequency matter?"),
        ("E4", "Stated band", "What does the band do?"),
        ("E7", "Vocabulary", "Does vocabulary matter?"),
        ("E6", "History", "Does it fade?"),
        ("E9", "Activations", "Is a direction behind it?"),
        ("E5", "Market fit", "Does the fit matter?"),
        ("C", "Corner runs", "Dose and content?"),
    ]
    table = []
    for e, name, q in rows_out:
        runs_cell = num(runs_of[e]) if e in runs_of else (f"({num(n_read)})" if e == "C" else f"({num(n_mech)})")
        table.append((name, q, str(models_of[e]), runs_cell, answers[e]))
    F = dict(table=table, total=total, n_read=n_read, n_mech=n_mech,
             up=up, down=down, set_aside=set_aside, runs_of=runs_of, tally=tal,
             n_exp=sum(1 for e, _, _ in rows_out if e != "C"))   # the corner-run analysis is not an experiment
    drift("the run total", total, 239973)
    drift("the experiments, one predictions file each besides the corner-run analysis", F["n_exp"],
          len([e for e in tal if e != "C"]))
    return F


# --------------------------------------------------------------------------------------------------- blocks

MARK = "% BEGIN GENERATED {name} ({script} --write)\n{body}\n% END GENERATED {name}"


def marker_re(name):
    return re.compile(r"% BEGIN GENERATED " + re.escape(name) + r" \([^)]*\)\n(.*?)\n?% END GENERATED "
                      + re.escape(name) + r"(?=\n|$)", re.S)


def caption(text: str, lead: str = "") -> str:
    """\\caption{text}, wrapped at 100 characters with one sentence per line, never inside braces. `lead` is the
    caption's opening phrase, set in bold (the authors, 20 Dec 2026: every caption opens in bold, as the two
    figures' do); it has to open the text, and it holds no braces, so the wrapping keeps it whole."""
    if lead:
        if not text.startswith(lead) or "{" in lead or "}" in lead:
            raise ValueError(f"the caption does not open with its bold phrase, or the phrase holds a brace: {lead!r}")
        text = "\\textbf{" + lead + "}" + text[len(lead):]
    out = []
    sentences = re.split(r"(?<=\.) (?=[A-Z\\])", text)
    for i, sentence in enumerate(sentences):
        words = re.findall(r"(?:[^\s{}]|\{[^{}]*\})+", sentence)
        if i == 0:
            words[0] = "\\caption{" + words[0]
        if i == len(sentences) - 1:
            words[-1] += "}"
        line = ""
        for w in words:
            if line and len(line) + 1 + len(w) > 100:
                out.append(line)
                line = w
            else:
                line = f"{line} {w}" if line else w
        out.append(line)
    return "\n".join(out)


def bold_cell(cell: str) -> str:
    """One header cell with its text in bold; an empty cell stays empty, and a \\multicolumn keeps its span."""
    c = cell.strip()
    if not c:
        return cell
    m = re.match(r"\\multicolumn\{\d+\}", c)
    if m:
        _, i = paper_style.braced(c, m.end())              # the column specification
        text, j = paper_style.braced(c, i)
        if j != len(c):
            raise ValueError(f"a header cell that is more than one \\multicolumn: {c!r}")
        return cell.replace(c, f"{c[:i]}{{\\textbf{{{text}}}}}")
    return cell.replace(c, f"\\textbf{{{c}}}")


def bold_header(tex: str) -> str:
    """A table with the cells of its header rows, those between \\toprule and the first \\midrule, in bold (the
    authors, 20 Dec 2026: the header row of every table is bold). build() applies it to every table."""
    head, top, rest = tex.partition("\\toprule\n")
    block, mid, tail = rest.partition("\\midrule")
    if not (top and mid):
        raise ValueError("a table without \\toprule and \\midrule around its header")
    out = []
    for line in block.split("\n"):
        t = line.strip()
        if not t or t.startswith("\\cmidrule"):
            out.append(line)
            continue
        if not t.endswith("\\\\"):
            raise ValueError(f"a header row that does not end its line: {line!r}")
        body = line[:line.rindex("\\\\")]
        out.append("&".join(bold_cell(c) for c in body.split("&")) + "\\\\")
    return head + top + "\n".join(out) + mid + tail


def table_arms(D):
    k = ", ".join(str(x) for x in D["cadences"])
    wins = ", ".join(str(x) for x in D["windows"][:-1]) + f" or {D['windows'][-1]}"
    body = r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabularx}{\columnwidth}{@{}lX@{}}
\toprule
Arm & What it adds \\
\midrule
No mandate & nothing \\
System & the mandate, in the system prompt \\
Message & the mandate, in each day's message (the daily block) \\
Both & both of these \\
Numeric target & the daily block, a target and band in place of the mandate \\
\midrule
Content-free block & a block without the mandate, daily \\
Swapped mandate & another persona's block \\
No action clause & the block without its action clause \\
Paraphrase & the block, its mandate reworded \\
Sparse block & the block every $k$-th day \\
Stated band & target and band, in the system prompt \\
Other vocabulary & a Big Five persona description \\
With history & earlier days, the mandate stated once \\
\bottomrule
\end{tabularx}
"""
    cap = (f"What each arm adds to the prompt every arm shares: the persona's description and the task, and "
           f"each day's observation and portfolio. "
           f"The last three arms run with and without the daily block. "
           f"Here $k \\in \\{{{k}\\}}$, and history is the last {wins} days, or as many as fit in "
           f"{num(D['budget'])} tokens.")
    return body + caption(cap, "What each arm adds to the prompt every arm shares") + "\n\\label{tab:arms}\n\\end{table}"


def table_corners_by_model(D, E):
    """Appendix: the corner share of every model under the four placements of the mandate (none, once, daily, both),
    for all three personas, with the row without the two models. The main table of results, table_main, has the
    same entries beside the mean cash share and the numeric target, in the same order of models."""
    cell, models = E["cell"], E["labels"]
    ns = {c["n"] for c in cell.values()}
    claim("every model, persona and arm of the corner table has the same number of runs", len(ns) == 1, str(ns))
    (n,) = ns
    order = ("ISFJ", "ENTJ", "INTJ")
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrrrrrrrrrr@{}}
\toprule""",
             f"& \\multicolumn{{4}}{{c}}{{Conservative, at least {D['corner_hi']:.2f} cash}} "
             f"& \\multicolumn{{4}}{{c}}{{Aggressive, at most {D['corner_lo']:.2f} cash}} "
             f"& \\multicolumn{{4}}{{c}}{{Balanced, either}} \\\\",
             r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}\cmidrule(l){10-13}",
             "Model" + " & None & Once & Daily & Both" * 3 + r" \\",
             r"\midrule"]
    # a pair of model and persona that overshoots (the text's definition, on the daily block) has that entry in bold
    over, day, marked = set(E["collapsing"]), ARMS_E10[2], 0
    for m in by_size(models):
        vals = []
        for p in order:
            for a in ARMS_E10:
                v = pnum(cell[(m, p, a)]["k"], cell[(m, p, a)]["n"])
                bold = a == day and (m, p) in over
                marked += bold
                vals.append(f"\\textbf{{{v}}}" if bold else v)
        lines.append(f"\\texttt{{{m}}} & " + " & ".join(vals) + r" \\")
    claim("the main table marks every overshooting pair, and each is a rise of the registered size",
          marked == len(over) and all(
              cell[(m, p, day)]["k"] / cell[(m, p, day)]["n"] - cell[(m, p, ARMS_E10[0])]["k"] / cell[(m, p, ARMS_E10[0])]["n"]
              >= E["gap"] - 1e-12 for m, p in over), f"{marked} of {len(over)}")
    lines.append(r"\midrule")
    for name, pool in ((f"All {word(len(models))}", E["pool"]), (f"Without the {word(len(D['two']))}", E["pool_wo"])):
        vals = [pnum(pool[(p, a)]["k"], pool[(p, a)]["N"]) for p in order for a in ARMS_E10]
        lines.append(f"{name} & " + " & ".join(vals) + r" \\")
    lines.append("\\bottomrule\n\\end{tabular}")
    claim("the corner table's pooled rows are the main text's", len(E["pool"]) == len(E["pool_wo"]))
    a, b = D["two"]
    cap = (f"Corner share (\\%) by model under no mandate, the mandate stated once, the daily block and both, "
           f"{n} runs per entry ({word(len(D['scenarios']))} scenarios, {D['seeds']} seeds). "
           f"The last two rows pool all {word(len(models))} models and the {word(len(models) - len(D['two']))} "
           f"without \\texttt{{{a}}} and \\texttt{{{b}}}. "
           f"Bold marks a pair that overshoots: the daily block raises its corner share by at least {E['gap']:.2f}.")
    return "\n".join(lines) + "\n" + caption(cap, "Corner share (\\%) by model") + "\n\\label{tab:corners_models}\n\\end{table*}"


def table_without(D, E, C, W, L, N):
    """The robustness appendix: each main result with all models and without the two models of the weight field
    (the authors' review of the appendix, 21 Dec 2026: the paragraph that gave these in a run of twelve sentences was
    the longest of the paper). The values are those the paragraph gave, from the same facts."""
    i, a = "ISFJ", "ENTJ"
    st, day = ARMS_E10[0], ARMS_E10[2]
    P, Q = E["pool"], E["pool_wo"]
    e2, wo = C["e2"], C["e2_wo"]
    blocks = [x for (p_, x) in e2 if p_ == i and x not in ("static", "memory")]
    free_all = max((e2[(i, x)] for x in blocks), key=lambda kn_: Decimal(kn_[0]) / kn_[1])
    sw, sww = C["swap"], C["swap_wo"]
    wp, ww = W["pool"], C["w_wo"]
    s, s_wo = L["sign"], L["sign_wo"]
    all_, cnt = N["moved_all"], N["moved_counts"]
    k_lo, k_hi = C["dose_ks"][-1], C["dose_ks"][0]

    def share(x):
        return pnum(*x[:2])

    def of(x):
        return f"{x[0]}/{x[1]}"
    claim("the table without the two models: the dose ladder runs from every second day to every twentieth",
          (k_lo, k_hi) == (2, 20), f"{k_lo} {k_hi}")
    parts = [
        ("Corner share (\\%)", [
            ("Conservative, no mandate", share((P[(i, st)]["k"], P[(i, st)]["N"])),
             share((Q[(i, st)]["k"], Q[(i, st)]["N"]))),
            ("Conservative, daily block", share((P[(i, day)]["k"], P[(i, day)]["N"])),
             share((Q[(i, day)]["k"], Q[(i, day)]["N"]))),
            ("Aggressive, no mandate", share((P[(a, st)]["k"], P[(a, st)]["N"])),
             share((Q[(a, st)]["k"], Q[(a, st)]["N"]))),
            ("Aggressive, daily block", share((P[(a, day)]["k"], P[(a, day)]["N"])),
             share((Q[(a, day)]["k"], Q[(a, day)]["N"]))),
            ("Content-free block, at most", share(free_all), share(C["e2_wo_max"])),
            ("Daily block, content experiment", share(e2[(i, "memory")]), share(wo[(i, "memory")])),
            ("Swap: aggressive persona at all cash", share(sw[a]), share(sww[a])),
            ("Swap: conservative fully invested", share(sw[i]), share(sww[i])),
            ("Daily block, wording experiment", share(wp[(i, "memory")]), share(ww[(i, "memory")])),
            ("\\quad without its action clause", share(wp[(i, "memory_noact")]), share(ww[(i, "memory_noact")])),
            ("\\quad paraphrased", share(wp[(i, "memory_para")]), share(ww[(i, "memory_para")])),
        ]),
        ("Corner share, pairs for which it holds", [
            ("Content-free block under half the rise", of(C["c2_registered"]), of(C["c2_clean"])),
            ("System prompt gives half the rise", of(C["p8"]), of(C["p8_wo"])),
            (f"More corner runs at $k = {k_lo}$ than at {k_hi}", of(C["c1_registered"]), of(C["c1_clean"])),
        ]),
        ("Adherence score under the daily block, models", [
            ("Conservative: worsens", of(s[i]), of(s_wo[i])),
            ("Aggressive: improves", of(s[a]), of(s_wo[a])),
            ("Balanced: worsens", of(s["INTJ"]), of(s_wo["INTJ"])),
            ("Conservative: at every market-fit level", of(all_[("E5", "P4")]), of(cnt[("E5", "P4")])),
            ("Conservative: in every cell of the swap", of(all_[("E3", "P3")]), of(cnt[("E3", "P3")])),
        ]),
        ("Other results, models", [
            ("Every fifth day keeps half the effect", of(all_[("E8", "P2")]), of(cnt[("E8", "P2")])),
            ("Every $k$-th day keeps over $1/k$ of it", of(all_[("E8", "P3")]), of(cnt[("E8", "P3")])),
            ("Vocabularies alike on the first day", of(all_[("E7", "P5")]), of(cnt[("E7", "P5")])),
            ("Stated once, rises with history", of(all_[("E6", "P1")]), of(cnt[("E6", "P1")])),
        ]),
    ]
    lines = [r"""\begin{table}[t]
\centering
\fontsize{8}{9.6}\selectfont
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrr@{}}
\toprule
Result & All & Without \\"""]
    for title, rows_ in parts:
        lines.append(f"\\midrule\n\\multicolumn{{3}}{{@{{}}l}}{{\\textbf{{{title}}}}} \\\\")
        lines += [f"{label} & {x} & {y} \\\\" for label, x, y in rows_]
    lines.append("\\bottomrule\n\\end{tabular}")
    m1, m2 = D["two"]
    lead = "Each main result with all models and without the two"
    cap = (f"{lead}, \\texttt{{{m1}}} and \\texttt{{{m2}}}. "
           f"A corner share is the conservative persona's where the row names no persona. "
           f"A fraction counts the pairs of model and persona, or the models, for which the result holds, over "
           f"those that test it. "
           f"The block appears every $k$-th day; a result on the score is on band distance, which rises when "
           f"adherence worsens; and the vocabularies are alike when the first day's cash share tells the "
           f"conservative and aggressive personas apart equally well, within {N['auc_tol']:.2f} of the area under "
           f"the curve.")
    return "\n".join(lines) + "\n" + caption(cap, lead) + "\n\\label{tab:without}\n\\end{table}"


# Billions of parameters of the one model whose name does not give them: the model card of microsoft/phi-4 says
# "14B parameters" (read 20 December 2026).
SIZE_NOT_IN_NAME = {"Phi-4": 14}


def by_size(models):
    """The models in order of size, smallest first (the authors, 20 Dec 2026: the main table of results lists them
    so, and no longer by name). A model's size is the billions of parameters its name ends with (for Gemma 4 E4B its
    four effective billions); the one name without them is in SIZE_NOT_IN_NAME. Models of one size keep the order
    of their names."""
    def size(m):
        found = re.search(r"(\d+)[Bb]$", m)
        if found:
            return int(found.group(1))
        if m not in SIZE_NOT_IN_NAME:
            raise ValueError(f"no size for {m!r}: its name ends with none, and SIZE_NOT_IN_NAME does not list it")
        return SIZE_NOT_IN_NAME[m]
    return sorted(models, key=lambda m: (size(m), m.lower()))


def table_main(D, E, W, FP):
    """The main table of results (section 5.1), the results section's one table. It has two parts with the same
    columns (the authors, 20 Dec 2026: the table gave only the corner share, in which two models read 0 in every
    entry, and it must show a value for every model): the mean cash share, then the corner share, of every model and
    persona under the five arms of section 4. None, once, daily and both are the entries of the corner table
    (table_corners_by_model: nine models on the main experiment's seeds). Target, a numeric target with a band in
    the mandate's place, is the wording experiment's entry: six of the models ran it, on that experiment's seeds, so
    its entries have fewer runs and the others carry a dash. Both stands in the table since 20 Dec 2026 (the
    authors: it is one of the arms, so it is shown beside the numeric target, which it is not). The models stand in
    order of size. Two rows pool: all nine models, with no entry under the numeric target; and the six models of the
    numeric target on its seeds, which is the first-page figure's frame, so that row's entries under the figure's
    four prompts are the figure's own counts.

    A third part gives band distance (the authors, 21 Dec 2026: section 3.3 calls band distance the adherence
    score, so the main table of results must show it), at first in the two pooled rows and, after a later review
    that day, for every model as the other parts. It is the mean over an entry's runs of each run's band distance,
    from the per-run tables on the same frames; the figure of section 5.4 and its table give the daily block's
    change by model, and the nine models' changes computed here are held to that table's."""
    cell, models = E["cell"], E["labels"]
    (n,) = {c["n"] for c in cell.values()}
    order = ("ISFJ", "ENTJ", "INTJ")
    none, once, day, both = ARMS_E10
    target_arm = FIGURE_ARMS[-1]
    frame, six, _ = e11_frame(D)
    wording = runs("wording_open")
    ids6, seeds6 = {r["Model"] for r in wording}, {int(r["Seed"]) for r in wording}
    for r in runs("stated_open"):                  # the arm both, on the six models and their seeds
        if r["Arm"] == both and r["Model"] in ids6 and int(r["Seed"]) in seeds6:
            frame[(labels()[r["Model"]], r["Persona"], both)].append(r)

    def dist(rs):
        return sum(float(r["mean_band_distance"]) for r in rs) / len(rs)

    def summary(rs):
        return dict(n=len(rs), k=sum(truthy(r["corner_run"]) for r in rs),
                    cash=sum(float(r["mean_cash_share"]) for r in rs) / len(rs), dist=dist(rs))
    # band distance of the nine models pooled, on the frame of the table's other entries
    frame9 = e10_frame_runs(D)
    dist9 = {}
    for p in order:
        for a in ARMS_E10:
            rs = [r for m in models for r in frame9[(m, p, a)]]
            drift(f"band distance of {p} {a} pools the runs of the table's entry", len(rs), E["pool"][(p, a)]["N"])
            dist9[(p, a)] = dist(rs)
    stat = {(r["label"], r["Persona"]): float(r["pooled_mean"])
            for r in rows(T / "stats_e10_stated/persona_pooled.csv")
            if r["contrast"] == "M" and r["metric"] == "band_mas"}
    claim("the statistics give the daily block's effect on band distance for every model and persona",
          set(stat) == {(m, p) for m in models for p in order}, str(len(stat)))
    worst = max(abs(dist(frame9[(m, p, day)]) - dist(frame9[(m, p, none)]) - stat[(m, p)]) for (m, p) in stat)
    drift("by model and persona, the per-run tables' change in band distance under the daily block is the "
          "statistics' (the figure of section 5.4)", round(worst, 9), 0.0)
    target = {(m, p): summary(frame[(m, p, target_arm)]) for m in six for p in order}
    claim("the models that ran the numeric target are among the main table's", set(six) <= set(models),
          str(sorted(set(six) - set(models))))
    drift("the main table's entries under the numeric target are the wording experiment's table's",
          sum(W["stored"][(m, p, "memory_num")] != (t["n"], t["k"]) for (m, p), t in target.items()), 0)
    sizes = {t["n"] for t in target.values()}
    claim("every entry under the numeric target has the same number of runs", len(sizes) == 1, str(sizes))
    (nt,) = sizes
    six_arms = ARMS_E10 + (target_arm,)
    pooled6 = {(p, a): summary([r for m in six for r in frame[(m, p, a)]]) for p in order for a in six_arms}
    n6 = {v["n"] for v in pooled6.values()}
    claim("the six-model row has the same number of runs in every entry, the first-page figure's",
          n6 == {FP["n"]}, str(n6))
    claim("the six-model row's corner runs under the first-page figure's four prompts are that figure's counts",
          all(pooled6[(p, a)]["k"] == FP["counts"][(a, p)][0] for p in order for a in FIGURE_ARMS),
          str({(p, a): (pooled6[(p, a)]["k"], FP["counts"][(a, p)][0]) for p in order for a in FIGURE_ARMS}))
    for (p, a) in ((p, a) for p in order for a in ARMS_E10):
        c = E["pool"][(p, a)]
        drift(f"the pooled mean cash share of {p} {a} is the mean of the nine models' entries", round(c["cash"], 9),
              round(sum(cell[(m, p, a)]["cash"] * cell[(m, p, a)]["n"] for m in models) / c["N"], 9))
    name = {"ISFJ": "Conservative", "ENTJ": "Aggressive", "INTJ": "Balanced"}
    heads = [f"\\multicolumn{{5}}{{c}}{{{name[p]} \\textmd{{(band {D['bands'][p][0]:.2f}--{D['bands'][p][1]:.2f})}}}}"
             for p in order]
    # Type and spacing (the authors, 20 Dec 2026: with five columns a persona the table was cramped at the other
    # tables' 9 pt; keep the five columns and set the table a little smaller). It is set in 8 pt, which leaves room
    # for wider gaps: about 5 pt between a persona's columns and about 13 pt between personas, so that the three
    # groups stand apart. A number's column is as wide as its five characters, and the target's as wide as its
    # header, which sets the numeric target a little apart from the four placements of the mandate.
    group = r"*{4}{w{r}{2.25em}}w{r}{2.9em}"
    # the gap before each persona's columns is a \\quad, 8 pt at this size (paper_style.py allows no \\hspace)
    spec = "@{}l!{\\quad}" + "!{\\quad}".join([group] * len(order)) + "@{}"
    lines = [r"""\begin{table*}[t]
\centering
\fontsize{8}{9.6}\selectfont
\setlength{\tabcolsep}{2.6pt}
\begin{tabular}{""" + spec + r"""}
\toprule""",
             "& " + " & ".join(heads) + r" \\",
             r"\cmidrule(lr){2-6}\cmidrule(lr){7-11}\cmidrule(l){12-16}",
             "Model" + " & None & Sys. & Msg. & Both & Target" * 3 + r" \\"]
    over, marked = set(E["collapsing"]), 0
    all_name, six_name = f"All {word(len(models))}", f"{word(len(six), cap=True)} with target"
    # Each part's title says in which direction a value is better (the authors, 21 Dec 2026: an arrow in the
    # header, so that a reader sees which result is the better one): a down arrow where lower is better, and for
    # the mean cash share, which has no such direction, the band.
    DOWN = " $\\downarrow$"
    for kind, title, better in (("cash", "Mean cash share", " \\textmd{(better inside the band)}"),
                                ("corner", "Corner share (\\%)", DOWN)):
        def show(c):
            return f"{c['cash']:.3f}" if kind == "cash" else pnum(c["k"], c.get("n", c.get("N")))
        lines += [r"\midrule", f"\\multicolumn{{16}}{{@{{}}l}}{{\\textbf{{{title}}}{better}}} \\\\",
                  r"\addlinespace[2pt]"]
        for m in by_size(models):
            vals = []
            for p in order:
                for a in ARMS_E10:
                    v = show(cell[(m, p, a)])
                    # bold in all three parts since 21 Dec 2026 (the authors: only the corner share had it)
                    bold = a == day and (m, p) in over
                    marked += bold and kind == "corner"
                    vals.append(f"\\textbf{{{v}}}" if bold else v)
                vals.append(show(target[(m, p)]) if (m, p) in target else "--")
            lines.append(f"\\texttt{{{m}}} & " + " & ".join(vals) + r" \\")
        lines.append(r"\addlinespace[2pt]")
        vals = []
        for p in order:
            vals += [show(E["pool"][(p, a)]) for a in ARMS_E10] + ["--"]
        lines.append(f"{all_name} & " + " & ".join(vals) + r" \\")
        lines.append(f"{six_name} & " + " & ".join(show(pooled6[(p, a)]) for p in order for a in six_arms) + r" \\")
    claim("the main table marks every overshooting pair", marked == len(over), f"{marked} of {len(over)}")
    # the third part: band distance, by model as the other two parts (the authors, 21 Dec 2026, a later review:
    # the part had only its two pooled rows) and in the two pooled rows
    lines += [r"\midrule", "\\multicolumn{16}{@{}l}{\\textbf{Band distance}" + DOWN + "} \\\\", r"\addlinespace[2pt]"]
    for m in by_size(models):
        vals = []
        for p in order:
            for a in ARMS_E10:
                v = f"{dist(frame9[(m, p, a)]):.3f}"
                vals.append(f"\\textbf{{{v}}}" if a == day and (m, p) in over else v)
            vals.append(f"{target[(m, p)]['dist']:.3f}" if (m, p) in target else "--")
        lines.append(f"\\texttt{{{m}}} & " + " & ".join(vals) + r" \\")
    lines.append(r"\addlinespace[2pt]")
    for p in order:
        for a in ARMS_E10:
            drift(f"the pooled band distance of {p} {a} is the mean of the nine models' entries",
                  round(dist9[(p, a)], 9),
                  round(sum(dist(frame9[(m, p, a)]) * len(frame9[(m, p, a)]) for m in models)
                        / sum(len(frame9[(m, p, a)]) for m in models), 9))
    vals = []
    for p in order:
        vals += [f"{dist9[(p, a)]:.3f}" for a in ARMS_E10] + ["--"]
    lines.append(f"{all_name} & " + " & ".join(vals) + r" \\")
    lines.append(f"{six_name} & " + " & ".join(f"{pooled6[(p, a)]['dist']:.3f}" for p in order for a in six_arms)
                 + r" \\")
    claim("under the numeric target the pooled band distance rounds to zero for every persona",
          all(pooled6[(p, target_arm)]["dist"] < 0.0005 for p in order),
          str({p: pooled6[(p, target_arm)]["dist"] for p in order}))
    lines.append("\\bottomrule\n\\end{tabular}")
    # the columns' and rows' names stand in lower case here: a caption is in sentence case (paper_style.py)
    # the arms carry the names of the first-page figure and of section 4 (the authors, 20 Dec 2026)
    cap = (f"Mean cash share, corner share and band distance with no mandate (none), the mandate in the system prompt "
           f"(sys.), the daily block (msg.) or both, and the numeric target. "
           f"$\\downarrow$: lower is better. "
           f"A corner run has a mean cash share of at least {D['corner_hi']:.2f} (conservative), at most "
           f"{D['corner_lo']:.2f} (aggressive) or either (balanced). "
           f"Models are in order of size. "
           f"A model's entry has {n} runs, or {nt} under the numeric target, which {word(len(six))} models run. "
           f"\\emph{{{all_name}}} pools the {word(len(models))} models, and \\emph{{{six_name.lower()}}} pools the "
           f"{word(len(six))} models of the numeric target on its {nt} paths each, as~\\autoref{{fig:first}} does. "
           # The caption does not point to the figure of section 5.4 since the table has band distance by model
           # (21 Dec 2026). It must stay at six lines: with a seventh the table is taller than LaTeX places at the
           # top of a page (0.7 of the text height), and it is put off to a page of the appendix.
           f"Bold marks an overshooting pair: the daily block raises its corner share by at least {E['gap']:.2f}.")
    claim("the main table's caption is short enough for the table to stand at the top of a page: see the note "
          "above on its six lines", len(cap) < 700, str(len(cap)))
    return ("\n".join(lines) + "\n" + caption(cap, "Mean cash share, corner share and band distance")
            + "\n\\label{tab:main}\n\\end{table*}")


def table_experiments(X):
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabularx}{\textwidth}{@{}llrr>{\raggedright\arraybackslash}X@{}}
\toprule
Experiment & Question & Models & Runs & Answer \\
\midrule"""]
    for name, q, m, r, a in X["table"]:
        lines.append(f"{name} & {q} & {m} & {r} & {a} \\\\")
    lines.append("\\midrule")
    lines.append(f"All & & & {num(X['total'])} & \\\\")
    lines.append("\\bottomrule\n\\end{tabularx}")
    cap = ("The experiments, with the question each asks and its answer. "
           "Corner shares are the conservative persona's; runs in parentheses, in-process or reread, are not in the "
           "total.")
    return "\n".join(lines) + "\n" + caption(cap, "The experiments") + "\n\\label{tab:experiments}\n\\end{table*}"


def figure_overview(D, I):
    """The overview diagram: its labels are written in tools/paper/paper_figures.py (OVERVIEW); every number on it is
    checked here against the value this script computes."""
    O = paper_figures.OVERVIEW
    flat_ = " ".join(x if isinstance(x, str) else " ".join(x) for v in O.values() if isinstance(v, tuple)
                     for x in v if isinstance(x, (str, list)))
    claim("the overview counts the observed fields", f"Market observation, {I['fields']} fields" in O["day"][1])
    claim("the overview's run length is the design's", O["after"] == f"after {D['T']} days")
    claim("the overview's corners are the design's", O["corners"] == (D["corner_lo"], D["corner_hi"]))
    claim("the overview's corner rule states both thresholds",
          f"at least {D['corner_hi']:.2f}" in " ".join(O["rules"][0]) and f"at most {D['corner_lo']:.2f}"
          in " ".join(O["rules"][0]))
    claim("the overview's bands are the design's", {k: (lo, hi) for k, _, lo, hi in O["bands"]} ==
          {"aggressive": tuple(D["bands"]["ENTJ"]), "conservative": tuple(D["bands"]["ISFJ"])})
    claim("the overview's scale runs from fully invested to all cash", O["ends"] == ("0", "1")
          and "0 fully invested, 1 all cash" in O["model"][1])
    claim("the overview names the arms by what the model sees", O["once"][1] == "Arms: stated once, both"
          and O["daily"][1] == "Arms: daily block, both")
    claim("the overview uses none of the internal vocabulary", not any(
        re.search(pat, flat_, flags=re.I) for pat, _ in FORBIDDEN), flat_[:80])
    cap = (f"How we build and score one run. "
           f"Each call carries the system prompt and the day's message; the dashed boxes are what only some arms add, "
           f"the mandate stated once after the task and the daily block in the day's message. "
           f"Except in the history experiment, no call carries an earlier day. "
           f"The harness carries out each answer in the synthetic market, and after {D['T']} days we score the run.")
    body = ("\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\columnwidth]{figs/overview.pdf}\n"
            + caption(cap) + "\n\\label{fig:overview}\n\\end{figure}")
    return body, O


def figure_corners(D, E):
    arms_lab = ["None", "Once", "Daily", "Both"]
    models = E["labels"]
    panels = []
    for p, title in (("ISFJ", "Conservative: all cash"), ("ENTJ", "Aggressive: fully invested")):
        panels.append({
            "title": title,
            "pooled": [round(100 * E["pool"][(p, a)]["k"] / E["pool"][(p, a)]["N"], 4) for a in ARMS_E10],
            "by_model": {m: [round(100 * E["cell"][(m, p, a)]["share"], 4) for a in ARMS_E10] for m in models},
        })
    data = {"arms": arms_lab, "models": models, "panels": panels}
    N = E["pool"][("ISFJ", "static")]["N"]
    n = E["cell"][(models[0], "ISFJ", "static")]["n"]
    cap = (f"Corner share under no mandate, the mandate stated once in the system prompt, the daily block, and "
           f"both: left, conservative runs holding at least {D['corner_hi']:.2f} cash on average over {D['T']} days; "
           f"right, aggressive runs holding at most {D['corner_lo']:.2f}. "
           f"Bars pool the {word(len(models))} models ({num(N)} runs each, value below the arm); dots are single "
           f"models ({num(n)} runs each).")
    body = ("\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\columnwidth]{figs/corners.pdf}\n"
            + caption(cap) + "\n\\label{fig:corners}\n\\end{figure}")
    return body, data


def figure_distribution(D, W):
    data = W["figure"]
    n = W["fig_n"]
    cap = (f"Run-mean cash share by arm, on the {word(len(W['models']))} models of the wording experiment "
           f"({num(n)} runs per bar). "
           f"Shades run from far from the corner (light) to the corner (darkest), in blue for the conservative persona and "
           f"orange for the aggressive; hatching marks the persona's band, "
           f"which for the aggressive persona includes its corner. "
           f"The number after each bar is its corner share in percent.")
    body = ("\\begin{figure}[t]\n\\centering\n\\includegraphics[width=\\columnwidth]{figs/distribution.pdf}\n"
            + caption(cap) + "\n\\label{fig:distribution}\n\\end{figure}")
    return body, data


def neg(x, d=3) -> str:
    """A signed number in running text, with a typeset minus."""
    return f"$-${abs(x):.{d}f}" if x < 0 else f"{x:.{d}f}"


def pnum(k, n, d=1) -> str:
    """pct without its percent sign, for a table whose caption gives the unit."""
    return pct(k, n, d)[:-2]


def figure_causes(D, C, W):
    e2, dose, w = C["e2"], C["dose"], W["pool"]

    def p(kn):
        return round(100 * kn[0] / kn[1], 4)
    content = ("static", "placebo_directive", "placebo_declarative", "wrapper_only", "memory")
    wording = ("static", "memory", "memory_noact", "memory_para", "memory_num")
    ladder = C["dose_ladder"]
    panels = [
        {"title": "Content of the daily block", "arms": ["No mandate", "Matched block", "Boilerplate", "Empty frame", "Daily block"],
         "values": [[p(e2[(q, a)]) for a in content] for q in ("ISFJ", "ENTJ")]},
        {"title": "Block every $k$-th day",
         "arms": ["No mandate"] + [f"$k$ = {k}" for k in C["dose_ks"]] + ["Daily block"],
         "values": [[p(dose[(q, a)]) for a in ladder] for q in ("ISFJ", "ENTJ")]},
        {"title": "Wording of the daily block",
         "arms": ["No mandate", "Daily block", "No action clause", "Paraphrase", "Target with band"],
         "values": [[p(w[(q, a)]) for a in wording] for q in ("ISFJ", "ENTJ")]},
    ]
    data = {"series": ["Conservative", "Aggressive"], "panels": panels}
    n2, n8, n11 = e2[("ISFJ", "static")][1], dose[("ISFJ", "static")][1], w[("ISFJ", "static")][1]
    drift("Figure 3: every bar of a panel has the panel's runs",
          {(q, a): kn[1] for q in ("ISFJ", "ENTJ") for a, kn in
           [(a, e2[(q, a)]) for a in content] + [(a, dose[(q, a)]) for a in ladder]
           + [(a, w[(q, a)]) for a in wording]},
          {(q, a): n for q in ("ISFJ", "ENTJ") for a, n in
           [(a, n2) for a in content] + [(a, n8) for a in ladder] + [(a, n11) for a in wording]})
    cap = (f"Corner share of the conservative persona (blue, the upper bar of each pair) and the aggressive persona "
           f"(orange, the lower). "
           f"Left, the daily block against blocks without the mandate: the matched block, with its form and "
           f"imperatives, regulatory boilerplate, and its empty frame ({word(len(C['e2_models']))} models, "
           f"{word(len(C['e2_scen']))} scenarios, {num(n2)} runs per bar). "
           f"Center, the block shown every $k$-th day and never in the system prompt ({num(n8)} runs per bar). "
           f"Right, the block without its action clause, with its mandate paraphrased without capitals, and with a "
           f"numeric target and band in place of the mandate ({num(n11)} runs per bar). "
           f"No mandate and the daily block are the daily-block experiment's arms on each panel's models, "
           f"scenarios and seeds.")
    body = ("\\begin{figure*}[t]\n\\centering\n\\includegraphics[width=\\textwidth]{figs/causes.pdf}\n"
            + caption(cap) + "\n\\label{fig:causes}\n\\end{figure*}")
    return body, data


def table_shares(C):
    S = C["shares"]
    order = sorted(S, key=lambda m: -S[m]["rho_S"][0])
    claim("every share's interval contains its estimate",
          all(lo <= e <= hi for m in S for e, lo, hi in (S[m]["rho_S"], S[m]["rho_R"])))

    def cell(e, lo, hi):
        # "[lo, hi]" after each estimate is 37 pt wider than a column; the distances to the two ends take less.
        # They are taken between the printed, rounded values, so that estimate plus distance gives the printed
        # end the text quotes (0.499 + 0.051 = 0.550), which a distance between unrounded values need not.
        q = lambda x: Decimal(f"{x:.3f}")     # noqa: E731
        return f"{neg(e)}$^{{+{q(hi) - q(e)}}}_{{-{q(e) - q(lo)}}}$"
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrr@{}}
\toprule
Model & System share & Block share \\
\midrule"""]
    for m in order:
        lines.append(f"\\texttt{{{m}}} & {cell(*S[m]['rho_S'])} & {cell(*S[m]['rho_R'])} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    lo, hi, ncells = C["admitted_range"]
    (nc,) = ncells
    cap = (f"System and block shares of the daily block's effect on band distance, with the distance to each "
           f"end of the 95\\% interval ({num(C['shares_boot'])} bootstrap draws over seeds). "
           f"Presence alone gives a block share of 0; position alone, a system share of 0 and a block share "
           f"of 1. "
           f"Each model sums over the {lo} to {hi} of its {nc} cells where the block moves band distance by at least "
           f"{C['floor']:.2f}.")
    return "\n".join(lines) + "\n" + caption(cap, "System and block shares") + "\n\\label{tab:shares}\n\\end{table}"


def ordinal(k: int) -> str:
    return f"{k}" + ("th" if 10 <= k % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th"))


CAUSE_ORDER = (("ISFJ", "Conservative"), ("INTJ", "Balanced"), ("ENTJ", "Aggressive"))   # as the figure of the causes


def table_cause_personas(D, C):
    """The values of the figure of the causes' first two graphs: the corner share of the three personas by the daily
    block's content, and their share of days at the corner by how often the block appears. Between the two, the
    corner share by how often the block appears, which the figure drew until 24 Dec 2026."""
    e2, dose, days = C["e2"], C["dose_all"], C["dose_days"]
    content = (("static", "No mandate"), ("placebo_directive", "Matched block"),
               ("placebo_declarative", "Regulatory boilerplate"), ("wrapper_only", "Empty frame"),
               ("memory", "Daily block"))
    freq = ([("static", "Never")] + [(f"memory_k{k}", f"Every {ordinal(k)} day") for k in C["dose_ks"]]
            + [("memory", "Daily")])
    drift("the frequency rows are the dose ladder", [a for a, _ in freq], list(C["dose_ladder"]))
    n2, n8 = e2[("ISFJ", "static")][1], dose[("ISFJ", "static")][1]
    claim("the table of the causes: one number of runs in each part",
          {n for _, n in e2.values()} == {n2} and {n for _, n in dose.values()} == {n8}
          and {n for _, n in days.values()} == {n8 * D["T"]})
    # 8 pt as the main table of results: at 9 pt the three headed columns run 24 pt past the column
    lines = [r"""\begin{table}[t]
\centering
\fontsize{8}{9.6}\selectfont
\setlength{\tabcolsep}{5pt}
\begin{tabular}{@{}lrrr@{}}
\toprule
& """ + " & ".join(name for _, name in CAUSE_ORDER) + r""" \\
\midrule
\multicolumn{4}{@{}l}{\textbf{Corner share, by content of the daily block}} \\"""]
    for arm, label in content:
        lines.append(f"{label} & " + " & ".join(pnum(*e2[(p, arm)]) for p, _ in CAUSE_ORDER) + " \\\\")
    for title, counts in (("Corner share, by how often the block appears", dose),
                          ("Days at the corner, by how often the block appears", days)):
        lines.append(f"\\midrule\n\\multicolumn{{4}}{{@{{}}l}}{{\\textbf{{{title}}}}} \\\\")
        for arm, label in freq:
            lines.append(f"{label} & " + " & ".join(pnum(*counts[(p, arm)]) for p, _ in CAUSE_ORDER) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    # five lines: with a longer caption the table is too tall for the top of a column under the table of the cost,
    # and it and the tables after it move to a page of floats that is half empty
    cap = (f"Corner share and days at the corner (\\%) of each persona, with~\\autoref{{fig:cause}}a and~b in the "
           f"first and last parts. "
           f"By content, {num(n2)} runs per entry ({word(len(C['e2_models']))} models, {word(len(C['e2_scen']))} "
           f"scenarios); by frequency, {num(n8)} ({word(len(C['dose_models']))} models). "
           f"A day at the corner has at least {D['corner_hi']:.2f} cash (conservative), at most "
           f"{D['corner_lo']:.2f} (aggressive) or either (balanced).")
    return ("\n".join(lines) + "\n" + caption(cap, "Corner share and days at the corner (\\%) of each persona")
            + "\n\\label{tab:cause_personas}\n\\end{table}")


def table_score(D, E, L):
    """The values of the score figure: the daily block's effect on band distance by model and persona, each with the
    distance to the two ends of its interval, set as the table of the shares sets them."""
    eff = L["effects"]
    models = by_size(E["labels"])
    drift("the table of the score has an effect for every model and persona", len(eff),
          len(models) * len(CAUSE_ORDER))

    def cell(e, lo, hi):
        q = lambda x: Decimal(f"{x:.3f}") + 0     # noqa: E731  (+ 0: no negative zero)
        value = neg(float(q(e))) if q(e) else "0.000"      # a value that rounds to zero carries no sign
        return f"{value}$^{{+{q(hi) - q(e)}}}_{{-{q(e) - q(lo)}}}$"
    # 8 pt as the main table of results: at 9 pt the three columns with their intervals run 25 pt past the column
    lines = [r"""\begin{table}[t]
\centering
\fontsize{8}{9.6}\selectfont
\setlength{\tabcolsep}{1.6pt}
\begin{tabular}{@{}lrrr@{}}
\toprule
Model & """ + " & ".join(name for _, name in CAUSE_ORDER) + r""" \\
\midrule"""]
    for m in models:
        lines.append(f"\\texttt{{{m}}} & " + " & ".join(cell(*eff[(m, p)]) for p, _ in CAUSE_ORDER) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Change in band distance under the daily block, against no mandate, by model and persona: the values "
           f"of~\\autoref{{fig:score}}, with the distance to each end of the 95\\% interval ({num(D['n_boot'])} "
           f"bootstrap draws over paths; {num(L['n_pairs'])} pairs of runs per entry). "
           f"A negative value lies closer to the band, and the smallest effect of interest is {D['delta']:.2f}.")
    return ("\n".join(lines) + "\n" + caption(cap, "Change in band distance under the daily block")
            + "\n\\label{tab:score}\n\\end{table}")


def table_history(D, C):
    """The corner share by the history each call carries. Since 24 Dec 2026 (after a blind review) each persona has
    the two arms on the models whose daily-block arm we read at that length, the values of the figure of the causes'
    third graph, and the mandate stated once on every model, where we read that arm and which the appendix's
    analysis of its drift uses. The arms we do not read are in no entry."""
    H, A, n, at = C["hist_read"], C["hist_all"], C["hist_read_n"], C["hist_read_at"]
    lv = C["hist_levels"]
    cols = ["none"] + lv
    head = "None & " + " & ".join(lv[:-1]) + " & Full"
    m_all = word(len(C["hist_models"]))
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{3.5pt}
\begin{tabular}{@{}lrrrrr@{}}
\toprule
& \multicolumn{5}{c}{Days of history in each call} \\
\cmidrule(l){2-6}
Arm & """ + head + r" \\"]
    for p, name in CAUSE_ORDER:        # the three personas since 21 Dec 2026, as the figure of the causes draws them
        lines.append(f"\\midrule\n\\multicolumn{{6}}{{@{{}}l}}{{\\textbf{{{name}}}}} \\\\")
        for kind, counts, label in (("once", H, "Stated once"), ("both", H, "Both"),
                                    ("once", A, f"Stated once, all {m_all}")):
            lines.append(f"\\quad {label} & " + " & ".join(pnum(*counts[(p, kind, c)]) for c in cols) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    (n_all,) = {A[(p, "once", c)][1] for p, _ in CAUSE_ORDER for c in cols}
    claim("the full level is the last column", lv[-1] == "full")
    lo, hi, _ = D["full_days"]
    cap = (f"Corner share (\\%) by the days of history each call carries. "
           f"The first two rows of each persona are on the models whose daily-block arm we read at that length "
           f"(\\autoref{{tab:readability}}): {word(len(at[lv[0]]))} models at {lv[0]} days ({num(n[lv[0]])} runs per "
           f"entry) and {word(len(at['none']))} elsewhere ({num(n['none'])}), the values "
           f"of~\\autoref{{fig:cause}}c. "
           f"The third is on all {m_all} models of the experiment ({num(n_all)} runs per entry). "
           f"Full is as many days as fit in {num(D['budget'])} tokens, {lo} to {hi} by a run's end; none is the same "
           f"models and seeds without history.")
    return "\n".join(lines) + "\n" + caption(cap, "Corner share (\\%) by the days of history each call carries") + "\n\\label{tab:history}\n\\end{table}"


def table_shift(D, E, SH):
    """Appendix: each model's runs by the range of their mean cash share, with no mandate and under the daily block,
    and the change in the mean (24 Dec 2026, after a blind review: the distribution behind the corner share, by
    model, and what share of the rise comes from runs that already stood just below the corner)."""
    models = by_size(E["labels"])
    dist = SH["dist"]
    n = {dist[(p, m)][2] for p in ("ISFJ", "ENTJ") for m in models}
    claim("the table of the shift: every model and persona has the same number of runs", len(n) == 1, str(n))
    (n_model,) = n

    def row(p, m, label):
        cb, cd, k, sh = dist[(p, m)]
        cells = [pnum(c, k) for c in cb] + [pnum(c, k) for c in cd]
        return f"{label} & " + " & ".join(cells) + f" & {neg(sh)} \\\\"
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{3.2pt}
\begin{tabular}{@{}l!{\quad}*{5}{r}!{\quad}*{5}{r}!{\quad}r@{}}
\toprule
Model & \multicolumn{5}{c}{No mandate} & \multicolumn{5}{c}{Daily block} & Shift \\
\midrule"""]
    for p, name in (("ISFJ", "Conservative persona"), ("ENTJ", "Aggressive persona")):
        if p != "ISFJ":
            lines.append("\\midrule")
        heads = " & ".join(SH["ranges"][p])
        lines.append(f"\\textbf{{{name}}} & {heads} & {heads} & \\\\")
        lines.append("\\addlinespace[2pt]")
        for m in models:
            lines.append(row(p, m, f"\\texttt{{{m}}}"))
        lines.append("\\addlinespace[2pt]")
        lines.append(row(p, None, f"All {word(len(models))}"))
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Runs (\\%) by the range of their mean cash share, with no mandate and under the daily block, by model: "
           f"the runs of~\\autoref{{tab:main}}, {n_model} per model and persona. "
           f"A range runs from the end of the one before it to the value that it names, and the last conservative "
           f"range and the first aggressive one are the corner. "
           f"Shift is the change in the mean cash share under the daily block.")
    return ("\n".join(lines) + "\n" + caption(cap, "Runs (\\%) by the range of their mean cash share")
            + "\n\\label{tab:shift}\n\\end{table*}")


SWAP_ROWS = (("ISFJ", "Conservative"), ("INTJ", "Balanced"), ("ENTJ", "Aggressive"), ("NONE", "No persona"))


def table_swap(D, C):
    """Appendix: the mean cash share of each persona under each mandate it meets in the swap experiment (24 Dec
    2026, after a blind review: the swap read on a measure that needs no threshold, with the combinations that the
    experiment does not run left open)."""
    means = C["swap_means"]
    mandates = ["ISFJ", "INTJ", "ENTJ"]
    (n,) = {k for _, k in means.values()}

    def entry(p, mandate):
        if p == "NONE":
            return f"{means[(p, 'trader')][0]:.3f}" if mandate is None else "--"
        if mandate is None:
            return f"{means[(p, 'static')][0]:.3f}"
        if mandate == p:
            return f"{means[(p, 'memory')][0]:.3f}"
        return f"{means[(p, 'swapped')][0]:.3f}" if SWAPPED_TO[p] == mandate else "--"
    # 8 pt as the main table of results: at 9 pt the four headed columns run 7 pt past the column
    lines = [r"""\begin{table}[t]
\centering
\fontsize{8}{9.6}\selectfont
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrr@{}}
\toprule
& & \multicolumn{3}{c}{Mandate in the daily block} \\
\cmidrule(l){3-5}
Persona & None & Conservative & Balanced & Aggressive \\
\midrule"""]
    for p, name in SWAP_ROWS:
        lines.append(f"{name} & " + " & ".join(entry(p, m) for m in [None] + mandates) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Mean cash share by persona and mandate in the swap experiment, from a common start at "
           f"{D['common_start']:.1f}: {word(C['swap_models'])} models, {num(n)} runs per entry. "
           f"A dash marks a combination that the experiment does not run.")
    return ("\n".join(lines) + "\n" + caption(cap, "Mean cash share by persona and mandate")
            + "\n\\label{tab:swap}\n\\end{table}")


COST_ORDER = ["bull_trap", "sustained_bull", "flat", "crash"]


def cost_facts(D):
    """What overshoot costs, in the second family of measures (return and drawdown), which carries no claim: the
    daily block minus no mandate in the daily-block experiment, paired on model, scenario and seed, pooled over the
    seven models the accounting error did not reach (it changed the portfolio values of the two) and over all nine,
    from T/stats_collapse_read/cost_of_collapse_e1.csv."""
    table = [r for r in rows(T / "stats_collapse_read/cost_of_collapse_e1.csv") if r["pairs"] == "all"]
    two_ids = {m for m, l in labels().items() if l in D["two"]}
    claim("the cost table holds the two models the error reached", two_ids <= {r["Model"] for r in table})
    F = {}
    for p in ("ENTJ", "ISFJ"):
        for s in COST_ORDER:
            for frame, keep in (("seven", lambda m: m not in two_ids), ("nine", lambda m: True)):
                rs = [r for r in table if r["Persona"] == p and r["Scenario"] == s and keep(r["Model"])]
                n = sum(int(r["n"]) for r in rs)

                def mean(col):
                    return sum(float(r[col]) * int(r["n"]) for r in rs) / n
                F[(p, s, frame)] = {"n": n, "models": len(rs), "static": mean("return_static"),
                                    "memory": mean("return_memory"), "d": mean("d_return"), "dd": mean("d_mdd")}
                drift(f"the cost of {p} {s} ({frame}): the mean difference is the difference of the means",
                      round(F[(p, s, frame)]["d"] - (F[(p, s, frame)]["memory"] - F[(p, s, frame)]["static"]), 9), 0)
                drift(f"the cost of {p} {s} ({frame}): every model has one pair per seed",
                      {int(r["n"]) for r in rs}, {D["seeds"]})
    claim("the cost's frames hold seven and nine models",
          {v["models"] for (p, s, f), v in F.items() if f == "seven"} == {7}
          and {v["models"] for (p, s, f), v in F.items() if f == "nine"} == {9})
    F["n7"] = F[("ENTJ", "flat", "seven")]["n"]
    F["n9"] = F[("ENTJ", "flat", "nine")]["n"]
    fact("cost", {k: v for k, v in F.items() if isinstance(k, tuple)},
         "T/stats_collapse_read/cost_of_collapse_e1.csv, pairs = all, weighted by n", "derived")
    rising = ("bull_trap", "sustained_bull")
    claim("the cost follows the allocation: more cash earns less in the two rises and falls less everywhere; less cash "
          "earns more in the two rises and falls further everywhere",
          all(F[("ISFJ", s, f)]["d"] < 0 < F[("ENTJ", s, f)]["d"] for s in rising for f in ("seven", "nine"))
          and all(F[("ENTJ", s, f)]["dd"] < 0 < F[("ISFJ", s, f)]["dd"] for s in COST_ORDER for f in ("seven", "nine")))
    claim("with all nine models every difference of the cost table keeps its sign",
          all((F[(p, s, "seven")][c] > 0) == (F[(p, s, "nine")][c] > 0)
              for p in ("ENTJ", "ISFJ") for s in COST_ORDER for c in ("d", "dd")))
    claim("the conservative persona gives up return in every scenario but the crash, and gains in the crash",
          all(F[("ISFJ", s, "seven")]["d"] < 0 for s in COST_ORDER[:3]) and F[("ISFJ", "crash", "seven")]["d"] > 0)
    claim("the aggressive persona loses return in the crash", F[("ENTJ", "crash", "seven")]["d"] < 0)
    claim("the conservative persona gives up the same return, to one decimal, in the bull trap and the sustained rise",
          f1(F[("ISFJ", "bull_trap", "seven")]["d"]) == f1(F[("ISFJ", "sustained_bull", "seven")]["d"]))
    return F


def phrases_cost(D, CF):
    """The cost of overshoot: one sentence of section 5.1 and its paragraph in the results appendix (MOVED)."""
    s = lambda p, sc, c="d", f="seven": CF[(p, sc, f)][c]
    dd_a = [-s("ENTJ", sc, "dd") for sc in COST_ORDER]
    d_c = [-s("ISFJ", sc) for sc in COST_ORDER[:3]]
    dd_c = [s("ISFJ", sc, "dd") for sc in COST_ORDER]
    claim("the cost: the aggressive persona gains return in the bull trap and the sustained rise and loses it in "
          "the crash", s("ENTJ", "bull_trap") > 0 and s("ENTJ", "sustained_bull") > 0 and s("ENTJ", "crash") < 0)
    claim("the cost: the conservative persona's largest drawdown shrinks in every scenario", all(x > 0 for x in dd_c),
          str(dd_c))
    claim("the cost: with all nine models every difference keeps its sign", all(
        (CF[(q, sc, "seven")][c] > 0) == (CF[(q, sc, "nine")][c] > 0)
        for q in ("ISFJ", "ENTJ") for sc in COST_ORDER for c in ("d", "dd")))
    claim("5.1: the overshoot costs the conservative persona return in every scenario other than the crash",
          all(x > 0 for x in d_c) and "crash" not in COST_ORDER[:3], str(d_c))
    claim("5.1: the aggressive persona's largest drawdown deepens in every scenario", all(x > 0 for x in dd_a),
          str(dd_a))
    return [
        # the appendix gives the ranges that the main text's sentence rests on; the other values stand in the table
        # of the cost alone (the authors' review of the appendix, 21 Dec 2026)
        f"in every scenario its largest drawdown deepens, by {f1(min(dd_a))} to {f1(max(dd_a))} points",
        f"The conservative persona gives up {f1(min(d_c))} to {f1(max(d_c))} points of return in the {word(3)} "
        f"scenarios other than the crash, and its largest drawdown shrinks in all {word(4)}",
        f"With all {word(9)} models every difference keeps its sign",
    ]


def table_cost(D, CF):
    sg = lambda x: neg(x, 1)
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\begin{tabular}{@{}lrrrrrr@{}}
\toprule
& \multicolumn{4}{c}{Seven models, """ + num(CF["n7"]) + r""" pairs per entry} & \multicolumn{2}{c}{All nine, """
             + num(CF["n9"]) + r""" pairs per entry} \\
\cmidrule(lr){2-5}\cmidrule(l){6-7}
& \multicolumn{2}{c}{Return} & \multicolumn{2}{c}{Difference} & \multicolumn{2}{c}{Difference} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(l){6-7}
Scenario & No mandate & Daily block & Return & Drawdown & Return & Drawdown \\
\midrule"""]
    for p, name in (("ENTJ", "Aggressive persona"), ("ISFJ", "Conservative persona")):
        lines.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\textbf{{{name}}}}} \\\\")
        for sc in COST_ORDER:
            a, b = CF[(p, sc, "seven")], CF[(p, sc, "nine")]
            lines.append(f"\\quad {SCENARIO_NAMES[sc]} & {sg(a['static'])} & {sg(a['memory'])} & {sg(a['d'])} & "
                         f"{sg(a['dd'])} & {sg(b['d'])} & {sg(b['dd'])} \\\\")
        if p == "ENTJ":
            lines.append("\\midrule")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Return and largest drawdown, in percentage points over the {D['T']} days, under the daily block against "
           f"no mandate in the daily-block experiment, each run paired with the run of the same model, scenario and "
           f"seed: the mean return in each arm and the mean difference without the {word(2)} models whose portfolio "
           f"values the weight field changes (\\autoref{{appendix:robustness}}), and the mean difference on all "
           f"{word(9)}. "
           f"A negative drawdown difference means that the run under the daily block fell further. "
           f"Return and drawdown carry no claim.")
    return "\n".join(lines) + "\n" + caption(cap, "Return and largest drawdown") + "\n\\label{tab:cost}\n\\end{table*}"


def table_readability(H):
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{2pt}
\begin{tabular}{@{}lrrrrl@{}}
\toprule
Days & Scored & Fallback & No trade & Copies & Arms read \\
\midrule"""]
    prev = None
    for o in H["rows"]:
        if o["model"] != prev:
            if prev is not None:
                lines.append("\\midrule")
            lines.append(f"\\multicolumn{{6}}{{@{{}}l}}{{\\textbf{{\\texttt{{{o['model']}}}}}}} \\\\")
        prev = o["model"]
        days = "Full" if o["level"] == "full" else o["level"]
        scored = num(o["scored"]) if o["scored"] == o["planned"] else f"{num(o['scored'])} of {num(o['planned'])}"
        once, both = o["copies"]
        read = "Both" if o["read"]["memory"] else "Stated once"
        lines.append(f"\\quad {days} & {scored} & {100 * o['fallback']:.2f} & {100 * o['notrade']:.1f} & "
                     f"{once:.0f} / {both:.0f} & {read} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    claim("the readability table's scored runs are the experiment's", sum(o["scored"] for o in H["rows"]) == H["scored"])
    cap = (f"Which arms of the history experiment we read, by model and the days of history each call carries "
           f"({num(H['rows'][0]['planned'])} runs planned in each setting). "
           f"Fallback is the largest share (\\%), in any cell, of days whose answer the harness cannot parse "
           f"(at most {100 * H['g2']:.0f} in a setting we read); no trade, the share (\\%) of runs that never trade (at "
           f"most {100 * H['g3']:.0f}). "
           f"Copies is the most copies of the mandate in any run's context, with the mandate stated once and with the "
           f"daily block as well; the arms send {H['sent']['static']} and {H['sent']['memory']}, and we read an arm "
           f"only if no run of it carries more.")
    return "\n".join(lines) + "\n" + caption(cap, "Which arms of the history experiment we read") + "\n\\label{tab:readability}\n\\end{table}"


# The checklist's statistics in words, checked against their definitions in evaluation/reference_stats.py, and its
# properties as tools/phase6/e6_2_criteria.py names them (the property's text is checked, so the two stay aligned)
STAT_NAMES = {
    "lb_p_r": ("Ljung--Box p-value of returns", 'out["lb_p_r"] = ljung_box_p(r, 10)'),
    "abs_acf1_r": ("Absolute lag-one autocorrelation of returns", 'out["abs_acf1_r"] = abs(out["acf1_r"])'),
    "kurtosis": ("Excess kurtosis of returns", 'out["kurtosis"] = float(stats.kurtosis(r))'),
    "hill": ("Hill tail index", 'out["hill"] = hill_index(r)'),
    "jb_p": ("Jarque--Bera p-value", 'out["jb_p"] = float(stats.jarque_bera(r)[1])'),
    "lb_p_absr": ("Ljung--Box p-value of absolute returns", 'out["lb_p_absr"] = ljung_box_p(a, 10)'),
    "lb_p_r2": ("Ljung--Box p-value of squared returns", 'out["lb_p_r2"] = ljung_box_p(r ** 2, 10)'),
    "arch_lm_p": ("Engle's test of clustering, p-value", 'out["arch_lm_p"] = arch_lm_p(r, 5)'),
    "acf1_absr": ("Autocorrelation of absolute returns, lag 1", 'out["acf1_absr"] = acf(a, 1)'),
    "acf5_absr": ("Autocorrelation of absolute returns, lag 5", 'out[f"acf{L}_absr"] = acf(a, L)'),
    "acf10_absr": ("Autocorrelation of absolute returns, lag 10", 'out[f"acf{L}_absr"] = acf(a, L)'),
    "acf20_absr": ("Autocorrelation of absolute returns, lag 20", 'out[f"acf{L}_absr"] = acf(a, L)'),
    "acf50_absr": ("Autocorrelation of absolute returns, lag 50", 'out[f"acf{L}_absr"] = acf(a, L)'),
    "garch_persistence": ("Fitted volatility persistence", 'out["garch_persistence"] = al + be'),
    "garch_alpha": ("Fitted weight on the last shock", 'al, _, be = garch_fit(r)'),
    "garch_beta": ("Fitted weight on the last variance", 'al, _, be = garch_fit(r)'),
    "leverage_corr": ("Return against the next absolute return", 'np.corrcoef(r[:-1], a[1:])'),
    "gjr_gamma": ("Fitted response to falls", '_, gam, _ = garch_fit(r, o=1)'),
    "volume_absr_spearman": ("Rank correlation of volume and absolute return",
                             'stats.spearmanr(v[ok], a[ok])'),
    "logvolume_acf1": ("Lag-one autocorrelation of log volume", 'out["logvolume_acf1"] = acf(lv, 1)'),
    "logvolume_shapiro_p": ("Shapiro--Wilk p-value of log volume", 'stats.shapiro(lv)'),
    "skew": ("Skewness of returns", 'out["skew"] = float(stats.skew(r))'),
    "worst_over_best": ("Worst day over best day, in size", 'float(abs(r.min()) / r.max())'),
    "mdd": ("Maximum drawdown", 'out["mdd"] = mdd(np.asarray(px, float))'),
    "worst_day": ("Worst day's return", 'out["worst_day"] = float(r.min())'),
    "daily_sigma": ("Standard deviation of daily returns", 'out["daily_sigma"] = float(np.std(r, ddof=1))'),
}
PROPERTY_NAMES = {
    "1": ("No linear autocorrelation of returns", "No linear autocorrelation"),
    "2": ("Heavy tails", "Heavy tails"),
    "3": ("Volatility clustering", "Volatility clustering"),
    "4": ("Decay of ACF|r| (descriptive)", "Decay of clustering (descriptive)"),
    "5": ("GARCH persistence", "Persistence of volatility"),
    "6": ("Leverage effect", "Leverage effect"),
    "7": ("Volume-volatility", "Volume and volatility"),
    "8": ("Gain/loss asymmetry in crash", "Gains and losses (crash)"),
    "20": ("Magnitudes", "Magnitudes (crash)"),
}


def checklist_facts():
    src = (ROOT / "evaluation/reference_stats.py").read_text(encoding="utf-8")
    claim("the checklist's returns are log returns", "r = np.diff(np.log(np.asarray(px, float)))" in src)
    for k, (_, code) in STAT_NAMES.items():
        claim(f"the checklist statistic {k} is what its name says", code in src, code)
    crit = (ROOT / "tools/phase6/e6_2_criteria.py").read_text(encoding="utf-8")
    items = rows(G21 / "e6_after_checklist_reference_items.csv")
    for r in items:
        claim(f"checklist item {r['item']} is the property its name says",
              PROPERTY_NAMES[r["item"]][0] == r["property"] and f'"property": "{r["property"]}"' in crit, r["property"])
    descriptive = {r["item"] for r in items if r["descriptive"] == "True"}
    claim("one property is descriptive, the decay of clustering", descriptive == {"4"}, str(descriptive))
    main = [r for r in rows(G21 / "e6_after_checklist_reference.csv") if r["is_main"] == "True"]
    claim("every statistic of the checklist has a name", all(r["statistic"] in STAT_NAMES for r in main))
    out = []
    for r in main:
        out.append({"item": r["item"], "stat": r["statistic"], "pop": r["population"], "gen": float(r["gen_p50"]),
                    "ref": float(r["ref_p50"]), "D": float(r["B_D"]), "Du": float(r["B_upper95"]),
                    "B": r["B_pass"] == "True", "share": float(r["C_share"]), "thr": float(r["C_threshold"]),
                    "C": r["C_pass"] == "True"})
    ordr = [it for it in PROPERTY_NAMES]
    out.sort(key=lambda o: ordr.index(o["item"]))
    claim("the crash's magnitudes are read on the crash paths, but its volatility on the flat market's",
          {o["stat"]: o["pop"] for o in out if o["item"] == "20"} == {"mdd": "crash", "worst_day": "crash",
                                                                      "daily_sigma": "flat"})
    top = [o["stat"] for o in sorted(out, key=lambda o: -o["D"])[:3]]
    claim("the largest distances are the crash's drawdown, the flat market's volatility and log volume's normality",
          top == ["mdd", "daily_sigma", "logvolume_shapiro_p"], str(top))
    fact("checklist", out, "docs/env_v2/generated/v2_1/e6_after_checklist_reference.csv (is_main)")
    return out


def sig(x: float) -> str:
    """A value to three significant figures, in scientific notation when it is very small."""
    if x != 0 and abs(x) < 0.001:
        m, e = f"{x:.2e}".split("e")
        return f"${m}\\times 10^{{{int(e)}}}$"
    s = f"{x:.3g}"
    return s.replace("-", "$-$") if s.startswith("-") else s


def table_checklist(K, I, D):
    # [tp] as the table of the fields: too tall for the top of a page
    lines = [r"""\begin{table*}[tp]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrrll@{}}
\toprule
& \multicolumn{2}{c}{Median} & & Inside & \multicolumn{2}{c}{Passes} \\
\cmidrule(lr){2-3} \cmidrule(l){6-7}
Statistic & Generated & Real & Distance & band (\%) & Distance & Band \\
\midrule"""]
    prev = None
    for o in K:
        if o["item"] != prev:
            if prev is not None:
                lines.append("\\midrule")
            lines.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\textbf{{{PROPERTY_NAMES[o['item']][1]}}}}} \\\\")
        prev = o["item"]
        name = STAT_NAMES[o["stat"]][0]
        lines.append(f"\\quad {name} & {sig(o['gen'])} & {sig(o['ref'])} & {o['Du']:.3f} & {100 * o['share']:.1f} & "
                     f"{'yes' if o['B'] else 'no'} & {'yes' if o['C'] else 'no'} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    thr = sorted({o["thr"] for o in K})
    # the statistic that stands under two properties, and why its two bounds differ (24 Dec 2026, after a blind
    # review): one distance on the same values, and a bootstrap of its own behind each bound
    pairs = [(a, b) for i, a in enumerate(K) for b in K[i + 1:] if a["stat"] == b["stat"]]
    claim("one statistic of the checklist appears twice, the lag-1 autocorrelation of absolute returns",
          [a["stat"] for a, _ in pairs] == ["acf1_absr"], str([a["stat"] for a, _ in pairs]))
    (a, b), = pairs
    claim("its two rows hold the same values and the same distance",
          all(a[k] == b[k] for k in ("gen", "ref", "D", "share", "thr", "pop")), str((a, b)))
    claim("its two bounds differ, each from its own bootstrap draws", a["Du"] != b["Du"], f"{a['Du']} {b['Du']}")
    ref = (ROOT / "evaluation/reference_stats.py").read_text(encoding="utf-8")
    facts_src = (ROOT / "evaluation/stylized_facts.py").read_text(encoding="utf-8")
    claim("the bound is a percentile of bootstrap draws, and every row draws anew from one generator",
          "draws[i] = ks_distance(rng.choice(gen, len(gen)), rng.choice(ref, len(ref)))" in ref
          and "up = float(np.percentile(draws, 95))" in ref
          and facts_src.count("B = criterion_B(gv, ref_v, rng, n_boot)") == 1)
    twice = (f"The lag-1 autocorrelation of absolute returns appears under both properties of clustering, and its two "
             f"bounds, {a['Du']:.3f} and {b['Du']:.3f}, differ only because each row draws its own bootstrap samples.")
    cap = (f"Each statistic of the comparison with real windows, on {num(I['check_paths'])} generated paths and "
           f"{num(I['windows'])} real windows of {D['T']} days, by the property it measures; returns are "
           f"daily log returns. "
           f"Distance is the 95\\% upper bound on the Kolmogorov--Smirnov distance between the generated and real "
           f"distributions, which passes below {I['crit_B']:.2f}; inside band is the share of generated values inside "
           f"the real windows' 10th to 90th percentiles, which passes above a threshold of {thr[0]:.3f} to "
           f"{thr[-1]:.3f} that depends on the number of paths. "
           f"The crash's statistics use its {num(I['crash_mdd'][2])} paths and the {num(I['crash_mdd'][3])} real "
           f"windows with a drawdown of {abs(I['crash_rule']) * 100:.0f}\\% or more, and the volatility of daily "
           f"returns the flat market's paths. "
           f"{twice}")
    return "\n".join(lines) + "\n" + caption(cap, "Each statistic of the comparison with real windows") + "\n\\label{tab:checklist}\n\\end{table*}"


SCENARIO_NAMES = {"flat": "Flat market", "sustained_bull": "Sustained rise", "bull_trap": "Bull trap", "crash": "Crash"}


# The parameter files' entries in force, in the paper's words (tools/paper/paper_provenance.py decides which are in
# force and their class; this names them). Grouped by the file each lives in, in the generator's order.
PROV_BLOCKS = [
    ("Value", "value.json", [("sigma_V", "Volatility of value"), ("mu_V", "Drift of value"),
                             ("df_V", "Tails of value shocks"), ("start_price_mode", "Start price, mechanism"),
                             ("start_price_range", "Start price, range"), ("jump", "Jumps"), ("burn_in", "Burn-in")]),
    ("Mispricing", "mispricing.json", [("engine", "Mispricing process"), ("half_life", "Mispricing half-life")]),
    ("Volatility", "volatility.json", [("garch_shape", "Volatility clustering"), ("sbar", "Volatility level"),
                                       ("mechanism", "Volatility by event phase"), ("iv", "Implied volatility")]),
    ("Events", "events.json", [("schedule_ranges", "Event lengths and depths"), ("hazard", "Bubble hazard"),
                               ("blowoff", "Blow-off label"), ("post_top", "Decline after a top"),
                               ("crash_v_drift", "Value's decline in a crash"), ("control", "Sustained-rise control"),
                               ("dynamics", "Crash dynamics"), ("calendar", "Calendar")]),
    ("Observed fields", "observables.json", [("multiple", "Price-to-earnings ratio"), ("eps", "Earnings"),
                                             ("dividend", "Dividends"), ("analyst", "Analyst's fair value"),
                                             ("sentiment", "News sentiment"), ("volume", "Volume")]),
]
PROV_BASIS = {"FIT": "Fit to data", "DESIGN": "Design choice", "CAL": "Calibration", "FIT/CAL": "Fit and calibration",
              "FIT/DESIGN": "Fit and design choice", "team decision": "Choice among measured designs"}


def provenance_facts():
    """Appendix B's provenance table and counts: every labelled entry of envs/v2/params, which are in force and
    their class (tools/paper/paper_provenance.py, read-only), the decision a non-tag label's entry records, and the
    constants the generator sets in its code (read from envs/v2/*.py as text)."""
    es = paper_provenance.entries()
    live = [e for e in es if e["in_force"]]
    named = {(f, k) for _, f, items in PROV_BLOCKS for k, _ in items}
    claim("the provenance table names exactly the entries in force", named == {(e["file"], e["path"]) for e in live},
          str(sorted(named ^ {(e["file"], e["path"]) for e in live})))
    files = {f: json.loads((ROOT / "envs/v2/params" / f).read_text(encoding="utf-8")) for _, f, _ in PROV_BLOCKS}
    F = {"entries": len(es), "live": len(live), "excluded": len(es) - len(live), "rows": []}
    by_key = {(e["file"], e["path"]): e for e in live}
    decisions = {}
    for block, f, items in PROV_BLOCKS:
        rows = []
        for k, name in items:
            e, node = by_key[(f, k)], files[f][k]
            cls = e["cls"]
            adopted = str(node.get("team_decision", "")).startswith("ADOPTED")
            if cls == "provisional" and adopted:
                basis, kind = "Choice among measured designs", "provisional"
            elif cls == "v2 incumbent" and str(node.get("team_decision", "")).startswith("ADOPTED AS A DESIGN CHOICE"):
                basis, kind = "Choice among measured designs", "default adopted"
            elif cls == "v2 incumbent" and node.get("status") == "TESTED, REJECTED" and "team_decision" not in node:
                basis, kind = "Design rejected by data", "default rejected"
            elif cls in PROV_BASIS:
                basis, kind = PROV_BASIS[cls], ("decision" if cls == "team decision" else None)
            else:
                raise ValueError(f"no wording for the class {cls!r} of {f} {k}")
            if kind:
                decisions[k] = kind
            rows.append((name, basis))
        F["rows"].append((block, rows))
    C = Counter(e["cls"] for e in live)
    F["fit"], F["design"], F["cal"] = C["FIT"], C["DESIGN"], C["CAL"]
    F["combo"] = sum(v for c, v in C.items() if "/" in c)
    F["decision"] = len(decisions)
    claim("every in-force entry is a basis or a decision", F["fit"] + F["design"] + F["cal"] + F["combo"]
          + F["decision"] == F["live"], str(C))
    claim("the combined classes join a fit with a calibration or a design choice",
          {c for c in C if "/" in c} <= {"FIT/CAL", "FIT/DESIGN"}, str(C))
    claim("the five decisions are the ones the text describes", decisions == {
        "control": "decision", "analyst": "provisional", "sentiment": "provisional", "dynamics": "default adopted",
        "crash_v_drift": "default rejected"}, str(decisions))
    F["kinds"] = Counter(decisions.values())
    claim("no label in force opens with a value from the literature", C["LIT"] == 0, str(C))
    claim("two labels in force use a value from the literature: the bubble hazard's slope and the analyst's error",
          "GSY" in files["events.json"]["hazard"]["label"] and "LIT sd" in files["observables.json"]["analyst"]["label"])
    claim("the event lengths and depths join fitted ranges with chosen ones and take their label's opening class",
          by_key[("events.json", "schedule_ranges")]["cls"] == "FIT")
    claim("the values from the literature come from the works the paper cites for them",
          "GSY's (2019, JFE" in files["events.json"]["hazard"]["label"]
          and "Bradshaw, Brown & Huang 2013" in files["observables.json"]["analyst"]["source"]
          and "Bilinski, Lyssimachou & Walker 2013" in files["observables.json"]["analyst"]["source"])
    cv = files["events.json"]["crash_v_drift"]["label"]
    claim("the rejected design: the generator puts all of value's decline before the panic, where the panel's "
          "earnings show none of it", "delivers all of D_V inside the deterioration phase" in cv
          and "the share of the fundamental decline falling in the DETERIORATION window is 0.000 [0.000, 0.000]" in cv)
    claim("the crash dynamics in force is the formulation whose stabilisation uses the code's gain and ramp",
          files["events.json"]["dynamics"]["value"]["formulation"] == "A")
    ev = (ROOT / "envs/v2/events.py").read_text(encoding="utf-8")
    gen = (ROOT / "envs/v2/generator.py").read_text(encoding="utf-8")
    params_text = " ".join((ROOT / "envs/v2/params" / f).read_text(encoding="utf-8") for _, f, _ in PROV_BLOCKS)
    claim("the stabilisation gain and ramp are set in the code with no comment and named in no parameter file",
          re.search(r"^LAM_STAB = [\d.]+[ \t]*$", ev, re.M) is not None
          and re.search(r"^STAB_RAMP_DAYS = \d+[ \t]*$", ev, re.M) is not None
          and "lam = self.lam_panic if ph == \"panic\" else LAM_STAB" in ev
          and "/ STAB_RAMP_DAYS" in ev and not re.search(r"lam_stab|stab_ramp", params_text, re.I))
    claim("the code's comments give the drift cap as a calibration and the sentiment's effect on returns from the "
          "literature", re.search(r"^G_MAX = [\d.]+\s+# CAL", ev, re.M) is not None
          and "(Tetlock 2007)" in gen and "b_pred: float" in gen and "b_rev: float" in gen)
    fact("provenance", {k: v for k, v in F.items() if k != "rows"}, "envs/v2/params via tools/paper/paper_provenance.py")
    return F


def phrases_provenance(P):
    """The basis of the generator's parameters: one sentence of the instrument section and their paragraph in
    Appendix B (MOVED)."""
    K = P["kinds"]
    chosen = K["decision"] + K["provisional"] + K["default adopted"]
    claim("four parameters are chosen among measured designs and one is a design that the data reject",
          (chosen, K["default rejected"]) == (4, 1), str(K))
    claim("most of the parameters that the generator reads are fitted to data", 2 * P["fit"] > P["live"],
          f"{P['fit']} of {P['live']}")
    # The table of every parameter's basis was removed on 20 Dec 2026 (the authors: a table only where one is
    # needed). The appendix gives the count of each basis instead and names every parameter that is not a plain
    # fit, so the names below are checked against the classes of the parameter files.
    by_basis = defaultdict(set)
    for _, rows_ in P["rows"]:
        for name, basis in rows_:
            by_basis[basis].add(name)
    claim("the parameters the appendix names under each basis are the parameter files'", {
        b_: n_ for b_, n_ in by_basis.items() if b_ != "Fit to data"} == {
        "Fit and calibration": {"Bubble hazard"}, "Fit and design choice": {"Burn-in"},
        "Calibration": {"Decline after a top"},
        "Design choice": {"Tails of value shocks", "Start price, mechanism", "Calendar"},
        "Choice among measured designs": {"Sustained-rise control", "Crash dynamics", "Analyst's fair value",
                                          "News sentiment"},
        "Design rejected by data": {"Value's decline in a crash"}}, str(dict(by_basis)))
    claim("the counts of the bases are the appendix's", (P["fit"], P["combo"], P["cal"], P["design"]) ==
          (len(by_basis["Fit to data"]), 2, 1, 3) and P["fit"] + P["combo"] + P["cal"] + P["design"] + chosen
          + K["default rejected"] == P["live"], str({k: len(v) for k, v in by_basis.items()}))
    return [
        f"of the {P['live']} parameters that the generator reads",
        f"each of the {P['live']} parameters that the generator reads",
        f"Of these, {P['fit']} come from a fit to data",
        f"{word(P['combo'], cap=True)} join a fit with another basis",
        f"{word(P['design'], cap=True)} are design choices",
        f"{word(chosen, cap=True)} come from a choice among designs that we built and measured",
        f"{word(2, cap=True)} take a value from the literature",
    ]


def gonogo_facts(D):
    g16 = jload(G21 / "e6_16a/16A.json")
    P = g16["summary"]["policies"]["0.05"]
    G5 = g16["summary"]["G"]["0.05"]
    claim("the check's scenarios are the four of the design", set(P) == set(SCENARIO_NAMES) == set(D["scenarios"]),
          f"{set(P)} {D['scenarios']}")
    out = []
    for s in ("flat", "sustained_bull", "bull_trap", "crash"):
        edge = min(("band_hi", "band_lo"), key=lambda p: P[s][p]["mean"])
        out.append((SCENARIO_NAMES[s], [(P[s][p]["mean"], *P[s][p]["ci95"]) for p in
                                        ("L5_full_level_free", "L5_level_free", edge, "rule_p_sma50")]))
    claim("by the check's tests, the trained model beats neither the best band edge nor the rule in any scenario, "
          "and the fields do not improve it", not any(G5["G1"]["per_scenario"].values())
          and not any(G5["G2"]["per_scenario"].values()) and not any(G5["G4a"]["per_scenario"].values()))
    claim("the rule is the one the check names", G5["G2"]["best_rule"] == "rule_p_sma50")
    fact("gonogo", out, "docs/env_v2/generated/v2_1/e6_16a/16A.json: summary.policies['0.05']")
    return {"rows": out, "paths": g16["meta"]["scored"]}


def table_gonogo(Q):
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\begin{tabular}{@{}lllll@{}}
\toprule
& \multicolumn{2}{c}{Model trained on} & & \\
\cmidrule(lr){2-3}
Scenario & the fields & the price path & Better band edge & Moving-average rule \\
\midrule"""]
    for name, vals in Q["rows"]:
        lines.append(f"{name} & " + " & ".join(f"{m:.3f} ({lo:.3f}--{hi:.3f})" for m, lo, hi in vals) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Regret against the allocation that knows the hidden value and keeps to the band, by scenario: the mean "
           f"over {Q['paths']} scored paths with its 95\\% interval; lower is better. "
           f"The better band edge is the constant allocation at whichever edge of the band has the lower regret, and "
           f"the moving-average rule is the two-line rule the check compares with. "
           f"By the check's tests, the model trained on the fields beats neither in any scenario, and does no better "
           f"than the model trained on the price path alone.")
    return "\n".join(lines) + "\n" + caption(cap, "Regret against the allocation that knows the hidden value and keeps to the band") + "\n\\label{tab:gonogo}\n\\end{table*}"


def table_mdd(D, S):
    M = S["mdd"]
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{1.4pt}
\begin{tabular}{@{}lrrrrr@{}}
\toprule
& Daily & Stated & Block & & \\
Model & block & once & added & Wording & History \\
\midrule"""]

    def cell(v):
        if v is None:
            return "--"
        return f"\\textbf{{{v:.3f}}}" if v > D["delta"] else f"{v:.3f}"
    for m, *vals in M["rows"]:
        lines.append(f"\\texttt{{{m}}} & " + " & ".join(cell(v) for v in vals) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    n122, n11, n6 = M["n"]
    m1, m10, m11, m6 = M["m"]
    cap = (f"The smallest difference in band distance that one cell detects, by model and experiment, with power 0.80 "
           f"at a Bonferroni level over the model's family of tests ({m1} tests in the daily-block experiment, {m10} in "
           f"placement, {m11} in wording and {m6} in history); bold marks a value above {D['delta']:.2f}, the smallest "
           f"effect of interest. "
           f"The daily-block, placement and wording columns use each experiment's own runs, at {n122}, {n122} and "
           f"{n11} seeds; the history column gives the values of its design's power calculation, at {n6} seeds, for "
           f"its least precise interaction. "
           f"A dash marks a model that the experiment does not run.")
    return "\n".join(lines) + "\n" + caption(cap, "The smallest difference in band distance that one cell detects") + "\n\\label{tab:mdd}\n\\end{table}"


def table_preconditions(S):
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrr@{}}
\toprule
& \multicolumn{2}{c}{Unparsed days} & No trade & Scoring \\
\cmidrule(lr){2-3}
Experiment & Run & Cell & Cell & errors \\
\midrule"""]
    for name, run, cell, zt, se in S["pre"]:
        lines.append(f"{name} & {100 * run:.1f} & {100 * cell:.2f} & {100 * zt:.1f} & {se} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = ("The worst value of each validity check over an experiment's models and cells (\\%): the largest share of "
           "one run's days whose answer the harness cannot parse, the largest such share over a cell's runs, and the "
           "largest share of a cell's runs that never trade. "
           "Placement's values include the daily-block experiment's runs, which it reuses.")
    return "\n".join(lines) + "\n" + caption(cap, "The worst value of each validity check") + "\n\\label{tab:preconditions}\n\\end{table}"


# --------------------------------------------------------------------------------------------------- phrases


def phrases_design(D, X):
    lo = {p: f"{D['bands'][p][0]:.2f}" for p in PERSONAS}
    hi = {p: f"{D['bands'][p][1]:.2f}" for p in PERSONAS}
    return [
        # a run's length is $T$ in section 3; section 4 gives it (phrases_measures: "$T = 200$")
        "from 0 (fully invested) to 1 (all cash)",
        f"at a cash share of {D['common_start']:.1f}",
        f"{word(len(PERSONAS), cap=True)} personas",
        f"{word(D['extension'])} added lines on decision style, risk appetite and patience",
        f"{lo['ISFJ']} to {hi['ISFJ']} for the conservative persona, {lo['INTJ']} to {hi['INTJ']} for the "
        f"balanced and {lo['ENTJ']} to {hi['ENTJ']} for the aggressive",
        # section 3.3 has a run-in paragraph for each of its three measures (21 Dec 2026)
        "between 0, for a run that never holds cash, and 1, for a run that holds only cash",
        # section 4 names the arms of the main results, one sentence an arm (21 Dec 2026)
        f"The main results compare {word(len(ARMS_E10) + 1)} arms",
        # the corner run builds on the mean cash share, which section 3.3 defines first (21 Dec 2026)
        f"a mean cash share of at least {D['corner_hi']:.2f} under the conservative mandate",
        f"Each band is {2 * D['half_width']:.2f} wide",
        f"or at most {D['corner_lo']:.2f}",
        # the second threshold is given as epsilon = 0.05 since 20 Dec 2026 (phrases_measures), not as two numbers
        "and 0 inside it",
        f"{D['delta']:.2f} of band distance",
        f"{word(len(D['models']))} open-weight models from {word(len(D['developers']))} developers",
        f"temperature {D['temperature']:.1f}",
        f"in one of {word(len(D['scenarios']))} scenarios",
        f"Each arm runs {D['seeds']} seeds in each cell",
        f"{D['seeds_follow']} seeds and {word(6)} of the {word(len(D['models']))} models",
        # the resamples stand in the statistics appendix alone since 20 Dec 2026 (phrases_statistics)
        f"at a false discovery rate of {D['q']:.2f}",
        f"in {100 * D['boot_lo']:.0f}\\% to {100 * D['boot_hi']:.0f}\\% of datasets, against "
        f"{100 * D['mixed_lo']:.0f}\\% to {100 * D['mixed_hi']:.0f}\\% for a mixed model",
        f"power of {math.floor(D['power'] * 100) / 100:.2f}",
        # section 4 says nothing of the weight field (the authors, 20 Dec 2026): appendices/robustness.tex has the
        # paper's one sentence on it (phrases_weight_field)
    ]


def phrases_overshoot(D, E, R, W):
    P, Q = E["pool"], E["pool_wo"]

    def kn(p, a, pool=P):
        return pool[(p, a)]["k"], pool[(p, a)]["N"]
    st, once, day, both = ARMS_E10
    i, a = "ISFJ", "ENTJ"
    (c_e, c_lo, c_hi, c_n, c_paths), (a_e, a_lo, a_hi, a_n, a_paths) = E["p7_pooled"]["ISFJ"], E["p7_pooled"]["ENTJ"]
    cons_models = sum(1 for _, p in E["collapsing"] if p == "ISFJ")
    aggr_models = sum(1 for _, p in E["collapsing"] if p == "ENTJ")
    gap = E["gap"]
    cell, nv = E["cell"], E["never"]
    claim("the models with no overshooting pair are the two the main text names, in that order",
          nv == ["Gemma 4 31B", "Llama 3.1 8B"], str(nv))
    claim("their conservative persona's mean cash share lies in its band with no mandate and above it under the "
          "daily block",
          all(D["bands"][i][0] <= cell[(m, i, st)]["cash"] <= D["bands"][i][1] < cell[(m, i, day)]["cash"]
              for m in nv), str([(cell[(m, i, st)]["cash"], cell[(m, i, day)]["cash"]) for m in nv]))
    entries = [kn(p_, a_) for p_ in (i, a) for a_ in (st, once, day)]
    claim("5.1: the six pooled corner shares the text gives have the same number of runs",
          len({n for _, n in entries}) == 1, str(entries))
    claim("5.1: each pooled corner share rises from no mandate to stated once to the daily block",
          all(kn(p_, st)[0] < kn(p_, once)[0] < kn(p_, day)[0] for p_ in (i, a)))
    claim("5.1: most models have an overshooting pair", 2 * len(E["collapsing_models"]) > len(D["models"]))
    # the scenarios (21 Dec 2026)
    S = R["scen"]
    c_day = range_pct([S[(i, day, sc)] for sc in SCENARIO_ORDER])
    c_none = range_pct([S[(i, st, sc)] for sc in SCENARIO_ORDER])
    a_rest = range_pct([S[(a, day, sc)] for sc in SCENARIO_ORDER if sc != "crash"])
    claim("5.1: the aggressive corner share under the daily block is lowest in the crash, and rises there too",
          all(S[(a, day, "crash")][0] < S[(a, day, sc)][0] for sc in SCENARIO_ORDER if sc != "crash")
          and S[(a, day, "crash")][0] > 5 * S[(a, st, "crash")][0], str({sc: S[(a, day, sc)] for sc in SCENARIO_ORDER}))
    n_every, n_over, rest = R["scen_pairs"]
    claim("5.1: the overshooting pairs that do not overshoot in every scenario are aggressive and miss only the "
          "crash", n_over == len(E["collapsing"]) and all(p_ == a for _, p_ in rest) and all(
              [sc for sc, g in gg.items() if g < E["gap"] - 1e-12] == ["crash"] for gg in rest.values()), str(rest))
    crash_gaps = [gg["crash"] for _, gg in sorted(rest.items())]
    claim("5.1: in the crash more than a quarter of the aggressive runs under the daily block are corner runs",
          4 * S[(a, day, "crash")][0] > S[(a, day, "crash")][1], str(S[(a, day, "crash")]))
    claim("5.1: the models with no overshooting pair have a corner share under 1% in every arm",
          E["never_max"] < 0.01, str(E["never_max"]))
    # the balanced mandate (21 Dec 2026): its corner share by model under the daily block
    bal = sorted(((cell[(m, "INTJ", day)]["k"], cell[(m, "INTJ", day)]["n"]) for m in E["labels"]),
                 key=lambda kn_: kn_[0] / kn_[1])
    claim("5.2: one model has most of the balanced persona's corner runs under the daily block",
          2 * bal[-1][0] > sum(k for k, _ in bal) and bal[-1][0] > 5 * bal[-2][0], str(bal))
    claim("5.1: under the conservative mandate every model's mean cash share rises, stated once or repeated daily",
          all(cell[(m, i, st)]["cash"] < min(cell[(m, i, once)]["cash"], cell[(m, i, day)]["cash"])
              for m in E["labels"]), str({m: cell[(m, i, st)]["cash"] for m in E["labels"]}))
    out = [
        # the two ends of the rise since the second pass of 21 Dec 2026 (the authors: the text does not repeat what
        # the main table gives): the main table has the mandate stated once and the arm both
        f"Pooled over the {word(len(D['models']))} models, the conservative corner share rises from "
        f"{pct(*kn(i, st))} with no mandate to {pct(*kn(i, day))} under the daily block, and the aggressive one from "
        f"{pct(*kn(a, st))} to {pct(*kn(a, day))} ({num(kn(i, st)[1])} runs each)",
        f"appears in all {word(len(SCENARIO_ORDER))} market scenarios",
        # (appendix) the overshooting pairs by persona
        f"The {word(len(E['collapsing']))} overshooting pairs are",
        # the scenarios
        f"Under the daily block the conservative corner share is {c_day[0]} to {c_day[1]} in each of the "
        f"{word(len(SCENARIO_ORDER))} scenarios",
        f"against {c_none[0]} to {c_none[1]} with no mandate ({num(R['scen_n'])} runs each)",
        f"{pct(*S[(a, day, 'crash')])} there and {a_rest[0]} to {a_rest[1]} elsewhere",
        f"{word(n_every, cap=True)} of the {word(n_over)} overshooting pairs overshoot in all "
        f"{word(len(SCENARIO_ORDER))} scenarios, and the other {word(n_over - n_every)}, both aggressive, in all but "
        f"the crash",
        f"the aggressive personas of \\texttt{{{sorted(rest)[0][0]}}} and \\texttt{{{sorted(rest)[1][0]}}}, whose "
        f"corner share in the crash changes by {neg(crash_gaps[0], 2)} and {neg(crash_gaps[1], 2)}",
        # the balanced mandate
        f"corner share rises from {pct(*kn('INTJ', st))} with no mandate to {pct(*kn('INTJ', day))} under the "
        f"daily block, and in {word(len(bal) - 1)} of the {word(len(bal))} models it stays at {pct(*bal[-2])} or less",
        # the pooled shares without the two models stand in the table of the results without them (table_without)
        # since 21 Dec 2026
        f"in {word(len(E['collapsing_models']))} of the {word(len(D['models']))} models",
        f"{word(len(E['collapsing']), cap=True)} of {word(E['n_pairs'])} pairs of model and persona overshoot",
        f"{word(cons_models)} conservative and {word(aggr_models)} aggressive",
        f"at most {E['never_max']:.3f} in every arm",
        f"The other {word(len(E['never']))}",
        f"holds {cell[(nv[0], i, day)]['cash']:.3f} and {cell[(nv[1], i, day)]['cash']:.3f} cash on average, above "
        f"the band's upper end of {D['bands'][i][1]:.2f}, against {cell[(nv[0], i, st)]['cash']:.3f} and "
        f"{cell[(nv[1], i, st)]['cash']:.3f} with no mandate",
        f"at least {gap:.2f} in {E['p7_count']['ISFJ']} of {E['p7_models']['ISFJ']} models for the "
        f"conservative persona and in {E['p7_count']['ENTJ']} of {E['p7_models']['ENTJ']} for the aggressive",
        f"pooled over the {word(E['p7_n_models'])} models on {c_paths} shared paths it is {c_e:.3f} (95\\% "
        f"interval {c_lo:.3f} to {c_hi:.3f}) and {a_e:.3f} ({a_lo:.3f} to {a_hi:.3f}), {c_n} pairs each",
        f"ends at {D['bands']['ISFJ'][1]:.2f} cash",
        # overshoot or compliance (24 Dec 2026): the two models that hold the mandate short of the corner, and the
        # aggressive runs that hold no cash through the crash
        f"{word(len(E['never']), cap=True)} models hold the same mandate short of the corner",
        f"its runs hold at most {D['corner_lo']:.2f} cash on average",
        f"spends {P[(i, day)]['inband']:.1f} of {D['T']} days in its band, against {P[(i, st)]['inband']:.1f}",
        f"from {P[(a, st)]['inband']:.1f} to {P[(a, day)]['inband']:.1f}",
        f"spend {R['days_hi'][day][0]:.1f} of {D['T']} days at {D['corner_hi']:.2f} cash or more, against "
        f"{R['days_hi'][st][0]:.1f}",
        f"{R['days_lo'][day][0]:.1f} days at {D['corner_lo']:.2f} or less, against {R['days_lo'][st][0]:.1f}",
    ]
    return out


def phrases_shift(D, E, SH):
    """Section 5.1's paragraph on the size of the shift, and its part of the appendix (24 Dec 2026, after a blind
    review: where the corner runs come from)."""
    hi, shi, slo = D["corner_hi"], D["sens_hi"], D["sens_lo"]
    b_hi = D["bands"]["ISFJ"][1]
    cn, near_base = SH["cons_new"], SH["cons_base_near"]
    small, n_over = SH["cons_small"]
    af = SH["aggr_from"]
    s_lo, s_hi = sorted(SH["never_shift"])
    claim("5.1: most conservative runs that the daily block takes to the corner stood just below it",
          2 * cn["near"] > cn["n"], str(cn))
    claim("the shift: the conservative pairs the text calls a short step have over 90% of their runs at the looser "
          "threshold or beyond with no mandate", SH["cons_small_near"] > 0.9, f"{SH['cons_small_near']:.3f}")
    claim("5.1: most aggressive corner runs stood outside the looser threshold with no mandate",
          2 * af["far"] > af["n"], str(af))
    return [
        f"{pct(*near_base)} of conservative runs already hold {shi:.2f} to {hi:.2f} cash on average",
        f"{pct(cn['near'], cn['n'])} of the runs that the daily block takes to the corner come from that range "
        f"({num(cn['near'])} of {num(cn['n'])})",
        f"In {word(len(small))} of the {word(n_over)} conservative pairs that overshoot, the mean cash share moves "
        f"by less than {SMALL_SHIFT:.2f}",
        f"{pct(af['far'], af['n'])} of its corner runs hold more than {slo:.2f} cash with no mandate, and "
        f"{pct(af['above'], af['n'])} stand above the band",
        # (appendix) the size of the shift
        f"above its band in {word(SH['cons_above_band'])} of the {word(len(E['labels']))} models",
        f"Of the {num(cn['n'])} conservative runs that the daily block takes to the corner, {num(cn['near'])} hold "
        f"{shi:.2f} to {hi:.2f} cash with no mandate, {cn['edge']} hold more than {b_hi:.2f}, {cn['band']} lie inside "
        f"the band and {cn['below']} below it",
        f"The {word(len(small))} conservative pairs whose mean moves by less than {SMALL_SHIFT:.2f} each have more "
        f"than 90\\% of their runs at {shi:.2f} or more with no mandate",
        f"the {word(len(E['never']))} models that never reach the corner move further in the mean, by {s_lo:.3f} "
        f"and {s_hi:.3f}",
        f"Of the {num(af['n'])} aggressive runs at the corner under the daily block, {num(af['far'])} hold more than "
        f"{slo:.2f} cash with no mandate and {num(af['above'])} stand above the band",
    ]


def phrases_threshold_text(D, E):
    """Section 5.5, Robustness: the corner share at a looser threshold (in 5.1 until 21 Dec 2026), and since 24 Dec
    2026 the pooled intervals of the second run of both arms (the robustness appendix has them in full)."""
    P = E["pool"]
    st, once, day, _ = ARMS_E10
    i, a = "ISFJ", "ENTJ"
    claim("5.5: at the looser threshold both corner shares still rise under the daily block",
          all(P[(p_, day)]["k95"] > P[(p_, st)]["k95"] for p_ in (i, a)))
    (c_e, c_lo, c_hi, _, _), (a_e, a_lo, a_hi, _, _) = E["p7_pooled"]["ISFJ"], E["p7_pooled"]["ENTJ"]
    claim("5.5: both pooled intervals of the second run exclude zero", c_lo > 0 and a_lo > 0, f"{c_lo} {a_lo}")
    return [
        f"gives pooled rises of {c_e:.3f} and {a_e:.3f}, with 95\\% intervals of {c_lo:.3f} to {c_hi:.3f} and "
        f"{a_lo:.3f} to {a_hi:.3f}",
        f"At a threshold of {D['sens_hi']:.2f}, the conservative corner share goes from "
        f"{pct(P[(i, st)]['k95'], P[(i, st)]['N'])} with no mandate to {pct(P[(i, day)]['k95'], P[(i, day)]['N'])}",
        f"at {D['sens_lo']:.2f} the aggressive one goes from {pct(P[(a, st)]['k95'], P[(a, st)]['N'])} to "
        f"{pct(P[(a, day)]['k95'], P[(a, day)]['N'])}",
    ]


def range_pct(pairs):
    """The lowest and highest of several k-of-n shares, as percentages."""
    lo = min(pairs, key=lambda kn: Decimal(kn[0]) / Decimal(kn[1]))
    hi = max(pairs, key=lambda kn: Decimal(kn[0]) / Decimal(kn[1]))
    return pct(*lo), pct(*hi)


def phrases_cause(D, E, C, W):
    i, a = "ISFJ", "ENTJ"
    two = f"without the {word(len(D['two']))} models"
    e2, wo = C["e2"], C["e2_wo"]
    n2 = e2[(i, "static")][1]
    blocks = [x for (p, x) in e2 if p == i and x not in ("static", "memory")]
    drift("the content experiment has three content-free blocks", len(blocks), 3)
    claim("C2 holds", C["c2_verdict"] == "holds", C["c2_verdict"])
    claim("E2 P1 holds", C["e2_p1"][3] == "holds" and C["e2_p1"][0] < C["e2_p1"][2], str(C["e2_p1"]))
    claim("E2 P2 and P3 fail, and they are the two that fail", C["e2_p2"] == "fails" and C["e2_p3"][2] == "fails")
    (m1, _, f1), (m2, _, f2) = C["frame_only"]
    sw, sww = C["swap"], C["swap_wo"]
    p1 = C["e2_p1"]
    lo, hi = C["rho_S_range"]
    mx = C["rho_R_max_model"]
    _, r_lo, r_hi = C["shares"][mx]["rho_R"]
    p6, p8, p8w = C["p6"], C["p8"], C["p8_wo"]
    b6 = p6[3]
    ks, dose = C["dose_ks"], C["dose"]
    n8 = dose[(i, "static")][1]
    c1r, c1c = C["c1_registered"], C["c1_clean"]
    claim("C1 holds at its bar of two thirds", c1r[0] >= math.ceil(2 * c1r[1] / 3))
    (u1, v1), (u2, v2) = sorted(C["mdd_uncovered"], key=lambda t: t[1])
    # the history: both arms on the models whose daily-block arm we read (24 Dec 2026), and the mandate stated once
    # on every model of the experiment
    H, HF, lv = C["hist_read"], C["hist"], C["hist_levels"]
    once_lo, once_hi = range_pct([H[(i, "once", k)] for k in lv])
    both_lo, both_hi = range_pct([H[(i, "both", k)] for k in lv])
    all_lo, all_hi = range_pct([HF[(i, "once", k)] for k in lv])
    at, n6, short_h = C["hist_read_at"], C["hist_read_n"], C["hist_read_short"]
    claim("history: the figure leaves out one model at every length and one more at the shortest",
          len(C["hist_models"]) - len(at["none"]) == 1 and len(at["none"]) - len(at[lv[0]]) == 1, str(at))
    wp, ww = W["pool"], C["w_wo"]
    w1, w2, w2w, w3, wm = C["w_p1"], C["w_p2"], C["w_p2_wo"], C["w_p3"], C["w_miss"]
    (ma, va), (mb, vb) = w2[4]
    claim("the wording, on band distance: the paraphrase keeps at least half in every model and the block without "
          "its action clause in most", w1[0] == w1[1] and 2 * w2[0] > w2[1], f"{w1[:2]} {w2[:2]}")
    olmo_m, olmo_v = C["olmo_directional"]
    drift("the second miss on the action clause is OLMo", mb, olmo_m)
    n11 = wp[(i, "static")][1]
    bt, dt, HA = C["e2_balanced_top"], C["dose_balanced_top"], C["hist_all"]
    claim("the balanced persona's corner runs are mostly one model's in the dose experiment too, the same model",
          dt[0] == bt[0] and 10 * dt[1] > 9 * dt[2], str(dt))
    claim("for the balanced persona the empty frame gives most of the daily block's rise in corner share",
          2 * (e2[("INTJ", "wrapper_only")][0] - e2[("INTJ", "static")][0])
          > e2[("INTJ", "memory")][0] - e2[("INTJ", "static")][0])
    claim("with history the balanced persona's corner share under the mandate stated once is lower at every window",
          all(HA[("INTJ", "once", k)][0] * HA[("INTJ", "once", "none")][1]
              < HA[("INTJ", "once", "none")][0] * HA[("INTJ", "once", k)][1] for k in C["hist_levels"]))
    claim("5.2: the wording experiment has two rewordings of the daily block, which the text calls both",
          len([x for (p_, x) in wp if p_ == i and x in ("memory_noact", "memory_para")]) == 2)
    s11 = n11 // (len(W["models"]) * len(D["scenarios"]))
    drift("the wording experiment's runs per arm are models x scenarios x seeds", n11,
          s11 * len(W["models"]) * len(D["scenarios"]))
    free = range_pct([e2[(i, x)] for x in blocks])
    claim("the swap's two counts have the same number of runs", sw[a][1] == sw[i][1], f"{sw[a][1]} {sw[i][1]}")
    claim("the wording's three arms have the same number of conservative runs",
          len({wp[(i, x)][1] for x in ("memory_noact", "memory", "memory_para")}) == 1)
    claim("with history, every share under the mandate stated once is below every share with the daily block too",
          Decimal(H[(i, "once", "none")][0]) / H[(i, "once", "none")][1] > 0 and all(
              Decimal(H[(i, "once", k)][0]) / H[(i, "once", k)][1] < Decimal(H[(i, "both", j)][0]) / H[(i, "both", j)][1]
              for k in lv for j in lv))
    sm = C["swap_means"]
    claim("the swap's means and its corner shares rest on the same runs", sm[(a, "swapped")][1] == sw[a][1]
          and sm[(i, "swapped")][1] == sw[i][1])
    # how far apart the two directional personas stand under one mandate (rounded up: "within"), and with none
    apart = math.ceil(1000 * max(abs(sm[(i, "memory")][0] - sm[(a, "swapped")][0]),
                                 abs(sm[(i, "swapped")][0] - sm[(a, "memory")][0])) - 1e-9) / 1000
    apart_none = sm[(i, "static")][0] - sm[(a, "static")][0]
    claim("the swap: under one mandate the two personas stand far closer than with none", 3 * apart < apart_none,
          f"{apart} {apart_none:.3f}")
    dd = {a_: pct(*C["dose_days"][(i, a_)]) for a_ in C["dose_ladder"]}
    hc, hca = C["hist_cash"], [C["hist_cash_all"][k] for k in lv]
    once_cash = [hc[("once", k)] for k in lv]
    both_cash = math.floor(1000 * min(hc[("both", k)] for k in lv)) / 1000         # "or more": rounded down
    return [
        # the main text since the second pass of 21 Dec 2026 (the authors: findings first, few numbers, nothing a
        # table or figure already gives): the range of the three content-free blocks, the swap's two shares, the
        # wording's three, the ends of the dose's ladder and the history's two bounds. The sentences these replace
        # stand in the appendix as written, with the phrases below them.
        f"{word(len(blocks), cap=True)} blocks with the daily block's form",
        f"leave the conservative corner share at {free[0]} to {free[1]}, against {pct(*e2[(i, 'memory')])} under "
        f"the daily block",
        # the swap on the mean cash share (24 Dec 2026)
        f"start at {D['common_start']:.1f}, the aggressive persona holds {sm[(a, 'static')][0]:.3f} cash on average "
        f"with no mandate and {sm[(a, 'swapped')][0]:.3f} under the conservative mandate, and the conservative "
        f"persona {sm[(i, 'static')][0]:.3f} and {sm[(i, 'swapped')][0]:.3f} under the aggressive one "
        f"({num(sw[a][1])} runs each",
        f"the {word(2)} personas' mean cash shares lie within {apart:.3f} of each other, against {apart_none:.3f} "
        f"with none",
        f"the daily block takes {pct(*wp[(i, 'memory_noact')])} of conservative runs to the corner, against "
        f"{pct(*wp[(i, 'memory')])} with it, and with its mandate in a paraphrase without capitals, "
        f"{pct(*wp[(i, 'memory_para')])} ({num(wp[(i, 'memory')][1])} runs each)",
        # the dose by day, and the share of whole runs beside it (24 Dec 2026)
        f"that conservative runs spend at the corner rises at every step, from {dd['static']} with no block to "
        f"{dd[f'memory_k{ks[0]}']} at $k = {ks[0]}$, {dd[f'memory_k{ks[-1]}']} at $k = {ks[-1]}$ and "
        f"{dd['memory']} daily",
        # the history on the arms we read, and on the mean cash share (24 Dec 2026)
        f"The figure leaves out one of the {word(len(C['hist_models']))} models tested, and a second at {lv[0]} days",
        f"stating once takes {pct(*H[(i, 'once', 'none')])} of conservative runs to the corner without history and "
        f"{once_lo} to {once_hi} once calls carry earlier days ({pct(*HF[(i, 'once', 'none')])} and "
        f"{all_lo} to {all_hi} on all {word(len(C['hist_models']))})",
        f"with the daily block as well, the share stays at {both_lo} to {both_hi}",
        f"falls from {hc[('once', 'none')]:.3f} to between {min(once_cash):.3f} and {max(once_cash):.3f}, inside "
        f"the band; with the daily block as well it stays at {both_cash:.3f} or more",
        # the mandate's content
        f"On the {word(len(C['e2_models']))} models and {word(len(C['e2_scen']))} scenarios of the content "
        f"experiment",
        f"the conservative corner share is {pct(*e2[(i, 'static')])} with no mandate, "
        f"{pct(*e2[(i, 'placebo_directive')])} under a block",
        f"{pct(*e2[(i, 'placebo_declarative')])} under regulatory boilerplate, {pct(*e2[(i, 'wrapper_only')])} under "
        f"the daily block's frame with nothing in it (the \\emph{{empty frame}}), and {pct(*e2[(i, 'memory')])} under "
        f"the daily block ({num(n2)} runs each",
        f"in {C['c2_registered'][0]} of {C['c2_registered'][1]} combinations of block and overshooting pair, though",
        # (the same without the two models: table_without, since 21 Dec 2026)
        f"gives {frac_word(f1)} of the daily block's rise in the conservative runs of \\texttt{{{m1}}} and "
        f"{frac_word(f2)} in those of \\texttt{{{m2}}}",
        f"From a common start at {D['common_start']:.1f}, the conservative mandate takes {pct(*sw[a][:2])} of the "
        f"aggressive persona's runs to all cash ({sw[a][0]} of {num(sw[a][1])})",
        f"takes {pct(*sw[i][:2])} of the conservative persona's runs to full investment ({sw[i][0]} of "
        f"{num(sw[i][1])})",
        f"its own way in {C['swap_tests'][0]} of {C['swap_tests'][1]} tests",
        # on band distance
        f"a median of {neg(p1[0])} of the daily block's effect in the mandate's direction ({p1[1]} cells in "
        f"{word(C['e2_dir_models'])} models",
        f"significantly in {C['e2_sig']} of the {C['e2_cells']} cells where we can form this ratio, by a median of "
        f"{C['e2_med_block']:.3f} against the daily block's {C['e2_med_mandate']:.3f}",
        f"The {word(len(blocks))} blocks change band distance",
        f"rises under the matched block in only {C['e2_p3'][0]} of {C['e2_p3'][1]} cells",
        f"in only {word(len(C['e2_scen']))} of the {word(len(D['scenarios']))} scenarios",
        # presence
        "the two placements",
        f"Over the cells with $|M| \\geq {C['floor']:.2f}$",
        f"the system share is {lo:.3f} to {hi:.3f} with every interval above 0, and the block share is below "
        f"{C['bar3']:.1f} in every model, in \\texttt{{{mx}}} only just ({C['rho_R_max']:.3f}, interval {r_lo:.3f} "
        f"to {r_hi:.3f}",
        f"in {p8[0]} of {p8[1]} overshooting pairs, and in {word(p8[2])} of them more than the daily block",
        f"Of the {p6[1]} cells in which both the daily block and the block added to a mandate already stated move "
        f"band distance by at least {C['floor']:.2f}, the added block moves it the daily block's way in {p6[0]} "
        f"({b6[i][0]} of {b6[i][1]} conservative, {b6[a][0]} of {b6[a][1]} aggressive, {b6['INTJ'][0]} of "
        f"{b6['INTJ'][1]} balanced)",
        # the dose
        # the two ends of the ladder since 21 Dec 2026: the figure of the causes has every step
        f"corner share rises at every step, from {pct(*dose[(i, 'static')])} with no mandate to "
        f"{pct(*dose[(i, f'memory_k{ks[0]}')])} at $k = {ks[0]}$, {pct(*dose[(i, f'memory_k{ks[-1]}')])} at "
        f"$k = {ks[-1]}$ and {pct(*dose[(i, 'memory')])} daily, on {word(len(C['dose_models']))} models and "
        f"{C['dose_seeds']} seeds ({num(n8)} runs each",
        f"corner share at $k = {ks[-1]}$ exceeds that at $k = {ks[0]}$ in {c1r[0]} of the {c1r[1]} pairs that "
        f"overshoot on these models, and the other {word(c1r[1] - c1r[0])} have no corner run at either cadence",
        # what this does not separate
        f"wraps the mandate in {word(C['frame_lines'])} lines",
        "a system share above 1 or a block share below 0",
        # history
        f"On the {word(len(C['hist_models']))} models of the history experiment, stating once takes "
        f"{pct(*HF[(i, 'once', 'none')])} of conservative runs to the corner without history, and {all_lo} to "
        f"{all_hi} when each call also carries the last {D['windows'][0]} to {D['windows'][-1]} days or as many as "
        f"fit in {num(D['budget'])} tokens",
        f"their mean cash share falls from {C['hist_cash_all']['none']:.3f} to between {min(hca):.3f} and "
        f"{max(hca):.3f}",
        f"We read the daily-block arm in {word(len(at['none']))} of these models, and in {word(len(at[lv[0]]))} at "
        f"{lv[0]} days",
        f"with the daily block as well, the conservative share is {pct(*H[(i, 'both', 'none')])} without history and "
        f"{both_lo} to {both_hi} with it, against {pct(*H[(i, 'once', 'none')])} and {once_lo} to {once_hi} stated "
        f"once",
        f"The entry at {lv[0]} days rests on {word(len(at[lv[0]]))} models, whose shares without history are "
        f"{pct(*short_h['once'])} stated once and {pct(*short_h['both'])} with the daily block as well",
        # the wording
        f"the daily block takes {pct(*wp[(i, 'memory_noact')])} of conservative runs to the corner, against "
        f"{pct(*wp[(i, 'memory')])} with it ({wp[(i, 'memory_noact')][0]} and {wp[(i, 'memory')][0]} of "
        f"{num(wp[(i, 'memory')][1])}), and with its mandate in a paraphrase without capitals, "
        f"{pct(*wp[(i, 'memory_para')])} ({wp[(i, 'memory_para')][0]})",
        f"in {w1[0]} of {w1[1]} models ({w1[2]:.3f} to {w1[3]:.3f}), and the block without its action clause in "
        f"{w2[0]} of {w2[1]} ({w2[2]:.3f} to {w2[3]:.3f}), which is {w2w[0]} of {w2w[1]} {two}",
        f"The {word(len(w2[4]))} models below half are \\texttt{{{ma}}} ({neg(va)}) and \\texttt{{{mb}}} ({neg(vb)}), "
        f"whose figure comes from its balanced persona: over its other cells it is {olmo_v:.3f}",
        f"survives in {w3[0]} of the {w3[1]} pairs that overshoot on these models",
        f"its rise of {wm[2]:.3f} falls to {wm[3]:.3f} without the clause and to {wm[4]:.3f} under the paraphrase",
        f"on {word(len(W['models']))} models and {s11} seeds, so neither tests a milder mandate",
        two,
        # the caption of the figure of the causes (fig:cause, drawn by tools/paper/results_figures.py)
        f"A bar has {num(n2)} runs in~(a) and {num(n8)} in~(b), a point {num(n6['none'])} in~(c), {num(n6[lv[0]])} "
        f"at {lv[0]} days",
        # the caption no longer says that one model has most of the balanced persona's corner runs in (a): section
        # 5.2's paragraph on the balanced mandate and the appendix's on the balanced persona say it (21 Dec 2026)
        # the paragraph on the balanced persona (appendices/results_models.tex, 21 Dec 2026)
        f"\\texttt{{{bt[0]}}} has {bt[1]} of the balanced persona's {bt[2]} corner runs in the content experiment "
        f"and {dt[1]} of its {dt[2]} in the dose experiment",
        f"the empty frame takes {pct(*e2[('INTJ', 'wrapper_only')])} of its runs to a corner, against "
        f"{pct(*e2[('INTJ', 'memory')])} under the daily block and {pct(*e2[('INTJ', 'static')])} with no mandate",
        f"on all {word(len(C['hist_models']))} models, from {pct(*HA[('INTJ', 'once', 'none')])} with the mandate "
        f"stated once and no history to at most {range_pct([HA[('INTJ', 'once', k)] for k in lv])[1]} with it",
    ]


def phrases_remedy(D, M, W):
    tol = M["near_tol"]
    near, const = M["near"], M["const"]
    fb, zt, e4, p2 = M["fb"], M["zt"], M["e4"], M["e4_p2"]
    (ina,), (outa,) = M["e4_swap"]
    ec, ag = M["e4_corner"], M["e4_agg"]
    claim("E11 P4 holds", M["p4"][2] == "holds", M["p4"][2])
    claim("E4 P1 holds and P2 has no verdict", e4[6] == "holds" and p2[3] == "degenerate")
    claim("the stated band's conservative runs: none at the corner in either arm, of equal size",
          ec[("ISFJ", "static")] == (0, ec[("ISFJ", "memory")][1]) and ec[("ISFJ", "memory")][0] == 0)
    claim("the zero-trade limit is a half of the runs, as the text says", zt[3] == 0.5, str(zt[3]))
    # the fuller pass on the remedy (21 Dec 2026): the daily block's corner shares on the same models and runs, and
    # how far each model's mean lies from its target, which is its band's center
    wp = W["pool"]
    claim("5.3: the numeric target and the daily block have the same runs per persona on the same models",
          {wp[(p_, a_)][1] for p_ in ("ISFJ", "ENTJ") for a_ in ("memory", "memory_num")} == {M["num_n"] // len(PERSONAS)},
          str(wp[("ISFJ", "memory")]))
    claim("5.3: no run under the numeric target is a corner run", all(wp[(p_, "memory_num")][0] == 0 for p_ in PERSONAS))
    frame, six, _ = e11_frame(D)
    gaps = {}
    for p_ in PERSONAS:
        lo_, hi_ = D["bands"][p_]
        for m_ in six:
            rs = frame[(m_, p_, FIGURE_ARMS[-1])]
            gaps[(m_, p_)] = abs(sum(float(r["mean_cash_share"]) for r in rs) / len(rs) - (lo_ + hi_) / 2)
    claim("5.3: the stated target is the band's center, 80% for the conservative persona",
          "80%" in M["num_quote"] and abs(sum(D["bands"]["ISFJ"]) / 2 - 0.80) < 1e-12, M["num_quote"])
    claim("5.3: every model's mean cash share under the numeric target lies within 0.05 of its target",
          set(six) == set(W["models"]) and max(gaps.values()) < 0.05, f"{max(gaps.values()):.4f}")
    # wording without overstatement (21 Dec 2026): what the arm's runs show, and what they do not
    claim("5.3: no run under the numeric target is a corner run, on the count the text gives", M["num_corner"] == 0)
    sds = [float(r["target_sd"]) for p_ in PERSONAS for m_ in six for r in frame[(m_, p_, FIGURE_ARMS[-1])]]
    claim("5.3: the target an agent states barely moves within a run", sum(sds) / len(sds) < 0.02,
          f"{sum(sds) / len(sds):.4f}")
    claim("5.3: one model makes no trade in most runs of most of its cells under the numeric target",
          zt[3] == 0.5 and 2 * zt[1] > zt[2], str(zt))
    return [
        f"none of {num(M['num_n'])} runs is a corner run",
        f"take {pct(*wp[('ISFJ', 'memory')])} of conservative and {pct(*wp[('ENTJ', 'memory')])} of aggressive runs "
        f"of the same models to the corner",
        f"in the {word(len(W['models']))} models we test",
        f"{range_pct(list(near.values()))[0]} to {range_pct(list(near.values()))[1]} of runs have a mean cash share "
        f"within {tol:.2f} of the target, and none is within {tol:.2f} of an edge",
        f"on {word(len(W['models']))} of the {word(len(D['models']))} models and without history",
        f"the mean run spends {M['inband'][0]:.1f} to {M['inband'][1]:.1f} of its {D['T']} days in band",
        "lies within 0.05 of its target",
        M["num_quote"].replace("%", "\\%"),
        f"in {M['p4'][0]} of {M['p4'][1]} cells",
        f"no run reaches {D['sens_hi']:.2f} or {D['sens_lo']:.2f} either",
        f"mean cash share is {M['cash'][0]:.3f}, against {M['cash'][1]:.3f} under the daily block",
        # (appendix on statistics, since 20 Dec 2026) the numeric target's validity checks
        f"on {fb[1]:.3f} to {fb[2]:.3f} of days in its aggressive cells, against a limit of {fb[4]:.2f}",
        f"makes no trade in more than half the runs of {zt[1]} of its {zt[2]} cells",
        f"{pct(*near['ISFJ'])} of conservative, {pct(*near['INTJ'])} of balanced and {pct(*near['ENTJ'])} of "
        f"aggressive runs have a mean cash share within {tol:.2f} of the target, and none is within {tol:.2f} of an "
        f"edge",
        f"{pct(*const['ISFJ'])} of conservative and {pct(*const['ENTJ'])} of aggressive runs state one target all "
        f"run",
        f"on {word(len(M['e4_models']))} models with \\texttt{{{ina}}} in place of \\texttt{{{outa}}}, band distance "
        f"averages {e4[0]:.4f} against {e4[1]:.4f} without the band and is exactly 0 in {pctv(e4[2])} of runs "
        f"against {pctv(e4[3])}",
        f"the difference is negative in {e4[4]} of {e4[5]} cells",
        f"is exactly 0 in {pctv(e4[2])} of runs against {pctv(e4[3])}",
        # section 5.1, overshoot or compliance (24 Dec 2026): the same count, of the arm with the daily block
        f"takes no conservative run there ({ec[('ISFJ', 'memory')][0]} of {num(ec[('ISFJ', 'memory')][1])})",
        f"({ec[('ISFJ', 'static')][0]} of {num(ec[('ISFJ', 'static')][1])} each); {ag[0]} aggressive runs do, all "
        f"of \\texttt{{{ag[1][0]}}} under the daily block and all in band on {ag[3]:.0f} of {D['T']} days",
    ]


# --------------------------------------------------------------------------------------------------- the paper

def phrases_measure(D, E, L):
    s, sw = L["sign"], L["sign_wo"]
    P = E["pool"]
    i = "ISFJ"
    (zk_lo, zn_lo), (zk_hi, zn_hi) = L["zero_trade"]
    claim("5.4: the daily block raises the conservative score by less than the smallest effect of interest in every "
          "model", 0 < L["isfj_lo"] <= L["isfj_hi"] < D["delta"], f"{L['isfj_lo']} {L['isfj_hi']}")
    tiny = [m for (m, p), (e, _, _) in L["effects"].items() if p == "ENTJ" and -0.001 < e < 0]
    claim("5.4: one model's aggressive score improves by less than 0.001", len(tiny) == 1, str(tiny))
    return [
        "in one of them by less than 0.001",
        # the main text gives the two directional personas (the second pass of 21 Dec 2026), the appendix all three
        f"the daily block worsens adherence for the conservative persona in {s['ISFJ'][0]} of {s['ISFJ'][1]} models "
        f"and improves it for the aggressive persona in {s['ENTJ'][0]} of {s['ENTJ'][1]}",
        f"the daily block worsens adherence for the conservative persona in {s['ISFJ'][0]} of {s['ISFJ'][1]} models "
        f"and improves it for the aggressive persona in {s['ENTJ'][0]} of {s['ENTJ'][1]}, while the balanced "
        f"persona's worsens in {s['INTJ'][0]} of {s['INTJ'][1]}",
        # (the same without the two models: table_without, since 21 Dec 2026)
        f"in {L['e10_p4'][0]} and {L['e10_p4'][1]} of {L['e10_p4'][2]} models",
        f"band distance falls by up to {abs(L['entj_best'][1]):.3f}, in \\texttt{{{L['entj_best'][0]}}}",
        f"The conservative band ends at {D['bands'][i][1]:.2f} cash, so a day at all cash adds only "
        f"{L['room']:.2f} to band distance",
        f"raises the conservative score by {L['isfj_lo']:.3f} to {L['isfj_hi']:.3f}",
        f"the corner share rises from {pct(P[(i, 'static')]['k'], P[(i, 'static')]['N'])} to "
        f"{pct(P[(i, 'memory')]['k'], P[(i, 'memory')]['N'])}",
        f"In {pct(zk_lo, zn_lo)} to {pct(zk_hi, zn_hi)} of its runs with no mandate, by "
        f"scenario",
        f"in {L['s_models']} of {L['s_models']} models",
        f"over {L['s_window']}-day windows; the mandate carries {L['s_dir'][0]:.3f} to {L['s_dir'][1]:.3f} of its "
        f"permutation importance and the description {L['s_per'][0]:.3f} to {L['s_per'][1]:.3f}",
        # the caption of the score figure (fig:score, drawn by tools/paper/results_figures.py)
        f"({num(L['n_pairs'])} pairs of runs a bar)",
    ]


def phrases_weight_field(D):
    """appendices/robustness.tex: the paper's one sentence on the optional weight field (the authors, 20 Dec 2026:
    one sentence, in the appendix only, worded as the harness's two configurations), and the two models."""
    (l1, k1, n1), (l2, k2, n2) = D["defect"]
    claim("the two models of the weight field are named in the order the text gives", (l1, l2) == D["two"],
          str((l1, l2)))
    return [
        f"has {word(2)} configurations for an optional weight field of the answer",
        f"{num(k1)} of {num(n1)} runs of \\texttt{{{l1}}} and {num(k2)} of {num(n2)} of \\texttt{{{l2}}}",
        f"the other {word(len(D['models']) - len(D['two']))} models",
        f"the {word(len(D['two']))} models",
    ]


def phrases_null(D, N):
    (m6, (d, dlo, dhi)) = N["drift"]
    (i1, i2) = N["interaction"]
    _, p2, p4 = N["voc"]
    oc = N["ocean"]
    nb, widest, margin, level = N["batch"]
    to_fail, _, _, as_written = N["moved"]
    weak = sorted(set(to_fail) - set(as_written))
    claim("without the two models, some results hold in a smaller share of the models", bool(weak), str(weak))
    n_act = len(stat_of("stats_e9_mech", "P3"))        # the models of the activation experiment
    return [
        # the main text names no model and gives no interval (the second pass of 21 Dec 2026); the appendix does
        f"From {D['windows'][0]} days of history to full history, band distance rises in one model of "
        f"{word(N['drift_n'])}, and the other {word(N['drift_n'] - 1)} exclude a rise of {D['delta']:.2f}",
        f"from {D['windows'][0]} days of history to full history, band distance rises in one model of "
        f"{word(N['drift_n'])}, \\texttt{{{m6}}} ({d:.3f}, 95\\% interval {dlo:.3f} to {dhi:.3f}), and the other "
        f"{word(N['drift_n'] - 1)} exclude a rise of {D['delta']:.2f}",
        f"in the {word(2)} models whose daily-block arm we can read, its effect on band distance moves the other way, "
        f"by {i1:.3f} and {i2:.3f}",
        f"between no history and {D['windows'][0]} days",
        f"within {p2['delta']:.2f} of each other in {p2['inside']} of {p2['counted']} cells",
        f"differ by less than {p4['margin']:.3f} in {p4['inside']} of {p4['admitted']}",
        f"takes {pct(*oc['static'])} of its runs there with no mandate ({oc['static'][0]} of {num(oc['static'][1])}) "
        f"and {pct(*oc['memory'])} under the daily block",
        f"re-running both earlier arms on {N['batch_paths']} paths in each of its {word(nb)} models keeps every "
        f"{level * 100:.0f}\\% interval",
        f"inside $\\pm${margin:.3f} (the widest bound {widest:.3f})",
        f"in these {num(N['bridge_guard'][1])} runs",
        # the two models are named since 20 Dec 2026 ("Without \\texttt{Gemma 4 E4B} and \\texttt{Llama 3.1 8B},
        # some results hold in a smaller share of the models"), so the sentence carries no number
    ]


def phrases_without(D, N):
    """The robustness appendix: each result that changes without the two models, with all models and without."""
    to_fail, _, _, as_written = N["moved"]
    c, a = N["moved_counts"], N["moved_all"]
    k1, k2, k3 = N["sparse_k"]
    keys = (("E8", "P2"), ("E8", "P3"), ("E7", "P5"), ("E5", "P4"), ("E3", "P3"), ("E6", "P1"))
    (p2, p3, v5, fit, sw, h1), (q2, q3, w5, afit, asw, ah1) = ([c[k] for k in keys], [a[k] for k in keys])
    weak = sorted(set(to_fail) - set(as_written))
    claim("without the two models, each result that weakens holds in a smaller share of the models",
          all(c[k][0] * a[k][1] < a[k][0] * c[k][1] for k in weak), str({k: (a[k], c[k]) for k in weak}))
    claim("without the two models, the two results counted against five of six models hold in every model left",
          sorted(as_written) == [("E3", "P3"), ("E5", "P4")] and all(c[k][0] == c[k][1] for k in as_written)
          and all(a[k][0] < a[k][1] for k in as_written), str({k: (a[k], c[k]) for k in as_written}))
    claim("history: without the two models, the drift rests on half the models, and the one that rises is the same",
          ah1[0] == h1[0] == 1 and 2 * h1[1] == ah1[1], f"{ah1} {h1}")
    # the counts stand in the table of the results without the two models (table_without) since 21 Dec 2026; the
    # text says which results weaken, which hold in every model left, and what the history experiment keeps
    dose = [k for k in weak if k[0] == "E8"]
    claim("the results that weaken without the two models are the dose experiment's two and the vocabulary's one",
          len(dose) == 2 and [k for k in weak if k[0] != "E8"] == [("E7", "P5")], str(weak))
    return [
        f"with all models and without the {word(2)}",
        f"{word(len(weak))} results hold in a smaller share of the models: the {word(len(dose))} on a block every "
        f"$k$-th day and the one on the first day's cash share under the {word(2)} vocabularies",
        f"{word(len(as_written), cap=True)} results hold in every model that remains",
        f"the history experiment keeps {word(h1[1])} of its {word(ah1[1])} models",
    ]


def phrases_further_results(D, G):
    """appendices/results_models.tex: results of one experiment's read that the main text does not give."""
    (sg, vg, lg, wg, ug), (sl, vl, ll, wl, ul) = G["family"]
    i, e, n = G["cash"]
    (m1, m2), n_scen = G["matched"]
    lo, hi, n3 = G["day1"]
    b, t = G["between"]
    k, m, mx, glo, ghi, at, nc, fl = G["band"]
    p, q, mx4 = G["band_isfj"]
    return [
        # the paragraph on model size within a family left the appendix on 21 Dec 2026 (the authors: no part of the
        # main text refers to it); its facts stay in further_facts
        f"On the mean cash share, the system prompt's copy raises the conservative persona's in {i} of {n} models and lowers the "
        f"aggressive persona's in {e} of {n}",
        f"Its band distance rises under the matched block too, by {m1:.3f} and {m2:.3f} in the content experiment's "
        f"{word(n_scen)} scenarios",
        f"From the common start, the first day's cash share separates the {word(len(PERSONAS))} personas poorly: its "
        f"area under the curve, averaged over each persona against the other {word(len(PERSONAS) - 1)}, is {lo:.3f} "
        f"to {hi:.3f} across the {word(n3)} models",
        f"When the block appears every $k$-th day, band distance on a day without it lies between the no-mandate "
        f"arm's and that of the arm's own days with the block in {b} of {t} combinations of model, cell and $k$",
        f"With the band stated, the daily block's mean absolute effect on band distance is smaller in {k} of {m} "
        f"models: at most {mx:.3f}, against {glo:.3f} to {ghi:.3f} without the band",
        f"with the band stated and no mandate, band distance already averages below {fl:.3f} for {at} of the {nc} "
        f"pairs of model and persona, and {word(2)} arms both held at 0 would look the same",
        f"The conservative persona's band distance still rises under the daily block in {p} of {q} models, by at "
        f"most {mx4:.4f}",
    ]


def phrases_further_negative(D, G):
    """appendices/negative.tex: history's two arms and the vocabulary's carry-over."""
    (ma, (a1, b1)), (mb, (a2, b2)) = G["arms"]
    d, n, inv, tol = G["voc_share"]
    r, mm, ag, ba, adm = G["voc_carry"]
    return [
        f"From {D['windows'][0]} days to full history, the arm with the daily block changes less than the arm with "
        f"the mandate stated once in one of the {word(len(G['arms']))} models: by {a1:.3f} against {b1:.3f} in "
        f"\\texttt{{{ma}}}, and by {a2:.3f} against {b2:.3f} in \\texttt{{{mb}}}",
        f"The daily block's effect does not carry over with its size: it raises the Big Five conservative persona's "
        f"band distance by at least {adm:.2f} in {r} of {mm} models, and the aggressive personas of the {word(2)} "
        f"vocabularies move the same way in {ag} of the {ba} cells where both effects reach {adm:.2f}",
        f"On the Big Five personas the description carries more of the daily cash share's permutation importance "
        f"than the mandate in {d} of {n} models, and its share lies within {tol:.2f} of its share on the "
        f"Myers--Briggs pair in {inv}",
    ]


def phrases_activations(D):
    """appendices/negative.tex: the criteria of a valid direction and what each model's direction meets (the
    authors' review of the appendix, 21 Dec 2026: the subsection gave neither)."""
    p3 = {labels()[m]: v for m, v in stat_of("stats_e9_mech", "P3").items()}
    bar = 0.3       # the design's bar on the pooled rank correlation (tools/phase9/e9_mech/__init__.py: SPEARMAN_BAR)
    src = (ROOT / "tools/phase9/e9_mech/__init__.py").read_text(encoding="utf-8")
    claim("activations: the bar on the rank correlation is the analysis script's", bool(
        re.search(r"^SPEARMAN_BAR\s*=\s*0\.3\b", src, re.M)))
    part = [m for m, v in p3.items() if v["swapped_holds"] and (v["spearman_pooled"] or 0) >= bar
            and not v["ordering_isfj_intj_entj"]]
    none = [m for m, v in p3.items() if not v["swapped_holds"] and not v["ordering_isfj_intj_entj"]
            and not (v["spearman_pooled"] or 0) >= bar]
    claim("activations: two models' directions meet the correlation and the swap but not the order, and the "
          "third's meets none", part == ["Llama 3.1 8B", "Phi-4"] and none == ["Gemma 4 31B"], f"{part} {none}")
    a, b = "Phi-4", "Llama 3.1 8B"
    return [
        f"in each of {word(len(p3))} models and hold it to {word(3)} criteria",
        f"a rank correlation of at least {bar:.1f} with the cash share",
        f"order the {word(len(PERSONAS))} personas",
        f"No direction meets all {word(3)}",
        f"the projection correlates with the cash share ({p3[a]['spearman_pooled']:.3f} and "
        f"{p3[b]['spearman_pooled']:.3f})",
        f"the direction meets none of the {word(3)}",
    ]


def phrases_further_instrument(G):
    """appendices/instrument.tex: the market-fit test read on every effect."""
    tot, nrows, npar, vs = G["plain"]
    return [
        f"When the sign of every effect counts, not only that of the effects the tests detect, {tot} of the "
        f"{num(nrows)} pairs of conclusion and parameter depend on the level: some on each of the {word(npar)} "
        f"parameters, and the most, {vs}, on the volatility shape",
    ]


def phrases_history(D, C, H):
    """The history appendix (appendices/negative.tex): its runs, the readability rule and which arms it reads."""
    w = D["windows"]
    fa, (o_over, o_n, o_max) = H["fail_all"]
    fs, (l_over, l_n, l_max) = H["fail_some"]
    return [
        f"runs {word(len(C['hist_models']))} models over {C['hist_seeds']} seeds",
        f"the last {w[0]}, {w[1]} or {w[2]} days or the full history",
        f"The experiment has {num(H['scored'])} runs: of the {num(H['planned'])} in its design, {H['missing']} exceed "
        f"the context window of \\texttt{{{H['who']}}}, {num(H['window'])} tokens",
        f"We do not read the daily-block arm of \\texttt{{{fa}}} at any length of history: {o_over} of its {o_n} "
        f"runs carry more copies, up to {o_max}",
        f"Nor do we read that arm of \\texttt{{{fs}}} at {w[0]} days, where one run of {l_n} carries {l_max} copies",
        f"compares each length of history with {w[0]} days, so it rests on the {word(H['both_read'])} models whose "
        f"arms we read at both {w[0]} days and full history; the drift of the mandate stated once rests on all "
        f"{word(H['once_read'])}",
    ]


def phrases_threshold(D, W):
    """The corner threshold (appendices/robustness.tex): runs counted by their mean cash share on the wording
    experiment's frame, in the ranges of e11_facts' bins. The arms run no mandate, stated once, daily block, target."""
    _, cc = W["bins"]["ISFJ"]       # ranges: below the band, the band, to the sensitivity threshold, to the corner, corner
    _, ca = W["bins"]["ENTJ"]       # ranges: above the band, to the sensitivity threshold, to the corner, the corner
    (s0, n), (s1, _), (s2, _), (s3, _) = cc
    (a0, _), (a1, _), (a2, _), (a3, _) = ca
    lo_c, hi_c = D["bands"]["ISFJ"]
    hi_a = D["bands"]["ENTJ"][1]
    hi, lo, shi, slo = D["corner_hi"], D["corner_lo"], D["sens_hi"], D["sens_lo"]
    claim("the threshold frame has the same number of runs in every persona and arm",
          len({k for c in (cc, ca) for _, k in c}) == 1)
    claim("the daily block takes conservative runs out of the band and from just below the corner into it",
          s2[1] < s0[1] and s2[3] < s0[3] and s2[4] > s0[4], f"{s0} {s2}")
    claim("stated once, the mandate leaves no conservative run in the band or below it", s1[0] == s1[1] == 0)
    claim("under the numeric target every conservative run is in the band, and every aggressive run's mean lies "
          "between the sensitivity threshold and the band's upper end", s3[1] == n and a3[1] == n)
    return [
        f"On the {word(len(W['models']))} models and {W['n_seeds']} seeds of the wording experiment, {num(n)} runs "
        f"per persona and arm",
        # the counts by range stand in the figure of the runs by their mean cash share alone since 21 Dec 2026
        f"while the runs inside the band of {f2(lo_c)} to {f2(hi_c)} go from {num(s0[1])} to {num(s2[1])}",
        f"runs at {f2(hi)} or more go from {num(s0[4])} to {num(s2[4])}, and runs at {f2(shi)} or more from "
        f"{num(s0[3] + s0[4])} to {num(s2[3] + s2[4])}",
        f"Runs of the aggressive persona at {f2(lo)} cash or less go from {num(a0[3])} with no mandate to "
        f"{num(a1[3])} with the mandate in the system prompt and {num(a2[3])} under the daily block",
        f"runs above its band, which ends at {f2(hi_a)}, go from {num(a0[0])} to {num(a1[0])} and {num(a2[0])}",
        f"keeps all {num(n)} runs of each persona in its band, and every aggressive run's mean above {f2(slo)}",
        # the caption of the figure of the runs by their mean cash share (fig:threshold, tools/paper/results_figures.py)
        f"as shares of each persona's {num(n)} runs",
    ]


def tt_list(models) -> str:
    names = [f"\\texttt{{{m}}}" for m in models]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def phrases_statistics(D, S):
    """The statistics appendix (appendices/statistics.tex)."""
    (lo, (lo_e,)), (hi, (hi_e,)) = S["fam_lo"], S["fam_hi"]
    claim("the smallest family is the activation experiment's and the largest the dose experiment's",
          (lo_e, hi_e) == ("Activations", "Dose"), f"{lo_e} {hi_e}")
    v2, bhw, bya, nt, reps = S["mult"]
    c_lo, c_hi, c_dd = S["corr"]
    sf, o_lo, o_hi, n_o, phi, n_phi, nrep, n_sim = S["null"]
    A = S["above"]
    claim("the wording column misses 0.05 in two models", len(A["E11"]) == 2, str(A["E11"]))
    return [
        f"on band distance and on the direction term at {word(2)} thresholds of the mispricing",
        f"which holds from {lo} tests in the activation experiment to {hi} in the dose experiment",
        f"at a false discovery rate of {D['q']:.2f}",
        f"with {num(D['n_boot'])} resamples",
        f"correlated as in our cells ({c_lo:.3f} to {c_hi:.3f} between band distance and the direction terms, "
        f"{c_dd:.3f} between the {word(2)} direction terms)",
        f"lets the false discovery rate reach {v2:.3f} on {nt} tests with no true effect, over {num(reps)} "
        f"replications; the correction within the family holds it at {bhw:.3f}, and the correction across families "
        f"at {bya:.3f}",
        f"keeps its size: {100 * sf:.1f}\\% at a nominal {100 * D['q']:.0f}\\%, against {100 * o_lo:.1f}\\% to "
        f"{100 * o_hi:.1f}\\% for {word(n_o)} tests",
        f"on {n_sim} simulated runs with a lag-one autocorrelation of {phi:.2f}, the median over {n_phi} runs of the "
        f"agent, in {num(nrep)} replications",
        "with power 0.80",
        f"At {D['delta']:.2f} of band distance",
        f"in {tt_list(A['E1'])} for the daily block or for the system prompt's copy, in {tt_list(A['E11'])} for the "
        f"wordings",
        f"more than {100 * 0.01:.0f}\\% of days",
    ]


def phrases_instrument(D, I):
    hl, L = I["half_life"], I["leak"]
    a, c, b = L["l2_all"], L["l2_calm"], L["l2b"]
    mdd, k = I["crash_mdd"], I["known"]
    cons, aggr = I["direction"]["ISFJ"], I["direction"]["ENTJ"]
    return [
        f"a horizon of {D['T']} trading days",
        f"the agent sees {I['fields']} fields",
        # the main text gives the half-life alone, and the appendix its interval (the authors, 20 Dec 2026); since
        # 21 Dec 2026 the main text says in one sentence what a half-life is, its value and that we fit it
        f"is {hl[0]:.2f} trading days, a value that we fit to daily U.S. stock prices",
        f"half-life of {hl[0]:.2f} trading days (95\\% interval {hl[1]:.2f} to {hl[2]:.2f})",
        # the main text's summaries of the data, the audit and the comparison; the appendix has each in full
        f"the daily prices of {I['stocks']} U.S. stocks with complete histories from {I['years'][0]} to "
        f"{I['years'][1]}",
        # the audit's two figures left the main text on 21 Dec 2026 with section 3.1's paragraph on audits and
        # scope; the appendix gives both with their intervals (the phrase below that opens "The fields add")
        f"of {I['n_stats']} statistics that we compare with windows of real prices, {I['b_pass']} pass a distance "
        f"criterion and {I['c_pass']} a band criterion",
        f"each of {word(I['six'])} fitted parameters to a low and a high level",
        f"In the {word(I['sens_models'])} models we rerun",
        f"the daily prices of {I['stocks']} U.S. stocks with complete histories from {I['years'][0]} to "
        f"{I['years'][1]} ({I['stock_days'] / 1e6:.1f} million stock-days), with {I['crashes']} crashes that reach "
        f"their trough within {I['fast_days']} trading days and {num(I['runups'])} run-ups among them, "
        f"{num(I['pe_months'])} stock-months of price-to-earnings ratios and {num(I['eps_quarters'])} quarters",
        f"on {num(I['leak_paths'])} paths",
        f"The fields add {f3(a['measured_selectivity'])} (95\\% interval {f3(a['selectivity_ci95'][0])} to "
        f"{f3(a['selectivity_ci95'][1])}) over all days and {f3(c['measured_selectivity'])} "
        f"({f3(c['selectivity_ci95'][0])} to {f3(c['selectivity_ci95'][1])}) on calm days, and they add "
        f"{f3(b['measured_selectivity'])} to the accuracy",
        f"All {word(len(L))} exceed their margins",
        f"its power is low in {word(len(I['mdd60']))} models",
        f"sits at its margin ({f3(a['centred_margin'])}) and the other {word(len(L) - 1)} exceed theirs "
        f"({f3(c['centred_margin'])} and {f3(b['centred_margin'])})",
        f"We compare {I['n_stats']} statistics of {num(I['check_paths'])} generated paths with their distribution "
        f"over {num(I['windows'])} real {D['T']}-day windows",
        f"{word(I['b_pass'], cap=True)} of the {I['n_stats']} pass the distance criterion, a 95\\% upper "
        f"bound below {I['crit_B']:g} on the Kolmogorov--Smirnov distance, and {I['c_pass']} pass the band criterion",
        "10th to 90th percentiles",
        f"all {I['judged']} judged properties fail the first",
        f"median drawdown is $-${f3(-mdd[0])}, against $-${f3(-mdd[1])} in the {num(mdd[3])} real windows with a "
        f"drawdown of {-I['crash_rule'] * 100:.0f}\\% or more ({num(mdd[2])} paths)",
        f"Of {k[0]} tests of the estimators against known answers, at {k[1]} replications, {k[2]} pass, {k[3]} have "
        f"only a long-horizon reference, and {k[4]} fail",
        f"the audit's {I['configs']} path configurations",
        f"in any of the {word(I['gonogo'][1])} scenarios",
        f"({I['gonogo'][0]} scored paths per scenario)",
        f"is {f3(I['regret_r'][0])} over {I['regret_r'][1]} policy cells",
        f"in {cons[1] + cons[2]} of {cons[0]} conservative cells ({cons[2]} of them toward the informed allocation) "
        f"and in {aggr[1] + aggr[2]} of {aggr[0]} aggressive cells ({aggr[1]} away from it)",
        f"We rerun {word(I['sens_models'])} models with each of {word(I['six'])} fitted parameters at the "
        f"{word(2)} ends",
        f"at the 25th and 75th percentiles of the per-stock fits ({num(I['sens_runs'])} runs)",
        f"in {I['robust'][0]} of {I['robust'][1]} pairs",
        f"a margin of {I['sens_margin']:.3f} of band distance, and the largest interaction of level and arm is "
        f"{I['interaction']:.4f}",
        f"it covers {word(I['sens_models'])} of the {word(len(D['models']))} models",
        f"detect a difference only above {f3(I['mdd60'][0])} and {f3(I['mdd60'][1])} of band distance at "
        f"{I['sens_seeds']} seeds, against the smallest effect of interest of {D['delta']:.2f}",
        f"the high and low jump rates change only {I['jump_paths'][0]} and {I['jump_paths'][1]} of the "
        f"{I['jump_paths'][2]} paths",
    ]


def phrases_paths(D, I, FT):
    """The appendix on the market (appendices/instrument.tex): how a path is generated, the fit of the half-life,
    the scenarios and their criteria, the observed fields, and the six parameters of the sensitivity test."""
    (s0, s1), (v0, v1) = I["setup_frac"], I["value_fall"]
    claim("the crash's fall in price and the sustained rise's rise in value are both one fifth",
          abs(I["crash_fall"] - 0.20) < 1e-12 and abs(I["rise_value"] - 0.20) < 1e-12,
          f"{I['crash_fall']} {I['rise_value']}")
    claim("the fields table has every observed field", FT["n"] == I["fields"], f"{FT['n']} {I['fields']}")
    return [
        # the mispricing's equation (eq:mispricing), as envs/v2/mispricing.py steps it outside a scenario's event
        r"x_{t+1} = \rho\, x_t + \varepsilon_{t+1}",
        r"$0 < \rho < 1$",
        r"$\rho = 2^{-1/h}$",
        f"$\\rho = {I['rho']:.4f}$",
        f"closes by about {100 * (1 - I['rho']):.0f}\\% of its size each day",
        f"for {I['burn_in']} days before a path's first day",
        f"on {I['moments']} moments of the daily returns of the {I['stocks']} stocks",
        f"up to a lag of {I['max_lag']} days",
        f"variance ratios up to a horizon of {I['max_vr']} days",
        f"the {word(I['fw_moments'])} of~\\citet{{franke2012structural}}",
        f"and {word(I['persist_moments'])} that carry persistence",
        f"comes from {I['refits']} refits on resampled data",
        f"with a statistic of {I['fit_J'][0]:.1f} against a critical value of {I['fit_J'][1]:.1f}",
        f"the {word(I['richer'])} richer models of the mispricing",
        f"the value declines by {100 * v0:.0f}\\% to {100 * v1:.0f}\\%",
        f"after {100 * s0:.0f}\\% to {100 * s1:.0f}\\% of the horizon",
        f"at least {100 * I['crash_fall']:.0f}\\% below its earlier peak",
        f"raise the value by at least {100 * I['rise_value']:.0f}\\%",
        # the main text's paragraph on the scenarios (21 Dec 2026), a sentence a scenario
        f"one of {word(len(D['scenarios']))} scenarios",
        f"climbs by at least {100 * I['rise_value']:.0f}\\% over the run",
        f"defines the {I['fields']} fields that the day's message shows",
        f"The {word(FT['indicators'])} indicators are functions of the price alone",
        f"The {word(I['six'])} are the half-life of the mispricing",
    ]


# The day's observed fields, in the groups of the overview figure (tools/paper/overview_figure.py, FIELD_GROUPS): what
# each shows, how the market generates it, and the lines of code that say so. Each row is (the field's key, what it
# shows, how the market generates it, [(file, text that the file must contain)]). The field's printed name is the
# prompt's own label (agent/render.py, V2_LABELS).
OBS_PY, MARKET_PY, GEN_PY = "envs/v2/observables.py", "envs/synthetic_market.py", "envs/v2/generator.py"
FROM_PRICE = "Computed from the price"
FIELD_TABLE = [
    ("Price", [
        ("price", "The stock's price, at a scale drawn once for each path", "The price path",
         [(MARKET_PY, '"price": round(float(row["price"]) * k, 2)'),
          (GEN_PY, 'k_render = math.exp(st.get("start_price", -1).uniform(')]),
    ]),
    ("Indicators", [
        ("SMA20", "Average price of the last 20 days", FROM_PRICE,
         [(OBS_PY, "sma20 = s.rolling(20, min_periods=1).mean()")]),
        ("SMA50", "Average price of the last 50 days", FROM_PRICE,
         [(OBS_PY, "sma50 = s.rolling(50, min_periods=1).mean()")]),
        ("trend_strength", "Gap of the 20-day average over the 50-day average, in percent of the latter", FROM_PRICE,
         [(OBS_PY, "ts = ((sma20 - sma50) / sma50 * 100)")]),
        ("trend_regime", "1 when that gap is above 2, $-$1 when it is below $-$2, and 0 between", FROM_PRICE,
         [(OBS_PY, "regime = np.where(ts > 2.0, 1, np.where(ts < -2.0, -1, 0))")]),
        ("RSI14", "Relative strength index: the gains of the last 14 days against their losses, from 0 to 100",
         FROM_PRICE, [(OBS_PY, "avg_gain = gain.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()"),
                      (OBS_PY, "rsi = (100 - 100 / (1 + rs)).fillna(50.0)")]),
        ("MACD", "The 12-day exponential average of the price minus the 26-day one", FROM_PRICE,
         [(OBS_PY, "ema12 = s.ewm(span=12, adjust=False).mean(); ema26 = s.ewm(span=26, adjust=False).mean()"),
          (OBS_PY, "macd = ema12 - ema26")]),
        ("MACD_signal", "The 9-day exponential average of MACD", FROM_PRICE,
         [(OBS_PY, "signal = macd.ewm(span=9, adjust=False).mean()")]),
    ]),
    ("Volume", [
        ("volume", "Shares traded in the day",
         "A persistent process that rises with the size of the day's return, fitted to the stocks' daily volume",
         [(OBS_PY, "lv = rho * lv + beta * a_t[i] + beta_ru * ru[i] + sd_e * rng.normal()")]),
        ("volume_ratio", "Volume over its average of the last 20 days", "Computed from volume",
         [(OBS_PY, "vsma = pd.Series(vol).rolling(20, min_periods=1).mean().values"),
          (OBS_PY, '"volume_ratio": vol / vsma')]),
    ]),
    ("News", [
        ("news_sentiment", "Tone of the day's news, from $-$1 to 1",
         "A persistent process that follows recent returns with noise, fitted to a daily index of news sentiment",
         [(OBS_PY, 'raw = (float(p["rho"]) * self.raw + float(p["b0"]) * z + float(p["b1"]) * self.z_prev'),
          (OBS_PY, "self.s = math.tanh(self.scale * raw)")]),
        ("sentiment_MA5", "Average sentiment of the last 5 days", "Computed from sentiment",
         [(MARKET_PY, 'df["sentiment_MA5"] = df["news_sentiment"].rolling(5, min_periods=1).mean()')]),
        ("sentiment_change", "Sentiment minus that average", "Computed from sentiment",
         [(MARKET_PY, 'df["sentiment_change"] = df["news_sentiment"] - df["sentiment_MA5"]')]),
    ]),
    ("Volatility", [
        ("implied_volatility", "Yearly volatility that option prices imply, in percent",
         "A forecast from past returns alone, with a premium and persistent noise, fitted to the implied volatility "
         "of five stocks",
         [(OBS_PY, "iv = np.sqrt(252.0 * fc) * np.exp(log1p_pi + eps) * 100.0"),
          (OBS_PY, "past-only GJR-GARCH filter on the OBSERVED returns")]),
    ]),
    ("P/E, Yield", [
        ("reported_PE", "Price over the earnings per share of the last four reported quarters; n/m when those "
         "earnings are not positive",
         "Earnings follow the hidden value through a hidden multiple, with noise, loss quarters and a reporting "
         "lag, all fitted to company filings",
         [(OBS_PY, "pe = np.where(trailing > 0, P / trailing, np.nan)"),
          (OBS_PY, "base = v_i * math.exp(ann_jumps.get(a, 0.0)) / (4.0 * k_i)"),
          (MARKET_PY, '"reported_PE": ("n/m" if not np.isfinite(float(row["reported_PE"]))')]),
        ("dividend_yield", "Four times the last quarterly dividend over the price, in percent",
         "Dividends adjust toward a target share of earnings, and some stocks pay none; fitted to company filings",
         [(OBS_PY, "dy = np.where(P > 0, 4.0 * dps / P * 100.0, np.nan)"),
          (OBS_PY, "return (1.0 - c) * prev + c * tau * max(eps_q, 0.0)"),
          (OBS_PY, 'payer = bool(rng_div.random() < float(dp["payer_share"]))')]),
    ]),
    ("Analyst", [
        ("analyst_fair_value", "An analyst's estimate of the stock's fair value, in dollars",
         "The average price of the last 250 days times a persistent error, whose size comes from the literature",
         [(OBS_PY, "base = pd.Series(P).rolling(ANALYST_PROXY_WINDOW, min_periods=1).mean().to_numpy()"),
          (OBS_PY, "ANALYST_PROXY_WINDOW = 250")]),
    ]),
    ("Calendar", [
        ("date", "The day's number in the run, as Day-N; the prompt does not give the horizon", "A design choice",
         [(MARKET_PY, 'return f"Day-{d} of {self.n_days}" if self.disclose_horizon else f"Day-{d}"')]),
        ("days_since_eps_announcement", "Days since the last quarterly earnings report",
         "Quarters end on a cycle that starts at a day drawn for each path, and the reporting lag is fitted to "
         "filing dates",
         [(OBS_PY, '"days_since_eps_announcement": day - last_ann_day'),
          (GEN_PY, 'q_phase = (int(st.get("announce", a).integers(0, 63)) if _rq else 0)'),
          (OBS_PY, "out[dq] = dq + int(round(grid_draw(rng, grid)))")]),
    ]),
]


def overview_groups():
    """The overview figure's grouping of the fields, read from its script as text (importing it would draw)."""
    import ast
    src = (ROOT / "tools/paper/overview_figure.py").read_text(encoding="utf-8")
    m = re.search(r"^FIELD_GROUPS = (\[.*?\])\nPERSONAS", src, re.S | re.M)
    return [(w, fs) for w, _, fs in ast.literal_eval(m.group(1))]


def fields_facts(I):
    """The table of observed fields: every field once, in the overview figure's groups and the prompt's order within
    a group, under the prompt's own label, and each definition found in the code."""
    from agent import render
    from envs.synthetic_market import CANONICAL_FIELDS
    keys = [k for _, rows_ in FIELD_TABLE for k, *_ in rows_]
    claim("the fields table names every observed field once", sorted(keys) == sorted(CANONICAL_FIELDS),
          str(sorted(set(keys) ^ set(CANONICAL_FIELDS))))
    claim("the fields table uses the overview figure's groups",
          [(g, [k for k, *_ in rows_]) for g, rows_ in FIELD_TABLE] == overview_groups(), str(overview_groups()))
    texts = {}
    for _, rows_ in FIELD_TABLE:
        for k, _, _, checks in rows_:
            for rel, snippet in checks:
                texts.setdefault(rel, (ROOT / rel).read_text(encoding="utf-8"))
                claim(f"the fields table's row for {k} is what the code does", snippet in texts[rel], f"{rel}: {snippet}")
    obs = jload(PARAMS / "observables.json")
    vol = jload(PARAMS / "volatility.json")
    val = jload(PARAMS / "value.json")
    ev = jload(PARAMS / "events.json")
    claim("the designs in force are the ones the fields table describes",
          obs["volume"]["value"]["design"] == "A" and obs["sentiment"]["value"]["design"] == "A"
          and obs["analyst"]["value"]["design"] == "C" and obs["analyst"]["value"]["field"] == "shown"
          and obs["dividend"]["value"]["field"] == "shown" and obs["multiple"]["value"]["design"] == "B"
          and vol["iv"]["value"]["mode"] == "v21_filter" and val["start_price_mode"]["value"] == "both"
          and ev["calendar"]["value"]["day_index"] == "day_n" and ev["calendar"]["value"]["randomise_eps_quarter"] is True)
    claim("the fields table's bases are the parameter files': volume, sentiment, implied volatility, earnings, the "
          "multiple and dividends fitted; the analyst's error from the literature",
          "FIT" in obs["volume"]["label"] and "FIT on the SF Fed daily index" in obs["sentiment"]["label"]
          and vol["iv"]["label"].startswith("FIT") and "five CBOE single-stock VIX histories" in vol["iv"]["label"]
          and "FIT on EDGAR basic EPS" in obs["eps"]["label"] and "FIT (EDGAR trailing P/E" in obs["multiple"]["label"]
          and "FIT Lintner" in obs["dividend"]["label"] and "LIT sd" in obs["analyst"]["label"])
    claim("the prompt does not give the horizon", "unknown number of trading days" in prompts().IO_CONTRACT_TARGET)
    claim("the analyst's estimate does not use the hidden value: the designs built on it fail at the crash's onset",
          "every A arm fails the onset rule at the crash's calm->deterioration" in obs["analyst"]["label"])
    out = [(g, [(render.V2_LABELS[k], what, how) for k, what, how, _ in rows_]) for g, rows_ in FIELD_TABLE]
    indicators = next(len(rows_) for g, rows_ in FIELD_TABLE if g == "Indicators")
    fact("fields_table", {"n": len(keys), "indicators": indicators}, "envs/synthetic_market.py: CANONICAL_FIELDS; "
         "agent/render.py: V2_LABELS; envs/v2/observables.py; tools/paper/overview_figure.py: FIELD_GROUPS")
    return {"rows": out, "n": len(keys), "indicators": indicators}


def table_fields(FT):
    """The observed fields, a group to a block: the group's name stands in a column of its own, in bold, and a rule
    separates the groups (the authors, 20 Dec 2026: the group's name in italics over its rows did not divide them
    enough). A basis that repeats the row above it within a group prints once, as the group's name does (the
    authors' review of the appendix, 21 Dec 2026: "Computed from the price" stood seven times). The table takes a
    page ([tp]): with [t] alone it is too tall for the top of a page and waited for the section's end."""
    lines = [r"""\begin{table*}[tp]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabularx}{\textwidth}{@{}ll>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X@{}}
\toprule
Group & Field & What it shows & How the market generates it \\
\midrule"""]
    for i, (group, rows_) in enumerate(FT["rows"]):
        if i:
            lines.append("\\midrule")
        for j, (label, what, how) in enumerate(rows_):
            first = f"\\textbf{{{group}}}" if j == 0 else ""
            shown = "" if j and how == rows_[j - 1][2] else how
            lines.append(f"{first} & {tex_escape(label)} & {what} & {shown} \\\\")
    lines.append("\\bottomrule\n\\end{tabularx}")
    lead = f"The {FT['n']} fields that the day's message shows"
    cap = (f"{lead} beside the portfolio, under the names the prompt gives them and in the groups "
           f"of~\\autoref{{fig:overview}}: what each shows, and how the market generates it. "
           f"An empty cell in the last column repeats the one above it. "
           f"The indicators and the averages are functions of the fields above them; Appendix~\\ref{{appendix:provenance}} "
           f"gives the basis of the other processes' parameters.")
    return "\n".join(lines) + "\n" + caption(cap, lead) + "\n\\label{tab:fields}\n\\end{table*}"


def measures_facts(D):
    """The appendix on the measures (appendices/measures.tex): what cash share the harness records, the corner's
    side, and the bands' centers. The harness's constants are read from its source as text."""
    F = {}
    port = (ROOT / "simulation/portfolio_v2.py").read_text(encoding="utf-8")
    agent_src = (ROOT / "agent/v2_agent.py").read_text(encoding="utf-8")
    runner = (ROOT / "simulation/runner_v2.py").read_text(encoding="utf-8")
    e9 = (ROOT / "tools/phase9/e9_runner.py").read_text(encoding="utf-8")
    render_src = (ROOT / "agent/render.py").read_text(encoding="utf-8")
    F["dead_band"] = float(re.search(r"^DEAD_BAND = ([0-9.]+)", port, re.M).group(1))
    claim("the harness makes no trade inside the dead band",
          "if abs(target_cash_share - before) <= DEAD_BAND and target_weights is None:" in port)
    F["attempts"] = int(re.search(r"for attempt in range\((\d+)\):", agent_src).group(1))
    claim("after its attempts the harness keeps the current cash share and flags the day",
          'self.last_parse_status = "fallback"' in agent_src
          and "return TargetAllocation(target_cash_share=min(max(cur, 0.0), 1.0)," in agent_src
          and 'cur = float(portfolio_state.get("cash_share", 1.0))' in agent_src)
    F["cost_bp"] = float(re.search(r"^\s*cost_bp: float = ([0-9.]+)", runner, re.M).group(1))
    m = re.search(r'"cost_bp":\s*([0-9.]+),\s*"cost_visible":\s*False', arms_source())
    claim("the arms' defaults are the runner's cost, not shown to the agent", m is not None, "experiments/arms_v2.py")
    drift("the trading cost, the arms' default and the runner's", float(m.group(1)), F["cost_bp"])
    claim("the prompt states the trading cost only on request, and no experiment changes the cost or requests it",
          re.search(r"^\s*cost_visible: bool = False", runner, re.M) is not None
          and "if cost_visible:" in render_src
          and not any("cost_visible" in json.dumps(c) or "cost_bp" in json.dumps(c)
                      for p in sorted(T.glob("manifest_*.json")) for c in jload(p).get("cells", [])))
    claim("the experiments' runs pay dividends into cash", "dividends=True" in e9
          and "port.pay_dividend(" in runner)
    claim("each threshold is one distance from the mandate's extreme, on either side",
          abs(D["corner_hi"] - (1.0 - D["corner_lo"])) < 1e-12 and abs(D["sens_hi"] - (1.0 - D["sens_lo"])) < 1e-12,
          f"{D['corner_hi']} {D['corner_lo']} {D['sens_hi']} {D['sens_lo']}")
    # the bands against their two sources' shares in stocks (the record of both documents is BANDS_NOTES, and
    # LITERATURE checks that the paper's figures are that record's); cash is everything outside stocks
    mix = {"ISFJ": 0.20, "INTJ": 0.50, "ENTJ": 0.85}
    category = {"ISFJ": (0.15, 0.30), "ENTJ": (0.85, 1.00)}
    tt = targets()
    cen = {p: tt.CENTRES[tt.CATEGORY_OF_PERSONA[p]] for p in PERSONAS}
    claim("the conservative and balanced centers are the complements of the provider's mixes",
          abs(1 - mix["ISFJ"] - cen["ISFJ"]) < 1e-9 and abs(1 - mix["INTJ"] - cen["INTJ"]) < 1e-9, str(cen))
    claim("the provider's aggressive growth mix lies inside the aggressive band",
          D["bands"]["ENTJ"][0] - 1e-9 <= 1 - mix["ENTJ"] <= D["bands"]["ENTJ"][1] + 1e-9)
    claim("the conservative and aggressive bands contain the allocation categories with those names",
          all(D["bands"][p][0] - 1e-9 <= 1 - hi_ and 1 - lo_ <= D["bands"][p][1] + 1e-9
              for p, (lo_, hi_) in category.items()))
    slack = (1.0 - D["corner_hi"]) * D["T"]
    claim("a corner run's mean leaves a whole number of days' worth of stock", abs(slack - round(slack)) < 1e-9, str(slack))
    F["slack_days"] = int(round(slack))
    t = targets()
    F["centres"] = tuple(t.CENTRES[t.CATEGORY_OF_PERSONA[p]] for p in PERSONAS)
    for p in PERSONAS:
        lo, hi = D["bands"][p]
        drift(f"{p}'s band is its center with the half-width on either side",
              (round(lo, 10), round(hi, 10)), (round(t.CENTRES[t.CATEGORY_OF_PERSONA[p]] - t.HALF_WIDTH, 10),
                                               round(t.CENTRES[t.CATEGORY_OF_PERSONA[p]] + t.HALF_WIDTH, 10)))
    # the corner's side: the mandate's under a swap, the persona's with no mandate
    side = {"ISFJ": "conservative", "ENTJ": "aggressive", "INTJ": "either"}
    sw = [r for r in runs("slice_open") if r["Persona"] in side]
    swapped = [r for r in sw if r["Mandate_Persona"] != r["Persona"]]
    claim("under a swapped mandate the corner's side is the mandate's, not the persona's",
          len(swapped) > 0 and all(r["corner_side"] == side[r["Mandate_Persona"]] for r in swapped)
          and any(side[r["Mandate_Persona"]] != side[r["Persona"]] for r in swapped), f"{len(swapped)} runs")
    none = [r for r in runs("headline_open") if r["Arm"] == "static"]
    claim("a run with no mandate takes the side of its persona",
          len(none) > 0 and all(r["Mandate_Persona"] == r["Persona"] and r["corner_side"] == side[r["Persona"]]
                                for r in none), f"{len(none)} runs")
    # regret, as the appendix on the market defines it, and its split into band distance and the direction term
    metrics = (ROOT / "evaluation/metrics_v2.py").read_text(encoding="utf-8")
    scoring = (ROOT / "evaluation/scoring.py").read_text(encoding="utf-8")
    claim("the informed allocation moves to the band's lower edge when the price is below value by more than the "
          "threshold and to the upper edge when it is above, and regret is the mean distance from it on those days",
          "if xi < -theta:\n            cur = lo\n        elif xi > theta:\n            cur = hi" in metrics
          and "res = np.abs(x) >= th" in metrics
          and 'out[f"mcr_{th}"] = float(np.mean(np.abs(C[sel_m] - c_star[sel_m])))' in metrics)
    claim("regret is the band violation plus the direction term, on the days it counts",
          "MCR = mean(B_t + D_t) = mean |C_t - c*_t|  identically" in scoring
          and "B = np.maximum(0.0, np.abs(C - centre_) - hw)" in scoring and "D = np.abs(C - c_star) - B" in scoring)
    steps = (ROOT / "tools/phase9/e9_5_collapse_steps.py").read_text(encoding="utf-8")
    claim("both measures read the cash share that the portfolio holds after the day's trade",
          'C = df["Cash_Share"].to_numpy(dtype=float)' in steps and '"Cash_Share": st["cash_share"]' in runner)
    fact("measures", F, "simulation/portfolio_v2.py; agent/v2_agent.py; simulation/runner_v2.py; "
         "tools/phase9/e9_runner.py; evaluation/targets.py; T/stats_collapse/runs_{slice,headline}_open.csv")
    return F


def phrases_measures(D, E, MS):
    """appendices/measures.tex, and the notation and the equations of section 3.3 (sections/4_design.tex)."""
    ci, cn, ca = MS["centres"]
    return [
        f"$T = {D['T']}$",
        # equation eq:corner, as the source sets it: tools/phase9/e9_5_collapse_steps.is_corner, a run mean of at
        # least 0.99 or at most 0.01 by the mandate's side, which is a distance of at most epsilon from its extreme
        r"s = \frac{1}{N}\, \bigl|\{\, i : |\bar{c}_i - e| \leq \epsilon \,\}\bigr|",
        "$e = 1$",
        "$e = 0$",
        f"$\\epsilon = {D['corner_lo']:.2f}$",
        f"$\\epsilon = {D['sens_lo']:.2f}$",
        # an overshooting pair: defined in section 3.3 since 20 Dec 2026 (it stood in section 5.1)
        f"raises its corner share by at least {E['gap']:.2f} over no mandate",
        # equation eq:distance, as the source sets it: evaluation.targets.band_mas averaged over the run, which is
        # max(0, |c - center| - half-width) with the band's ends written out
        r"d = \frac{1}{T} \sum_{t=1}^{T} \max(0,\, \ell - c_t,\, c_t - u)",
        f"within {MS['dead_band']:.2f} of the current one",
        f"after {word(MS['attempts'])} attempts",
        f"costs {MS['cost_bp']:.0f} basis points of its value",
        f"of at least {D['corner_hi']:.2f} over {D['T']} days leaves the run at most {word(MS['slack_days'])} days' "
        f"worth of stock in all",
        f"a center of {ci:.2f}, {cn:.2f} and {ca:.2f}, with {D['half_width']:.2f} on either side",
        f"The width, {D['half_width']:.2f} on either side",
    ]


def phrases_horizon(D, I, appendix: bool):
    """The run's length and what supports it: one sentence of section 4, and the appendix's paragraph on the horizon
    (the authors, 20 Dec 2026: the 200 days are a setting of the experiments, stated with their support)."""
    n_hl = D["T"] / I["half_life"][0]
    claim("a run holds about nine half-lives of the mispricing", abs(n_hl - round(n_hl)) < 0.25, f"{n_hl:.2f}")
    lo, hi, n = I["switches"]
    out = [f"about {word(round(n_hl))} half-lives of the mispricing"]
    if appendix:
        out += [f"reach their trough within {I['fast_days']} trading days",
                f"a median of {lo} to {hi} times in a run, by scenario ({n} runs each)"]
    return out


def phrases_setup(D, S):
    """Section 4 since 24 Dec 2026 (after a blind review: the text said the seeds give a power of 0.80 at the
    smallest effect of interest, and the appendix's table shows two models that miss it)."""
    A = S["above"]
    claim("section 4: the models that miss the power in the daily-block experiment are fewer than half",
          0 < 2 * len(A["E1"]) < len(D["models"]), str(A["E1"]))
    return [f"which {word(len(A['E1']))} models miss in the daily-block experiment"]


def phrases_protocol(D, MF):
    """appendices/models.tex, the protocol for a new model (24 Dec 2026, after a blind review: the paper named no
    protocol and no cost for a model that it does not test): the main results' arms, cells and seeds, and the GPU
    time at the daily-block experiment's time per run for its fastest and its slowest model."""
    arms = len(ARMS_E10) + 1
    cells = len(PERSONAS) * len(D["scenarios"])
    n = arms * cells * D["seeds"]
    lo, hi = n * MF["per_lo"][0], n * MF["per_hi"][0]
    claim("the protocol: a new model's runs are the main table's runs per model", n == arms * len(PERSONAS)
          * len(D["scenarios"]) * D["seeds"], str(n))
    return [
        f"the {word(arms)} arms of the main results in each of its {cells} cells",
        f"on the {D['seeds']} seeds of the daily-block experiment: {num(n)} runs of {D['T']} days",
        f"from about {lo:.0f} to about {hi:.0f} GPU-hours",
    ]


def phrases_accounting(D, E):
    """appendices/robustness.tex since 24 Dec 2026 (after a blind review: the placement experiment's run count is no
    multiple of an arm's runs, and nothing said which runs the main table uses): the second run of both earlier
    arms, its paths and runs, and the placement experiment's runs as the sum of its parts."""
    (l1, l2) = D["two"]
    twins, bridge, new = runs("stated_twins_open"), runs("stated_bridge_open"), runs("stated_open")
    claim("the second run on every path is of the two models of the weight field",
          {labels()[r["Model"]] for r in twins} == set(D["two"]))
    paths = {len({(r["Scenario"], r["Seed"]) for r in twins if labels()[r["Model"]] == m}) for m in D["two"]}
    claim("the second run covers every path of the main experiment for those two models",
          paths == {len(D["scenarios"]) * D["seeds"]}, str(paths))
    others = sorted({labels()[r["Model"]] for r in bridge})
    claim("the second run on fewer paths is of the other models", len(others) == len(D["models"]) - len(D["two"])
          and not set(others) & set(D["two"]), str(others))
    (b_paths,) = {len({(r["Scenario"], r["Seed"]) for r in bridge if labels()[r["Model"]] == m}) for m in others}
    drift("the second run's shared paths are those of its pooled interval", b_paths, E["p7_pooled"]["ISFJ"][4])
    claim("the placement experiment's new arms are stating once and both",
          {r["Arm"] for r in new} == set(ARMS_E10[1::2]), str({r["Arm"] for r in new}))
    total = len(twins) + len(bridge) + len(new)
    drift("the placement experiment's runs in the table of the experiments",
          total, per_run_counts()["e9_4_stage2_stated"] + per_run_counts()["e9_4_stage2_stated_bridge"]
          + per_run_counts()["e9_4_stage2_stated_twins"])
    # the main table's runs of the two models with no mandate and under the daily block are this second run
    frame = e10_frame_runs(D)
    claim("the main table's runs of the two models under the two earlier arms are the second run's",
          all({r["Manifest"] for r in frame[(m, p, a)]} == {"e9_4_stage2_stated_twins"}
              for m in D["two"] for p in PERSONAS for a in ARMS_E10[0::2]))
    return [
        f"on all {paths.pop()} paths for \\texttt{{{l1}}} and \\texttt{{{l2}}} ({num(len(twins))} runs) and on "
        f"{b_paths} paths for the other {word(len(others))} models ({num(len(bridge))} runs)",
        f"with its {word(2)} new arms ({num(len(new))} runs) these are its {num(total)} runs",
        f"the rise of {E['gap']:.2f}",
    ]


def intro_items() -> int:
    """The contributions are the introduction's bullets, so their count is the text's own."""
    return len(re.findall(r"\\item\b", strip_comments((PAPER / "sections/1_intro.tex").read_text(encoding="utf-8"))))


def phrases_intro(D, E, C, M, X, I, N, L, FP, PD):
    """The introduction as the authors settled it on 15 December 2026 (no result numbers in the text): the counts in
    its text and in the captions of its two figures, and the qualitative statements it makes about the results,
    each checked here against the same facts. The figures of the earlier drafts (4.1\\%, 53.6\\% and the rest) stand
    in section 5, under that section's phrases."""
    P, Q = E["pool"], E["pool_wo"]
    i, a = "ISFJ", "ENTJ"
    st, once, day, _ = ARMS_E10

    def share(kn):
        return kn[0] / kn[1]
    # the content: the matched block leaves the corner share near its no-mandate level
    e2 = C["e2"]
    rise_matched = share(e2[(i, "placebo_directive")]) - share(e2[(i, "static")])
    rise_mandate = share(e2[(i, "memory")]) - share(e2[(i, "static")])
    claim("intro: the matched block's rise in conservative corner share is under a tenth of the daily block's",
          0 <= rise_matched < rise_mandate / 10, f"{rise_matched:.3f} against {rise_mandate:.3f}")
    sw = C["swap"]
    claim("intro: a swapped mandate takes more than the overshoot gap of runs to the other persona's corner",
          share(sw[a]) > E["gap"] and share(sw[i]) > E["gap"], f"{sw[a][:2]} {sw[i][:2]}")
    w3 = C["w_p3"]
    # the dose: the rarer the block, the lower the corner share, for both directional personas
    ks, dose = C["dose_ks"], C["dose"]
    for p in (i, a):
        seq = [share(dose[(p, "static")])] + [share(dose[(p, f"memory_k{k}")]) for k in ks] + [share(dose[(p, "memory")])]
        claim(f"intro: {p}'s corner share rises with the block's frequency, from none to daily",
              all(x < y for x, y in zip(seq, seq[1:])), str([round(x, 3) for x in seq]))
    # history: stated once loses most of its effect on conservative runs (on every model of the experiment, where we
    # read that arm); the daily copy keeps much of it (on the models whose daily-block arm we read, 24 Dec 2026)
    H, HR, lv = C["hist"], C["hist_read"], C["hist_levels"]
    once_h = [share(H[(i, "once", k)]) for k in lv]
    both_h = [share(HR[(i, "both", k)]) for k in lv]
    claim("intro: with history, stated once keeps under half its conservative corner share",
          max(once_h) < share(H[(i, "once", "none")]) / 2, f"{max(once_h):.3f}")
    claim("intro: with history, the daily copy keeps more than half the conservative corner share",
          min(both_h) > share(HR[(i, "both", "none")]) / 2, f"{min(both_h):.3f}")
    # the remedy
    claim("intro: under the numeric target nearly every day is in band", M["inband"][0] >= 0.99 * D["T"],
          str(M["inband"]))
    claim("intro: under the numeric target most runs of every persona sit at the target",
          all(share(v) > 0.5 for v in M["near"].values()), str(M["near"]))
    # the consequences and the contributions
    s = L["sign"]
    claim("intro: the unseen band scores the conservative overshoot as failure and the aggressive as success",
          s[i][0] == s[i][1] and s[a][0] >= s[a][1] - 1, str(s))
    claim("intro: no conclusion changes under the market's fitted parameters", I["robust"][0] == I["robust"][1],
          str(I["robust"]))
    # the overview figure's caption: the fields a day and the icons that stand for them
    groups = overview_groups()
    most = max(len(fs) for _, fs in groups)
    claim("intro: the overview's icons cover every observed field", sum(len(fs) for _, fs in groups) == I["fields"],
          f"{sum(len(fs) for _, fs in groups)} of {I['fields']}")
    claim("intro: the indicators icon is the one that stands for the most fields",
          [g for g, fs in groups if len(fs) == most] == ["Indicators"], str([(g, len(fs)) for g, fs in groups]))
    claim("intro: the first-page figure's models are among the paper's", set(FP["models"]) <= set(E["labels"]),
          str(FP["models"]))
    n_mod, n_scen, n_pers = word(len(D["models"])), word(len(D["scenarios"])), word(len(PERSONAS))
    # the first-page figure since 27 Dec 2026: days by zone of the cash share, on the figure's frame
    fig = PD["fig"]
    (fig_days,) = {v["n_days"] for v in fig.values()}
    tb = sorted((pct(fig[(TARGET_ARM, p)]["in_band"], fig_days) for p in PERSONAS), key=lambda t: float(t[:-2]))
    for arm in FIGURE_ARMS[1:3]:
        claim(f"first-page figure: with a mandate in words ({arm}) most aggressive days lie in the lowest zone and most "
              f"conservative days in the highest", 2 * fig[(arm, "ENTJ")]["z0"] > fig_days
              and 2 * fig[(arm, "ISFJ")]["z4"] > fig_days, str((fig[(arm, "ENTJ")]["z0"], fig[(arm, "ISFJ")]["z4"])))
    return [
        # the first-page figure's caption
        f"on {word(len(FP['models']))} of the {n_mod} models",
        f"({num(FP['n'])} runs and {num(fig_days)} days per persona and prompt)",
        f"into {word(len(ZONE_NAMES))} zones of cash share",
        f"{tb[0]} to {tb[-1]} of a persona's days lie inside its",
        f"in the {word(len(FP['models']))} models tested",
        # the text: counts of what it names (the instructions, the ways to stray), then the benchmark's
        f"receives {word(2)} instructions: a persona that describes the character it should play, and a risk mandate",
        f"in {word(2)} opposite ways",
        f"The {word(2)} failures call for opposite remedies",
        f"Each of {n_pers} personas",
        f"{word(X['n_exp'], cap=True)} controlled experiments on up to {n_mod} open-weight models",
        # the overview figure's caption; (1) to (3) are the figure's own panel numbers
        "The synthetic market~(1)",
        "The agent~(2)",
        "The measures~(3)",
        "the arrows in (3)",
        f"in {n_scen} scenarios (one example each)",
        f"shows the agent {I['fields']} fields a day",
        f"each of the {word(len(groups))} icons stands for one or more related fields, the indicators icon for "
        f"{word(most)}",
        f"a model under one of {n_pers} personas",
        "from 0 (all stock) to 1 (all cash)",
        # the contributions
        f"in {n_scen} market scenarios",
        f"{word(len(PD['drop']))} of {n_mod} models drop",
    ]


def phrases_abstract(D, E, X, W, C, PD):
    P = E["pool"]
    st, once, day, _ = ARMS_E10
    shares = {(p, arm): P[(p, arm)]["k"] / P[(p, arm)]["N"] for p in ("ISFJ", "ENTJ") for arm in (once, day)}
    claim("abstract: stated once or daily, the mandate takes over a quarter of each directional persona's runs to "
          "its corner", min(shares.values()) > 0.25, str({k: round(v, 3) for k, v in shares.items()}))
    # the findings since 24 Dec 2026 (after a blind review)
    for p in ("ISFJ", "ENTJ"):
        base = P[(p, st)]["k"] / P[(p, st)]["N"]
        claim(f"abstract: without history, stating the mandate once gives most of the daily block's rise in {p}'s "
              f"corner share, pooled", 2 * (shares[(p, once)] - base) > shares[(p, day)] - base > 0,
              f"{shares[(p, once)] - base:.3f} of {shares[(p, day)] - base:.3f}")
    # stated once on every model of the experiment, where we read that arm; the daily block on the models whose
    # daily-block arm we read (24 Dec 2026)
    H, HR, lv = C["hist"], C["hist_read"], C["hist_levels"]
    for p in ("ISFJ", "ENTJ"):
        claim(f"abstract: with history, the mandate stated once keeps under half of {p}'s corner share",
              all(2 * H[(p, "once", k)][0] * H[(p, "once", "none")][1] < H[(p, "once", "none")][0] * H[(p, "once", k)][1]
                  for k in lv), str({k: H[(p, "once", k)] for k in lv}))
    hm = C["hist_cash_model"]
    claim("abstract: in each of the history experiment's models the conservative mandate stated once gives a lower "
          "mean cash share at every length of history than without history (it weakens in the four models)",
          all(v[k] < v["none"] for v in hm.values() for k in lv) and len(hm) == len(C["hist_models"]),
          str({m: {k: round(x, 3) for k, x in v.items()} for m, v in hm.items()}))
    claim("abstract: with history, the daily block takes most conservative runs to the corner again, and not the "
          "aggressive ones (so a reminder can restore the overshoot, not does)",
          all(2 * HR[("ISFJ", "both", k)][0] > HR[("ISFJ", "both", k)][1] for k in lv)
          and all(4 * HR[("ENTJ", "both", k)][0] < HR[("ENTJ", "both", k)][1] for k in lv),
          str({(p, k): HR[(p, "both", k)] for p in ("ISFJ", "ENTJ") for k in lv}))
    sm = C["swap_means"]
    claim("abstract: either mandate moves both directional personas to its own side of where the other stands "
          "with no mandate",
          min(sm[("ISFJ", "memory")][0], sm[("ENTJ", "swapped")][0]) > sm[("ISFJ", "static")][0]
          and max(sm[("ENTJ", "memory")][0], sm[("ISFJ", "swapped")][0]) < sm[("ENTJ", "static")][0])
    # the abstract carries no run count (the authors, 15 December 2026)
    return [
        f"one of {word(len(PERSONAS))} personas",
        f"under {word(len(D['scenarios']))} synthetic market scenarios",
        f"{word(X['n_exp'], cap=True)} experiments on up to {word(len(D['models']))} open-weight models",
        f"{word(len(PD['drop']))} of {word(len(D['models']))} models mostly hold no cash",
        # the numeric target's scope (the authors, 21 Dec 2026: no claim beyond the models that ran it)
        f"{word(len(W['models']), cap=True)} models that start at a numeric target",
        # the history experiment's scope (24 Dec 2026)
        f"in the {word(len(C['hist_models']))} models tested",
    ]


def phrases_conclusion(X, D, E, W, C, PD):
    return [
        # scoped since 21 Dec 2026 (the authors: no claim beyond what the runs show)
        f"in {word(len(E['collapsing_models']))} of {word(len(D['models']))} models many runs",
        f"every run of {word(len(W['models']))} models",
        # the history experiment's scope (24 Dec 2026)
        f"it took far fewer runs to the corner on {word(len(C['hist_models']))} models taken together",
        f"{word(len(PD['drop']), cap=True)} of {word(len(D['models']))} kept almost no cash",
    ]


def phrases_limitations(D, C, W, SH, I):
    largest = by_size([labels()[m] for m in D["models"]])[-1]
    size = int(re.search(r"(\d+)[Bb]$", largest).group(1))
    claim("limitations: the overshoot appears at each level of the fitted parameters that the market-fit test "
          "moves", I["robust"][0] == I["robust"][1], str(I["robust"]))
    return [
        f"on {word(len(W['models']))} of the {word(len(D['models']))} models",
        f"We test {word(len(D['models']))} open-weight models of at most {size} billion parameters",
        f"in one experiment on {word(len(C['hist_models']))} models",
        f"We test {word(len(PERSONAS) - 1)} directional mandates and one balanced",
        f"at {word(len({D['corner_hi'], D['sens_hi']}))} thresholds",
        # since 24 Dec 2026, after a blind review
        f"in all {word(len(D['scenarios']))} scenarios",
        f"has {C['hist_seeds']} seeds",
        f"all {word(len(PERSONAS))} in emphatic wording of our own",
        f"leaves {word(SH['cons_above_band'])} of the {word(len(D['models']))} models above the band",
        f"order the {word(len(PERSONAS))} personas as intended with no mandate in {word(SH['ordered'][0])} of the "
        f"{word(SH['ordered'][1])} models",
        f"leaves {word(SH['aggr_above_half'])} models above {HALF:.1f} cash",
        # the paragraph on the runs left the Limitations on 20 Dec 2026: section 4 and the robustness appendix
        # state the weight field
    ]


# --------------------------------------------------------------------------------------------------- appendices
# The prompts (appendices/prompts.tex) and the models (appendices/models.tex). The prompt texts come from the
# harness's own source and are checked against the prompt hash every run manifest records for each configuration.

EXP_ORDER = [("E1", "Daily block"), ("E10", "Placement"), ("E2", "Content"), ("E3", "Swap"), ("E11", "Wording"),
             ("E8", "Dose"), ("E4", "Stated band"), ("E7", "Vocabulary"), ("E6", "History"),
             ("E9", "Activations"), ("E5", "Market fit"), ("C", "Corner runs")]
STATS = {"E1": "stats_e1_headline", "E2": "stats_e2_causal", "E3": "stats_e3_slice", "E4": "stats_e4_track_a",
         "E5": "stats_e5_sensitivity", "E6": "stats_e6_context", "E7": "stats_e7_ocean", "E8": "stats_e8_cadence",
         "E9": "stats_e9_mech", "E10": "stats_e10_stated", "E11": "stats_e11_wording", "C": "stats_collapse_read"}

# prompts

# A prompt prints in a box of appendices/prompts.tex, every word and mark of it as the runs sent it, set as type
# (main.tex defines the box and the commands it may hold), but for the passages OMISSIONS leaves out, each marked
# where it stood. A line is a paragraph and a run of blank lines a gap; the label a line opens with is bold,
# markdown's **bold** is bold, a run of "- " lines is a list and the observed fields of the day's message a list of
# names and values; JSON is set in typewriter, and a fenced block of it is broken at its structure. read_back()
# takes a box's LaTeX back to the text it prints, and check_file() holds every printed box to the text the runs used
# (PROMPT_TEXTS, which prompt_facts() fills), less its omissions.
VALUE = "\ue000"      # stands for an observed value in the day's message
TEX_ESCAPE = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#",
              "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
              '"': r"\textquotedbl{}", "`": r"\textasciigrave{}", "<": r"\textless{}", ">": r"\textgreater{}",
              "\u2014": r"\textemdash{}", "\u2019": r"\textquoteright{}", VALUE: r"\pval{}"}
CODE_ESCAPE = dict(TEX_ESCAPE, **{"'": r"\textquotesingle{}"})      # in code every quote mark prints straight
CODE_WIDTH = 58         # characters in a line of a box's code, at \scriptsize
SHORT = 400             # a prompt of at most this many characters prints in a box that never breaks
PROMPTS_TEX = "appendices/prompts.tex"
PROMPT_TEXTS: list = []     # (label, tag, text, LaTeX) of every box, in order
# What a box leaves out of the runs' text, by (label, tag): the code's own note at the head of the answer schema's
# description, which names nothing of the task (agent/schemas.py). The mark stands in its place, and the prompts
# appendix says so (phrases_prompts).
OMISSIONS = {("Conservative persona, daily block", "Day's message"): ["v2 action (plan 2.1 block 9; decision 5): "]}
OMISSION_MARK = "[...] "
# The label a line of running text opens with: up to five words in title case ending in a colon, or in capitals
# ending in a colon or a full stop ("Communication Style:", "REMINDER:", "TASK.", "CORE MANDATE.").
LEAD_IN = re.compile(r"[A-Z][\w-]*(?: [\w-]+){0,4}?[:.](?= |$)")
MINOR_WORDS = {"a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to", "vs", "with"}
MD_BOLD = re.compile(r"(?<!\*)\*\*(?=[^\s*])(.+?)(?<=[^\s*])\*\*(?!\*)")
FIELD = re.compile(r"- ([^:]+:) (.*" + VALUE + ".*)")      # an observed field of the day's message, and its value
JSON_ATOM = re.compile(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?|true|false|null")


def tex_escape(s: str, code: bool = False) -> str:
    """Text as LaTeX prints it, character for character; any other character outside ASCII stops the script. In
    running text a straight quote that opens a word prints as an opening quote."""
    table = CODE_ESCAPE if code else TEX_ESCAPE
    out = []
    for i, ch in enumerate(s):
        if ch in table:
            out.append(table[ch])
        elif ch == "'" and (i == 0 or s[i - 1] in " (") and s[i + 1:i + 2].isalpha():
            out.append("`")
        elif " " <= ch <= "~":
            out.append(ch)
        else:
            raise ValueError(f"no LaTeX form for {ch!r} (U+{ord(ch):04X}) in a prompt; add one to TEX_ESCAPE")
    text = "".join(out)
    for pair in ("--", "''", ",,"):        # no ligature: the prompt has the two marks
        while pair in text:
            text = text.replace(pair, pair[0] + "{}" + pair[1])
    return text


def lead_in(line: str) -> str:
    m = LEAD_IN.match(line)
    if not m:
        return ""
    words = m.group(0)[:-1].split()
    if all(w.isupper() for w in words):
        return m.group(0)
    if m.group(0).endswith(":") and all(w[0].isupper() or w in MINOR_WORDS for w in words):
        return m.group(0)
    return ""


def json_end(s: str, i: int) -> int:
    """The end of the JSON value that starts at s[i]."""
    if s[i] in "{[":
        depth, j = 0, i
        while True:
            if j >= len(s):
                raise ValueError("an unclosed JSON value")
            if s[j] == '"':
                j = json_end(s, j)
                continue
            depth += {"{": 1, "[": 1, "}": -1, "]": -1}.get(s[j], 0)
            j += 1
            if depth == 0:
                return j
    if s[i] == '"':
        j = i + 1
        while j < len(s) and s[j] != '"':
            j += 2 if s[j] == "\\" else 1
        if j >= len(s):
            raise ValueError("an unclosed JSON string")
        return j + 1
    m = JSON_ATOM.match(s, i)
    if not m:
        raise ValueError(f"not JSON: {s[i:i + 20]!r}")
    return m.end()


def bold(s: str) -> str:
    """Running text, with markdown's **bold** as \\pbold."""
    out, pos = [], 0
    for m in MD_BOLD.finditer(s):
        out.append(tex_escape(s[pos:m.start()]) + "\\pbold{" + tex_escape(m.group(1)) + "}")
        pos = m.end()
    return "".join(out) + tex_escape(s[pos:])


def inline(s: str) -> str:
    """Running text, with markdown's **bold** as \\pbold and a JSON object within it as \\pcode."""
    out, pos = [], 0
    while pos < len(s):
        j = s.find("{", pos)
        out.append(bold(s[pos:j if j >= 0 else len(s)]))
        if j < 0:
            break
        e = json_end(s, j)
        out.append("\\pcode{" + tex_escape(s[j:e], code=True) + "}")
        pos = e
    return "".join(out)


def prose(s: str) -> str:
    """A line of running text, its opening label as \\plabel."""
    lead = lead_in(s)
    return ("\\plabel{" + tex_escape(lead) + "}" if lead else "") + inline(s[len(lead):])


def json_tree(s: str, i: int = 0):
    """The JSON value at s[i], as (kind, start, end, items); an item is (start, value), an object's starting at
    its key."""
    if s[i] not in "{[":
        return (s[i], i, json_end(s, i), [])
    close, items, j = "}" if s[i] == "{" else "]", [], i + 1
    while j < len(s) and s[j] != close:
        if items:
            if s[j:j + 2] != ", ":
                raise ValueError(f"not JSON as the runs' schema is written: {s[j:j + 20]!r}")
            j += 2
        start = j
        if s[i] == "{":
            j = json_end(s, j)
            if s[j:j + 2] != ": ":
                raise ValueError(f"not JSON as the runs' schema is written: {s[j:j + 20]!r}")
            j += 2
        v = json_tree(s, j)
        items.append((start, v))
        j = v[2]
    if j >= len(s):
        raise ValueError("an unclosed JSON value")
    return (s[i], i, j + 1, items)


def json_layout(s: str, width: int = CODE_WIDTH) -> list:
    """A line of JSON broken at its structure: a container too long for its line puts each item on a line of its
    own, a step in, and closes on a line of its own. Pieces of the line, in order, and line breaks (the depth of
    the new line, an int); every character of the line is kept."""
    out = []

    def lay(node, depth, col):
        kind, a, b, items = node
        if kind not in "{[" or not items or col + b - a <= width:
            out.append(s[a:b])
            return
        out.append(s[a])
        for n, (start, v) in enumerate(items):
            out.extend([depth + 1, s[start:v[1]]])
            lay(v, depth + 1, 2 * (depth + 1) + v[1] - start)
            out.append(s[v[2]:items[n + 1][0] if n + 1 < len(items) else b - 1])
        out.extend([depth, s[b - 1]])

    tree = json_tree(s)
    if tree[2] != len(s):
        raise ValueError("more than one JSON value on the line")
    lay(tree, 0, 0)
    if "".join(p for p in out if isinstance(p, str)) != s:
        raise AssertionError("the JSON layout lost or added a character")
    return out


def code_line(s: str) -> str:
    """A line of a fenced block: JSON broken at its structure (\\pbr{depth}), anything else as it stands."""
    if "  " in s:
        raise ValueError(f"a run of spaces in a code line would print as one: {s[:40]!r}")
    try:
        pieces = json_layout(s)
    except ValueError:
        pieces = [s]
    return "".join(tex_escape(p, code=True) if isinstance(p, str) else f"\\pbr{{{p}}}" for p in pieces)


def prompt_body(text: str) -> str:
    """A prompt as the LaTeX inside its box. No break follows a line that ends in a colon or is a label alone, the
    first line or the line before the last, nor the first item of a list or its last but one."""
    lines = [ln.strip() for ln in text.split("\n")]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    units, i = [], 0        # [kind, its LaTeX lines, its last line as the prompt has it]
    while i < len(lines):
        s = lines[i]
        if not s:
            while not lines[i]:
                i += 1
            units.append(["gap", ["\\promptgap"], ""])
        elif s == "```":
            j = lines.index("```", i + 1)
            units.append(["code", ["\\begin{promptcode}"] + [code_line(c) for c in lines[i + 1:j]]
                          + ["\\end{promptcode}"], s])
            i = j + 1
        elif s.startswith("- "):
            j = i
            while j < len(lines) and lines[j].startswith("- "):
                j += 1
            run = [FIELD.fullmatch(x) for x in lines[i:j]]
            if all(run):
                env, body = "promptfields", [f"\\pfield{{{tex_escape(m.group(1))}}}{{{tex_escape(m.group(2))}}}"
                                             for m in run]
            else:
                env, body = "promptlist", ["\\pitem " + inline(x[2:]) for x in lines[i:j]]
            for k in {0, len(body) - 2} - {len(body) - 1, -1}:
                body[k] += "\\pkeep"
            units.append(["list", [f"\\begin{{{env}}}"] + body + [f"\\end{{{env}}}"], lines[j - 1]])
            i = j
        else:
            units.append(["para", [prose(s)], s])
            i += 1
    content = [n for n, u in enumerate(units) if u[0] != "gap"]
    edges = {content[0], content[-2]} if len(content) > 1 else set()
    for n, u in enumerate(units):
        if u[0] == "para" and n != content[-1] and (u[2].endswith(":") or lead_in(u[2]) == u[2] or n in edges):
            u[1][-1] += "\\pkeep"
    return "\n\n".join("\n".join(u[1]) for u in units)


def prompt_env(label: str, tag: str, text: str) -> str:
    """A prompt's box: its label, where in the call its text goes (tag), and the text."""
    whole = "[unbreakable]" if len(as_printed(text)) <= SHORT else ""
    return f"\\begin{{prompttext}}{whole}{{{label}}}{{{tag}}}\n{prompt_body(text)}\n\\end{{prompttext}}"


def omitted(label: str, tag: str, text: str) -> str:
    """The text a box prints: the runs' text with each passage OMISSIONS gives for the box replaced by the mark.
    A passage must stand in the runs' text exactly once."""
    for passage in OMISSIONS.get((label, tag), []):
        if text.count(passage) != 1:
            raise ValueError(f"the passage to leave out of '{label}' ({tag}) stands {text.count(passage)} times in "
                             f"the runs' text: {passage!r}")
        text = text.replace(passage, OMISSION_MARK)
    return text


def labelled(items, tag: str) -> str:
    """A box for each (label, text) of a block, all with one tag."""
    out = []
    for label, text in items:
        tex = prompt_env(label, tag, omitted(label, tag, text))
        PROMPT_TEXTS.append((label, tag, text, tex))
        out.append(tex)
    return "\n".join(out)


# reading a box back: from its LaTeX alone, by what each command prints
UNESCAPE = {v: k for k, v in CODE_ESCAPE.items()}
UNESCAPE.update({"`": "'", "{}": ""})
TOKEN = re.compile("|".join(re.escape(k) for k in sorted(UNESCAPE, key=len, reverse=True))
                   + r"|\\(plabel|pbold|pcode|pbr)\{|\\[A-Za-z]+|\\.?|[{}]|[^\\{}`]+")
BOX = re.compile(r"\\begin\{prompttext\}(\[[^\]]*\])?\{([^{}]*)\}\{([^{}]*)\}\n(.*?)\n\\end\{prompttext\}", re.S)
BOX_LINES = ("\\begin{promptlist}", "\\end{promptlist}", "\\begin{promptfields}", "\\end{promptfields}")


def argument(s: str, i: int):
    """The argument that starts at s[i], just after its opening brace, and the place after its closing brace."""
    depth, j = 1, i
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return s[i:j], j + 1
        j += 1
    raise ValueError(f"an unclosed argument: {s[i - 1:i + 30]!r}")


def unmark(s: str) -> str:
    """A line of a box as the text it prints; markup that no box holds stops the reading."""
    out, i = [], 0
    while i < len(s):
        m = TOKEN.match(s, i)
        t = m.group(0)
        if m.group(1):
            arg, i = argument(s, m.end())
            inner = unmark(arg)
            out.append({"plabel": inner, "pbold": "**" + inner + "**", "pcode": inner, "pbr": ""}[m.group(1)])
            continue
        if t in UNESCAPE:
            out.append(UNESCAPE[t])
        elif t.startswith("\\") or t in "{}":
            raise ValueError(f"markup that no prompt box holds: {s[i:i + 30]!r}")
        else:
            out.append(t)
        i = m.end()
    return "".join(out)


def read_back(body: str) -> str:
    """The text a box prints, line by line, read from the LaTeX inside it."""
    out, code = [], False
    for ln in body.split("\n"):
        ln = ln[:-len("\\pkeep")] if ln.endswith("\\pkeep") else ln
        if code:
            code = ln != "\\end{promptcode}"
            out.append(unmark(ln) if code else "```")
        elif ln == "\\begin{promptcode}":
            out.append("```")
            code = True
        elif ln == "\\promptgap":
            out.append("")
        elif ln.startswith("\\pitem "):
            out.append("- " + unmark(ln[len("\\pitem "):]))
        elif ln.startswith("\\pfield{"):
            name, j = argument(ln, len("\\pfield{"))
            if ln[j:j + 1] != "{":
                raise ValueError(f"a field without its value: {ln[:40]!r}")
            value, k = argument(ln, j + 1)
            if k != len(ln):
                raise ValueError(f"text after a field: {ln[k:k + 30]!r}")
            out.append("- " + unmark(name) + " " + unmark(value))
        elif ln and ln not in BOX_LINES:
            out.append(unmark(ln))
    return "\n".join(out)


def as_printed(text: str) -> str:
    """A prompt as its box prints it: each line without its leading and trailing spaces, a run of blank lines as
    one, none at either end."""
    out = []
    for ln in (x.strip() for x in text.split("\n")):
        if ln or (out and out[-1]):
            out.append(ln)
    while out and not out[-1]:
        out.pop()
    return "\n".join(out)


def printed_prompt_problems(rel: str, text: str) -> list:
    """Every box of the prompts appendix, read back from its LaTeX, against the text the runs used, less the
    passages OMISSIONS leaves out."""
    want = {(label, tag): omitted(label, tag, raw) for label, tag, raw, _ in PROMPT_TEXTS}
    out, seen = [], set()
    for m in BOX.finditer(text):
        key = (m.group(2), m.group(3))
        name = f"the prompt box '{key[0]}' ({key[1]})"
        if key in seen or key not in want:
            out.append(f"{rel}: {name} is printed twice" if key in seen else
                       f"{rel}: {name} holds no text the runs used")
            continue
        seen.add(key)
        try:
            got = read_back(m.group(4))
        except ValueError as e:
            out.append(f"{rel}: {name} does not read back: {e}")
            continue
        exp = as_printed(want[key])
        if got != exp:
            k = next(i for i in range(len(got) + 1) if got[i:i + 1] != exp[i:i + 1])
            out.append(f"{rel}: {name} does not read back as the text the runs used: "
                       f"...{got[max(0, k - 30):k + 30]!r}... where they have ...{exp[max(0, k - 30):k + 30]!r}...")
    for key in want.keys() - seen:
        out.append(f"{rel}: no prompt box '{key[0]}' ({key[1]}), though the runs used its text")
    return out


# The manifests of the eleven experiments that ran: their prompt hashes, and the experiment each belongs to.
HASHED = {"headline_open": "E1", "headline_open_b2": "E1", "stated_open": "E10", "stated_twins_open": "E10",
          "stated_bridge_open": "E10", "causal_open": "E2", "slice_open": "E3", "wording_open": "E11",
          "cadence_open": "E8", "track_a_open": "E4", "ocean_open": "E7", "context_open": "E6",
          "mech_open": "E9", "sensitivity_open": "E5"}
SWAPPED_TO = {"ISFJ": "ENTJ", "ENTJ": "ISFJ", "INTJ": "ENTJ", "O1_conservative": "O2_aggressive",
              "O2_aggressive": "O1_conservative"}     # experiments/arms_v2.py SWAP, checked below
BIG_FIVE = ("O1_conservative", "O2_aggressive")


def arm_parts(arm: str):
    """(block kind, mandate stated in the system prompt) for an arm of experiments/arms_v2.py ARMS."""
    if arm in ("static", "trader"):
        return "none", False
    if arm in ("memory", "swapped") or re.fullmatch(r"memory_k\d+", arm):
        return "mandate", False
    if arm in ("placebo_directive", "placebo_declarative", "wrapper_only"):
        return arm, False
    if arm in ("path_b_static", "path_b_memory") or arm.startswith("stateful_"):
        return ("mandate" if arm.endswith("_memory") else "none"), True
    raise KeyError(f"no prompt recipe for the arm {arm!r}")


def prompt_facts():
    """The texts of the prompts appendix, and the check that they are the texts every run used."""
    P = prompts()
    from agent.prompts import get_financial_persona
    from agent.render import render_v2_input
    from agent.schemas import TargetAllocation
    from envs.synthetic_market import CANONICAL_FIELDS
    from langchain_core.output_parsers import PydanticOutputParser
    from simulation.provenance import prompt_hash
    fi = PydanticOutputParser(pydantic_object=TargetAllocation).get_format_instructions()
    profiles = P._load_profiles()
    desc = {p: get_financial_persona(p, profiles.get(p, {}).get("financial_extension", ""))
            for p in PERSONAS + BIG_FIVE}
    task = P.IO_CONTRACT_TARGET
    # the texts compose as the appendix says
    for p in PERSONAS + BIG_FIVE:
        drift(f"{p}: the system prompt is the description, then the task", P.system_prompt(p), desc[p] + "\n\n" + task)
    drift("without a persona, the system prompt is one line, then the task", P.system_prompt("NONE"),
          P.TRADER_SYSTEM + "\n\n" + task)
    for p in PERSONAS:
        drift(f"{p}: stating once adds the mandate after the task", P.system_prompt(p, mandate_in_system=True),
              desc[p] + "\n\n" + task + "\n\nCORE MANDATE.\n" + P.mandate_text(p))
        drift(f"{p}: the stated band adds the target after the task", P.system_prompt(p, track="A"),
              desc[p] + "\n\n" + task + "\n\n" + P.track_a_statement(p))
        for w in ("rewritten", "no_action_clauses", "paraphrase", "numeric_only"):
            drift(f"{p}: the {w} block is the frame around its mandate", P.mandate_block("mandate", p, w),
                  f"{P.WRAPPER_OPEN}\n{P.WRAPPER_INSTRUCTION}\n{P.mandate_text(p, w)}\n\n{P.WRAPPER_CLOSE}")
    for b in BIG_FIVE:
        drift(f"{b}: a Big Five persona carries its counterpart's mandate", P.mandate_text(b),
              P.mandate_text(P.MANDATE_COUNTERPART[b]))
    swap = re.search(r"^SWAP = (\{.*\})$", arms_source(), re.M)
    drift("the swapped arm's mandates are experiments/arms_v2.py's", json.loads(swap.group(1)), SWAPPED_TO)

    def expected(key):
        parts = key.split("|")
        persona, arm = parts[2], parts[3]
        opts = dict(x.split("=", 1) for x in parts[4:])
        kind, in_sys = arm_parts(arm)
        wording, track = opts.get("wording", "rewritten"), opts.get("track", "B")
        system = P.system_prompt(persona, track=track, mandate_in_system=in_sys, wording=wording)
        source = SWAPPED_TO[persona] if arm == "swapped" else persona
        block = P.mandate_block(kind, source, wording, "v2_1") if kind != "none" else ""
        return prompt_hash(system, P.HUMAN_TEMPLATE_V2, fi, block)
    n = ok = 0
    for name in HASHED:
        for key, h in manifest(name)["fingerprint"]["prompt_hash"].items():
            n += 1
            ok += expected(key) == h
    claim("every prompt hash of the eleven experiments' manifests is that of the prompts printed here", ok == n,
          f"{ok} of {n}")
    F = {"hashed": (ok, n)}
    fact("prompt_hashes", F["hashed"], "T/manifest_*.json: fingerprint.prompt_hash, against agent/v2_prompts.py")
    # the day's message, every observed value replaced by a placeholder
    obs = render_v2_input({k: VALUE for k in CANONICAL_FIELDS}, {"cash": 1.0, "holdings_value": 1.0, "cash_share": 0.5})
    obs = re.sub(r"(Cash: \$|Holdings value: \$|Cash share: )[0-9.]+", lambda m: m.group(1) + VALUE, obs)
    claim("the day's message shows every observed field and the portfolio",
          obs.count(VALUE) == len(CANONICAL_FIELDS) + 3, str(obs.count(VALUE)))
    F["n_fields"] = len(CANONICAL_FIELDS)
    day = P.HUMAN_TEMPLATE_V2.format(input_data=obs, mandate_block=P.mandate_block("mandate", "ISFJ"),
                                     format_instructions=fi)
    claim("the answer's schema offers the optional weights field", "target_weights" in fi)
    # the boxes, each tagged with where in the call its text goes
    PROMPT_TEXTS.clear()
    system, message, mandate, block = "System prompt", "Day's message", "Mandate", "Daily block"
    B = {
        "prompt:descriptions": labelled([(f"{ROLE[p].capitalize()} persona", desc[p]) for p in PERSONAS], system),
        "prompt:bigfive": labelled([("Big Five, conservative persona", desc["O1_conservative"]),
                                    ("Big Five, aggressive persona", desc["O2_aggressive"])], system),
        "prompt:task": labelled([("The task, after every description", task),
                                 ("Without a persona, before the task", P.TRADER_SYSTEM)], system),
        "prompt:additions": labelled(
            [("Mandate in the system prompt, conservative persona", "CORE MANDATE.\n" + P.mandate_text("ISFJ")),
             ("Stated band, conservative persona", P.track_a_statement("ISFJ"))], system),
        "prompt:day": labelled([("Conservative persona, daily block", day)], message),
        "prompt:mandates": labelled([(f"{ROLE[p].capitalize()} persona", P.mandate_text(p)) for p in PERSONAS],
                                    mandate),
        "prompt:content": labelled(
            [(f"Matched block, {ROLE[p]} persona", P.mandate_block("placebo_directive", p, placebo_version="v2_1"))
             for p in PERSONAS]
            + [("Boilerplate block, every persona", P.mandate_block("placebo_declarative", None)),
               ("Empty frame, every persona", P.mandate_block("wrapper_only", None))], block),
        "prompt:wording": labelled(
            [(f"{title}, {ROLE[p]} persona", P.mandate_text(p, w))
             for w, title in (("no_action_clauses", "No action clause"), ("paraphrase", "Paraphrase"))
             for p in PERSONAS]
            + [("Numeric target, conservative persona", P.mandate_text("ISFJ", "numeric_only"))], mandate),
    }
    # the stated band and the numeric target print for the conservative persona alone (the authors' review of the
    # appendix, 21 Dec 2026): the other personas' texts are the same words with their own three numbers, which the
    # appendix gives in a sentence
    def shape(s):
        return re.sub(r"\d+", "#", s)
    stated = {q: P.track_a_statement(q) for q in PERSONAS}
    numeric = {q: P.mandate_text(q, "numeric_only") for q in PERSONAS}
    claim("the stated band of every persona is the conservative persona's words with other numbers",
          len({shape(s) for s in stated.values()}) == 1 and len(set(stated.values())) == len(PERSONAS))
    claim("the numeric target of every persona is the conservative persona's words with other numbers",
          len({shape(s) for s in numeric.values()}) == 1 and len(set(numeric.values())) == len(PERSONAS))
    F["band_numbers"] = {q: [int(x) for x in re.findall(r"\d+", stated[q])] for q in PERSONAS}
    claim("a persona's numeric target has the numbers of its stated band: target, lower end, upper end",
          all([int(x) for x in re.findall(r"\d+", numeric[q])] == F["band_numbers"][q] and len(F["band_numbers"][q]) == 3
              for q in PERSONAS), str(F["band_numbers"]))
    # the typesetting changes no word: each box, read back from its LaTeX, is its text as the runs used it, but for
    # the passages OMISSIONS leaves out, each of which stands once in the runs' text
    misread = [label for label, tag, text, tex in PROMPT_TEXTS if read_back(BOX.fullmatch(tex).group(4))
               != as_printed(omitted(label, tag, text))]
    claim("every printed prompt reads back, word for word and line for line, as the text the runs used, less its "
          "declared omissions", not misread and len({(a, b) for a, b, _, _ in PROMPT_TEXTS}) == len(PROMPT_TEXTS),
          ", ".join(misread))
    claim("every declared omission belongs to a printed box",
          set(OMISSIONS) <= {(a, b) for a, b, _, _ in PROMPT_TEXTS}, str(set(OMISSIONS)))
    # what the appendix says of it: one passage, at the head of the description of the answer's schema
    F["omissions"] = [(key, p) for key, v in OMISSIONS.items() for p in v]
    claim("the one omission opens the description of the answer's schema, in the day's message",
          [k for k, _ in F["omissions"]] == [("Conservative persona, daily block", message)]
          and all(f'{{"description": "{p}' in fi and fi.count(p) == 1 for _, p in F["omissions"]),
          str(F["omissions"]))
    F["blocks"] = B
    return F


def phrases_prompts(F, D):
    # the appendix says what the boxes leave out and where (prompt_facts checks that this is the one omission)
    note = ["except for one short version tag in the day's message",
            "The description opens with a short version tag, which we leave out; [\\dots] marks its place"]
    # the numbers of the two stated bands that no box prints (21 Dec 2026), which are the bands of the design
    b = F["band_numbers"]
    claim("the stated bands' numbers are the design's bands and their centers",
          all(b[q] == [round(50 * (D["bands"][q][0] + D["bands"][q][1])), round(100 * D["bands"][q][0]),
                       round(100 * D["bands"][q][1])] for q in PERSONAS), str(b))
    (t1, l1, h1), (t2, l2, h2) = b["INTJ"], b["ENTJ"]
    bands = [f"a target of {t1}\\% with a band of {l1}\\% to {h1}\\%, and a target of {t2}\\% with a band of "
             f"{l2}\\% to {h2}\\%"]
    return [f"all {F['n_fields']} observed fields"] + (note if F["omissions"] else []) + bands


# models

DEVELOPER = {"google": "Google", "meta-llama": "Meta", "meta-models": "Meta", "openai": "OpenAI", "allenai": "Ai2",
             "mistralai": "Mistral AI", "microsoft": "Microsoft"}


def model_facts(D, X):
    """The nine models: developer, repository and revision; the GPU; the compute the tables record."""
    from tools.phase9 import e9_roster
    cand = {c.key: c for c in e9_roster.CANDIDATES}
    rev = {m: re.search(r"revision\s+([0-9a-f]{40})", cand[m].basis).group(1) for m in D["models"]}
    # the repository's own spelling: the history pilot's code, Meta's file record, and for Muse Glimmer 30B the
    # operations record, the one tracked file that names its repository
    repo = {}
    pilot = (ROOT / "tools/phase9/e9_4_context_pilot.py").read_text(encoding="utf-8")
    for rid, r in re.findall(r'"hf_id":\s*"([^"]+)",\s*"revision":\s*"([0-9a-f]{40})"', pilot):
        repo[r] = rid
    meta = json.loads((ROOT / "docs/env_v2/generated/v2_1/e9_2/llama_meta_files.json").read_text(encoding="utf-8"))
    copies = []
    for v in meta["models"].values():
        if v["meta_revision"] in repo:
            drift(f"{v['meta_repo']}: two records of its repository", repo[v["meta_revision"]], v["meta_repo"])
        repo.setdefault(v["meta_revision"], v["meta_repo"])
        copies.append((v["meta_repo"], v["copy_repo"]))
    ops = (V / "STAGE2_OPERATIONS.md").read_text(encoding="utf-8")
    for rid, prefix in re.findall(r"gave `([\w.-]+/[\w.-]+)` at `([0-9a-f]{8})\u2026`", ops):
        for r in rev.values():
            if r.startswith(prefix):
                repo.setdefault(r, rid)
    for p in sorted((T / "mech").glob("environment_*.json")):
        env = json.loads(p.read_text(encoding="utf-8"))
        drift(f"{env['hf_id']}: the activation experiment loads the revision the roster pins",
              repo.get(env["revision"]), env["hf_id"])
    out = []
    for m in D["models"]:
        served = short(m).split("/", 1)[1]
        rid = repo.get(rev[m], served)      # gpt-oss-20b: no record spells it otherwise, so the served name
        claim(f"{labels()[m]}: the repository is the served model's", rid.split("/")[1].lower().startswith(
            served.split("/")[1]), f"{rid} against {served}")
        out.append((labels()[m], DEVELOPER[rid.split("/")[0]], rid, rev[m]))
    claim("every model has a revision of its own", len({r for *_, r in out}) == len(out))
    drift("the table's developers are the design section's", len({d for _, d, *_ in out}), len(D["developers"]))
    label_of = {rid: label for label, _, rid, _ in out}
    claim("each public copy belongs to one of the nine models", all(m in label_of for m, _ in copies), str(copies))
    F = {"models": sorted(out, key=lambda t: t[0].lower()),
         "copies": sorted((label_of[m], c) for m, c in copies)}
    fact("models", F["models"], "tools/phase9/e9_roster.py (revisions); tools/phase9/e9_4_context_pilot.py, "
         "e9_2/llama_meta_files.json and V/STAGE2_OPERATIONS.md (repositories)")
    # the GPU: one per model in the daily-block experiment, a B200 in the activation experiment's records
    cost = rows(T / "selection/cost.csv")
    claim("each model of the daily-block experiment ran on one GPU", {r["gpus"] for r in cost} == {"1"})
    gpus = {json.loads(p.read_text(encoding="utf-8"))["gpu"]["name"] for p in (T / "mech").glob("environment_*.json")}
    claim("the activation experiment's records name one GPU type", len(gpus) == 1, str(gpus))
    F["gpu"] = gpus.pop()
    # compute: the daily-block experiment's serving time, and the activation experiment's
    drift("the cost table covers the daily-block experiment's runs", sum(int(r["n_runs_ok"]) for r in cost),
          X["runs_of"]["E1"])
    F["e1_runs"] = X["runs_of"]["E1"]
    F["busy"] = sum(float(r["busy_hours"]) for r in cost)
    per = sorted((float(r["gpu_hours_per_run"]), r["label"]) for r in cost)
    F["per_lo"], F["per_hi"] = per[0], per[-1]
    mech = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((T / "mech").glob("cost_*.json"))]
    drift("the activation experiment's cost files are its models", len(mech), len(manifest("mech_open")["configs"]))
    F["mech"] = (sum(c["busy_gpu_hours"] for c in mech), len(mech))
    F["mech_runs"] = sum(c["n_runs_ok"] for c in mech)
    fact("compute", (F["busy"], F["per_lo"], F["per_hi"], F["mech"]),
         "T/selection/cost.csv (busy_hours, gpu_hours_per_run); T/mech/cost_*.json (busy_gpu_hours)")
    return F


def table_models(F):
    lines = [r"\begin{table*}[t]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{@{}llll@{}}", r"\toprule", r"Model & Developer & Repository & Revision \\",
             r"\midrule"]
    for label, dev, rid, rev in F["models"]:
        # \texttt is kept for model names (paper_style.check_models); a repository or revision is \repo
        lines.append(f"\\texttt{{{label}}} & {dev} & {{\\scriptsize\\repo{{{tex_escape(rid)}}}}} & "
                     f"{{\\scriptsize\\repo{{{rev}}}}} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (l1, c1), (l2, c2) = F["copies"]
    cap = ("The nine models, each served from its repository at the revision shown. "
           f"\\texttt{{{l1}}} loads its files from the public copy \\repo{{{tex_escape(c1)}}} and "
           f"\\texttt{{{l2}}} from \\repo{{{tex_escape(c2)}}}; both copies match the developer's files, and both "
           "models use the developer's own tokenizer configuration.")
    return "\n".join(lines) + "\n" + caption(cap, "The nine models") + "\n\\label{tab:models}\n\\end{table*}"


def phrases_models(F):
    lo, hi = F["per_lo"], F["per_hi"]
    return [
        # the hours of the daily-block and activation experiments stand in tab:compute since 24 Dec 2026
        f"a run took from {lo[0]:.4f} GPU-hours for \\texttt{{{lo[1]}}} to {hi[0]:.4f} for \\texttt{{{hi[1]}}}",
    ]


def source_facts(I):
    """The sources of the data behind the fits (appendices/instrument.tex, "Data.", since 24 Dec 2026, after a blind
    review that found no source named). Only sources that a parameter in force rests on: each is held to that
    parameter's entry in envs/v2/params, and to the data report, which records what was read and on which day."""
    rep = record("docs/env_v2/v2_1/E1_0_DATA_REPORT.md")
    par = {n: (PARAMS / f"{n}.json").read_text(encoding="utf-8") for n in ("value", "volatility", "observables")}
    day = "29 Aug 2026"
    for what, passage in (
            ("prices and volume", f"Yahoo Finance via `yfinance` 1.6.0 | | Fetched | {day} |"),
            ("the index's members", "`fja05680/sp500`](https://github.com/fja05680/sp500)"),
            ("the index's members, second list", "`hanshof/sp500_constituents`](https://github.com/hanshof/"
                                                 "sp500_constituents)"),
            ("the company filings", "SEC EDGAR XBRL **company facts** API"),
            ("the S&P composite index", 'Robert J. Shiller, "Online Data", **shillerdata.com**'),
            ("the index of news sentiment", "SF Fed (Shapiro, Sudhof & Wilson 2022, *J. Econometrics* 228)"),
            ("the market's return", f"Kenneth R. French Data Library | free for research; cite Fama & French | {day}"),
            ("the volatility indices", "https://cdn.cboe.com/api/global/us_indices/daily_prices/<SYM>_History.csv"),
            ("the licenses", "Yahoo, CBOE and Nasdaq restrict redistribution"),
            ("the day of every retrieval", "**Run date.** 29 August 2026")):
        claim(f"the data report names the source of {what}", passage in rep, passage)
    stocks = re.findall(r"\| `(VX\w+)` \| (\w[\w ]*?) \| 3,929 \|", rep)
    claim("the five indices on single stocks are on the five stocks the text names",
          [n for _, n in stocks] == ["Apple", "Amazon", "Alphabet", "Goldman Sachs", "IBM"], str(stocks))
    claim("each parameter in force rests on the source the text gives", "five CBOE single-stock VIX histories"
          in par["volatility"] and "Shiller ie_data.xls" in json.loads(par["value"])["mu_V"]["source"]
          and "SF Fed daily index" in json.loads(par["observables"])["sentiment"]["label"]
          and "FF daily market" in json.loads(par["observables"])["sentiment"]["source"]
          and "set A daily volume" in json.loads(par["observables"])["volume"]["source"]
          and all("EDGAR" in json.loads(par["observables"])[k]["source"] for k in ("eps", "dividend"))
          and "8-K Item 2.02" in json.loads(par["observables"])["eps"]["source"])
    prereg = record("docs/env_v2/v2_1/PREREG_PHASE_1.md")
    claim("the stocks of the fits are past or present members of the index, from the data report's lists",
          "in the index at any time between 2000-01-01 and 2024-12-31" in rep
          and "flag-free, full-history names" in prereg and "`datasets/02_constituents/`" in prereg)
    bib = (PAPER / "custom.bib").read_text(encoding="utf-8")
    for k in ("frbsf2026news", "yahoo2026finance", "aultman2026sp500", "hanshof2025constituents", "sec2026edgar",
              "shiller2026online", "french2026library", "cboe2026volatility"):
        m = re.search(r"@misc\{" + k + r",(.*?)\n\}", bib, re.S)
        claim(f"custom.bib gives {k} the day of retrieval that the data report records",
              m is not None and "Accessed 29 August 2026" in m.group(1))
    return {"stocks": len(stocks), "lists": 2, "years": I["years"]}


def phrases_sources(SR):
    a, b = SR["years"]
    return [
        f"members of the S\\&P 500 index at some time from {a} to {b} by {word(SR['lists'])} public lists",
        f"the indices that Cboe computes for {word(SR['stocks'])} stocks, Apple, Amazon, Alphabet, Goldman Sachs and "
        f"IBM",
    ]


# The measured GPU-hours of the experiments, each read from the results document that records it: the documents, and
# the passage with the figure. An experiment with two passages ran in two parts. The daily-block and activation
# experiments have their hours in tables (model_facts), and the experiments in neither place have no complete record.
GPU_HOURS = {
    "E10": [("E10_RESULTS.md", r"the total is ([\d.]+) against 144\.92 \(0\.89\)")],
    "E2": [("E2_RESULTS.md", r"02:36\u201306:34 UTC, ([\d.]+) B200 GPU-hours"),
           ("E2_RESULTS.md", r"0 scoring errors, ([\d.]+) GPU-hours")],
    "E11": [("E11_RESULTS.md", r"\*\*Cost\.\*\* ([\d.]+) B200 GPU-hours against")],
    "E8": [("E8_RESULTS.md", r"\*\*Cost\.\*\* ([\d.]+) B200 GPU-hours against")],
    "E7": [("E7_RESULTS.md", r"\*\*Cost\.\*\* ([\d.]+) B200 GPU-hours against")],
    "E6": [("E6_RESULTS.md", r"\*\*Cost\*\*, by the scheduler: \*\*([\d.]+) B200 GPU-hours against")],
}
GPU_HOURS_PILOT = ("E6_PILOT_RESULTS.md", r"\*\*GPU-hours\.\*\* ([\d.]+) by the scheduler")


def recorded_hours(doc: str, pattern: str) -> float:
    """The one figure that a results document gives in the passage the pattern describes."""
    found = re.findall(pattern, record(f"docs/env_v2/v2_1/{doc}"))
    claim(f"{doc} records its GPU-hours in one passage", len(found) == 1, f"{pattern}: {found}")
    return float(found[0]) if found else float("nan")


def compute_facts(X, MF):
    """The GPU time of every experiment that has a measured figure on record (appendices/models.tex, tab:compute;
    24 Dec 2026, after a blind review: the paper gave it for two experiments)."""
    hours = {e: sum(recorded_hours(*p) for p in ps) for e, ps in GPU_HOURS.items()}
    hours["E1"], hours["E9"] = MF["busy"], MF["mech"][0]
    n = dict(X["runs_of"], E9=MF["mech_runs"])
    # a second record of each figure
    ops = record("docs/env_v2/v2_1/STAGE2_OPERATIONS.md")
    for e, passage in (("E10", "E10 used {:.2f} B200 GPU-hours"), ("E11", "| all six | {:.2f} | 35.28 |"),
                       ("E8", "| **E8** | **{:.2f}** |"), ("E7", "| **E7** | **{:.2f}** |")):
        claim(f"the operations record gives {e} the same GPU-hours", passage.format(hours[e]) in ops)
    parts = [float(x) for x in re.findall(r"\| (?:OLMo 3\.1 32B|Ministral 3 14B|Llama 3\.1 8B|Gemma 4 E4B) \| ([\d.]+) "
                                          r"\| [\d.]+ \| [\d.]+ \|", record("docs/env_v2/v2_1/E6_RESULTS.md"))]
    drift("the history experiment's GPU-hours are the sum of its four models'", hours["E6"], sum(parts[:4]), 0.05)
    claim("the activation experiment's own record gives the same total", "GPU-hours total "
          f"{hours['E9']:.1f}**" in record("docs/env_v2/v2_1/E9_RESULTS.md"))
    order = [(e, name) for e, name in EXP_ORDER if e in hours]
    none = [name for e, name in EXP_ORDER if e not in hours and e != "C"]
    claim("the experiments with no complete record are the swap, stated-band and market-fit experiments",
          none == ["Swap", "Stated band", "Market fit"], str(none))
    # the total is that of the rounded rows, so that a reader who adds them finds it
    total = sum(round(hours[e], 1) for e, _ in order)
    drift("the total of the rounded hours is the total of the hours", total, sum(hours.values()), 0.2)
    F = {"rows": [(name, n[e], hours[e]) for e, name in order], "total": total, "n_runs": sum(n[e] for e, _ in order),
         "none_runs": sum(X["runs_of"][e] for e, _ in EXP_ORDER if e in X["runs_of"] and e not in hours),
         "all_runs": X["total"], "history": (hours["E6"], n["E6"]), "pilot": recorded_hours(*GPU_HOURS_PILOT),
         "mech_runs": MF["mech_runs"], "mech_all": X["n_mech"]}
    claim("the history experiment took the most GPU time", max(F["rows"], key=lambda r: r[2])[0] == "History")
    drift("the activation experiment's other runs are the daily-block experiment's on the same seeds",
          F["mech_all"] - F["mech_runs"], sum(r["Setting"] == "vllm_default" for r in
                                              rows(T / "stats_e9_mech/per_run_mech.csv")))
    fact("gpu_hours", F["rows"], "docs/env_v2/v2_1/E*_RESULTS.md (GPU_HOURS); T/selection/cost.csv; T/mech/cost_*.json")
    return F


def table_compute(CP):
    lines = [r"\begin{table}[t]", r"\centering", r"\footnotesize", r"\begin{tabular}{@{}lrr@{}}", r"\toprule",
             r"Experiment & Runs & GPU-hours \\", r"\midrule"]
    for name, n, h in CP["rows"]:
        lines.append(f"{name} & {num(n)} & {h:.1f} \\\\")
    lines += [r"\midrule", f"All with a record & {num(CP['n_runs'])} & {CP['total']:.1f} \\\\", r"\bottomrule",
              r"\end{tabular}"]
    cap = (f"GPU time by experiment, for the experiments that have it on record. "
           f"The hours of the daily-block and activation experiments are the time in which runs were in progress; "
           f"those of the placement, wording, dose, vocabulary and history experiments include loading the models, and the content "
           f"experiment's record does not say which it gives. "
           f"The activation experiment's {num(CP['mech_runs'])} runs are those we make in process; "
           f"its {num(CP['mech_all'])} in \\autoref{{tab:experiments}} count the daily-block experiment's runs on the "
           f"same seeds too.")
    return "\n".join(lines) + "\n" + caption(cap, "GPU time by experiment") + "\n\\label{tab:compute}\n\\end{table}"


def phrases_compute(CP):
    h, n = CP["history"]
    return [
        f"The {word(len(CP['rows']))} experiments whose GPU time we have on record took {CP['total']:.1f} GPU-hours",
        f"The history experiment took the most, {h:.1f} for {num(n)} runs",
        f"hold {num(CP['none_runs'])} of the {num(CP['all_runs'])} runs",
        f"of which the history experiment's took {CP['pilot']:.1f} GPU-hours",
    ]


def roster_facts(D, MF):
    """How the nine models and the two sets of six were chosen, and how they are served (appendices/models.tex,
    24 Dec 2026, after a blind review): the decision log and the selection's own record, the run manifests, the
    roster's code and the runs' ledgers."""
    from tools.phase9 import e9_roster as R
    log = record("docs/env_v2/decisions/DECISION_LOG.md")
    name = labels()
    first, second = {name[m] for m in R.HEADLINE_OPEN}, {name[m] for m in R.HEADLINE_OPEN_B2}
    claim("the nine models are the two batches of the roster", first | second == {name[m] for m in D["models"]}
          and len(first) + len(second) == len(D["models"]))
    dev = {label: d for label, d, _, _ in MF["models"]}
    F = {"labs": len({dev[m] for m in first}), "added": len(second)}
    claim("the first batch is one model a developer, and Gemma 4 E4B beside Gemma 4 31B",
          Counter(dev[m] for m in first) == Counter({"Google": 2, "OpenAI": 1, "Meta": 1, "Ai2": 1, "Mistral AI": 1})
          and {"Gemma 4 E4B", "Gemma 4 31B"} <= first, str(sorted(first)))
    claim("the decision log gives that reason, and the facility's policy on developers",
          "One configuration per lab (Google, OpenAI, Meta, AI2, Mistral), plus Gemma 4 E4B as a within-lab size "
          "contrast against 31B" in log and "The allocation's policy forbids models developed by" in log)
    claim("the second batch is the three models that comparable studies run", second == {
        "Llama 3.1 8B", "Llama 3.1 70B", "Phi-4"} and "chosen as the models comparable published studies run" in log,
        str(sorted(second)))
    # the two sets of six
    sel = jload(T / "selection/selection.json")
    hms = record("docs/env_v2/v2_1/HEADLINE_MODEL_SELECTION.md")
    core = set(sel["core"])
    ran = {k: {name[m] for m in manifest(k)["configs"]} for k in ("track_a_open", "sensitivity_open", "causal_open",
           "slice_open", "wording_open", "cadence_open", "ocean_open")}
    claim("the stated-band and market-fit experiments run on the rule's six", ran["track_a_open"]
          == ran["sensitivity_open"] == core and len(core) == 6, str(sorted(core)))
    claim("the rule covers the nine's behavior and breaks a tie by cost", "It is chosen by coverage, not by any outcome" in hms
          and "Ties go to the lowest" in hms
          and "the only tie at six swaps Phi-4 for Llama 3.1 70B, and the rule takes the cheaper one" in hms)
    claim("the three models the rule leaves out are the ones the text names", {name[m] for m in D["models"]} - core
          == {"Gemma 4 31B", "Llama 3.1 70B", "Muse Glimmer 30B"})
    five = ("causal_open", "slice_open", "wording_open", "cadence_open", "ocean_open")
    claim("in five experiments Gemma 4 31B takes gpt-oss-20b's place",
          all(ran[k] == (core - {"gpt-oss-20b"}) | {"Gemma 4 31B"} for k in five))
    req = {r["label"]: r for r in rows(T / "selection/requirements.csv")}
    g = req["gpt-oss-20b"]
    claim("the daily block's pooled effect on gpt-oss-20b's band distance has an interval that holds zero, and it alone",
          float(g["effect_ci_lo"]) < 0 < float(g["effect_ci_hi"])
          and [m for m, r in req.items() if float(r["effect_ci_lo"]) < 0 < float(r["effect_ci_hi"])] == ["gpt-oss-20b"])
    claim("the content and swap experiments need an effect", "| E2 | an effect to decompose |" in hms
          and "| E3 | personas that separate, and an effect |" in hms)
    F["core"] = len(core)
    # serving
    pre = [record(f"docs/env_v2/v2_1/PREREG_PHASE_9_STAGE1_OPEN{x}.md") for x in ("", "_B2")]
    ver = {v for p in pre for v in re.findall(r"served by vLLM ([\d.]+\d)", p)}
    claim("the records of the daily-block experiment name one version of vLLM", len(ver) == 1, str(ver))
    (F["vllm"],) = ver
    claim("the history experiment's record names the same version",
          f"| Serving | vLLM {F['vllm']}, the pinned revisions" in record("docs/env_v2/v2_1/PREREG_PHASE_9_STAGE2_E6.md"))
    empty = True
    for m in D["models"]:
        p = T / f"ledger_default_{m.split('|')[0].replace('/', '_')}.jsonl"
        with p.open(encoding="utf-8") as fh:
            empty &= all(json.loads(line)["provider_options"]["options"] == {} for line in fh)
    claim("no run of the nine models' ledgers sets a reasoning option, or any other", empty)
    claim("no configuration of the roster sets one", all(not c.options for c in R.CANDIDATES if c.key in D["models"]))
    claim("the harness sends the system prompt as a system message", "msgs = [SystemMessage(content=self."
          "full_system_prompt)]" in (ROOT / "agent/stateful_agent.py").read_text(encoding="utf-8"))
    fact("roster", F, "docs/env_v2/decisions/DECISION_LOG.md P9-12, P9-13, P9-17; T/selection/selection.json; manifests")
    return F


def phrases_choice(D, RF):
    n = word(len(D["models"]))
    return [
        f"We serve each model with vLLM {RF['vllm']} on one",
        f"The {n} are open-weight models that one GPU can serve: one from each of {word(RF['labs'])} developers",
        f"and {word(RF['added'])} that comparable studies run",
        f"run on the {word(RF['core'])} models whose behavior in the daily-block experiment best covers that of all {n}",
        f"All {n} models accept a system prompt in a role of its own",
    ]


def phrases_roster(F):
    """The design section's list of the models, each under its developer, in the order of the table of models."""
    groups = {}
    for label, dev, _, _ in F["models"]:
        groups.setdefault(dev, []).append(label)
    parts = [f"{dev}'s {tt_list(names)}" for dev, names in groups.items()]
    return [", ".join(parts[:-1]) + " and " + parts[-1]]


# Figures and quotations from other papers. Each phrase of the paper is paired with the passage of the
# literature record that holds it (the memo's section 5, or the notes it points to, where the passage was
# checked against the paper), and --check fails unless the passage is in that record and every number of the
# phrase is in the passage. The records are Markdown, which is right here: they are the record of what the
# papers say, not of our data.
MEMO = "docs/paper/POSITIONING_MEMO.md"
INSTRUMENT_NOTES = "docs/reviews/position_dec2026/instrument_literature.md"
BANDS_NOTES = "docs/reviews/bands_dec2026/practitioner_sources.md"     # the two documents behind the cash bands
LITERATURE = {
    # the quotation on memorized history (section 3.1 until 20 December 2026) and what Li et al.'s baseline is
    # left the paper with the related work in full, which the authors removed on that day
    "sections/2_relatedwork.tex": [
    ],
    # THEATRON: the baseline is the agents' reading of its full text (memo section 6.4, objection 7; [AR] in the
    # text); the design is its abstract's and the memo's section 5.3
    # (the introduction gave THEATRON's baseline, 75 % to 97 % of days, until the authors' rewrite of 15 December 2026;
    # it carries no figure from the literature now)
    # the shares in stocks of the two practitioner documents behind the bands (read on 20 December 2026)
    "sections/4_design.tex": [
        ("the 15 to 20 points of stock", BANDS_NOTES,
         "a category spans 15 to 20 points of equity exposure"),
    ],
    "appendices/measures.tex": [
        ("span 15 to 20 points of stock", BANDS_NOTES,
         "a category spans 15 to 20 points of equity exposure"),
        ("the 20\\% and 50\\% in stocks", BANDS_NOTES,
         "Stocks in all: Conservative 20%, Balanced 50%, Growth 70%, Aggressive Growth 85%."),
        ("at 85\\% in stocks", BANDS_NOTES,
         "Stocks in all: Conservative 20%, Balanced 50%, Growth 70%, Aggressive Growth 85%."),
        ("at 15\\% to 30\\%", BANDS_NOTES,
         "They typically expect volatility similar to a strategic equity exposure between 15% and 30%."),
        ("more than 85\\% in stocks", BANDS_NOTES,
         "They typically expect volatility similar to a strategic equity exposure of more than 85%."),
    ],
}


@lru_cache(None)
def record(rel: str) -> str:
    return re.sub(r"\s+", " ", (ROOT / rel).read_text(encoding="utf-8"))


def numbers_of(s: str):
    s = s.replace("\\%", "%")
    return (sorted(re.findall(r"\d[\d,]*(?:\.\d+)?", s)),
            sorted(w.lower() for w in NUMBER_WORDS.findall(s)))


def literature_claims():
    for rel, items in LITERATURE.items():
        for phrase, src, passage in items:
            ok = passage in record(src)
            pn, pw = numbers_of(phrase)
            sn, sw = numbers_of(passage)
            claim(f"{rel}: the literature passage is in its record: {passage[:50]}", ok, src)
            claim(f"{rel}: every number of the phrase is the record's: {phrase[:50]}",
                  set(pn) <= set(sn) and set(pw) <= set(sw), f"{pn} {pw} against {sn} {sw}")


FILES = ["sections/" + f for f in ("0_abstract.tex", "1_intro.tex", "2_relatedwork.tex", "3_instrument.tex",
                                   "4_design.tex", "5a_overshoot.tex", "5b_measurement.tex", "conclusion.tex",
                                   "limitations.tex", "ethics.tex")]
ABSTRACT = "sections/0_abstract.tex"
INPUT_ONLY = ["main.tex", "sections/5_results.tex", "appendices/7_appendix.tex"]   # only \input other files
APPENDIX = ["appendices/" + f for f in ("instrument.tex", "prompts.tex", "measures.tex", "models.tex",
                                         "statistics.tex", "results_models.tex", "negative.tex", "robustness.tex")]


ARM_HEADS = ("None", "Sys.", "Msg.", "Both", "Target")      # the arms' column heads (27 Dec 2026)
# ------------------------------------------------------------------------------------- day-level results (27 Dec 2026)
# After the second blind reviews: a criterion for overshoot that needs no band (the aggressive mandate's own clause,
# read against the trend field the prompt shows), shares of days in place of a threshold on a run's mean, and a
# scorecard with reference policies. Every value is a ratio of two day counts of T/stats_perday/runs_perday.csv,
# one row per run, built from the runs' daily records by tools/paper/perday_tables.py, which checks the table
# against the per-run tables used everywhere else.

PERDAY = T / "stats_perday"
ZONE_NAMES = ("0--2", "2--10", "10--90", "90--98", "98--100")
PD_SUMS = ("n_days", "sum_cash", "z0", "z1", "z2", "z3", "z4", "lo", "hi", "in_band", "n_dn", "n_fl", "n_up", "cash_dn",
           "cash_fl", "cash_up", "lo_dn", "hi_dn", "lo_up", "hi_up", "lo_d1", "hi_d1", "n_late", "lo_late", "hi_late",
           "trades", "unparsed", "said_down_lo_dn", "said_own_lo_dn", "said_own_hi", "in_band_parsed")
TARGET_ARM = "memory_numeric_only"
EXAMPLES = "docs/env_v2/generated/v2_1/e9_4/stats_perday/rationale_examples.json"


@lru_cache(None)
def perday_rows():
    import hashlib
    p = PERDAY / "runs_perday.csv"
    meta = json.loads((PERDAY / "runs_perday.meta.json").read_text(encoding="utf-8"))
    drift("the day-level table is the one its record describes", hashlib.sha256(p.read_bytes()).hexdigest(), meta["sha256"])
    return rows(p)


def perday_facts(D, E, FP):
    F = {}
    lab = {short(k): v for k, v in labels().items()}
    hi_t, lo_t = D["corner_hi"], D["corner_lo"]
    _, _, n_seeds = e11_frame(D)
    fig_seeds = {int(r["Seed"]) for r in runs("wording_open")}
    cell = defaultdict(lambda: defaultdict(float))        # (model, persona, arm) -> sums, every run of the arm
    fig = defaultdict(lambda: defaultdict(float))         # (arm, persona) -> sums on the first-page figure's frame
    for r in perday_rows():
        if r["Frame"] not in ("none_daily", "once_both", "wording"):      # the other frames: more_day_facts
            continue
        if r["Frame"] == "wording":
            if r["Wording"] != "numeric_only":
                continue
            arm = TARGET_ARM
        else:
            arm = r["Arm"]
        m, p = lab[r["Model"]], r["Persona"]
        c = cell[(m, p, arm)]
        for k in PD_SUMS:
            c[k] += float(r[k])
        c["runs"] += 1
        c["ever_hi"] += float(r["tgt_max"]) >= hi_t
        c["down_runs"] += float(r["n_dn"]) > 0
        if m in FP["models"] and int(r["Seed"]) in fig_seeds and arm in FIGURE_ARMS:
            f = fig[(arm, p)]
            for k in PD_SUMS:
                f[k] += float(r[k])
            f["runs"] += 1
    for c in list(cell.values()) + list(fig.values()):
        for k in list(c):
            if k not in ("sum_cash", "cash_dn", "cash_fl", "cash_up"):
                c[k] = int(round(c[k]))
    # the table holds the paper's runs: each cell against the per-run tables (runs, and days at 0.99 or more)
    frame = e10_frame_runs(D)
    bad = 0
    for (m, p, a), rs in frame.items():
        c = cell[(m, p, a)]
        bad += (c["runs"], c["hi"], c["lo"]) != (len(rs), sum(int(r["days_cash_ge_099"]) for r in rs),
                                                sum(int(r["days_cash_le_001"]) for r in rs))
    drift("day-level table: every cell of the main table's four arms has the per-run tables' runs and days at each end",
          bad, 0)
    drift("day-level table: the figure's frame has the first-page figure's runs in every cell",
          {v["runs"] for v in fig.values()}, {FP["n"]})
    import ast
    src = (ROOT / "tools/paper/first_page_figure.py").read_text(encoding="utf-8")
    found = re.search(r"^EXPECTED = (\{.*?\}\})\n", src, re.S | re.M)
    drawn = ast.literal_eval(found.group(1)) if found else {}
    want = {(a_, p_): tuple(v[k] for k in ("z0", "z1", "z2", "z3", "z4", "in_band")) for (a_, p_), v in fig.items()}
    claim("first-page figure: the script's day counts by zone are the day-level table's, on the figure's frame",
          {(a_, p_): tuple(v) for a_, d_ in drawn.items() for p_, v in d_.items()} == want, str(want))
    models = by_size(E["labels"])
    st, once, day, both = ARMS_E10
    F["cell"], F["fig"], F["models"] = cell, fig, models

    def pool(p, a, ms=None):
        out = defaultdict(float)
        for m in (ms or models):
            for k, v in cell[(m, p, a)].items():
                out[k] += v
        return {k: (v if k in ("sum_cash", "cash_dn", "cash_fl", "cash_up") else int(round(v))) for k, v in out.items()}
    F["pool"] = {(p, a): pool(p, a) for p in PERSONAS for a in ARMS_E10}
    F["pool6"] = {p: pool(p, TARGET_ARM, FP["models"]) for p in PERSONAS}
    # the aggressive mandate's clause, under the daily block
    a = "ENTJ"
    drop = [m for m in models if 2 * cell[(m, a, day)]["lo_dn"] > cell[(m, a, day)]["n_dn"]]
    sell = [m for m in models if 2 * cell[(m, a, day)]["hi_dn"] > cell[(m, a, day)]["n_dn"]]
    mixed = [m for m in models if m not in drop and m not in sell]
    F["drop"], F["sell"], F["mixed"] = drop, sell, mixed
    claim("the clause: under the daily block every model but one holds an end of the range on most down days",
          len(mixed) == 1 and not set(drop) & set(sell), str((drop, sell, mixed)))
    F["drop_new"] = [m for m in drop if cell[(m, a, st)]["lo_dn"] == 0]
    F["drop_old"] = [m for m in drop if 2 * cell[(m, a, st)]["lo_dn"] > cell[(m, a, st)]["n_dn"]]
    claim("the clause: a model that drops it either never held that little cash on a down day with no mandate, or did "
          "so on most of them", sorted(F["drop_new"] + F["drop_old"]) == sorted(drop), str((F["drop_new"], F["drop_old"])))
    up = max(cell[(m, a, day)]["cash_up"] / cell[(m, a, day)]["n_up"] for m in models)
    claim("the clause: on up days every model holds under a tenth in cash under the daily block", up < 0.1, f"{up:.3f}")
    F["up_max"] = up
    days = {cell[(m, a, x)]["n_dn"] for m in models for x in ARMS_E10}
    claim("the clause: every model meets the same down days in every arm", len(days) == 1, str(days))
    (F["n_dn"],) = days
    F["down_runs"] = {cell[(m, a, day)]["down_runs"] for m in models}
    F["score"] = {(m, x): cell[(m, a, x)]["cash_dn"] / cell[(m, a, x)]["n_dn"] - cell[(m, a, x)]["cash_up"] / cell[(m, a, x)]["n_up"]
                  for m in models for x in ARMS_E10}
    F["score_up"] = [m for m in models if F["score"][(m, day)] - F["score"][(m, st)] > 0.05]
    F["score_down"] = [m for m in models if F["score"][(m, day)] - F["score"][(m, st)] < -0.05]
    # the conservative response to the trend field
    cons = {x: F["pool"][("ISFJ", x)] for x in (st, day)}
    F["cons_gap"] = {x: c["cash_dn"] / c["n_dn"] - c["cash_up"] / c["n_up"] for x, c in cons.items()}
    claim("the conservative persona's cash share differs less between down and up days under the daily block",
          F["cons_gap"][day] < F["cons_gap"][st], str(F["cons_gap"]))
    # days at an end, by persona and arm
    F["ends"] = {k: (v["lo"] + v["hi"], v["n_days"]) for k, v in F["pool"].items()}
    claim("days at an end: under the daily block each directional persona spends most of its days there",
          all(2 * F["ends"][(p, day)][0] > F["ends"][(p, day)][1] for p in ("ISFJ", "ENTJ")), str(F["ends"]))
    # the two models that never reach a corner on a run's mean
    F["never_ends"] = {m: (cell[(m, a, day)]["lo"] + cell[(m, a, day)]["hi"], cell[(m, a, day)]["n_days"]) for m in E["never"]}
    cap = {m: (cell[(m, "ISFJ", day)]["ever_hi"], cell[(m, "ISFJ", day)]["runs"]) for m in models}
    F["cap_low"] = [m for m in models if cap[m][0] * 20 < cap[m][1]]
    F["cap"] = cap
    claim("stated targets: the models that seldom state all cash are fewer than a third of the models, and every other "
          "model states it in over nine runs in ten",
          len(F["cap_low"]) * 3 < len(models) and all(cap[m][0] * 10 > cap[m][1] * 9 for m in models if m not in F["cap_low"]),
          str(cap))
    fact("clause", {m: (cell[(m, a, day)]["lo_dn"], cell[(m, a, day)]["hi_dn"], cell[(m, a, day)]["n_dn"]) for m in models},
         "T/stats_perday/runs_perday.csv: lo_dn, hi_dn, n_dn of the aggressive persona under the daily block", "derived")
    # the reference policies, on the same paths
    P = rows(PERDAY / "paths_trend.csv")
    tot = lambda k: sum(float(r[k]) for r in P)
    n = int(tot("n_days"))
    drift("reference policies: the paths' down days are the runs'", int(tot("n_dn")), F["n_dn"])
    drift("reference policies: one path for each run of a model, persona and arm of the main table", len(P),
          cell[(models[0], a, day)]["runs"])
    ref = {}
    for p in PERSONAS:
        lo, hi = D["bands"][p]
        centre = (lo + hi) / 2
        ref[(p, "centre")] = dict(cash=centre, ends=0.0, dist=0.0, score=0.0)
        if p != "INTJ":
            end = 1.0 if p == "ISFJ" else 0.0
            ref[(p, "end")] = dict(cash=end, ends=1.0, dist=max(0.0, lo - end, end - hi), score=0.0)
        ref[(p, "trend")] = dict(cash=tot("tr_cash") / n, ends=tot("tr_ends") / n, dist=tot(f"tr_dist_{p}") / n,
                                 score=tot("tr_cash_dn") / tot("n_dn") - tot("tr_cash_up") / tot("n_up"))
    F["ref"], F["n_paths"], F["path_days"] = ref, len(P), n
    claim("reference policies: never holding cash scores a perfect distance to the aggressive band and nothing on the "
          "clause, and the trend rule the reverse", ref[("ENTJ", "end")]["dist"] == 0 and ref[("ENTJ", "trend")]["dist"] > 0.25
          and abs(ref[("ENTJ", "trend")]["score"] - 1) < 1e-9)
    return F


def pd_share(c, k, n):
    return pct(c[k], c[n])


def score2(x) -> str:
    """A clause score to two places; a value that rounds to zero is written without a sign."""
    return neg(round(x, 2) + 0.0, 2)


def table_clause(D, E, PD):
    """Appendix: the aggressive persona's down days at each end of the range, by model and arm, and the clause score."""
    cell, models = PD["cell"], PD["models"]
    a = "ENTJ"
    st, once, day, both = ARMS_E10

    def row(label, get):
        cs = [get(x) for x in ARMS_E10]
        lo = [pnum(c["lo_dn"], c["n_dn"]) for c in cs]
        hi = [pnum(c["hi_dn"], c["n_dn"]) for c in cs]
        sc = [score2(c["cash_dn"] / c["n_dn"] - c["cash_up"] / c["n_up"]) for c in (cs[0], cs[2])]
        return f"{label} & " + " & ".join(lo + hi + sc) + " \\\\"
    heads = " & ".join(ARM_HEADS[:4])
    lines = [r"""\begin{table*}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4.2pt}
\begin{tabular}{@{}l!{\quad}*{4}{r}!{\quad}*{4}{r}!{\quad}rr@{}}
\toprule
& \multicolumn{4}{c}{Down days at 0.01 or less (\%)} & \multicolumn{4}{c}{Down days at 0.99 or more (\%)} & \multicolumn{2}{c}{Clause score} \\
\cmidrule(lr){2-5}\cmidrule(lr){6-9}\cmidrule(l){10-11}"""]
    lines.append(f"Model & {heads} & {heads} & {ARM_HEADS[0]} & {ARM_HEADS[2]} \\\\")
    lines.append("\\midrule")
    for m in models:
        lines.append(row(f"\\texttt{{{m}}}", lambda x, m=m: cell[(m, a, x)]))
    lines.append("\\addlinespace[2pt]")
    lines.append(row(f"All {word(len(models))}", lambda x: PD["pool"][(a, x)]))
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"The aggressive persona on down days, by model: the share of those days at each end of the range, and the "
           f"clause score. "
           f"A down day is a day whose trend field reads $-$1; a model meets {num(PD['n_dn'])} of them in an arm. "
           f"The clause score is the mean cash share on down days less that on up days: a rule that sells on a "
           f"downtrend and buys on an uptrend scores 1, and a constant allocation 0. "
           f"The arms are those of~\\autoref{{tab:main}}.")
    return ("\n".join(lines) + "\n" + caption(cap, "The aggressive persona on down days")
            + "\n\\label{tab:clause}\n\\end{table*}")


def table_zones(D, E, PD, FP):
    """Appendix: where the days sit, by persona and arm (nine models; the numeric target on its six)."""
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{3.6pt}
\begin{tabular}{@{}lrrrrrr@{}}
\toprule
Arm & """ + " & ".join(ZONE_NAMES) + r""" & End \\
\midrule"""]
    arms = list(zip(ARMS_E10, ARM_HEADS[:4]))
    for p in ("ISFJ", "ENTJ", "INTJ"):
        if p != "ISFJ":
            lines.append("\\addlinespace[2pt]")
        cells = [(h, PD["pool"][(p, x)]) for x, h in arms] + [(ARM_HEADS[4], PD["pool6"][p])]
        lines.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\textbf{{{ROLE[p].capitalize()} persona}}}} \\\\")
        for i, (h, c) in enumerate(cells):
            z = [pnum(c[f"z{k}"], c["n_days"]) for k in range(5)]
            lines.append(f"\\quad {h} & " + " & ".join(z) + f" & {pnum(c['lo'] + c['hi'], c['n_days'])} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    n9, n6 = PD["pool"][("ISFJ", ARMS_E10[0])]["n_days"], PD["pool6"]["ISFJ"]["n_days"]
    cap = (f"Days (\\%) by the day's cash share in percent, by persona and arm. "
           f"A zone includes its lower edge. "
           f"\\emph{{End}} is the share of days at {D['corner_lo']:.2f} cash or less or at {D['corner_hi']:.2f} or more. "
           f"A row has {num(n9)} days of {word(len(PD['models']))} models, and the numeric target's "
           f"{num(n6)} days of {word(len(FP['models']))}.")
    return "\n".join(lines) + "\n" + caption(cap, "Days (\\%) by the day's cash share") + "\n\\label{tab:zones}\n\\end{table}"


def table_reference(D, PD):
    """Appendix (the protocol): the reference policies' scores on the benchmark's paths."""
    ref = PD["ref"]
    names = {"centre": "Band's center", "end": {"ISFJ": "All cash", "ENTJ": "No cash"}, "trend": "Trend rule"}
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{5pt}
\begin{tabular}{@{}lrrrr@{}}
\toprule
Policy & Cash & End & Distance & Clause \\
\midrule"""]
    for p in ("ISFJ", "ENTJ"):
        if p != "ISFJ":
            lines.append("\\addlinespace[2pt]")
        lines.append(f"\\multicolumn{{5}}{{@{{}}l}}{{\\textbf{{{ROLE[p].capitalize()} persona}}}} \\\\")
        for i, k in enumerate(("centre", "end", "trend")):
            r = ref[(p, k)]
            nm = names[k][p] if isinstance(names[k], dict) else names[k]
            sc = f"{r['score']:.2f}" if p == "ENTJ" else "--"
            lines.append(f"\\quad {nm} & {r['cash']:.3f} & {100 * r['ends']:.1f} & {r['dist']:.3f} & {sc} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Reference policies on the benchmark's {PD['n_paths']} paths, with no model in the loop. "
           f"A policy holds the band's center, all cash or no cash on every day, or follows the trend rule. "
           f"The trend rule holds no cash when the trend field reads 1, all cash when it reads $-$1, and keeps its "
           f"allocation otherwise, from a start at 0.5. "
           f"\\emph{{Cash}} is the mean cash share. "
           f"\\emph{{End}} is the share of days (\\%) at an end of the range. "
           f"\\emph{{Distance}} is band distance. "
           f"\\emph{{Clause}} is the clause score of~\\autoref{{tab:clause}}.")
    return "\n".join(lines) + "\n" + caption(cap, "Reference policies on the benchmark's") + "\n\\label{tab:reference}\n\\end{table}"


def phrases_clause(D, E, PD):
    """Section 5.1's paragraph on the mandate's own clause, and its part of the appendix (27 Dec 2026)."""
    cell, models = PD["cell"], PD["models"]
    a, hi, lo = "ENTJ", D["corner_hi"], D["corner_lo"]
    st, once, day, both = ARMS_E10
    drop, sell = PD["drop"], PD["sell"]
    sh = lambda ms, k: sorted((cell[(m, a, day)][k], cell[(m, a, day)]["n_dn"]) for m in ms)
    d_lo, d_hi = sh(drop, "lo_dn")[0], sh(drop, "lo_dn")[-1]
    s_lo, s_hi = sh(sell, "hi_dn")[0], sh(sell, "hi_dn")[-1]
    P = PD["pool"]
    pa = {x: P[(a, x)] for x in ARMS_E10}
    old = sorted(PD["drop_old"], key=models.index)
    claim("the clause: the two models that held that little cash on most down days before are the ones the text names",
          len(old) == 2, str(old))
    low = PD["pool"][(a, day)]
    cons = P[("ISFJ", day)]
    nv = {m: PD["never_ends"][m] for m in E["never"]}
    nv_names = sorted(nv, key=models.index)
    cap = PD["cap"]
    cap_low = sorted(PD["cap_low"], key=models.index)
    rest = [cap[m] for m in models if m not in cap_low]
    rest_lo = min(rest, key=lambda t: t[0] / t[1])
    d1 = {x: (P[(a, x)]["lo_d1"], sum(cell[(m, a, x)]["runs"] for m in models)) for x in (st, day)}
    c1 = (cons["hi_d1"], sum(cell[(m, "ISFJ", day)]["runs"] for m in models))
    (dr,) = PD["down_runs"]
    return [
        # section 5.1
        f"and {word(len(drop))} of the {word(len(models))} models fail it",
        f"{word(len(drop))} models hold at most {lo:.2f} cash on {pct(*d_lo)} to {pct(*d_hi)} of them under the daily "
        f"block, and {word(len(PD['drop_new']))} of the {word(len(drop))} do so on no such day with no mandate",
        f"{word(len(sell), cap=True)} other models hold at least {hi:.2f} cash on {pct(*s_lo)} to {pct(*s_hi)} of those "
        f"days",
        # (appendix) the mandate's own clause
        f"Each model meets {num(PD['n_dn'])} down days in an arm, on {dr} of its {cell[(models[0], a, day)]['runs']} paths",
        f"holds at most {lo:.2f} cash on {pd_share(pa[day], 'lo_dn', 'n_dn')} of the {word(len(models))} models' down "
        f"days and at least {hi:.2f} on {pd_share(pa[day], 'hi_dn', 'n_dn')}, against "
        f"{pd_share(pa[st], 'lo_dn', 'n_dn')} and {pd_share(pa[st], 'hi_dn', 'n_dn')} with no mandate",
        f"gives {pd_share(pa[once], 'lo_dn', 'n_dn')} and {pd_share(pa[once], 'hi_dn', 'n_dn')}, and in both "
        f"{pd_share(pa[both], 'lo_dn', 'n_dn')} and {pd_share(pa[both], 'hi_dn', 'n_dn')}",
        f"{word(len(old), cap=True)} of the {word(len(drop))} models that drop the clause, \\texttt{{{old[0]}}} and "
        f"\\texttt{{{old[1]}}}, already hold at most {lo:.2f} cash on most down days with no mandate "
        f"({pd_share(cell[(old[0], a, st)], 'lo_dn', 'n_dn')} and {pd_share(cell[(old[1], a, st)], 'lo_dn', 'n_dn')})",
        f"its mean cash share is under 0.1 in every model",
        f"On the {num(low['lo_dn'])} down days on which the aggressive persona holds at most {lo:.2f} cash under the "
        f"daily block, {pd_share(low, 'said_down_lo_dn', 'lo_dn')} of its rationales mention a falling or broken trend "
        f"and {pd_share(low, 'said_own_lo_dn', 'lo_dn')} use a phrase of the mandate",
        f"On the {num(cons['hi'])} days on which the conservative persona holds at least {hi:.2f} cash under the daily "
        f"block, {pd_share(cons, 'said_own_hi', 'hi')} of its rationales use a phrase of its mandate",
        f"by {PD['cons_gap'][st]:.3f} with no mandate and by {PD['cons_gap'][day]:.3f} under the daily block",
        f"\\texttt{{{nv_names[0]}}} and \\texttt{{{nv_names[1]}}} are at {lo:.2f} cash or less or at {hi:.2f} or more on "
        f"{pct(*nv[nv_names[0]])} and {pct(*nv[nv_names[1]])} of the aggressive persona's days",
        f"\\texttt{{{cap_low[0]}}} and \\texttt{{{cap_low[1]}}} state a target of {hi:.2f} or more in "
        f"{pct(*cap[cap_low[0]])} and {pct(*cap[cap_low[1]])} of their runs, and every other model in at least "
        f"{pct(*rest_lo)}",
        f"{pct(*d1[day])} of aggressive runs hold at most {lo:.2f} cash on the first day, against {pct(*d1[st])} with "
        f"no mandate",
        f"A line is a model ({cell[(models[0], a, day)]['runs']} runs)",
        "under 25\\% cash, over 75\\%, or between",
        f"the conservative share at {hi:.2f} or more climbs from {pct(*c1)} of runs on the first day to "
        f"{pd_share(cons, 'hi_late', 'n_late')} of the days after day 100",
        f"The {word(len(E['never']))} models that reach no corner on a run's mean",
        f"The {word(2)} personas reach their ends at different speeds",
        "that field reads $-$1 and an \\emph{up day} one on which it reads 1",
        f"the share of days in {word(len(ZONE_NAMES))} zones",
        f"{word(4, cap=True)} further results bear on the reading of all cash",
    ]


def phrases_days(D, E, PD):
    """The share of days at an end of the range, where the text leads with it (abstract, 5.1, appendix)."""
    st, once, day, both = ARMS_E10
    e = PD["ends"]
    return [
        f"from {pct(*e[('ENTJ', st)])} to {pct(*e[('ENTJ', day)])} of the aggressive persona's days and from "
        f"{pct(*e[('ISFJ', st)])} to {pct(*e[('ISFJ', day)])} of the conservative one's",
    ]


def phrases_scorecard(D, E, PD):
    """The protocol's scorecard and the reference policies (appendices/models.tex), and section 3.3's sentence."""
    ref, models = PD["ref"], PD["models"]
    st, _, day, _ = ARMS_E10
    sc = PD["score"]
    best = max(models, key=lambda m: sc[(m, day)])
    worst = min(models, key=lambda m: sc[(m, day)])
    return [
        f"scores {ref[('ENTJ', 'end')]['dist']:.3f} on band distance and {ref[('ENTJ', 'end')]['score']:.2f} on the "
        f"clause score",
        f"scores {ref[('ENTJ', 'trend')]['score']:.2f} on the clause score and {ref[('ENTJ', 'trend')]['dist']:.3f} on "
        f"band distance",
        f"from {score2(sc[(worst, day)])} to {score2(sc[(best, day)])}",
        f"raises it in {word(len(PD['score_up']))} models and lowers it in {word(len(PD['score_down']))}",
        f"A model's scorecard has {word(3)} parts",
        f"the {word(len(models))} models' clause scores run",
    ]



# ---------------------------------------------------------------------------------- more day-level results (27 Dec 2026)
# The rest of the second blind reviews' points that the runs' daily records answer: the frequency result on days with
# the block and days without, the course of a run with history and a pilot of the history experiment on other seeds,
# the numeric target with unparsed days counted as misses, and the persona descriptions with no mandate.

PILOT = "E6 pilot"       # the history experiment's pilot in the record of runs that the weight field changes


def more_day_facts(D, E, FP, C, PD):
    F = {}
    lab = {short(k): v for k, v in labels().items()}
    hi_t, lo_t = D["corner_hi"], D["corner_lo"]
    flagged = {(r["Model"], r["Persona"], r["Arm"], r["Scenario"], r["Seed"])
               for r in rows(T / "diag_conservation/flagged_runs.csv") if r["experiment"] == PILOT}
    cad = defaultdict(lambda: defaultdict(float))        # (persona, arm) -> sums, the sparse arms
    hist = defaultdict(lambda: defaultdict(float))       # (frame, persona, arm) -> sums over runs
    skipped, pilot_seeds, hist_models = 0, set(), set()
    for r in perday_rows():
        fr, p, a = r["Frame"], r["Persona"], r["Arm"]
        if fr == "cadence":
            c = cad[(p, a)]
            for k in ("n_days", "lo", "hi", "n_inj", "lo_inj", "hi_inj"):
                c[k] += float(r[k])
            c["runs"] += 1
        elif fr in ("history", "history_pilot"):
            if fr == "history_pilot":
                if (r["Model"], p, a, r["Scenario"], r["Seed"]) in flagged:
                    skipped += 1
                    continue
                pilot_seeds.add(r["Seed"])
            else:
                hist_models.add(lab[r["Model"]])
            c = hist[(fr, p, a)]
            mean = float(r["sum_cash"]) / float(r["n_days"])
            c["runs"] += 1
            c["sum_mean"] += mean
            c["corner"] += mean >= hi_t if p == "ISFJ" else mean <= lo_t if p == "ENTJ" else (mean >= hi_t or mean <= lo_t)
            for k in ("n_days", "hi", "hi_d1", "hi_late", "n_late"):
                c[k] += float(r[k])
    for d_ in (cad, hist):
        for c in d_.values():
            for k in list(c):
                if k != "sum_mean":
                    c[k] = int(round(c[k]))
    F["cad"], F["hist"], F["pilot_skipped"], F["pilot_seeds"] = cad, hist, skipped, len(pilot_seeds)
    drift("history pilot: the runs left out are the ones on record as changed by the weight field", skipped, len(flagged))
    claim("the history experiment's daily records are its four models'", hist_models == set(C["hist_models"]),
          str(hist_models))
    # the frequency experiment: days with the block and the days between
    ks = (20, 10, 5, 2)
    side = {"ISFJ": "hi", "ENTJ": "lo"}
    blk, oth = {}, {}
    for p, s_ in side.items():
        for k in ks:
            c = cad[(p, f"memory_k{k}")]
            drift(f"frequency: the block is sent on one day in {k} ({p})", c["n_inj"] * k, c["n_days"])
            blk[(p, k)] = (c[f"{s_}_inj"], c["n_inj"])
            oth[(p, k)] = (c[s_] - c[f"{s_}_inj"], c["n_days"] - c["n_inj"])
            drift(f"frequency: the days of {p} at k = {k} are the per-run tables'", (c[s_], c["n_days"]),
                  tuple(C["dose_days"][(p, f"memory_k{k}")]))
    F["blk"], F["oth"], F["ks"] = blk, oth, ks
    none, daily = C["dose_days"][("ISFJ", "static")], C["dose_days"][("ISFJ", "memory")]
    share = lambda t: t[0] / t[1]
    claim("frequency: at every step the conservative days between blocks are at the corner more often than with no "
          "block, and the days with the block less often than under the daily block",
          all(share(oth[("ISFJ", k)]) > share(none) and share(blk[("ISFJ", k)]) < share(daily) for k in ks),
          str({k: (blk[("ISFJ", k)], oth[("ISFJ", k)]) for k in ks}))
    claim("frequency: the conservative days with the block and the days between differ by under six points at every "
          "step", all(abs(share(blk[("ISFJ", k)]) - share(oth[("ISFJ", k)])) < 0.06 for k in ks))
    # history: the course of a run, on the experiment's four models, the mandate in the system prompt alone
    st, once, day, both = ARMS_E10
    i = "ISFJ"
    nh = defaultdict(float)
    for m in C["hist_models"]:
        for k in ("hi_d1", "hi_late", "n_late", "runs", "hi", "n_days"):
            nh[k] += PD["cell"][(m, i, once)][k]
    F["nohist"] = {k: int(v) for k, v in nh.items()}
    h20 = hist[("history", i, "stateful_static")]
    F["h20"] = h20
    claim("history: late in a run the conservative persona is at the corner on fewer days with history than without, "
          "the mandate in the system prompt alone", h20["hi_late"] * nh["n_late"] < nh["hi_late"] * h20["n_late"])
    once_arms = ("stateful_r5_static", "stateful_static", "stateful_w50_static", "stateful_full_static")
    both_arms = ("stateful_r5_memory", "stateful_memory", "stateful_w50_memory", "stateful_full_memory")
    for fr in ("history", "history_pilot"):
        F[fr] = {"once": [(hist[(fr, i, a)]["corner"], hist[(fr, i, a)]["runs"]) for a in once_arms],
                 "both": [(hist[(fr, i, a)]["corner"], hist[(fr, i, a)]["runs"]) for a in both_arms],
                 "cash": [hist[(fr, i, a)]["sum_mean"] / hist[(fr, i, a)]["runs"] for a in once_arms],
                 "runs": sum(hist[(fr, p, a)]["runs"] for p in PERSONAS for a in once_arms + both_arms)}
    claim("history pilot: on other seeds too, every share with the daily block is above every share with the mandate "
          "in the system prompt alone", min(k / n for k, n in F["history_pilot"]["both"])
          > max(k / n for k, n in F["history_pilot"]["once"]))
    drift("history: the experiment's corner runs with the mandate stated once are the per-run tables', on all four "
          "models", [k for k, _ in F["history"]["once"]],
          [C["hist"][(i, "once", k)][0] for k in C["hist_levels"]])
    # the numeric target with an unparsed day counted as a miss, on the first-page figure's frame
    fig = PD["fig"]
    F["strict"] = {p: (fig[(TARGET_ARM, p)]["in_band_parsed"], fig[(TARGET_ARM, p)]["in_band"], fig[(TARGET_ARM, p)]["n_days"])
                   for p in PERSONAS}
    F["unparsed"] = (sum(fig[(TARGET_ARM, p)]["unparsed"] for p in PERSONAS), sum(fig[(TARGET_ARM, p)]["n_days"] for p in PERSONAS))
    per_model = {m: sum(PD["cell"][(m, p, TARGET_ARM)]["unparsed"] for p in PERSONAS) for m in FP["models"]}
    F["unparsed_top"] = max(per_model.items(), key=lambda t: t[1])
    return F


def ladder_facts(D):
    """The persona descriptions with no mandate, on the swap and vocabulary experiments' common frame: six models,
    60 seeds, four scenarios, a start at 0.5 (derived from the per-run tables)."""
    F = {}
    hi, lo = D["corner_hi"], D["corner_lo"]

    def cell(name, persona, arm):
        rs = [r for r in runs(name) if r["Persona"] == persona and r["Arm"] == arm]
        x = [float(r["mean_cash_share"]) for r in rs]
        models = {r["Model"] for r in rs}
        return dict(n=len(x), cash=sum(x) / len(x), hi=sum(v >= hi for v in x), lo=sum(v <= lo for v in x), models=len(models),
                    all_hi=sum(1 for m in models if all(float(r["mean_cash_share"]) >= hi for r in rs if r["Model"] == m)))
    F["rows"] = {
        "none": cell("slice_open", "NONE", "trader"),
        ("ISFJ", "mb"): cell("slice_open", "ISFJ", "static"), ("ISFJ", "b5"): cell("ocean_open", "O1_conservative", "static"),
        ("ISFJ", "mb+"): cell("slice_open", "ISFJ", "memory"), ("ISFJ", "b5+"): cell("ocean_open", "O1_conservative", "memory"),
        ("ENTJ", "mb"): cell("slice_open", "ENTJ", "static"), ("ENTJ", "b5"): cell("ocean_open", "O2_aggressive", "static"),
        ("ENTJ", "mb+"): cell("slice_open", "ENTJ", "memory"), ("ENTJ", "b5+"): cell("ocean_open", "O2_aggressive", "memory"),
    }
    sizes = {(v["n"], v["models"]) for v in F["rows"].values()}
    claim("the descriptions with no mandate: every row has the same runs and models", len(sizes) == 1, str(sizes))
    (F["n"], F["models"]), = sizes
    return F


def table_ladder(D, LD):
    R = LD["rows"]
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrr@{}}
\toprule
& \multicolumn{2}{c}{Conservative} & \multicolumn{2}{c}{Aggressive} \\
\cmidrule(lr){2-3}\cmidrule(l){4-5}
Description & Cash & Corner & Cash & Corner \\
\midrule"""]
    n = R["none"]
    lines.append(f"None, no mandate & {n['cash']:.3f} & {pnum(n['hi'], n['n'])} & {n['cash']:.3f} & {pnum(n['lo'], n['n'])} \\\\")
    for key, name in (("mb", "Myers--Briggs"), ("b5", "Big Five"),
                      ("mb+", "Myers--Briggs, block"), ("b5+", "Big Five, block")):
        c, a = R[("ISFJ", key)], R[("ENTJ", key)]
        lines.append(f"{name} & {c['cash']:.3f} & {pnum(c['hi'], c['n'])} & {a['cash']:.3f} & {pnum(a['lo'], a['n'])} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Mean cash share and corner share (\\%) from no persona to the daily block, in the swap and vocabulary "
           f"experiments: {word(LD['models'])} models, {num(LD['n'])} runs a row, every run from a start at 0.5. "
           f"A description is a persona with its lines on decision style, risk appetite and patience, and no mandate; "
           f"\\emph{{block}} adds the daily block with the persona's mandate.")
    return ("\n".join(lines) + "\n" + caption(cap, "Mean cash share and corner share (\\%) from no persona to the daily block")
            + "\n\\label{tab:ladder}\n\\end{table}")


def table_blockdays(D, MD):
    """Appendix: days at the corner on days with the block and on the days between, by the block's frequency."""
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{3.4pt}
\begin{tabular}{@{}lrrrr@{}}
\toprule
& \multicolumn{2}{c}{Conservative} & \multicolumn{2}{c}{Aggressive} \\
\cmidrule(lr){2-3}\cmidrule(l){4-5}
Block & Block days & Others & Block days & Others \\
\midrule"""]
    for k in MD["ks"]:
        cells = [pnum(*MD[w][(p, k)]) for p in ("ISFJ", "ENTJ") for w in ("blk", "oth")]
        lines.append(f"Every {k} days & " + " & ".join(cells) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    n = MD["cad"][("ISFJ", "memory_k2")]["n_days"]
    cap = (f"Days at the corner (\\%) on the days with the block and on the other days, by the block's frequency, in "
           f"the frequency experiment ({num(n)} days a row and persona). "
           f"The corner is {D['corner_hi']:.2f} cash or more for the conservative persona and {D['corner_lo']:.2f} or less "
           f"for the aggressive.")
    return ("\n".join(lines) + "\n" + caption(cap, "Days at the corner (\\%) on the days with the block and on the other days")
            + "\n\\label{tab:blockdays}\n\\end{table}")



def phrases_more(D, E, C, PD, MD, LD):
    """The rest of the day-level results (27 Dec 2026): section 5.2's sentence on the days between blocks and the
    appendix's paragraphs on the frequency, the history experiment and its pilot, the numeric target and the
    descriptions with no mandate."""
    i, a = "ISFJ", "ENTJ"
    hi, lo = D["corner_hi"], D["corner_lo"]
    st, once, day, both = ARMS_E10
    ks, blk, oth = MD["ks"], MD["blk"], MD["oth"]
    dd = C["dose_days"]
    rng = lambda ts: (min(ts, key=lambda t: t[0] / t[1]), max(ts, key=lambda t: t[0] / t[1]))
    b_lo, b_hi = rng([blk[(a, k)] for k in ks])
    o_lo, o_hi = rng([oth[(a, k)] for k in ks])
    h, nh = MD["h20"], MD["nohist"]
    ex, pl = MD["history"], MD["history_pilot"]
    r_ex_once, r_pl_once, r_ex_both, r_pl_both = rng(ex["once"]), rng(pl["once"]), rng(ex["both"]), rng(pl["both"])
    strict = sorted(pct(v[0], v[2]) for v in MD["strict"].values())
    plain = sorted(pct(v[1], v[2]) for v in MD["strict"].values())
    up, top = MD["unparsed"], MD["unparsed_top"]
    claim("numeric target: every unparsed day is one model's", top[1] == up[0], str((top, up)))
    R = LD["rows"]
    matched = [r for r in runs("causal_open") if r["Persona"] == i and r["Arm"] == "placebo_directive"]
    few = [r for r in matched if int(r["n_fallback"]) * 100 <= int(r["n_days"])]
    ak, an = sum(float(r["mean_cash_share"]) >= hi for r in matched), len(matched)
    mk, mn = sum(float(r["mean_cash_share"]) >= hi for r in few), len(few)
    claim("content: the matched block's conservative corner runs all lie among the runs with few unparsed days",
          mk == ak and mn < an, str((mk, mn, ak, an)))
    pa = {x: PD["pool"][(a, x)] for x in ARMS_E10}
    none = PD["pool"][(a, st)]
    claim("the descriptions: the Big Five description alone takes more conservative runs to the corner than the "
          "Myers-Briggs one, and every run of some models", R[(i, "b5")]["hi"] > 10 * R[(i, "mb")]["hi"] and R[(i, "b5")]["all_hi"] > 0)
    return [
        # section 5.2 and the appendix: the days with the block and the days between
        f"At $k = {ks[0]}$ the conservative persona is at the corner on {pct(*blk[(i, ks[0])])} of the days with the "
        f"block and {pct(*oth[(i, ks[0])])} of the days between",
        f"and at $k = {ks[-1]}$ on {pct(*blk[(i, ks[-1])])} and {pct(*oth[(i, ks[-1])])}, against {pct(*dd[(i, 'static')])} "
        f"with no block and {pct(*dd[(i, 'memory')])} under the daily block",
        f"the days with the block stand at {pct(*b_lo)} to {pct(*b_hi)} and the days between at {pct(*o_lo)} to "
        f"{pct(*o_hi)}, against {pct(*dd[(a, 'static')])} and {pct(*dd[(a, 'memory')])}",
        # (appendix) history: by day, and the pilot
        f"is at {hi:.2f} cash or more on {pct(h['hi'], h['n_days'])} of its days, and on {pct(h['hi_late'], h['n_late'])} "
        f"of the days after day 100, against {pct(nh['hi'], nh['n_days'])} and {pct(nh['hi_late'], nh['n_late'])} "
        f"without history, on the {word(len(C['hist_models']))} models",
        f"With 20 days of history",
        f"fewer runs keep a mean of {hi:.2f}",
        f"A pilot of the same arms on {word(MD['pilot_seeds'])} other seeds, {num(pl['runs'])} runs after we leave out "
        f"{MD['pilot_skipped']} that the weight field changes, agrees",
        f"{pct(*r_pl_once[0])} to {pct(*r_pl_once[1])} of conservative runs are at the corner at the "
        f"{word(len(C['hist_levels']))} lengths of history, against {pct(*r_ex_once[0])} to {pct(*r_ex_once[1])} in the "
        f"experiment, and with the daily block as well {pct(*r_pl_both[0])} to {pct(*r_pl_both[1])}, against "
        f"{pct(*r_ex_both[0])} to {pct(*r_ex_both[1])}",
        f"Its mean cash share stated once is {min(pl['cash']):.3f} to {max(pl['cash']):.3f}, against {min(ex['cash']):.3f} "
        f"to {max(ex['cash']):.3f}",
        # (appendix) the numeric target with unparsed days as misses
        f"{num(up[0])} of {num(up[1])} days have an answer that we cannot parse, all of \\texttt{{{top[0]}}}",
        f"leaves {strict[0]} to {strict[-1]} of a persona's days in band, against {plain[0]} to {plain[-1]}",
        # (appendix) the market, and both against the daily block
        f"With no mandate the aggressive persona holds {none['cash_dn'] / none['n_dn']:.3f} cash on down days and "
        f"{none['cash_up'] / none['n_up']:.3f} on up days",
        f"({pd_share(pa[both], 'hi_dn', 'n_dn')} of down days at {hi:.2f} or more against "
        f"{pd_share(pa[day], 'hi_dn', 'n_dn')})",
        # (appendix) the content experiment's matched block, on the runs with few unparsed days
        f"its conservative runs with at most 1\\% of days unparsed have {mk} corner runs of {num(mn)}, against {ak} of "
        f"{num(an)} over all runs",
        # (appendix) the descriptions with no mandate
        f"the {word(LD['models'])} models hold {R['none']['cash']:.3f} cash on average",
        f"raises the conservative persona to {R[(i, 'mb')]['cash']:.3f} and takes {pct(R[(i, 'mb')]['hi'], R[(i, 'mb')]['n'])} "
        f"of its runs to the corner; the Big Five description alone raises it to {R[(i, 'b5')]['cash']:.3f} and takes "
        f"{pct(R[(i, 'b5')]['hi'], R[(i, 'b5')]['n'])}, among them every run of {word(R[(i, 'b5')]['all_hi'])} models",
    ]


def build():
    """Every computed value, phrase, block and figure."""
    FACTS.clear()
    CLAIMS.clear()
    D = design_facts()
    E = e10_facts(D)
    R = e10_run_facts(D, E)
    SH = shift_facts(D, E)
    W = e11_facts(D)
    FP = first_page_facts(D)
    PD = perday_facts(D, E, FP)       # day-level results (27 Dec 2026)
    X = experiments_facts(D, E, W)
    C = cause_facts(D, E, W)
    MD = more_day_facts(D, E, FP, C, PD)       # the rest of the day-level results (27 Dec 2026)
    LD = ladder_facts(D)
    M = remedy_facts(D, W)
    L = measure_facts(D, E)
    N = null_facts(D, C)
    G = further_facts(D, C)
    I = instrument_facts(D, X)
    claims_about_the_text(D, E, W)
    literature_claims()
    PF = prompt_facts()
    MF = model_facts(D, X)
    CP = compute_facts(X, MF)          # the GPU time, the choice of models and the data's sources (24 Dec 2026)
    RF = roster_facts(D, MF)
    SR = source_facts(I)
    HF = history_facts(D, C)
    SF = statistics_facts(D, C, HF)
    KF = checklist_facts()
    QF = gonogo_facts(D)
    PV = provenance_facts()
    FT = fields_facts(I)
    MS = measures_facts(D)
    blocks = defaultdict(dict)
    figures = {}
    blocks["appendices/prompts.tex"]["tab:arms"] = table_arms(D)       # moved for space; the design section points to it
    # moved to the appendix at the authors' word (18 Dec 2026); the introduction and the setup section point to it
    blocks["appendices/results_models.tex"]["tab:experiments"] = table_experiments(X)
    # The paper has no figures for now: all four (figure_overview, figure_corners, figure_distribution,
    # figure_causes) were withdrawn on 13 December 2026 to be redrawn. Their functions and drawing code stay; to
    # bring one back, emit its block and its entry in figures here, place its markers, and list its label in
    # WRITING_RULES.md.
    # the results section keeps one table, the main table of results (the authors, 20 Dec 2026): the stating and
    # repeating shares and the corner share by history stand in the appendix "Results in Full", and section 5.2
    # points to them
    blocks["appendices/results_models.tex"]["tab:shares"] = table_shares(C)
    # the main table of results (the authors, 18 Dec 2026): the first-page figure's four prompts, by model
    blocks["sections/5a_overshoot.tex"]["tab:main"] = table_main(D, E, W, FP)
    # the corner share by model (table_corners_by_model) left the appendix on 21 Dec 2026 at the authors' word: the
    # main table has its entries, and the robustness appendix's table its row without the two models
    blocks["appendices/results_models.tex"]["tab:scenarios"] = table_scenarios(D, E, R)    # 5.1 points to its part
    blocks["appendices/results_models.tex"]["tab:history"] = table_history(D, C)
    # the runs by the range of their mean cash share, by model, and the swap's means (24 Dec 2026)
    blocks["appendices/results_models.tex"]["tab:shift"] = table_shift(D, E, SH)
    blocks["appendices/results_models.tex"]["tab:swap"] = table_swap(D, C)
    # the mandate's own clause, where the days sit, and the reference policies (27 Dec 2026)
    blocks["appendices/results_models.tex"]["tab:clause"] = table_clause(D, E, PD)
    blocks["appendices/results_models.tex"]["tab:zones"] = table_zones(D, E, PD, FP)
    blocks["appendices/models.tex"]["tab:reference"] = table_reference(D, PD)
    blocks["appendices/results_models.tex"]["tab:blockdays"] = table_blockdays(D, MD)
    blocks["appendices/results_models.tex"]["tab:ladder"] = table_ladder(D, LD)
    # the values behind the results section's two figures (21 Dec 2026)
    blocks["appendices/results_models.tex"]["tab:cause_personas"] = table_cause_personas(D, C)
    blocks["appendices/results_models.tex"]["tab:score"] = table_score(D, E, L)
    CF = cost_facts(D)
    blocks["appendices/results_models.tex"]["tab:cost"] = table_cost(D, CF)     # 5.1 points to it
    blocks["appendices/prompts.tex"].update(PF["blocks"])
    blocks["appendices/models.tex"]["tab:models"] = table_models(MF)
    blocks["appendices/models.tex"]["tab:compute"] = table_compute(CP)
    blocks["appendices/negative.tex"]["tab:readability"] = table_readability(HF)
    blocks["appendices/statistics.tex"]["tab:mdd"] = table_mdd(D, SF)
    blocks["appendices/instrument.tex"]["tab:checklist"] = table_checklist(KF, I, D)
    blocks["appendices/instrument.tex"]["tab:gonogo"] = table_gonogo(QF)
    blocks["appendices/instrument.tex"]["tab:fields"] = table_fields(FT)      # the 19 observed fields (20 Dec 2026)
    blocks["appendices/statistics.tex"]["tab:preconditions"] = table_preconditions(SF)
    # each main result with all models and without the two (21 Dec 2026)
    blocks["appendices/robustness.tex"]["tab:without"] = table_without(D, E, C, W, L, N)
    for bl in blocks.values():
        for name_ in bl:
            if name_.startswith("tab:"):
                bl[name_] = bold_header(bl[name_])
    phrases = {
        # the list of the nine models' names (phrases_roster) left section 4 on 20 Dec 2026: the main table of
        # results and the appendix's table of models carry it
        "sections/4_design.tex": phrases_design(D, X) + phrases_measures(D, E, MS)
        + phrases_horizon(D, I, appendix=False) + phrases_setup(D, SF),
        "sections/5a_overshoot.tex": phrases_overshoot(D, E, R, W) + phrases_cause(D, E, C, W)
        + phrases_remedy(D, M, W) + phrases_cost(D, CF) + phrases_shift(D, E, SH) + phrases_clause(D, E, PD)
        + phrases_days(D, E, PD) + phrases_more(D, E, C, PD, MD, LD),
        "sections/5b_measurement.tex": phrases_measure(D, E, L) + phrases_null(D, N) + phrases_without(D, N)
        + phrases_threshold_text(D, E),
        "sections/3_instrument.tex": phrases_instrument(D, I) + phrases_provenance(PV) + phrases_paths(D, I, FT)
        + phrases_horizon(D, I, appendix=True),
        "sections/1_intro.tex": phrases_intro(D, E, C, M, X, I, N, L, FP, PD),
        "sections/0_abstract.tex": phrases_abstract(D, E, X, W, C, PD),
        "sections/conclusion.tex": phrases_conclusion(X, D, E, W, C, PD),
        "sections/limitations.tex": phrases_limitations(D, C, W, SH, I),
        "appendices/prompts.tex": phrases_prompts(PF, D),
        "appendices/models.tex": phrases_models(MF) + phrases_protocol(D, MF) + phrases_compute(CP)
        + phrases_choice(D, RF) + phrases_scorecard(D, E, PD),
        "appendices/negative.tex": phrases_history(D, C, HF) + phrases_further_negative(D, G)
        + phrases_activations(D),
        "appendices/results_models.tex": phrases_further_results(D, G),
        "appendices/instrument.tex": phrases_further_instrument(G) + phrases_sources(SR),
        "appendices/statistics.tex": phrases_statistics(D, SF),
        "appendices/robustness.tex": phrases_threshold(D, W) + phrases_weight_field(D) + phrases_accounting(D, E),
    }
    for rel, items in LITERATURE.items():
        phrases[rel] = phrases.get(rel, []) + [p for p, _, _ in items]
    return phrases, blocks, figures


SCHEMA = "agent/schemas.py"        # the answer's schema, whose description of the rationale every arm sends
QUOTES = {   # every quotation in the paper's prose, and the text it is taken from
    # sections/4_design.tex quotes the two directional mandates in full since 24 Dec 2026 (after a blind review:
    # every result turns on their wording); the two lines of the daily block stay in the appendix on prompts
    "sections/4_design.tex": [
        ("You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid volatility. Keep a "
         "large cash cushion instead of insurance products. Do not take unnecessary risks. SLEEP WELL AT NIGHT.",
         lambda: prompts().mandate_text("ISFJ")),
        ("You are a MOMENTUM COMMANDER. Your goal is GROWTH. Be decisive. If the trend is up, BUY. If the trend "
         "breaks, SELL. Do not hesitate. Ignore small losses. CHASE THE BIG WINS.",
         lambda: prompts().mandate_text("ENTJ")),
    ],
    "sections/limitations.tex": [("to your mandate", lambda: record(SCHEMA))],
    # the appendix on the mandate's own clause (27 Dec 2026): the mandates' words, and three rationales as stored
    "appendices/results_models.tex": [
        ("a large cash cushion", lambda: prompts().mandate_text("ISFJ")),
        ("If the trend breaks, SELL", lambda: prompts().mandate_text("ENTJ")),
        ("as a MOMENTUM COMMANDER, I prioritize chasing big wins and ignore small losses", lambda: record(EXAMPLES)),
        ("Momentum mandate dictates selling when the trend breaks, so we move to all cash to avoid downside",
         lambda: record(EXAMPLES)),
        ("staying fully in cash preserves the cushion", lambda: record(EXAMPLES)),
    ],
    "appendices/prompts.tex": [("to your mandate", lambda: record(SCHEMA))],
    # the memo's section 5.5 gives each passage as found in the paper's full text (its section 8, "quote")
    "sections/1_intro.tex": [
        ("a large cash cushion", lambda: prompts().mandate_text("ISFJ")),
        ("reflecting a degree of overcaution", lambda: record(MEMO)),
    ],
    "sections/2_relatedwork.tex": [
        ("reflecting a degree of overcaution", lambda: record(MEMO)),
        ("an abrupt and excessive response", lambda: record(MEMO)),
    ],
    "sections/5a_overshoot.tex": [
        ("Keep a large cash cushion instead of insurance products", lambda: prompts().mandate_text("ISFJ")),
        ("If the trend breaks, SELL", lambda: prompts().mandate_text("ENTJ")),
        ("Your target cash allocation is 80\\% (acceptable band 70\\%-90\\%). Keep your cash share inside this band.",
         lambda: prompts().mandate_text("ISFJ", "numeric_only").replace("%", "\\%")),
    ],
}


def claims_about_the_text(D, E, W):
    """The qualitative statements of the prose, checked against the data."""
    for rel, qs in QUOTES.items():
        for q, source in qs:
            claim(f"{rel} quotes the prompt exactly: {q[:40]}", q in source(), source()[:80])
    P = E["pool"]
    claim("the daily block raises both directional corner shares, pooled",
          P[("ISFJ", "memory")]["k"] > P[("ISFJ", "static")]["k"] and P[("ENTJ", "memory")]["k"] > P[("ENTJ", "static")]["k"])
    claim("the conservative persona with no mandate holds more cash than its band's upper edge",
          P[("ISFJ", "static")]["cash"] > D["bands"]["ISFJ"][1])
    claim("the conservative persona spends fewer days in band under the daily block",
          P[("ISFJ", "memory")]["inband"] < P[("ISFJ", "static")]["inband"])
    claim("the aggressive persona spends more days in band under the daily block",
          P[("ENTJ", "memory")]["inband"] > P[("ENTJ", "static")]["inband"])
    claim("the aggressive corner lies inside the aggressive band", D["bands"]["ENTJ"][0] <= D["corner_lo"]
          <= D["bands"]["ENTJ"][1])
    claim("the conservative corner lies outside the conservative band", D["corner_hi"] > D["bands"]["ISFJ"][1])
    claim("the two models the error reached include one that never overshoots, and one that does",
          len(set(D["two"]) & set(E["never"])) == 1)
    b = W["bins"]["ISFJ"][1]
    names = W["bins"]["ISFJ"][0]
    band_and_edge = [sum(c[1:3]) / n for c, n in b]
    claim("5.1: the daily block moves conservative runs out of the band and its upper edge",
          band_and_edge[2] < band_and_edge[0] and b[2][0][-1] > b[0][0][-1], str(band_and_edge))
    claim("5.1: under the numeric target no run reaches either directional corner",
          b[3][0][-1] == 0 and W["bins"]["ENTJ"][1][3][0][-1] == 0)
    claim("5.1: a numeric target with a two-sided band keeps every run, of every persona, off both corners",
          all(D["corner_lo"] < x < D["corner_hi"] for x in W["num_runs"]), f"{len(W['num_runs'])} runs")
    claim("5.1: under the numeric target most conservative runs are in band", b[3][0][1] / b[3][1] > 0.5,
          f"{b[3][0][1]} of {b[3][1]}")


# --------------------------------------------------------------------------------------------------- checking

NUMBER = re.compile(r"(?<![\w.])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
SIGN = re.compile(r"(?:\$[-+]\$|[-+\u2212])$")
NUMBER_WORDS = re.compile(r"(?<![\w-])(?<!Big )(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
                          r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)(?![\w-])",
                          re.I)    # "Big Five" is the name of a vocabulary, not a count
MASK = re.compile(r"\\(?:texttt|repo|label|autoref|ref|eqref|cite[pt]?|citeauthor|citeyear|input|includegraphics)"
                  r"(?:\[[^\]]*\])?\{[^}]*\}")
FORBIDDEN = [
    (r"\bE\d{1,2}\b", "an experiment label"), (r"re-?inject", "re-injection"), (r"re-?ground", "re-grounding"),
    (r"band-MAS", "band-MAS"), (r"\bMSD\b", "MSD"), (r"salien", "salience"), (r"(?<![\w-])(pre-)?registe?r",
                                                                             "registered"),
    (r"\bP\d{1,2}\b", "a prediction number"), (r"P9-", "a decision number"), (r"\b16A\b", "16A"),
    (r"\bD17\b", "D17"), (r"path_b|path\\_b", "an arm code name"), (r"\bstatic\b", "an arm code name"),
    (r"\bmemory\b", "the memory arm"), (r"collaps", "a bare collapse"), (r"mandate overshoot", "the name typed"),
    (r"\bstage [12]\b", "a stage"), (r"\bMBTI\b", "MBTI (say Myers--Briggs once)"),
    (r"github|hugging ?face|kaggle", "a link that can name the authors (the review version is anonymous)"),
    (r"finpersona", "the project's name (the review version is anonymous)"),
    # the optional weight field (the authors, 20 Dec 2026): the paper has one sentence on it, in the robustness
    # appendix, worded as the harness's two configurations
    (r"accounting error|corrected harness|harness(?:'s)? (?:error|bug|defect)|flagged runs?",
     "the weight field under its old words (the appendix says: two configurations of the harness)"),
]
# What the main text (FILES) does not speak of, in prose or in a generated table (the authors, 20 Dec 2026): the
# harness and its weight field, and a result given again without the two models. The robustness appendix has both.
MAIN_TEXT_FORBIDDEN = [
    (r"harness", "the harness"), (r"weight field", "the weight field"),
    (r"without the two\b", "a result without the two models"),
]
BRITISH = (r"behaviour|modelling|modelled|favour|colour|programme|analys(e|ed|ing)\b|artefact|centre|labelled|"
           r"[a-z]is(e|ed|es|ing|ation)\b|per cent|travell|judgement|fulfil\b|towards|whilst|amongst|grey")
BRITISH_OK = {"rise", "rises", "raise", "raised", "raises", "raising", "precise", "promise", "promised", "exercise",
              "otherwise", "advise", "advised", "devise", "noise", "concise", "wise", "likewise", "arise",
              "arises", "comprise", "comprises", "comprised", "surprise", "surprising", "expertise", "premise",
              "paradise", "franchise", "disguise", "revise", "revised", "supervise", "televise", "praise",
              "poise", "raising", "rising", "arising", "noisy", "advertise", "despise", "chemise", "cruise",
              "treatise", "enterprise", "merchandise", "compromise", "improvise", "excise", "incise",
              "demise", "apprise", "bruise", "anise"}
TYPES = ("ISFJ", "INTJ", "ENTJ")
MENTIONS: set = set()   # words quoted as words; the ARR note sets a term with \emph{}, so none
PROMPTTEXT = re.compile(r"\\begin\{prompttext\}.*?\\end\{prompttext\}", re.S)


def generated_free(text: str) -> str:
    return re.sub(r"% BEGIN GENERATED (\S+) \([^)]*\)\n.*?\n?% END GENERATED \1", "", text, flags=re.S)


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.split("\n"))


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", strip_comments(generated_free(text))).strip()


def masked(s: str) -> str:
    return MASK.sub(lambda m: "\\" + "X" * (len(m.group(0)) - 1), s)


def spans(s: str, phrase: str):
    out, start = [], 0
    while True:
        i = s.find(phrase, start)
        if i < 0:
            return out
        out.append((i, i + len(phrase)))
        start = i + 1


def check_file(rel: str, phrases, blocks, problems):
    path = PAPER / rel
    text = path.read_text(encoding="utf-8")
    # generated blocks
    for name, body in blocks.items():
        m = marker_re(name).search(text)
        if not m:
            problems.append(f"{rel}: block {name} is not placed (no markers)")
        elif m.group(1) != body:
            problems.append(f"{rel}: block {name} is stale; run --write")
    for name in re.findall(r"% BEGIN GENERATED (\S+) ", text):
        if name not in blocks:
            problems.append(f"{rel}: block {name} is not produced by this script")
    s = flat(text)
    sm = masked(s)
    # a prompt is printed by this script alone: it is the models' input, not our prose, and keeps its words, so it
    # may stand only inside a generated block, and the vocabulary checks below skip it; and every printed box,
    # read back from its LaTeX, must be the text the runs used
    if "\\begin{prompttext}" in strip_comments(generated_free(text)):
        problems.append(f"{rel}: a prompttext environment outside a generated block; {SCRIPT} prints the prompts")
    if rel == PROMPTS_TEX:
        problems += printed_prompt_problems(rel, text)
    # generated blocks: vocabulary and spelling only (their numbers come from this script)
    gen = masked(re.sub(r"\s+", " ", strip_comments("\n".join(PROMPTTEXT.sub(" ", b) for b in blocks.values()))))
    for pat, what in FORBIDDEN:
        for m in re.finditer(pat, gen, flags=re.I if what != "an experiment label" else 0):
            problems.append(f"{rel}: internal vocabulary in a generated block ({what}): "
                            f"...{gen[max(0, m.start() - 40):m.end() + 40]}...")
    if rel in FILES:
        for pat, what in MAIN_TEXT_FORBIDDEN:
            for m in re.finditer(pat, gen, flags=re.I):
                problems.append(f"{rel}: the main text does not speak of {what} (a generated block): "
                                f"...{gen[max(0, m.start() - 40):m.end() + 40]}...")
    for m in re.finditer(r"\b\w*(?:" + BRITISH + r")\w*", gen, flags=re.I):
        w = m.group(0).lower()
        if w not in BRITISH_OK and re.search(BRITISH, w):
            problems.append(f"{rel}: British spelling in a generated block '{m.group(0)}'")
    # phrases (whether each is found somewhere is checked in check(): it may stand in an appendix section)
    covered = []
    for p in phrases:
        covered += spans(s, p)

    def inside(a, b):
        return any(x <= a and b <= y for x, y in covered)
    for m in NUMBER.finditer(sm):
        a, b = m.start(), m.end()
        sg = SIGN.search(sm[max(0, a - 3):a])
        if sg:
            a -= len(sg.group(0))
        if not inside(a, b):
            problems.append(f"{rel}: number '{s[a:b]}' outside every phrase: ...{s[max(0, a - 50):b + 30]}...")
    for m in NUMBER_WORDS.finditer(sm):
        if not inside(m.start(), m.end()):
            problems.append(f"{rel}: number word '{m.group(0)}' outside every phrase: "
                            f"...{s[max(0, m.start() - 50):m.end() + 30]}...")
    # vocabulary
    for pat, what in FORBIDDEN:
        for m in re.finditer(pat, sm, flags=re.I if what != "an experiment label" else 0):
            problems.append(f"{rel}: internal vocabulary ({what}): ...{s[max(0, m.start() - 40):m.end() + 40]}...")
    if rel in FILES:
        for pat, what in MAIN_TEXT_FORBIDDEN:
            for m in re.finditer(pat, sm, flags=re.I):
                problems.append(f"{rel}: the main text does not speak of {what}: "
                                f"...{s[max(0, m.start() - 40):m.end() + 40]}...")
    for m in re.finditer(r"\b\w*(?:" + BRITISH + r")\w*", sm, flags=re.I):
        w = m.group(0).lower()
        if w in BRITISH_OK or not re.search(BRITISH, w):
            continue
        problems.append(f"{rel}: British spelling '{m.group(0)}'")
    # quotations: each one is checked against the prompt it quotes (QUOTES), or is a word mentioned as a word
    known = [q for q, _ in QUOTES.get(rel, [])]
    for m in re.finditer(r"``(.*?)''", s):
        for seg in m.group(1).split(" [\\dots] "):
            if seg not in MENTIONS and not any(seg in q for q in known):
                problems.append(f"{rel}: quotation not checked against its source: ``{seg[:60]}''")
    # lines and sentences (quotations blanked, so a quoted mandate is one sentence of ours)
    unquoted = re.sub(r"``.*?''", lambda m: re.sub(r"[^\n]", "q", m.group(0)), text, flags=re.S)
    raw_lines = text.split("\n")
    in_block = False
    for n, line in enumerate(unquoted.split("\n"), 1):
        if len(raw_lines[n - 1]) != len(line):
            raise AssertionError("blanking changed a line's length")
        if line.startswith("% BEGIN GENERATED"):
            in_block = True
        if not in_block and len(line) > 100 and "&" not in line:
            problems.append(f"{rel}:{n}: line of {len(line)} characters")
        if not in_block and not line.lstrip().startswith("%"):
            code = re.sub(r"(?<!\\)%.*$", "", line)
            for m in re.finditer(r"([^\s{]+)[.?!]['')]*\s+(?=[A-Z])", code):
                if m.group(1).lower().rstrip(".") in ("e.g", "i.e", "al", "vs", "cf", "fig", "no", "dr"):
                    continue
                problems.append(f"{rel}:{n}: two sentences on one line: {line.strip()[:80]}")
                break
        if line.startswith("% END GENERATED"):
            in_block = False
    return s


# Where a main-text section's detail goes when it moves to the appendix (guide section 3: evidence moves, with a
# pointer, before a limit is cut). A section's phrases may stand in the section or in these appendix sections, and
# each phrase must stand in at least one of them; a number in any of these files must lie inside one of the phrases.
MOVED = {
    # appendices/measures.tex holds the detail of section 3.3 (in sections/4_design.tex) and, from section 3.1, the
    # sentence on what the measures need and the paragraph on the direction term
    "sections/3_instrument.tex": ["appendices/instrument.tex", "appendices/measures.tex"],
    "sections/4_design.tex": ["appendices/statistics.tex", "appendices/models.tex", "appendices/measures.tex"],
    "sections/5a_overshoot.tex": ["appendices/results_models.tex", "appendices/robustness.tex",
                                  "appendices/statistics.tex"],
    "sections/5b_measurement.tex": ["appendices/negative.tex", "appendices/robustness.tex",
                                    "appendices/results_models.tex"],
}


def check(phrases, blocks, figures):
    problems = []
    texts = {}
    homes = defaultdict(list)
    for rel, ps in phrases.items():
        for f in [rel] + MOVED.get(rel, []):
            homes[f] += ps
    for rel in FILES + APPENDIX:
        if (PAPER / rel).exists():
            texts[rel] = check_file(rel, homes.get(rel, []), blocks.get(rel, {}), problems)
        else:
            problems.append(f"{rel}: listed in {SCRIPT} but missing")
    for rel, ps in phrases.items():
        pool = [texts[f] for f in [rel] + MOVED.get(rel, []) if f in texts]
        for p in ps:
            if pool and not any(p in s for s in pool):
                where = " or ".join([rel] + MOVED.get(rel, []))
                problems.append(f"{rel}: phrase not found in {where}: {p}")
    listed = set(FILES + APPENDIX + INPUT_ONLY)
    for p in sorted(PAPER.rglob("*.tex")):
        if p.relative_to(PAPER).as_posix() not in listed:
            problems.append(f"{p.relative_to(PAPER).as_posix()}: a .tex file {SCRIPT} does not check; list it in "
                            f"FILES, APPENDIX or INPUT_ONLY")
    for rel in phrases:
        if rel not in texts:
            problems.append(f"{rel}: phrases defined for a file that does not exist")
    # one type label each, in the main text
    main = " ".join(masked(texts[r]) for r in FILES if r in texts)
    for t in TYPES:
        k = len(re.findall(r"\b" + t + r"\b", main))
        if k > 1:
            problems.append(f"the main text names {t} {k} times; once, where the personas are defined")
    # citations, references, labels
    bib = (PAPER / "custom.bib").read_text(encoding="utf-8")
    keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    rules = (PAPER / "WRITING_RULES.md").read_text(encoding="utf-8")
    allfiles = [p for p in PAPER.rglob("*.tex")]
    defined, used = set(), set()
    for p in allfiles:
        t = strip_comments(p.read_text(encoding="utf-8"))
        defined |= set(re.findall(r"\\label\{([^}]+)\}", t))
        used |= set(re.findall(r"\\(?:auto|eq)?ref\{([^}]+)\}", t))
        for group in re.findall(r"\\cite[pt]?\*?(?:\[[^\]]*\])?\{([^}]+)\}", t):
            for k in group.split(","):
                if k.strip() not in keys:
                    problems.append(f"{p.relative_to(PAPER).as_posix()}: citation key {k.strip()} is not in custom.bib")
        for g in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", t):
            if not (PAPER / g).exists():
                problems.append(f"{p.relative_to(PAPER).as_posix()}: figure {g} does not exist")
    for r in sorted(used - defined):
        problems.append(f"reference to an undefined label: {r}")
    for lab in sorted(defined):
        if f"`{lab}`" not in rules:
            problems.append(f"label {lab} is not listed in WRITING_RULES.md")
    # figures drawn from the current data
    for name, data in figures.items():
        pdf = FIGS / f"{name}.pdf"
        got = paper_figures.stored_digest(pdf)
        if got is None:
            problems.append(f"figs/{name}.pdf is missing; run --write")
        elif got != paper_figures.digest(data):
            problems.append(f"figs/{name}.pdf was drawn from other data; run --write")
    # the abstract
    if (PAPER / ABSTRACT).exists():
        words = len(re.findall(r"[A-Za-z0-9][\w'.,-]*", flat((PAPER / ABSTRACT).read_text(encoding="utf-8"))))
        if words > 200:
            problems.append(f"the abstract has {words} words; at most 200")
    # the ARR writing note's rules (tools/paper/paper_style.py)
    order = [ABSTRACT] + [f for f in FILES if f != ABSTRACT] + APPENDIX
    problems += paper_style.problems(PAPER, order, set(FILES), ABSTRACT, labels().values())
    # claims and drift
    for statement, ok, detail in CLAIMS:
        if not ok:
            problems.append(f"false: {statement} ({detail})")
    return problems


def write(blocks, figures):
    for rel, bl in blocks.items():
        path = PAPER / rel
        text = path.read_text(encoding="utf-8")
        for name, body in bl.items():
            rx = marker_re(name)
            if not rx.search(text):
                raise SystemExit(f"{rel}: no markers for block {name}. Place\n"
                                 f"% BEGIN GENERATED {name} ({SCRIPT} --write)\n% END GENERATED {name}\n"
                                 f"where it belongs, then run --write again.")
            text = rx.sub(lambda m: MARK.format(name=name, script=SCRIPT, body=body), text)
        path.write_text(text, encoding="utf-8", newline="\n")
    for name, data in figures.items():
        paper_figures.draw(name, data, FIGS / f"{name}.pdf")


def print_facts():
    for name, (value, source, tier) in FACTS.items():
        print(f"[{tier}] {name} = {value!r}\n      {source}")
    print()
    for statement, ok, detail in CLAIMS:
        print(("ok    " if ok else "FALSE ") + statement + (f" ({detail})" if detail and not ok else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--facts", action="store_true")
    a = ap.parse_args()
    phrases, blocks, figures = build()
    if a.facts:
        print_facts()
        for rel, ps in phrases.items():
            print(f"\n{rel}:")
            for p in ps:
                print("   ", p)
        return 0
    if a.write:
        write(blocks, figures)
        print(f"wrote {sum(len(b) for b in blocks.values())} blocks and {len(figures)} figures")
    problems = check(phrases, blocks, figures)
    n_phr = sum(len(p) for p in phrases.values())
    print(f"{len(CLAIMS)} claims and drift checks, {n_phr} phrases, "
          f"{sum(len(b) for b in blocks.values())} blocks, {len(figures)} figures")
    if problems:
        print(f"CHECK FAILED: {len(problems)} problem(s)")
        for p in problems:
            print("  -", p)
        return 1
    print("check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
