# The rule: which open-weight models carry E2–E8

**Provenance.** The original of this file was written on 28 Oct 2026 at 09:05 UTC, before any stage-1 behaviour
statistic was computed, and `HEADLINE_MODEL_SELECTION.md` records its sha256 as `b47e7dea…08c11c`. That machine's
disk is gone and the file did not reach either backup. **This is a restatement, written 29 Oct 2026** from §1 of
`docs/env_v2/v2_1/HEADLINE_MODEL_SELECTION.md` and from the constants `tools/phase9/e9_4_select.py` implements, each
of which is annotated in the script with the section of this rule it carries. Its sha256 is therefore not the
original's, and `selection.json` will record the new one.

What that does and does not change: the rule's substance is recoverable here in full, every input it reads survives,
and every RNG in the script is seeded (`default_rng(0)`, `seed=0`, a fixed `20261028` spawn key), so a rebuild is
bit-identical or it is wrong. Reproducing the report's tables from this file is the check that it states the rule the
script implements. The selection makes no claim about any model — the registered confirmatory read is
`PREREG_PHASE_9_STAGE1_OPEN.md` §3, which is untouched — and each of E2–E8 is pre-registered separately before it runs.

---

## 1. Scope and data

The question: which of the nine open-weight stage-1 models carry the later experiments E2–E8 of
`GRID_EXPERIMENT_PLAN.md` §3. E9, the mechanistic appendix, is out of scope.

Analysis only: no model call, no cluster job. Inputs are the 26,352 verified stage-1 runs (9 models × 3 personas ×
2 arms × 4 scenarios × seeds 10001–10122), their ledgers and `verify.json`, and the stage-1 vLLM server logs for two
numbers per model (served length, KV-cache size). Nothing else from those logs reaches any output.

Every per-run metric is `evaluation.metrics_v2.score_run(scoring="v2_1")`, reused unmodified, as `e9_4_grid`'s score
stage uses it. Pairing and intervals are `tools.stats_v2.seed_level_pairs` and `pigeonhole_ci`, reused unmodified.

