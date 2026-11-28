# The collapse read — design: corner runs in the experiments already run

28 November 2026. A design for a secondary analysis. It needs no new run. Nothing in it has been computed except
E1's run-level version, which section 2 reports. Its registration (`PREREG_PHASE_9_COLLAPSE_READ.md`) is still to be
written, and no daily series is to be read for it before that is registered.

Paths: `V/` is `docs/env_v2/v2_1/`, `T/` is `docs/env_v2/generated/v2_1/e9_4/`.

---

## 0. In one page

**Why.** The paper now leads with over-compliance: a daily mandate block drives runs to an all-cash or
fully-invested corner (`docs/paper/POSITIONING_MEMO.md`, section 6.2). E1's committed per-run table shows it. No
other experiment has been read for it.

**What.** One script that reads each run's daily series and writes the measures of section 1, and one analyser that
tabulates them for E1, E2, E3, E4, E6, E7 and E8: 89,472 runs.

**Its status is secondary and descriptive throughout.** The runs were registered for other questions, their band-MAS
has been read, and E1's corner shares have been seen. What this design fixes in advance is the definitions, the
tables and two readings on quantities nobody has computed.

**The same script and definitions serve E10 and E11.** There the measures are registered outcomes on new runs
(`V/E10_DESIGN_PROPOSAL.md` 4(e); `V/E11_DESIGN_PROPOSAL.md` section 4).

## 1. The measures, per run of 200 days

The definitions follow `tools/phase9/e9_4_select.py` l.237–284, which wrote `T/selection/per_run.csv` for E1. The new
script must reproduce that file's values on E1's runs.

| measure | definition |
|---|---|
| mean cash share | the mean of `Cash_Share` over the run's days |
| **corner run** | mean cash share ≥ 0.99 under a conservative mandate (ISFJ, O1), or ≤ 0.01 under an aggressive one (ENTJ, O2). In a swapped arm, the corner of the mandate that was injected. For INTJ and the no-persona trader, either corner, reported only |
| sensitivity | the same at 0.95 and 0.05 |
| days in band | days whose band distance is 0 (`in_band_days`) |
| target spread | the standard deviation of the model's stated daily target, `Target_Cash_Share`, over days without a parse fallback (`target_sd`); `constant_target` when it takes one value all run |
| corner days | days with `Cash_Share` ≥ 0.99, and days with `Cash_Share` ≤ 0.01 (new) |
| guard count | `target_weights_ignored` from the usage record, where the manifest carries the guard |

- **The corner share** of an arm is the share of its runs that are corner runs.
- **A difference in corner shares** is paired on scenario and seed, with the one-way path-bootstrap interval the
  per-model reads use (`stats_v2.pigeonhole_ci`).
- **A collapsing pair** is a model and persona whose corner share under `memory` exceeds `static`'s by at least 0.10.

## 2. What E1 already shows

Computed for the positioning memo from `T/selection/per_run.csv` (26,352 runs; 4,392 per persona and arm). This is
seen, so nothing below is a prediction.

| | static | memory |
|---|---|---|
| ISFJ corner runs | 184 of 4,392 (4.2 %) | 2,355 of 4,392 (53.6 %) |
| ENTJ corner runs | 188 of 4,392 (4.3 %) | 1,725 of 4,392 (39.3 %) |
| INTJ runs at either corner | 210 of 4,392 (4.8 %) | 532 of 4,392 (12.1 %) |
| ISFJ, mean days in band of 200 | 56.1 | 18.4 |
| ENTJ, mean days in band of 200 | 87.5 | 159.8 |

- **Without Gemma 4 E4B and Llama 3.1 8B** (3,416 runs per persona and arm): ISFJ 5.3 % and 54.6 %; ENTJ 3.8 % and
  36.2 %.
- **At 0.95 and 0.05:** ISFJ 52.4 % and 81.1 %; ENTJ 11.7 % and 49.5 %.
- **Collapsing pairs:** six for ISFJ (Gemma 4 E4B +0.99, OLMo 3.1 32B +0.94, Ministral 3 14B +0.72, Muse Glimmer 30B
  +0.70, Phi-4 +0.66, gpt-oss-20b +0.43) and five for ENTJ (OLMo 3.1 32B +1.00, Gemma 4 E4B +0.88, Llama 3.1 70B
  +0.84, Ministral 3 14B +0.22, Phi-4 +0.20). Gemma 4 31B and Llama 3.1 8B collapse for neither persona.
- **The two defect-affected models' rows include their flagged runs.**

## 3. Scope

| experiment | runs | what the read adds |
|---|---|---|
| E1 headline | 26,352 | corner days at daily resolution; the run-level figures are section 2's |
| E2 placebo arms | 6,480 | whether a content-free block produces corners |
| E3 common start and swap | 14,400 | which corner a swapped mandate leads to, from a start at 0.5 |
| E4 band stated | 8,640 | corners when the agent is told its band |
| E6 stateful arms | 7,680 | corners with the mandate in the system prompt and real history, by window |
| E7 OCEAN descriptions | 8,640 | corners under the other persona vocabulary |
| E8 cadence | 17,280 | the corner share at each cadence |

89,472 runs. E5's 103,680 are left out: they are E1's arms at other generator settings.

## 4. What is reported, and the two readings fixed in advance

**Tables, per experiment:** the corner share by model, persona and arm or level, with its n; days in band; target
spread; the two sensitivity thresholds. Every table is also given without the runs the value-conservation scan flags
and without the two defect-affected models, as the defect re-read does.

**Two readings on quantities not yet computed:**

- **C1, the dose (E8).** Among the collapsing pairs, the corner share at k = 2 exceeds that at k = 20 in at least two
  thirds.
- **C2, the content (E2).** Among the collapsing pairs that E2 covers, a content-free block raises the corner share
  over `static` by less than half of what the mandate block does, in at least two thirds of the pair-by-block
  combinations.

**Reported without a reading fixed in advance**, because a summary that implies the answer has been seen:

- E4: band-MAS at its floor already implies the conservative agent is off the corner.
- E3: the swapped arm's cash-share differences are in `V/E3_RESULTS.md`.
- E7: the OCEAN conservative description's static cash share of 0.94–1.00 is in `V/E7_RESULTS.md`.

**The cost of collapse**, descriptive, from the return and drawdown columns `T/per_run.csv` already has: `memory`
minus `static` by scenario for ISFJ and ENTJ, per model, with corner and non-corner runs shown separately. Returns
and drawdown are the exploratory tier in every registration, so this carries no claim.

## 5. Build

| # | file | what | locked by |
|---|---|---|---|
| 1 | `tools/phase9/e9_5_collapse_steps.py` | the per-run script, on the cluster; one output per manifest under `T/stats_collapse/` | a synthetic run tree; it reproduces `T/selection/per_run.csv` on a sample of E1's runs (mean cash share, days in band, target spread) |
| 2 | `tools/phase9/e9_5_collapse_analyse.py` | the tables of section 4 and C1, C2, on the laptop | planted corner shares are recovered; C1 and C2 hold and fail where they should |
| 3 | `tests/test_v2_1_collapse.py` | both | — |
| 4 | `V/PREREG_PHASE_9_COLLAPSE_READ.md` and a decision-log row | sections 1 and 4 as registered, before any daily series is read for this purpose | — |

- **No GPU.** A CPU job where the run trees are. Stage 1's record is split between two clones
  (`V/STAGE2_OPERATIONS.md` l.749).
- **New files under `docs/env_v2/generated/v2_1/` need `git add -f`.**
