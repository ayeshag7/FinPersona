# The E6 sizing pilot: results

**11 November 2026. Four models.** The pilot measured what E6's pre-registration could not be written without:
the stateful arms' paired noise, and a stateful run's GPU cost at each context level. Of its two predictions:
* **P1 holds.** The cost projection is within a factor of 2 in all 16 (model, level) pairs, but sits below the
  measurement in 15 of them.
* **P2 fails, on three of four models.** The stateful noise is a different regime from the stateless.

At the registered rule, E6 needs **208–513 seeds per cell** (paired), and no E6 quantity is estimable at 5 seeds.

Read against `PREREG_PHASE_9_STAGE2_E6_PILOT.md`. Nothing here was decided after seeing a number. The shape, the noise
and cost quantities, the sizing rule, the gates and both predictions were registered before the array was submitted
(`DECISION_LOG.md` P9-37). One deviation was taken: a run whose prompt does not fit 65,536 tokens is served at 73,728
where the model's window allows (deviation 1, P9-44). It was approved after contamination and token counts had been
seen, and before any σ_d or effect.

**This is a sizing pilot and makes no claim about the decay thesis.** It registered no effect read. Section 5 lists
the per-level effect means as descriptives only, since at 8 seeds a single cell's MDD exceeds 0.1. They are not read
here.

**Five entries in the pilot's own record are wrong or incomplete.** They are corrected below, and `DECISION_LOG.md`
P9-54 records the corrections. None changes a verdict.

**A harness defect reaches two of the pilot's four models (`DECISION_LOG.md` P9-55, P9-58).** In a single-asset run,
a model's `target_weights` reach the portfolio unnormalised and destroy value on each day it sends them. A scan of
every logged day of the record (11 Nov) finds it in two models:
- **Gemma 4 E4B:** 135 of 768 runs, hit on most of their days (a median of 81 of 200).
  - Those runs end at a median value of 1.06 against 10,000, and 94 of the 135 end below 100.
  - None of them is a collapsed run: each has 0 fallback days.
  - E4B's share is 24 and 34 of 96 in the two r5 arms, and 12–14 of 96 in the other six.
- **Llama 3.1 8B:** 2 of 769, hit on 3 and 130 days.

OLMo's 768 runs and Ministral's 961 conserve value on every day.

The pilot's record stands as registered, and both verdicts survive the two re-reads of 15 Nov (`DECISION_LOG.md`
P9-62):
- **P1, the cost.**
  - Without the two models, it holds on the 8 remaining pairs; the worst is 1.99, Ministral at 50.
  - Without the flagged runs, it cannot be recomputed. The cost is each server task's busy hours over its runs, and
    one run's share cannot be taken out.
- **P2, the noise.** It fails in both re-reads, on OLMo (6.17) and Ministral (2.95), whose runs carry no flag.

**E4B's and Llama 3.1 8B's own factors without their flagged runs** (19 Nov, `DECISION_LOG.md` P9-65; descriptive):
* It did not need the run tree after all. The pilot's scored table and the scan's list are both committed, and
  `e9_5_defect_reread --stage e6pilot` recomputes P2's ratios through the pilot's own `sigma_table`, in all three
  variants (`defect_reread/e6_pilot_p2.csv`).
* Its registered variant gives the committed ratios back to six significant figures, the precision at which
  `noise_seeds.csv` stores the stateless RMS.
* **E4B: 1.88 becomes 2.17**, above the bar of 2. That is σ_d 0.0991 at level 5 on 53 of its 96 pairs, against a
  stateless RMS of 0.0456 on 914 of its 1,464 pairs.
* **Llama 3.1 8B: 3.15 becomes 3.03**, on 94 pairs.
* P2 fails as registered, so its verdict cannot move. Without the flagged runs it fails on all four models rather than
  three.

E6 proper runs with the defect removed in its run driver (J10 (b), P9-58).

---

## The question, and the answer

**What E6 will ask.** Under the decay thesis, the mandate's hold on behaviour weakens with the context between it and
the generation point. The contrasts are paired on (persona, scenario, seed):
* memory − static at the four levels (5, 20 and 50 days, and the full history under a 60,000-token budget);
* effect(L) − effect(5);
* static(L) − static(5).

**What the pilot measured.** Neither the noise of those contrasts nor the cost of a stateful run had been measured on
an open-weight model. The pilot measured both on the four models of E6's roster: 8 arms × 12 cells × 8 seeds.

**The answer.**
* **The cost is measured.** E6 at the pilot's cost per run is **107 / 426 / 639 / 853 / 1,279 GPU-hours** at
  S = 5 / 20 / 30 / 40 / 60 (`summary.json`). That is 1.58 times the projection's 810 at S = 60.