Fixed quantities: Δ = 0.05 band-MAS (D12); α′ = 0.05/36 (P9-14, each model's own family of 36); power 0.80;
tier C = (`band_mas`, `v21_mcr_D_0.05`, `v21_mcr_D_0.002`); the plan's S = 60; bootstrap sizes 1,999 (effects),
199 (nulls), 100 (half-splits), 200 (selection bootstrap).

**What each experiment needs** (`GRID_EXPERIMENT_PLAN.md` §3):

| Experiment | Needs a model with |
|---|---|
| E2 | an effect to decompose |
| E3 | personas that separate, and an effect |
| E4 | static-arm band-MAS of at least Δ = 0.05, so stating the band has something to fix |
| E5 | decisions that respond to what the model observes |
| E6 | a window and a KV cache that hold the long levels, and an effect that could decay |
| E7 | persona text that moves behaviour |
| E8 | an effect to sweep |

## 2. The measurements

Each is computed per model over all 2,928 of its runs unless stated.

- **U, usability.** Per cell: the parse-fallback share, the share of runs that are constant-target or zero-trade.
- **P, persona fidelity and separation.** Band-MAS and in-band share per persona; the static arm's separation
  between personas, and the share of runs whose ordering matches the mandates'.
- **E, the effect.** Memory − static on the same seed, per persona × scenario cell and pooled, by
  `seed_level_pairs` and the one-way path bootstrap `pigeonhole_ci` at 1,999 draws, seed 0.
- **M, response to the market.** Whether decisions track the 14 rendered observables beyond a circular-shift null.
- **N, noise.** σ_d, the sd of the paired difference, per cell; the largest and RMS over the 12 cells; its one-sided
  90 % limit; the seeds that limit implies at Δ, α′ and power 0.80 by the paired formula; the MDDs at S = 60 and 122.
- **C, cost.** GPU-hours as the length of the union of the 2,928 ledger intervals [utc − seconds, utc]; per run;
  mean concurrency; tokens per run. Model load and preflight fall outside.
- **X, context capacity for E6.** The per-call context at levels 5, 20, 50 and full against each model's native
  window and KV cache. Phi-4's window is its roster entry (16,384); Llama 3.1's is `model_max_length` from Meta's
  `tokenizer_config.json` (sha256 `177c7b61…`); the other six are known only to be at least 32,768, the length
  vLLM 0.29.0 served them at without `VLLM_ALLOW_LONG_MAX_MODEL_LEN`.
- **R, redundancy.** The behaviour profile, the distance and the noise floor of §3 step 2.

## 3. The selection

### Step 1 — gates

A model carries nothing if:

- **G1**: a run is missing or unverified;
- **G2**: its parse-fallback share exceeds **0.01** in any cell;
- **G3**: more than **half** (0.5) of its runs are constant-target or zero-trade.

G2 and G3 are DESIGN. Their sensitivity is reported at G2 ∈ {0.005, 0.02} and G3 ∈ {0.25, 0.75}, with the core each
threshold gives.

### Step 2 — the core, by coverage and nothing else

- A model's **behaviour profile** is 54 numbers, all in cash-share units, in four blocks:
  the 24 cell means of run-mean cash share; the 12 cell effects on band-MAS; the 12 cell effects on D at θ 0.05;
  the 6 persona × arm market amplitudes.
- The **distance** between two models is the mean over those four blocks of each block's RMS difference.
- A model's **noise floor** is the 95th percentile, over 100 random half-splits of its 122 seeds, of the distance
  between its two halves, divided by √2 — the distance two independent 122-seed estimates of the same model would show.
- The **coverage loss** of a subset is the largest amount by which any of the nine lies beyond the noise of its
  nearest member of that subset.
- The **core** is the size-6 subset with the smallest loss. Subsets within δ of the best are tied, where δ is the
  median noise floor. Ties go to the lowest E2–E5 GPU-hours at the subset's implied S.
- The **size** is the plan's 6, unless dropping to 5 loses no more than δ.

Robustness, reported: a path bootstrap of the profiles at 200 draws (paths resampled, the same draw for every model,
floors fixed); a mean-excess (k-median) objective in place of the largest; each gate threshold's sensitivity value.

### Step 3 — experiment requirements

These prune the core per experiment. **They never choose it.**

- **R_effect**: the pooled band-MAS memory − static CI excludes 0;
- **R_persona**: the static separation CI lies above 0;
- **R_headroom**: static band-MAS ≥ 0.05 for at least one persona;
- **R_market**: decisions beat a circular-shift null;
- **R_context**: the window and KV cache hold the four E6 levels.

E2–E5 take the core, pruned. Where pruning leaves an experiment short of the plan's model count, the top-up is the
excluded model that covers the nine best. E6, E7 and E8 take the plan's 4, 3 and 3 from the core members meeting
their requirement, by coverage of the core.

### C3 — costing

Runs per model per seed: E2 18 (3 personas × 3 arms × 2 scenarios), E3 40 (3 × 3 × 4, plus the NONE trader's 4),
E4 24 (3 × 2 × 4), E5 288 (12 generator levels × 3 × 2 × 4), E7 8. E6 is sized by its own stateful pilot and E8 is
"small" in the plan; both are unpriced here.

GPU-hours are quoted on three bases: the plan's S = 60; each model at its own implied S but never below 60; and one
common implied S for every member of the subset.

## 4. Not used

- **Effect size as a ranking.** It would carry a winner's curse into every later estimate.
- **Fidelity level**, except E4's headroom requirement: fidelity is the object of study, not a selection criterion.
- **Anything from the pilots or from the roster's reasoning** — no pilot prediction, pilot sizing, or argument from
  lab, size or licence enters the choice.
