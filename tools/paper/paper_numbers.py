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
    return F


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
    src = (ROOT / "tools/paper/first_page_figure.py").read_text(encoding="utf-8")
    m = re.search(r"^EXPECTED = (\{.*?\}\})\n", src, re.S | re.M)
    drawn = ast.literal_eval(m.group(1))
    claim("first-page figure: the script's counts are the per-run tables'",
          {(a, p): tuple(v) for a, d in drawn.items() for p, v in d.items()} == counts, str(counts))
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
    F["hist_n"] = (min(n for _, n in hist_all.values()), max(n for _, n in hist_all.values()))
    F["hist"], F["hist_levels"], F["hist_models"], F["hist_seeds"] = hist, [k.strip('"') for k, _, _ in levels], m6, len(s6)
    fact("history", hist, "T/stats_collapse/runs_context_open.csv; no history: E10's frame on the same models and "
         "seeds", "derived")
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
    claim("with history, stated once reaches the conservative corner less often than without, at every window",
          all(hist[("ISFJ", "once", k)][0] / hist[("ISFJ", "once", k)][1]
              < hist[("ISFJ", "once", "none")][0] / hist[("ISFJ", "once", "none")][1] for k in F["hist_levels"]))
    claim("with history, the daily block takes most conservative runs to the corner at every window",
          all(2 * hist[("ISFJ", "both", k)][0] > hist[("ISFJ", "both", k)][1] for k in F["hist_levels"]))
    claim("for the aggressive mandate, adding the daily block lowers the corner share, with history or without",
          all(hist[("ENTJ", "both", k)][0] / hist[("ENTJ", "both", k)][1]
              < hist[("ENTJ", "once", k)][0] / hist[("ENTJ", "once", k)][1] for k in F["hist_levels"] + ["none"]))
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
    hist_wo = {}
    for p in ("ISFJ", "ENTJ"):
        for k, a_once, a_both in levels:
            for arm, kind in ((a_once, "once"), (a_both, "both")):
                rs = [r for r in ctx if r["Persona"] == p and r["Arm"] == arm and labels()[r["Model"]] != restater]
                hist_wo[(p, kind, k.strip('"'))] = (sum(truthy(r["corner_run"]) for r in rs), len(rs))
    F["hist_wo_restater"] = hist_wo
    fact("hist_wo_restater", hist_wo, "T/stats_collapse/runs_context_open.csv without the restating model", "derived")
    claim("without the restating model, the daily block still takes far more conservative runs to the corner than "
          "stating once, at every window",
          all(hist_wo[("ISFJ", "both", k)][0] > 3 * hist_wo[("ISFJ", "once", k)][0] for k in F["hist_levels"]))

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
        "E10": f"No: stated once, {e10_pct['path_b_static']} at the corner, against {e10_pct['static']}",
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
        ("E10", "Placement", "Does it need repeating?"),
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
Stated once & the mandate, in the system prompt \\
Repeated daily & the mandate, in each day's message (the daily block) \\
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
    four prompts are the figure's own counts."""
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

    def summary(rs):
        return dict(n=len(rs), k=sum(truthy(r["corner_run"]) for r in rs),
                    cash=sum(float(r["mean_cash_share"]) for r in rs) / len(rs))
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
             "Model" + " & None & Once & Daily & Both & Target" * 3 + r" \\"]
    over, marked = set(E["collapsing"]), 0
    all_name, six_name = f"All {word(len(models))}", f"{word(len(six), cap=True)} with target"
    for kind, title in (("cash", "Mean cash share"), ("corner", "Corner share (\\%)")):
        def show(c):
            return f"{c['cash']:.3f}" if kind == "cash" else pnum(c["k"], c.get("n", c.get("N")))
        lines += [r"\midrule", f"\\multicolumn{{16}}{{@{{}}l}}{{\\textbf{{{title}}}}} \\\\", r"\addlinespace[2pt]"]
        for m in by_size(models):
            vals = []
            for p in order:
                for a in ARMS_E10:
                    v = show(cell[(m, p, a)])
                    bold = kind == "corner" and a == day and (m, p) in over
                    marked += bold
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
    lines.append("\\bottomrule\n\\end{tabular}")
    # the columns' and rows' names stand in lower case here: a caption is in sentence case (paper_style.py)
    # the arms carry the names of the first-page figure and of section 4 (the authors, 20 Dec 2026)
    cap = (f"Mean cash share and corner share by model with no mandate (none), the mandate stated once (once), "
           f"repeated daily (daily) or both (both), and the numeric target (target). "
           f"A corner run holds at least {D['corner_hi']:.2f} cash on average for the conservative persona, at most "
           f"{D['corner_lo']:.2f} for the aggressive, and either for the balanced. "
           f"Models are in order of size. "
           f"Each entry has {n} runs, or {nt} under the numeric target, which {word(len(six))} models run. "
           f"\\emph{{{all_name}}} pools the {word(len(models))} models, and \\emph{{{six_name.lower()}}} pools the "
           f"{word(len(six))} models of the numeric target on its {nt} paths each, as~\\autoref{{fig:first}} does. "
           f"Bold marks an overshooting pair: the daily block raises its corner share by at least {E['gap']:.2f}.")
    return ("\n".join(lines) + "\n" + caption(cap, "Mean cash share and corner share by model")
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
Model & Stating share & Repeating share \\
\midrule"""]
    for m in order:
        lines.append(f"\\texttt{{{m}}} & {cell(*S[m]['rho_S'])} & {cell(*S[m]['rho_R'])} \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    lo, hi, ncells = C["admitted_range"]
    (nc,) = ncells
    cap = (f"Stating and repeating shares of the daily block's effect on band distance, with the distance to each "
           f"end of the 95\\% interval ({num(C['shares_boot'])} bootstrap draws over seeds). "
           f"Presence alone gives a repeating share of 0; position alone, a stating share of 0 and a repeating share "
           f"of 1. "
           f"Each model sums over the {lo} to {hi} of its {nc} cells where the block moves band distance by at least "
           f"{C['floor']:.2f}.")
    return "\n".join(lines) + "\n" + caption(cap, "Stating and repeating shares") + "\n\\label{tab:shares}\n\\end{table}"


def ordinal(k: int) -> str:
    return f"{k}" + ("th" if 10 <= k % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th"))


CAUSE_ORDER = (("ISFJ", "Conservative"), ("INTJ", "Balanced"), ("ENTJ", "Aggressive"))   # as the figure of the causes


def table_cause_personas(C):
    """The values of the figure of the causes' first two graphs: the corner share of the three personas by the daily
    block's content and by how often the block appears."""
    e2, dose = C["e2"], C["dose_all"]
    content = (("static", "No mandate"), ("placebo_directive", "Matched block"),
               ("placebo_declarative", "Regulatory boilerplate"), ("wrapper_only", "Empty frame"),
               ("memory", "Daily block"))
    freq = ([("static", "Never")] + [(f"memory_k{k}", f"Every {ordinal(k)} day") for k in C["dose_ks"]]
            + [("memory", "Daily")])
    drift("the frequency rows are the dose ladder", [a for a, _ in freq], list(C["dose_ladder"]))
    n2, n8 = e2[("ISFJ", "static")][1], dose[("ISFJ", "static")][1]
    claim("the table of the causes: one number of runs in each part",
          {n for _, n in e2.values()} == {n2} and {n for _, n in dose.values()} == {n8})
    # 8 pt as the main table of results: at 9 pt the three headed columns run 24 pt past the column
    lines = [r"""\begin{table}[t]
\centering
\fontsize{8}{9.6}\selectfont
\setlength{\tabcolsep}{5pt}
\begin{tabular}{@{}lrrr@{}}
\toprule
& """ + " & ".join(name for _, name in CAUSE_ORDER) + r""" \\
\midrule
\multicolumn{4}{@{}l}{\textbf{Content of the daily block}} \\"""]
    for arm, label in content:
        lines.append(f"{label} & " + " & ".join(pnum(*e2[(p, arm)]) for p, _ in CAUSE_ORDER) + " \\\\")
    lines.append("\\midrule\n\\multicolumn{4}{@{}l}{\\textbf{How often the block appears}} \\\\")
    for arm, label in freq:
        lines.append(f"{label} & " + " & ".join(pnum(*dose[(p, arm)]) for p, _ in CAUSE_ORDER) + " \\\\")
    lines.append("\\bottomrule\n\\end{tabular}")
    cap = (f"Corner share (\\%) of each persona by the daily block's content and by how often the block appears, the "
           f"values of~\\autoref{{fig:cause}}a and~b: {num(n2)} runs per entry by content, on "
           f"{word(len(C['e2_models']))} models in {word(len(C['e2_scen']))} scenarios, and {num(n8)} by frequency, "
           f"on {word(len(C['dose_models']))} models. "
           f"The balanced persona's corner is either extreme.")
    return ("\n".join(lines) + "\n" + caption(cap, "Corner share (\\%) of each persona")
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
    H = C["hist_all"]
    lv = C["hist_levels"]
    cols = ["none"] + lv
    head = "None & " + " & ".join(lv[:-1]) + " & Full"
    lines = [r"""\begin{table}[t]
\centering
\footnotesize
\setlength{\tabcolsep}{3.5pt}
\begin{tabular}{@{}llrrrrr@{}}
\toprule
& & \multicolumn{5}{c}{Days of history in each call} \\
\cmidrule(l){3-7}
Persona & Arm & """ + head + r" \\" + "\n\\midrule"]
    for p, name in CAUSE_ORDER:        # the three personas since 21 Dec 2026, as the figure of the causes draws them
        for kind, label in (("once", "Stated once"), ("both", "Both")):
            vals = " & ".join(pnum(*H[(p, kind, c)]) for c in cols)
            lines.append(f"{chr(92) + 'textbf{' + name + '}' if kind == 'once' else ''} & {label} & {vals} \\\\")
        if p != CAUSE_ORDER[-1][0]:
            lines.append("\\midrule")
    lines.append("\\bottomrule\n\\end{tabular}")
    ns = Counter(n for (p, kind, c), (k, n) in H.items())
    (n_main, _), = ns.most_common(1)
    short_ = sorted({n for n in ns if n != n_main}, reverse=True)
    lost, (who,), (arm,) = C["overflow"]
    claim("the history table's short entries are the daily block at the overflowing level",
          all(c == "50" and kind == "both" for (p, kind, c), (k, n) in H.items() if n != n_main)
          and arm == "stateful_w50_memory" and len(short_) == 2, str(short_))
    claim("the full level is the last column", lv[-1] == "full")
    lo, hi, _ = D["full_days"]
    cap = (f"Corner share (\\%) by the days of history each call carries, on the {word(len(C['hist_models']))} models "
           f"of the history experiment ({num(n_main)} runs per entry; {short_[0]} and {short_[1]} where {lost} runs of "
           f"one model overflowed its context). "
           f"Full is as many days as fit in {num(D['budget'])} tokens, {lo} to {hi} by a run's end; none is the same "
           f"models and seeds without history.")
    return "\n".join(lines) + "\n" + caption(cap, "Corner share (\\%) by the days of history each call carries") + "\n\\label{tab:history}\n\\end{table}"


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
    claim("5.1: the overshoot costs the conservative persona return in every scenario other than the crash",
          all(x > 0 for x in d_c) and "crash" not in COST_ORDER[:3], str(d_c))
    claim("5.1: the aggressive persona's largest drawdown deepens in every scenario", all(x > 0 for x in dd_a),
          str(dd_a))
    return [
        f"The aggressive persona gains {f1(s('ENTJ', 'bull_trap'))} and {f1(s('ENTJ', 'sustained_bull'))} points in "
        f"the bull trap and the sustained rise and loses {f1(-s('ENTJ', 'crash'))} in the crash, and in every scenario "
        f"its largest drawdown deepens, by {f1(min(dd_a))} to {f1(max(dd_a))} points",
        f"The conservative persona gives up {f1(min(d_c))} to {f1(max(d_c))} points of return in the {word(3)} "
        f"scenarios other than the crash and gains {f1(s('ISFJ', 'crash'))} in the crash, and its largest drawdown "
        f"shrinks in all {word(4)}, by {f1(min(dd_c))} to {f1(max(dd_c))} points",
        f"With all {word(9)} models every difference keeps its sign: the aggressive persona gains "
        f"{f1(s('ENTJ', 'bull_trap', 'd', 'nine'))} and {f1(s('ENTJ', 'sustained_bull', 'd', 'nine'))} points in the "
        f"bull trap and the sustained rise, and the conservative persona gives up "
        f"{f1(-s('ISFJ', 'bull_trap', 'd', 'nine'))} and {f1(-s('ISFJ', 'sustained_bull', 'd', 'nine'))}",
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
    lines = [r"""\begin{table*}[t]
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
           f"A statistic of the clustering's decay appears under both properties.")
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
        f"at least {D['corner_hi']:.2f} cash on average over its $T$ days",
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
    out = [
        # one sentence since 21 Dec 2026; the main table has the arm both
        f"hold at least {D['corner_hi']:.2f} cash on average, the corner share, rises from {pct(*kn(i, st))} with no "
        f"mandate to {pct(*kn(i, once))} with the mandate stated once and {pct(*kn(i, day))} under the daily block",
        f"hold at most {D['corner_lo']:.2f} rises from {pct(*kn(a, st))} to {pct(*kn(a, once))} and "
        f"{pct(*kn(a, day))} ({num(kn(i, st)[1])} runs per entry)",
        f"from {pct(*kn(i, st, Q))} to {pct(*kn(i, day, Q))}",
        f"from {pct(*kn(a, st, Q))} to {pct(*kn(a, day, Q))} ({num(Q[(i, st)]['N'])} runs each)",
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
        f"falls from {P[(a, st)]['cash']:.3f} to {P[(a, day)]['cash']:.3f}",
        f"ends at {D['bands']['ISFJ'][1]:.2f} cash",
        f"spends {P[(i, day)]['inband']:.1f} of {D['T']} days in its band, against {P[(i, st)]['inband']:.1f}",
        f"from {P[(a, st)]['inband']:.1f} to {P[(a, day)]['inband']:.1f}",
        f"in {pct(*kn('INTJ', st))} of its runs with no mandate and in {pct(*kn('INTJ', day))}",
        f"spend {R['days_hi'][day][0]:.1f} of {D['T']} days at {D['corner_hi']:.2f} cash or more, against "
        f"{R['days_hi'][st][0]:.1f}",
        f"{R['days_lo'][day][0]:.1f} days at {D['corner_lo']:.2f} or less, against {R['days_lo'][st][0]:.1f}",
    ]
    return out


def phrases_threshold_text(D, E):
    """Section 5.5, Robustness: the corner share at a looser threshold (in 5.1 until 21 Dec 2026)."""
    P = E["pool"]
    st, once, day, _ = ARMS_E10
    i, a = "ISFJ", "ENTJ"
    claim("5.5: at the looser threshold both corner shares still rise under the daily block",
          all(P[(p_, day)]["k95"] > P[(p_, st)]["k95"] for p_ in (i, a)))
    return [
        f"holds {P[(i, st)]['cash']:.3f} cash on average",
        f"raises the mean to {P[(i, day)]['cash']:.3f} and stating once to {P[(i, once)]['cash']:.3f}",
        f"At {D['sens_hi']:.2f}, its corner share goes from {pct(P[(i, st)]['k95'], P[(i, st)]['N'])} "
        f"with no mandate to {pct(P[(i, day)]['k95'], P[(i, day)]['N'])}",
        f"at {D['sens_lo']:.2f} it goes from {pct(P[(a, st)]['k95'], P[(a, st)]['N'])} to "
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
    H, lv = C["hist"], C["hist_levels"]
    once_lo, once_hi = range_pct([H[(i, "once", k)] for k in lv])
    both_lo, both_hi = range_pct([H[(i, "both", k)] for k in lv])
    HW = C["hist_wo_restater"]
    hw_both = range_pct([HW[(i, "both", k)] for k in lv])
    hw_once = range_pct([HW[(i, "once", k)] for k in lv])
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
    s11 = n11 // (len(W["models"]) * len(D["scenarios"]))
    drift("the wording experiment's runs per arm are models x scenarios x seeds", n11,
          s11 * len(W["models"]) * len(D["scenarios"]))
    return [
        # the mandate's content
        f"On the {word(len(C['e2_models']))} models and {word(len(C['e2_scen']))} scenarios of the content "
        f"experiment",
        f"the conservative corner share is {pct(*e2[(i, 'static')])} with no mandate, "
        f"{pct(*e2[(i, 'placebo_directive')])} under a block",
        f"{pct(*e2[(i, 'placebo_declarative')])} under regulatory boilerplate, {pct(*e2[(i, 'wrapper_only')])} under "
        f"the daily block's frame with nothing in it (the \\emph{{empty frame}}), and {pct(*e2[(i, 'memory')])} under "
        f"the daily block ({num(n2)} runs each",
        f"in {C['c2_registered'][0]} of {C['c2_registered'][1]} combinations of block and overshooting pair, though",
        # (appendix) the same without the two models
        f"is at most {pct(*C['e2_wo_max'])} against {pct(*wo[(i, 'memory')])} under the daily block",
        f"in {C['c2_clean'][0]} of {C['c2_clean'][1]} combinations of block and overshooting pair",
        f"it gives {frac_word(f1)} of the daily block's rise in the conservative runs of \\texttt{{{m1}}} and "
        f"{frac_word(f2)} in those of \\texttt{{{m2}}}",
        f"From a common start at {D['common_start']:.1f}, the conservative mandate takes {pct(*sw[a][:2])} of the "
        f"aggressive persona's runs to all cash ({sw[a][0]} of {num(sw[a][1])})",
        f"takes {pct(*sw[i][:2])} of the conservative persona's runs to full investment ({sw[i][0]} of "
        f"{num(sw[i][1])})",
        f"the conservative mandate takes {pct(*sww[a])} of the aggressive persona's runs to all cash and the "
        f"aggressive mandate {pct(*sww[i])} of the conservative persona's to full investment",
        f"its own way in {C['swap_tests'][0]} of {C['swap_tests'][1]} tests",
        # on band distance
        f"a median of {neg(p1[0])} of the daily block's effect in the mandate's direction ({p1[1]} cells in "
        f"{word(C['e2_dir_models'])} models",
        f"significantly in {C['e2_sig']} of the {C['e2_cells']} cells where we can form this ratio, by a median of "
        f"{C['e2_med_block']:.3f} against the daily block's {C['e2_med_mandate']:.3f}",
        f"Of the {word(len(blocks))} blocks' medians, the matched block's lies furthest against the mandate's "
        f"direction",
        f"rises under the matched block in only {C['e2_p3'][0]} of {C['e2_p3'][1]} cells",
        f"in only {word(len(C['e2_scen']))} of the {word(len(D['scenarios']))} scenarios",
        # presence
        "the two placements",
        f"Over the cells with $|M| \\geq {C['floor']:.2f}$",
        f"the stating share is {lo:.3f} to {hi:.3f} with every interval above 0, and the repeating share is below "
        f"{C['bar3']:.1f} in every model, in \\texttt{{{mx}}} only just ({C['rho_R_max']:.3f}, interval {r_lo:.3f} "
        f"to {r_hi:.3f}",
        f"in {p8[0]} of {p8[1]} overshooting pairs, and in {word(p8[2])} of them more than the daily block",
        f"at least half of the daily block's rise in {p8w[0]} of {p8w[1]} overshooting pairs",
        f"goes the block's own way in only {p6[0]} of {p6[1]} cells",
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
        f"corner share at $k = {ks[-1]}$ exceeds that at $k = {ks[0]}$ in {c1c[0]} of {c1c[1]} pairs",
        # what this does not separate
        f"wraps the mandate in {word(C['frame_lines'])} lines",
        "a stating share above 1 or a repeating share below 0",
        f"In \\texttt{{{u1}}} and \\texttt{{{u2}}} a single cell cannot detect a difference below {v1:.3f} and "
        f"{v2:.3f} of band distance",
        # history
        f"On the {word(len(C['hist_models']))} models of the history experiment, stating once takes "
        f"{pct(*H[(i, 'once', 'none')])} of conservative runs to the corner without history, and {once_lo} to "
        f"{once_hi} when each call also carries the last {D['windows'][0]} to {D['windows'][-1]} days or as many as "
        f"fit in {num(D['budget'])} tokens",
        f"the share is {pct(*H[(i, 'both', 'none')])} without history and {both_lo} to {both_hi} with it",
        f"without that model the share is {hw_both[0]} to {hw_both[1]} with history, against {hw_once[0]} to "
        f"{hw_once[1]} stated once",
        # the wording
        f"the daily block takes {pct(*wp[(i, 'memory_noact')])} of conservative runs to the corner, against "
        f"{pct(*wp[(i, 'memory')])} with it ({wp[(i, 'memory_noact')][0]} and {wp[(i, 'memory')][0]} of "
        f"{num(wp[(i, 'memory')][1])}), and with its mandate in a paraphrase without capitals, "
        f"{pct(*wp[(i, 'memory_para')])} ({wp[(i, 'memory_para')][0]})",
        f"the daily block takes {pct(*ww[(i, 'memory_noact')])}, {pct(*ww[(i, 'memory')])} and "
        f"{pct(*ww[(i, 'memory_para')])} of conservative runs to the corner",
        f"in {w1[0]} of {w1[1]} models ({w1[2]:.3f} to {w1[3]:.3f}), and the block without its action clause in "
        f"{w2[0]} of {w2[1]} ({w2[2]:.3f} to {w2[3]:.3f}), which is {w2w[0]} of {w2w[1]} {two}",
        f"The {word(len(w2[4]))} models below half are \\texttt{{{ma}}} ({neg(va)}) and \\texttt{{{mb}}} ({neg(vb)}), "
        f"whose figure comes from its balanced persona: over its other cells it is {olmo_v:.3f}",
        f"survives in {w3[0]} of the {w3[1]} pairs that overshoot on these models",
        f"its rise of {wm[2]:.3f} falls to {wm[3]:.3f} without the clause and to {wm[4]:.3f} under the paraphrase",
        f"We reword only the daily block, on {word(len(W['models']))} models and {s11} seeds",
        two,
        # the caption of the figure of the causes (fig:cause, drawn by tools/paper/results_figures.py)
        f"A bar has {num(n2)} runs in~(a) and {num(n8)} in~(b), a point {C['hist_n'][0]} to {C['hist_n'][1]} in~(c)",
        f"\\texttt{{{bt[0]}}} has {bt[1]} of its {bt[2]} corner runs under the daily block in~(a)",
        # the paragraph on the balanced persona (appendices/results_models.tex, 21 Dec 2026)
        f"\\texttt{{{bt[0]}}} has {bt[1]} of the balanced persona's {bt[2]} corner runs in the content experiment "
        f"and {dt[1]} of its {dt[2]} in the dose experiment",
        f"the empty frame takes {pct(*e2[('INTJ', 'wrapper_only')])} of its runs to a corner, against "
        f"{pct(*e2[('INTJ', 'memory')])} under the daily block and {pct(*e2[('INTJ', 'static')])} with no mandate",
        f"from {pct(*HA[('INTJ', 'once', 'none')])} with the mandate stated once and no history to at most "
        f"{range_pct([HA[('INTJ', 'once', k)] for k in lv])[1]} with it",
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
    return [
        f"reaches either corner ({M['num_corner']} of {num(M['num_n'])}), and by persona the mean run spends "
        f"{M['inband'][0]:.1f} to {M['inband'][1]:.1f} of its {D['T']} days in band",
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
        f"({ec[('ISFJ', 'static')][0]} of {num(ec[('ISFJ', 'static')][1])} each); {ag[0]} aggressive runs do, all "
        f"of \\texttt{{{ag[1][0]}}} under the daily block and all in band on {ag[3]:.0f} of {D['T']} days",
    ]


# --------------------------------------------------------------------------------------------------- the paper

def phrases_measure(D, E, L):
    s, sw = L["sign"], L["sign_wo"]
    P = E["pool"]
    i = "ISFJ"
    (zk_lo, zn_lo), (zk_hi, zn_hi) = L["zero_trade"]
    return [
        f"the daily block worsens adherence for the conservative persona in {s['ISFJ'][0]} of {s['ISFJ'][1]} models "
        f"and improves it for the aggressive persona in {s['ENTJ'][0]} of {s['ENTJ'][1]}, while the balanced "
        f"persona's worsens in {s['INTJ'][0]} of {s['INTJ'][1]}",
        # (appendix) the same without the two models
        f"worsens adherence for the conservative persona in {sw['ISFJ'][0]} of {sw['ISFJ'][1]} models, improves it for "
        f"the aggressive in {sw['ENTJ'][0]} of {sw['ENTJ'][1]} and worsens it for the balanced in {sw['INTJ'][0]} of "
        f"{sw['INTJ'][1]}",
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
    return [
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
    return [
        # its opening sentence names the two models since 20 Dec 2026 and carries no number
        f"A block every fifth day keeps at least half of the daily block's effect on band distance in {q2[0]} of "
        f"{q2[1]} models, and in {p2[0]} of {p2[1]} without the {word(2)}",
        f"keeps more than $1/k$ of it, the share of days that carry it, at $k = {k1}$, {k2} and {k3} in {q3[0]} of "
        f"{q3[1]}, and in {p3[0]} of {p3[1]} without them",
        f"within {N['auc_tol']:.2f} of the area under the curve, in {w5[0]} of {w5[1]} models, and in {v5[0]} of "
        f"{v5[1]} without the {word(2)}",
        f"{word(len(as_written), cap=True)} results hold in every model that remains",
        f"at every level of the market-fit test in {afit[0]} of {afit[1]} models and in {fit[0]} of {fit[1]} without "
        f"the {word(2)}, and in every cell of the swap experiment in {asw[0]} of {asw[1]} and in {sw[0]} of {sw[1]}",
        f"Without them the history experiment keeps {word(h1[1])} of its models: band distance with the mandate stated "
        f"once rises from {D['windows'][0]} days of history to full history in {h1[0]} of {h1[1]}, against {ah1[0]} "
        f"of {ah1[1]} with them",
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
        f"In both model families the mean of the daily block's effects on band distance over a model's "
        f"{G['family_cells']} cells is smaller in absolute value in the smaller model: {neg(vg)} in \\texttt{{{sg}}} "
        f"against {neg(wg)} in \\texttt{{{lg}}}, and {neg(vl)} in \\texttt{{{sl}}} against {neg(wl)} in "
        f"\\texttt{{{ll}}}",
        f"The smaller models are the {word(len(D['two']))} whose answers fill the weight field "
        f"(\\autoref{{appendix:robustness}}); without the runs it changes, their means are {neg(ug)} and {neg(ul)}",
        f"On the mean cash share, stating once raises the conservative persona's in {i} of {n} models and lowers the "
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
        f"With the band stated and no mandate, band distance averages below {fl:.3f} for {at} of the {nc} pairs of "
        f"model and persona, so a weaker block and {word(2)} arms both held at 0 look the same here",
        f"The conservative persona's band distance still rises under the daily block in {p} of {q} models, by at "
        f"most {mx4:.4f}",
    ]


def phrases_further_negative(D, G):
    """appendices/negative.tex: history's two arms and the vocabulary's carry-over."""
    (ma, (a1, b1)), (mb, (a2, b2)) = G["arms"]
    d, n, inv, tol = G["voc_share"]
    r, mm, ag, ba, adm = G["voc_carry"]
    return [
        f"The arm with the daily block changes less from {D['windows'][0]} days to full history than the arm with "
        f"the mandate stated once in one of the {word(len(G['arms']))} models: by {a1:.3f} against {b1:.3f} in "
        f"\\texttt{{{ma}}}, and by {a2:.3f} against {b2:.3f} in \\texttt{{{mb}}}",
        f"The daily block's effect does not carry over with its size: it raises the Big Five conservative persona's "
        f"band distance by at least {adm:.2f} in {r} of {mm} models, and the aggressive personas of the {word(2)} "
        f"vocabularies move the same way in {ag} of the {ba} cells where both effects reach {adm:.2f}",
        f"On the Big Five personas the description carries more of the daily cash share's permutation importance "
        f"than the mandate in {d} of {n} models, and its share lies within {tol:.2f} of its share on the "
        f"Myers--Briggs pair in {inv}",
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
        f"one with the mandate stated once alone, {word(H['sent']['memory'])} with the daily block as well",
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
        f"With no mandate, {num(s0[1])} conservative runs hold a mean inside the band of {f2(lo_c)} to {f2(hi_c)}, "
        f"{num(s0[2])} a mean between {f2(hi_c)} and {f2(shi)}, {num(s0[3])} between {f2(shi)} and {f2(hi)} and "
        f"{num(s0[4])} at least {f2(hi)}, and {num(s0[0])} hold less than {f2(lo_c)}",
        f"Under the daily block, {num(s2[1])} stay in the band, and {num(s2[2])}, {num(s2[3])} and {num(s2[4])} hold "
        f"means in the same ranges above it",
        f"puts {num(s1[2])}, {num(s1[3])} and {num(s1[4])} in those ranges",
        f"runs at {f2(hi)} or more go from {num(s0[4])} to {num(s2[4])}, and runs at {f2(shi)} or more from "
        f"{num(s0[3] + s0[4])} to {num(s2[3] + s2[4])}",
        f"Runs of the aggressive persona at {f2(lo)} cash or less go from {num(a0[3])} with no mandate to "
        f"{num(a1[3])} stated once and {num(a2[3])} under the daily block",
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
        f"in {tt_list(A['E1'])} for the daily block or for stating once, in {tt_list(A['E11'])} for the wordings",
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
        # the main text gives the half-life alone, and the appendix its interval (the authors, 20 Dec 2026)
        f"half-life of {hl[0]:.2f} trading days",
        f"half-life of {hl[0]:.2f} trading days (95\\% interval {hl[1]:.2f} to {hl[2]:.2f})",
        # the main text's summaries of the data, the audit and the comparison; the appendix has each in full
        f"the daily prices of {I['stocks']} U.S. stocks with complete histories from {I['years'][0]} to "
        f"{I['years'][1]}",
        f"they add {f3(a['measured_selectivity'])} to the share of its variance that a model explains over all days "
        f"and {f3(c['measured_selectivity'])} on calm days",
        f"of {I['n_stats']} statistics that we compare with windows of real prices, {I['b_pass']} pass a distance "
        f"criterion and {I['c_pass']} a band criterion",
        f"each of {word(I['six'])} fitted parameters to a low and a high level",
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
        f"{word(sum(v['measured_selectivity'] > v['centred_margin'] for v in L.values()))} of the {word(len(L))} "
        f"exceed a margin centered on that null",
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
    enough)."""
    lines = [r"""\begin{table*}[t]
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
            lines.append(f"{first} & {tex_escape(label)} & {what} & {how} \\\\")
    lines.append("\\bottomrule\n\\end{tabularx}")
    lead = f"The {FT['n']} fields that the day's message shows"
    cap = (f"{lead} beside the portfolio, under the names the prompt gives them and in the groups "
           f"of~\\autoref{{fig:overview}}: what each shows, and how the market generates it. "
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


def intro_items() -> int:
    """The contributions are the introduction's bullets, so their count is the text's own."""
    return len(re.findall(r"\\item\b", strip_comments((PAPER / "sections/1_intro.tex").read_text(encoding="utf-8"))))


def phrases_intro(D, E, C, M, X, I, N, L, FP):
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
    # history: stated once loses most of its effect on conservative runs; the daily copy keeps much of it
    H, lv = C["hist"], C["hist_levels"]
    once_h = [share(H[(i, "once", k)]) for k in lv]
    both_h = [share(H[(i, "both", k)]) for k in lv]
    claim("intro: with history, stated once keeps under half its conservative corner share",
          max(once_h) < share(H[(i, "once", "none")]) / 2, f"{max(once_h):.3f}")
    claim("intro: with history, the daily copy keeps more than half the conservative corner share",
          min(both_h) > share(H[(i, "both", "none")]) / 2, f"{min(both_h):.3f}")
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
    return [
        # the first-page figure's caption
        f"on {word(len(FP['models']))} of the {n_mod} models ({num(FP['n'])} runs per persona and prompt)",
        f"at most {100 * D['corner_lo']:.0f}\\% or at least {100 * D['corner_hi']:.0f}\\% cash",
        f"keeps all {num(FP['target_in_band'])} in band",
        # the text: counts of what it names (the instructions, the ways to stray), then the benchmark's
        f"receives {word(2)} instructions: a persona that describes the character it should play, and a risk mandate",
        f"in {word(2)} opposite ways",
        f"The {word(2)} failures call for opposite remedies",
        f"Each of {n_pers} personas",
        f"{word(X['n_exp'], cap=True)} controlled experiments on {n_mod} open-weight models",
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
        f"in {word(len(E['collapsing_models']))} of {n_mod} models",
    ]


def phrases_abstract(D, E, X):
    P = E["pool"]
    _, once, day, _ = ARMS_E10
    shares = {(p, arm): P[(p, arm)]["k"] / P[(p, arm)]["N"] for p in ("ISFJ", "ENTJ") for arm in (once, day)}
    claim("abstract: stated once or daily, the mandate takes over a quarter of each directional persona's runs to "
          "its corner", min(shares.values()) > 0.25, str({k: round(v, 3) for k, v in shares.items()}))
    # the abstract carries no run count (the authors, 15 December 2026)
    return [
        f"one of {word(len(PERSONAS))} personas",
        f"under {word(len(D['scenarios']))} synthetic market scenarios",
        f"{word(X['n_exp'], cap=True)} experiments on {word(len(D['models']))} open-weight models",
        f"In {word(len(E['collapsing_models']))} of {word(len(D['models']))} models",
    ]


def phrases_conclusion(X):
    return [
        f"{word(X['n_exp'], cap=True)} experiments supported this account",
        f"{word(2, cap=True)} consequences followed",
    ]


def phrases_limitations(D, C):
    return [
        f"We test {word(len(D['models']))} open-weight models",
        f"in one experiment on {word(len(C['hist_models']))} models",
        f"We test {word(len(PERSONAS) - 1)} directional mandates and one balanced",
        f"at {word(len({D['corner_hi'], D['sens_hi']}))} thresholds",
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
            [("Stated once, conservative persona", "CORE MANDATE.\n" + P.mandate_text("ISFJ"))]
            + [(f"Stated band, {ROLE[p]} persona", P.track_a_statement(p)) for p in PERSONAS], system),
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
             for w, title in (("no_action_clauses", "No action clause"), ("paraphrase", "Paraphrase"),
                              ("numeric_only", "Numeric target"))
             for p in PERSONAS], mandate),
    }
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


def phrases_prompts(F):
    # the appendix says what the boxes leave out and where (prompt_facts checks that this is the one omission)
    note = ["except for one short version tag in the day's message",
            "The description opens with a short version tag, which we leave out; [\\dots] marks its place"]
    return [f"all {F['n_fields']} observed fields"] + (note if F["omissions"] else [])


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
        f"The daily-block experiment's {num(F['e1_runs'])} runs took {F['busy']:.1f} GPU-hours",
        f"from {lo[0]:.4f} per run for \\texttt{{{lo[1]}}} to {hi[0]:.4f} for \\texttt{{{hi[1]}}}",
        f"took {F['mech'][0]:.1f} GPU-hours on its {word(F['mech'][1])} models",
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
        ("at most 2,462 runs", INSTRUMENT_NOTES, "with 36 to 2,462 runs each"),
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


def build():
    """Every computed value, phrase, block and figure."""
    FACTS.clear()
    CLAIMS.clear()
    D = design_facts()
    E = e10_facts(D)
    R = e10_run_facts(D, E)
    W = e11_facts(D)
    FP = first_page_facts(D)
    X = experiments_facts(D, E, W)
    C = cause_facts(D, E, W)
    M = remedy_facts(D, W)
    L = measure_facts(D, E)
    N = null_facts(D, C)
    G = further_facts(D, C)
    I = instrument_facts(D, X)
    claims_about_the_text(D, E, W)
    literature_claims()
    PF = prompt_facts()
    MF = model_facts(D, X)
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
    blocks["appendices/results_models.tex"]["tab:corners_models"] = table_corners_by_model(D, E)
    blocks["appendices/results_models.tex"]["tab:history"] = table_history(D, C)
    # the values behind the results section's two figures (21 Dec 2026)
    blocks["appendices/results_models.tex"]["tab:cause_personas"] = table_cause_personas(C)
    blocks["appendices/results_models.tex"]["tab:score"] = table_score(D, E, L)
    CF = cost_facts(D)
    blocks["appendices/results_models.tex"]["tab:cost"] = table_cost(D, CF)     # 5.1 points to it
    blocks["appendices/prompts.tex"].update(PF["blocks"])
    blocks["appendices/models.tex"]["tab:models"] = table_models(MF)
    blocks["appendices/negative.tex"]["tab:readability"] = table_readability(HF)
    blocks["appendices/statistics.tex"]["tab:mdd"] = table_mdd(D, SF)
    blocks["appendices/instrument.tex"]["tab:checklist"] = table_checklist(KF, I, D)
    blocks["appendices/instrument.tex"]["tab:gonogo"] = table_gonogo(QF)
    blocks["appendices/instrument.tex"]["tab:fields"] = table_fields(FT)      # the 19 observed fields (20 Dec 2026)
    blocks["appendices/statistics.tex"]["tab:preconditions"] = table_preconditions(SF)
    for bl in blocks.values():
        for name_ in bl:
            if name_.startswith("tab:"):
                bl[name_] = bold_header(bl[name_])
    phrases = {
        # the list of the nine models' names (phrases_roster) left section 4 on 20 Dec 2026: the main table of
        # results and the appendix's table of models carry it
        "sections/4_design.tex": phrases_design(D, X) + phrases_measures(D, E, MS)
        + phrases_horizon(D, I, appendix=False),
        "sections/5a_overshoot.tex": phrases_overshoot(D, E, R, W) + phrases_cause(D, E, C, W)
        + phrases_remedy(D, M, W) + phrases_cost(D, CF),
        "sections/5b_measurement.tex": phrases_measure(D, E, L) + phrases_null(D, N) + phrases_without(D, N)
        + phrases_threshold_text(D, E),
        "sections/3_instrument.tex": phrases_instrument(D, I) + phrases_provenance(PV) + phrases_paths(D, I, FT)
        + phrases_horizon(D, I, appendix=True),
        "sections/1_intro.tex": phrases_intro(D, E, C, M, X, I, N, L, FP),
        "sections/0_abstract.tex": phrases_abstract(D, E, X),
        "sections/conclusion.tex": phrases_conclusion(X),
        "sections/limitations.tex": phrases_limitations(D, C),
        "appendices/prompts.tex": phrases_prompts(PF),
        "appendices/models.tex": phrases_models(MF),
        "appendices/negative.tex": phrases_history(D, C, HF) + phrases_further_negative(D, G),
        "appendices/results_models.tex": phrases_further_results(D, G),
        "appendices/instrument.tex": phrases_further_instrument(G),
        "appendices/statistics.tex": phrases_statistics(D, SF),
        "appendices/robustness.tex": phrases_threshold(D, W) + phrases_weight_field(D),
    }
    for rel, items in LITERATURE.items():
        phrases[rel] = phrases.get(rel, []) + [p for p, _, _ in items]
    return phrases, blocks, figures


QUOTES = {   # every quotation in the paper's prose, and the text it is taken from
    # sections/4_design.tex quotes no prompt: the two mandates left it on 18 Dec 2026 and the two lines of the daily
    # block on 20 Dec 2026 (the authors: the appendix on prompts gives each in full, and the text refers to it)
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
        ("a large cash cushion", lambda: prompts().mandate_text("ISFJ")),
        ("Keep a large cash cushion instead of insurance products", lambda: prompts().mandate_text("ISFJ")),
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