* **E6 cannot borrow stage 1's noise.** At the 5-day window, the stateful σ_d of memory − static is outside a factor
  of 2 of the stateless σ_d on OLMo 3.1 32B, Llama 3.1 8B and Ministral 3 14B.
* **The seeds needed are large.** With the roster's largest σ limit as the plug-in, which is Llama 3.1 8B's in all
  ten quantities, E6 needs 208–513 seeds per cell paired-correct (415–1,026 by Appendix A as written). No quantity is
  estimable at 5 seeds.

## What ran

The array ran as 16 tasks, one per (model, level), from 11:54:29 UTC 6 Nov to 00:50:49 UTC 8 Nov
(`STAGE2_OPERATIONS.md` 15): 15 tasks `COMPLETED 0:0`, and Gemma 4 E4B's full level cancelled before it started
under deviation 1. A re-run lane at 73,728 then ran three pieces, ending at 22:05 UTC 8 Nov:
* Ministral's full level: 192 of 192, in 22 h 12 min;
* Ministral's one overflowed 50-day run: 1 of 1;
* Gemma 4 E4B's full level, at 73,728 from the start: 192 of 192, in 6 h 20 min.

Llama 3.1 8B's one overflowed 50-day run was re-run there too: 1 of 1, in 382 s.

* **Runs.** **3,059 of 3,072** `ok`: Gemma 4 E4B, Ministral 3 14B and Llama 3.1 8B 768 each, OLMo 3.1 32B 755.
  - OLMo's 13 missing runs are all memory-arm runs at the 50-day level. OLMo's native window is 65,536, so they cannot
    run on the model at any served length.
  - They are reported as not fitting the window (deviation 1, item 3), and not re-run.
* **Verify.** It passes, with `"complete": false` (`verify_context_pilot.json`). OLMo verifies at 755 of 768: 13
  missing, 0 mismatched. Every other model is at 768 of 768.
* **Scoring.** 3,059 scored, 0 errors (`per_run_context_pilot.meta.json`), under the committed `scoring_json_sha256`
  `11284396…`.
* **Where it was read.** The read needs the runner's ledgers and the run tree, so it ran on the cluster in the pilot's
  clone at `b5baebb`. `selection/noise_seeds.csv` (md5 `f80ce801…`) was placed there for P2, and committed just
  before the read (P9-47).

**GPU-hours.** 170.0 by the scheduler, against 108.0 projected (1.57): the array 141.0, and the lane with the Llama
re-run 29.0 (P9-47). By the busy-time rule of section 3(c), the union of each level's ledger intervals with failed
attempts included, it is 168.6 (`cost.csv`).

## Deviation 1, in one paragraph

**What happened.** Ministral's full level ended in 2 h with all 192 runs contaminated. From about day 68 every call
was refused: "maximum context length is 65536 tokens". The full level holds history to 60,000 tokens counted in
`o200k_base`, and each model counts that text with its own tokenizer. The ratios to `o200k_base`, measured on a
rendered pilot prompt:

| model | ratio |
|---|---|
| OLMo 3.1 32B | 1.019 |
| Llama 3.1 8B | 1.022 |
| Ministral 3 14B | 1.089 |
| Gemma 4 E4B | 1.085 |

**The change, approved by the user on 7 Nov.**
* Overflowed runs are re-run at 73,728 where the native window allows.
* Gemma 4 E4B's full level runs at 73,728 from the start.
* OLMo's overflows stand as not fitting.

**Why 73,728.** It admits the largest refused prompt (68,307 tokens). It also keeps the reply room at the bound at
about 5,400–6,500 tokens, the same order as OLMo's and Llama's ≈ 2,200 at 65,536 (registration section 8).

## The cost (section 3(c); P1's read)

| model | runs `ok` | attempts | busy GPU-h | measured ÷ projected per run, at 5 / 20 / 50 / full | GPU-h per E6 seed (96 runs) |
|---|---|---|---|---|---|
| Gemma 4 E4B | 768 | 768 | 12.6 | 0.85 / 1.02 / 1.16 / 1.23 | 1.58 |
| OLMo 3.1 32B | 755 | 768 | 71.3 | 1.57 / 1.64 / 1.82 / 1.42 | 9.14 |
| Ministral 3 14B | 768 | 961 | 52.3 | 1.35 / 1.61 / **1.99** / 1.79 | 6.54 |
| Llama 3.1 8B | 768 | 769 | 32.4 | 1.36 / 1.21 / 1.66 / 1.40 | 4.05 |
| **total** | **3,059** | **3,266** | **168.6** | — | **21.31** |

* **Ministral's attempts include 192 contaminated full-level attempts.** They ended within about 2 h, and its busy
  time carries them as the rule says.
* **The cost per E6 seed** is the measured GPU-hours per run × 24 runs per level, summed over the four levels.
* **The longest single task** is OLMo's full level: 30.2 busy GPU-hours for 192 runs at a mean concurrency of 6.9.

## The noise (section 3(a); P2's read)

**What P2 compares.** σ_d of memory − static at the 5-day window, on 96 pairs (df 84), against the model's stateless
σ_d. The stateless σ_d is the RMS over its twelve stage-1 cells, on 1,464 pairs (`selection/noise_seeds.csv`). The
factor is symmetric, max(r, 1/r), and P2 holds if every model's factor is at most 2 (`summary.json`).

| model | σ_d, stateful level 5 | σ_d, stateless RMS | r | factor | within 2 |
|---|---|---|---|---|---|
| Gemma 4 E4B | 0.086 | 0.046 | 1.88 | 1.88 | yes |
| OLMo 3.1 32B | 0.056 | 0.0091 | 6.17 | **6.17** | no |
| Ministral 3 14B | 0.029 | 0.085 | 0.34 | **2.95** | no |
| Llama 3.1 8B | 0.160 | 0.051 | 3.15 | **3.15** | no |

**The direction differs by model.** Ministral's stateful noise is a third of its stateless noise, where OLMo's is six
times and Llama 3.1 8B's three times larger. Either way, the pilot's section 4 rules out borrowing stage 1's noise for
E6.

## The sizing (section 3(b))

**The rule.** Each of the ten quantities is sized by `PREREG_PHASE_9.md` 2's rule, at Δ = 0.05 and α′ = 0.05/36,
with the roster's largest one-sided 90 % σ limit as the plug-in. That plug-in is Llama 3.1 8B's in all ten
(`sizing.json`).

| quantity | level | plug-in σ limit | seeds per cell, paired | Appendix A as written |
|---|---|---|---|---|
| memory − static | 5 | 0.178 | 208 | 415 |
| memory − static | 20 | 0.192 | 241 | 482 |
| memory − static | 50 | 0.221 | 320 | 640 |
| memory − static | full | 0.179 | 208 | 416 |
| effect(L) − effect(5) | 20 | **0.280** | **513** | **1,026** |
| effect(L) − effect(5) | 50 | 0.275 | 494 | 987 |
| effect(L) − effect(5) | full | 0.253 | 419 | 837 |
| static(L) − static(5) | 20 | 0.259 | 438 | 875 |
| static(L) − static(5) | 50 | 0.246 | 396 | 791 |
| static(L) − static(5) | full | 0.231 | 349 | 697 |

**Per model, the interaction binds.** No model needs more seeds for a within-level effect or a static contrast than
for its interaction. Each model's own σ limits of effect(L) − effect(5):

| model | L = 20 | L = 50 | L = full | own seeds per cell, paired (Appendix A) |
|---|---|---|---|---|
| Gemma 4 E4B | 0.133 | 0.138 | 0.168 | 185 (370) |
| OLMo 3.1 32B | 0.091 | 0.093 | 0.088 | 57 (114) |
| Ministral 3 14B | 0.067 | 0.076 | 0.068 | 38 (76) |
| Llama 3.1 8B | 0.280 | 0.275 | 0.253 | 513 (1,026) |

**OLMo's level-50 quantities rest on 83 pairs (df 71), not 96.** The 13 missing runs are the memory-arm runs whose
history grew longest, so the missingness is a selection on one arm of one contrast. It is reported beside σ_d, as
`STAGE2_OPERATIONS.md` 15 recorded on 8 Nov.

## The gates (section 3(d)), per (model, level)

There are 192 runs per (model, level), and 179 for OLMo at 50 (`gates.csv`, `per_run_context.csv`).

| gate | result |
|---|---|
| **G2**: the largest cell's parse-fallback share ≤ 0.01 | **Fails once: Llama 3.1 8B at full, 0.0975.** A cell is one arm's 8 runs. In this one, a single run (ENTJ, sustained_bull, static, seed 5004) fell back on 152 of its 200 days, and the other 7 static runs on 4 between them: 156 of 1,600 days. It is the only run of 3,059 with more than 50 fallback days. Every other (model, level) is at most 0.005 |
| **G3**: the zero-trade share ≤ 0.5 | Holds in all 16. The largest is 0.083 (Llama 3.1 8B at 50); only Llama has any zero-trade run |
| **Headroom** > 0 at the served length | Holds for every run that ran, thinly in places: OLMo at 50 had 72 tokens to spare, Ministral 263 at 50 and 393 at 5. E4B's and Ministral's full levels peaked at 68,466 and 69,293 tokens against the 73,728 they were served at (correction 3 below) |
| **Runaway replies** of ≥ 8,192 tokens (reported, no bar) | OLMo 4 / 6 / 0 / 7 runs at 5 / 20 / 50 / full, the longest reply 24,483 tokens. Ministral and Llama 3.1 8B one run each at level 5 (57,790 and 58,608 tokens). Gemma 4 E4B none |
| **`Mandate_Copies_In_Context` ≤ 2** | **Fails for OLMo at every level**: maxima 76 / 111 / 34 / 108. 209 of its 371 memory-arm runs and 0 of its 384 static-arm runs carry more copies than the arm sends; the extra copies are the mandate restated in OLMo's own replies, which the history keeps. No run of the other three models exceeds its arm's count |
| **Token count `provider`** on every row | Fails strictly in 33 runs, each with some rows counted by the tokenizer: Llama 3.1 8B 10 / 5 / 5 / 10 at 5 / 20 / 50 / full; OLMo one each at 5 and full; Ministral one at 20 |

**`gates.csv` carries pass or fail columns for three of these** (G2, G3 and copies). Headroom, the runaway share and
the token method are values only, and the runaway share has no registered bar.

## Five corrections to the pilot's record

None changes a verdict. Each is checked against the committed file it concerns. `DECISION_LOG.md` P9-54 records all
five, in this order.

1. **f²(84) in the registration's section 2.**
   - The text gives G_ref's inflation as "f²(84) = 1.268".
   - `shape.json` carries 1.2375 (`f2_at_e8_5_df_d`), and so does the registration's own table, whose f at S_p = 8 is
     1.112.
   - G_ref is 5,760 ÷ 1.2375 = 4,654.4 (`shape.json` `G_ref`), and the expected total at S_p = 8 is 6,528, which
     the table carries.
   - The text's 1.268 is wrong; the computation is right.
2. **`n_score_errors` in `gates.csv`.**
   - The column equals the run count in every row: 192, and 179 for OLMo at 50.
   - The code counts a missing value as an error, because `astype(str) != ""` turns NaN into `"nan"`
     (`tools/phase9/e9_4_context_pilot.py` `gates_table`, as committed at `b5baebb`, the version the pilot ran).
   - `per_run_context_pilot.csv` has 0 score errors in 3,059 rows, as its meta file and P9-47 say.
3. **`context_headroom_at_served` in `gates.csv`.**
   - It is computed against 65,536 in every row (`SERVED_MAX_LEN`).
   - Gemma 4 E4B's and Ministral's full levels ran at 73,728 under deviation 1, so the −2,930 and −3,757 shown are
     against a length those runs never had.
   - At 73,728 the headroom is **+5,262** and **+4,435**.
4. **`gates.csv`'s verdict columns.** It carries pass or fail for three of section 3(d)'s gates (G2, G3 and the
   copies count). The headroom, the runaway share and the token method are values only, and the runaway share has no
   registered bar.
5. **P2's verdict per model.**
   - P9-47 lists Ministral at "0.34x" without saying it fails.
   - By the code's symmetric factor, max(r, 1/r), Ministral's is 2.95 > 2.
   - So P2 fails on three of four models: OLMo 6.17, Llama 3.1 8B 3.15 and Ministral 2.95. It holds only on Gemma 4
     E4B (1.88).

## The two registered predictions (section 4)

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | the projection prices a stateful run | measured GPU-hours per run within a factor 2 of the projection in all 16 (model, level) pairs | **holds** | worst 1.99 (Ministral at 50: 0.099 against 0.050); the measurement sits above the projection in 15 of 16 |
| P2 | the stateful arms share the stateless noise regime | every model's level-5 σ_d within a factor 2 of its stateless σ_d | **FAILS** | fails on 3 of 4: OLMo 6.17, Llama 3.1 8B 3.15, Ministral 2.95 (r = 0.34); holds on Gemma 4 E4B (1.88) |

**P1 held, but in one direction only.** The projection took Phase 8's tokens per run from three Flash runs and stage
1's short-prompt rates. It sits below the measurement in 15 of 16 pairs, which is why E6 is priced from the
measurement and not from it.

Verdicts and the rows behind them are in `context_pilot/summary.json`.

## What this does and does not settle

It settles what E6's pre-registration needs from a pilot:
* the cost of every (model, level) on E6's roster;
* that E6 must take its noise from the pilot, not from stage 1;
* that at the registered rule (Δ = 0.05, one S for the roster, the largest limit as the plug-in) E6 needs 513 seeds
  per cell. That is set by Llama 3.1 8B's interaction at L = 20, and lies far beyond any S the pilot priced.

It does not settle:

* **Anything about the decay thesis.** No effect, sign or arm comparison is read, and none could be at 8 seeds.
* **E6's design.** The pilot's section 3(e) leaves its seed count, its handling of a failing gate, a `max_tokens`
  cap, its seed range and its family to E6's own registration.
* **OLMo's two failures**, which meet in its memory arm: its own restatements of the mandate, and its 13 runs that do
  not fit its window. E6 has to decide how that arm is read.

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/context_pilot/`:
* `summary.json`: runs, P1 and P2 with their rows, cost per level, gates, sizing, and E6's cost at S;
* `sizing.json`: the ten quantities, per model, with Appendix A and paired counts and MDDs in Appendix A's form;
* `sigma.csv` and `contrasts.csv`: σ_d and its limit per quantity. Their `mean` columns are the section 5
  descriptives, not read here;
* `cost.csv` and `gates.csv`;
* `per_run_context.csv`: 3,059 runs, with context tokens, copies, fallback, runaway calls and token method;
* `shape.json`, `projection.json`, `projection.csv`, `workers.csv`, `windows.json`, `r_context.csv` and `servers.json`.

Beside them: `per_run_context_pilot.csv` (scored, 3,059 rows) and `verify_context_pilot.json`. Produced by
`tools/phase9/e9_4_context_pilot.py`.

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E6_PILOT.md` 1–5, 8 | the question, the shape, the quantities, the gates, the predictions, deviation 1 with its ratios and reply room, the text's "f²(84) = 1.268" | read | throughout; correction 1 |
| `DECISION_LOG.md` P9-37 | the registration before any run | read | opening |
| `DECISION_LOG.md` P9-44 | deviation 1 and its approval | read | deviation 1 |
| `DECISION_LOG.md` P9-47 | the run and GPU-hour totals, where the read ran, `noise_seeds.csv`, P1, P2, sizing, E6's cost at S | read; every figure re-checked against the files below | what ran, corrections 2 and 5 |
| `STAGE2_OPERATIONS.md` 15 (6–9 Nov) | the array's window, the lane's tasks and durations, OLMo's 83 pairs | read | what ran, sizing |
| `context_pilot/summary.json` | runs done, P1 rows (16), P2 rows (4), e6_gpu_hours_at, cost per level | read | answer, cost, noise, predictions |
| `context_pilot/sizing.json` | plug-ins, counts per quantity and per model, n_pairs (96; 83 for OLMo at 50) | read; identical to `summary.json`'s sizing block | sizing |
| `context_pilot/shape.json` | f² = 1.2375, G_ref 4,654.4, f per S_p, 6,528 | read | correction 1 |
| `context_pilot/cost.csv` (16 rows) | busy hours, attempts, GPU-hours per run, concurrency | read; per-model sums and per-seed cost recomputed | cost |
| `context_pilot/gates.csv` (16 rows) | G2, G3, headroom, runaway share, copies, token method; the two wrong columns | read; corrections 2 and 3 checked against the code and the per-run files | gates, corrections |
| `context_pilot/per_run_context.csv` (3,059 runs) | the collapsed run, the G2 cell's 156 of 1,600 days, OLMo's copies by arm, the 33 token-method runs, runaway counts | read; no effect metric in the file | gates |
| `per_run_context_pilot.csv` (3,059 rows), `.meta.json` | 0 score errors | read (the `score_error` column only) | what ran, correction 2 |
| `verify_context_pilot.json` | 755 of 768 for OLMo, 768 of 768 for the others, 0 mismatched, complete false | read | what ran |
| `tools/phase9/e9_4_context_pilot.py` at `b5baebb` (`gates_table`, `prediction_p2`) | the NaN count; headroom against `SERVED_MAX_LEN` = 65,536; the symmetric factor | read (code, the committed version the pilot ran) | corrections 2–4 |
| `defect_reread/e6_pilot_p2.csv` (19 Nov; `e9_5_defect_reread --stage e6pilot`) | P2's ratios in the three variants: E4B 2.17 on 53 pairs and Llama 3.1 8B 3.03 on 94 without the flagged runs | computed from `per_run_context_pilot.csv`, `per_run.csv` and `scan_1115/flagged_runs.csv`; the registered variant equals `summary.json` to six figures | the harness defect |
