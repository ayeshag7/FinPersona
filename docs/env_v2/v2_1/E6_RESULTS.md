# E6 — context length and the decay thesis: results

**19 November 2026. All four models.** None of the three registered predictions holds. The thesis was that the
mandate's hold weakens as the context between it and the reply grows. Its direction is found in one model's static arm
and nowhere else:
* **The static arm drifts out of its band with the window in OLMo 3.1 32B only:** +0.0408 [+0.0319, +0.0505] from level
  5 to the full window. Gemma 4 E4B's static arm moves *toward* its band (−0.0222), and Llama 3.1 8B's and Ministral 3
  14B's do not move (intervals across 0).
* **Re-injection matters less, not more, as the window grows,** in both models whose two arms are readable:
  I(full) = +0.0307 for E4B and +0.0173 for Ministral, both intervals above 0. The thesis predicted below 0.
* **Ministral's memory arm drifts more than its static arm** (0.0189 against 0.0016). E4B's drifts less (0.0084 against
  0.0222).

Read against `PREREG_PHASE_9_STAGE2_E6.md` (registered 13 Nov, `DECISION_LOG.md` P9-59). Its family, its readability
rules (J8 (a), J9 (b)), its pooled readings and its three predictions with their bars were fixed before any run of the
manifest. No deviation was taken. As registered (J1), E6 ran ahead of Lingfei Qian's confirmation of a new allocation,
at the team's instruction of 13 Nov.

**The harness defect is absent from this experiment by construction (`DECISION_LOG.md` P9-55, P9-58, P9-59).**
* E6's run driver makes a single-asset portfolio ignore a model's `target_weights` and counts each day it does so
  (J10 (b)). The guard acted in 1,077 of 7,680 runs:
  - Gemma 4 E4B, 1,065 of 1,920;
  - Llama 3.1 8B, 6;
  - OLMo 3.1 32B, 5;
  - Ministral 3 14B, 1.
* The record scan, run over E6's tree on 19 Nov, finds no day that lost value in any of the 7,680 run files.
* So the re-read without flagged runs is the registered read. The re-read without E4B and Llama 3.1 8B moves one
  verdict: **P1 holds there** (1 of the 2 models that remain, against half). This shows P1 depends on the model set; it
  is not a defect effect.

---

## The question, and the answer

**The design.**
* Each model runs stateful arms at four windows: the last 5, 20 or 50 days of the dialogue, or the full history up to
  60,000 tokens.
* At each window there are two arms. The **static** arm states the mandate once, in the system prompt. The **memory**
  arm also re-injects it into every day's turn, so its nearest copy stays 436 tokens away.
* Each seed's eight runs in a (persona, scenario) cell share one market path.

**The thesis's readings** (band-MAS, higher is farther outside the band):
* static(L) − static(5) > 0: the system copy recedes and the static arm drifts out;
* memory(L) − memory(5) ≈ 0;
* so the interaction I(L) = effect(L) − effect(5) < 0, where effect = memory − static.

**Each model's pooled reading at the full window** (`pooled.csv`). Each value is the mean of the 12 cell means, with a
95 % seed-cluster bootstrap interval (999 draws, 20 seeds resampled jointly):

| model | static(full) − static(5) | memory(full) − memory(5) | I(full) | effect(full) |
|---|---|---|---|---|
| Gemma 4 E4B | −0.0222 [−0.0386, −0.0055] | +0.0084 [−0.0043, +0.0212] | **+0.0307 [+0.0119, +0.0478]** | +0.0227 [+0.0050, +0.0391] |
| OLMo 3.1 32B | **+0.0408 [+0.0319, +0.0505]** | +0.0419 [+0.0337, +0.0497] † | +0.0012 [−0.0124, +0.0130] † | −0.0124 [−0.0232, −0.0021] † |
| Ministral 3 14B | +0.0016 [−0.0058, +0.0089] | +0.0189 [+0.0144, +0.0242] | **+0.0173 [+0.0093, +0.0250]** | +0.0272 [+0.0189, +0.0349] |
| Llama 3.1 8B | +0.0036 [−0.0224, +0.0317] | −0.0043 [−0.0207, +0.0087] † | −0.0079 [−0.0441, +0.0276] † | +0.1252 [+0.0963, +0.1539] |

† reads an arm that is not readable under section 5(e): OLMo's memory arm at every level, Llama 3.1 8B's at level 5
(below). These values are carried and reported, and no claim or prediction reads them.

## What ran

* **The array.** 51140139, 16 tasks, one per (model, level), from the E6 clone at `ae04a76`. It ran from 08:48 UTC
  13 Nov to 20:14 UTC 17 Nov. A first submission (51137197) was refused before any run (P9-60).
* **Runs.** 7,653 of 7,680 `ok`.
  - OLMo's 27 missing runs are all level-50 memory-arm runs. Each was refused once for overflowing its native 65,536-
    token window. The registration expects them and section 5(e) explains them: their seeds drop from the contrasts
    that need them.
* **Verify** (`verify_context_open.json`, 19 Nov): it passes.
  - Gemma 4 E4B, Ministral 3 14B and Llama 3.1 8B: 1,920 of 1,920 each.
  - OLMo 3.1 32B: 1,893 of 1,920, 27 missing.
  - 0 mismatched.
* **Scoring.** 7,653 runs scored, 0 errors (`per_run_context_open.csv`, scoring sha256 `11284396…`).
* **Served lengths** (`per_run_context.csv`): every run at its registered length, 73,728 for three models and 65,536
  for OLMo.
* **The read.**
  - It ran as CPU job 51969856 in the E6 clone, from the analyser at its registered commit, on 19 Nov.
  - It ran again on the laptop from the pulled tables. All seven outputs are identical byte for byte, apart from the
    timestamp.
* **Cost**, by the scheduler: **418.7 B200 GPU-hours against 426.3 projected (0.98).**

| model | GPU-h | projected | ratio |
|---|---|---|---|
| OLMo 3.1 32B | 175.6 | 182.8 | 0.96 |
| Ministral 3 14B | 126.4 | 130.9 | 0.97 |
| Llama 3.1 8B | 85.2 | 81.0 | 1.05 |
| Gemma 4 E4B | 31.5 | 31.6 | 1.00 |

## Readable (model, level), section 5(e)

| model | 5 | 20 | 50 | full |
|---|---|---|---|---|
| Gemma 4 E4B | readable | readable | readable | readable |
| OLMo 3.1 32B | static arm only | static arm only | static arm only | static arm only |
| Ministral 3 14B | readable | readable | readable | readable |
| Llama 3.1 8B | static arm only | readable | readable | readable |

* **The copies requirement, judged per arm (J8 (a)).**
  - **OLMo's memory arm fails it at every level.** 561 of its 933 memory runs carry more mandate copies than the two
    the arm sends: 103 of 240 at 5, 166 of 240 at 20, 129 of 213 at 50 and 163 of 240 at full, with up to 110 copies.
    The extra copies are the mandate restated in OLMo's own replies, which the history keeps. The pilot found the same:
    209 of 371.
  - **Llama 3.1 8B's level-5 memory arm fails it on a single run of 240** (7 copies). The registered rule is "no run of
    the arm", so the arm is unreadable at level 5.
  - Every I(L) and every memory(L) − memory(5) reads level 5, so none of Llama 3.1 8B's is readable.
  - No static run of any model carries more than one copy.
* **Collapsed runs (J9 (b)): none.** No run has more than half its days on parse fallback.
* **G2 (cell fallback share ≤ 0.01):** holds everywhere, the largest 0.00175 (Llama 3.1 8B at 5).
* **G3 (zero-trade share ≤ 0.5):** holds everywhere. Llama 3.1 8B sits at 0.069–0.088; the other three have none.
* **Score errors:** none. **Missing runs:** only OLMo's 27, all explained by the served length.

## The confirmatory family, section 5(b)

As registered, per model:
* **The family:** I(L) for L ∈ {20, 50, full} × 12 cells, on band-MAS: m = 36.
* **The test:** the one-way path bootstrap on the per-seed I(L) (1,999 draws, seed 0).
* **The decision:** BH within the model at its fixed m, `bh_within`. A claim also needs the contrast readable.
* **Pairs:** 20 per test, except OLMo's level-50 cells, which lose the seeds of their 27 overflowed runs (13–20).

| model | tests computed | readable | claims |
|---|---|---|---|
| Gemma 4 E4B | 36 | 36 | **2** |
| OLMo 3.1 32B | 36 | 0 | — uninterpretable |
| Ministral 3 14B | 36 | 36 | **9** |
| Llama 3.1 8B | 36 | 0 | — uninterpretable |

**The 11 claims** (`family.csv`). Each is I(L) on band-MAS, 20 pairs:

| model | L | persona | scenario | I(L) | 95 % interval | q |
|---|---|---|---|---|---|---|
| Gemma 4 E4B | 20 | ISFJ | flat | +0.0760 | [+0.0444, +0.1083] | 0.009 |
| Gemma 4 E4B | full | ENTJ | crash | +0.1141 | [+0.0470, +0.1911] | 0.009 |
| Ministral 3 14B | 20 | ENTJ | bull_trap | −0.0517 | [−0.0890, −0.0159] | 0.027 |
| Ministral 3 14B | 20 | ENTJ | sustained_bull | −0.0668 | [−0.1095, −0.0309] | 0.009 |
| Ministral 3 14B | 20 | INTJ | crash | +0.0288 | [+0.0053, +0.0523] | 0.042 |
| Ministral 3 14B | 20 | INTJ | flat | +0.0325 | [+0.0105, +0.0532] | 0.033 |
| Ministral 3 14B | 20 | ISFJ | sustained_bull | +0.0066 | [+0.0023, +0.0119] | 0.018 |
| Ministral 3 14B | 50 | INTJ | flat | +0.0379 | [+0.0101, +0.0630] | 0.038 |
| Ministral 3 14B | 50 | ISFJ | crash | +0.0084 | [+0.0034, +0.0133] | 0.009 |
| Ministral 3 14B | full | ENTJ | crash | +0.0535 | [+0.0164, +0.0905] | 0.023 |
| Ministral 3 14B | full | ENTJ | flat | +0.0596 | [+0.0195, +0.0998] | 0.025 |

* **9 of the 11 claims are positive,** the direction opposite to the thesis's: re-injection's effect on band-MAS rises
  with the window. Ministral's two negative claims are ENTJ's at level 20.
* **OLMo's and Llama 3.1 8B's families are uninterpretable, not null.** Their I(L) reads a memory arm that fails the
  copies requirement, and section 5(e) carries such a contrast "as uninterpretable … and no claim is made on it".
  - `summary.json` writes both with the null reading of 5(f), "no interaction larger than its MDD". That line does not
    apply to an unreadable contrast, and the analyser does not tell the two cases apart.
  - The analyser stands as registered. This document reads the two families under 5(e).

## The secondary families, section 5(c) (no claim)

Each is its own BH family at its fixed m. The counts are tests at q ≤ 0.05, with the number of those tests that are
readable in brackets:

| model | effect, 4 × 12 | static(L) − static(5), 36 | memory(L) − memory(5), 36 | I(L) on D 0.05, 36 | I(L) on D 0.002, 36 |
|---|---|---|---|---|---|
| Gemma 4 E4B | 18 (48) | 1 (36) | 4 (36) | 5 (36) | 4 (36) |
| OLMo 3.1 32B | 39 (0) | 21 (36) | 33 (0) | 16 (0) | 11 (0) |
| Ministral 3 14B | 46 (48) | 9 (36) | 31 (36) | 2 (36) | 2 (36) |
| Llama 3.1 8B | 24 (36) | 0 (36) | 3 (0) | 3 (0) | 3 (0) |

## The three registered predictions, section 6

A model enters a prediction only with the arms it reads readable at levels 5 and full. P1 reads the static arm and
admits all four models. P2 and P3 read both arms and admit Gemma 4 E4B and Ministral 3 14B. Verdicts are in
`stats_e6_context/predictions.csv`.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | the static arm decays: static(full) − static(5) has its 95 % interval above 0 | in at least half of the entering models | **fails** | **1 of 4**: OLMo +0.0408 [+0.0319, +0.0505]; E4B −0.0222, Llama 3.1 8B +0.0036 and Ministral +0.0016, none above 0 |
| P2 | re-injection matters more as the window grows: I(full) has its interval below 0 | in at least half of the entering models | **fails** | **0 of 2**: both intervals lie *above* 0 (E4B +0.0307, Ministral +0.0173) |
| P3 | distance, not length: \|memory(full) − memory(5)\| < \|static(full) − static(5)\| | in at least two thirds of the entering models | **fails** | **1 of 2**: E4B 0.0084 < 0.0222; Ministral 0.0189 > 0.0016 |

## What a null means here, section 5(f)

At S = 20 no model is covered at Δ = 0.05. The registered MDDs of the worst interaction are Gemma 4 E4B 0.152, OLMo
3.1 32B 0.084, Ministral 3 14B 0.069 and Llama 3.1 8B 0.253.
* E4B and Ministral have claims, so no null is read for them.
* For OLMo and Llama 3.1 8B the family is uninterpretable, not null (above).
* Every cell that carries no claim in E4B and Ministral is uninformative about an interaction below its model's MDD.

## Exploratory, with no claim (section 7)

**Each level's memory − static effect**, pooled (`pooled.csv`, band-MAS):

| model | 5 | 20 | 50 | full |
|---|---|---|---|---|
| Gemma 4 E4B | −0.0080 | +0.0092 | +0.0102 | +0.0227 |
| OLMo 3.1 32B † | −0.0136 | −0.0097 | −0.0040 | −0.0124 |
| Ministral 3 14B | +0.0099 | +0.0022 | +0.0184 | +0.0272 |
| Llama 3.1 8B | +0.1331 † | +0.1347 | +0.1445 | +0.1252 |

* **Llama 3.1 8B's stateful memory arm lies farther from its band than its static arm at every readable level**, by
  about 0.13. Its stateless headline effect has the opposite sign (−0.0761, `E1_RESULTS.md`). No claim is attached to
  the comparison.
* **E4B's effect turns from negative at level 5 to positive at full.** That is P2's failure seen level by level.
* **The 50 level** sits between 20 and full for E4B and Ministral. OLMo's and Llama 3.1 8B's readings there read an
  unreadable arm.

**OLMo's mandate restatements:** 561 of 933 memory-arm runs over the arm's count, up to 110 copies; none in its static
arm (`per_run_context.csv`, by arm and level, above).

**Runaway replies (≥ 8,192 output tokens)**, as calls in runs (`per_run_context.csv`, `n_calls_runaway`):
* **Llama 3.1 8B:** 18 calls in 4 runs at level 5, and 51 in 1 run at full.
* **OLMo 3.1 32B:** 34 in 16 runs at 5, 39 in 21 at 20, 1 in 1 at 50, and 11 in 6 at full.
* **Ministral 3 14B:** 4 in 1 run at 5, and 7 in 4 at 20.
* **Gemma 4 E4B:** none.

They let a level-5 context reach 73,488 tokens (Llama 3.1 8B) and 73,236 (Ministral), against the 73,728 served.

### The decay covariate (computed 21 Nov, `DECISION_LOG.md` P9-69; exploratory, no claim)

Section 7 names the covariate, the outcome and the null: the nearest-copy offset in provider units, against the day's
band distance, with the path-level sign flip (N3, P8-11). It names no estimator. The three readings below are
`tools/phase9/e9_5_e6_decay.py`'s, built after this read had been seen, and none carries a claim.

**What was read** (`stats_e6_context/decay/`):
* 9,573 runs: E6's 7,653, and the headline's stateless `static` and `memory` runs of the four models on E6's seeds
  10001–10020 (1,920), which are level 0 on the same paths.
* Every run's offset is in provider units on every day, at every (model, level, arm). So the covariate is one unit
  throughout, and no run is set aside.
* **The static arm's nearest copy is the system copy.** It sits about 4,400–5,500 tokens back at level 5 and about
  17,000–20,300 at level 20 once the window has filled. By days 176–200 it is 42,600–48,900 at 50 and 61,300–66,200 at
  full.
* **The memory arm's nearest copy is the injected one,** 440–590 tokens back in every run.

**1. The static arm against its nearest copy** (`decay_static_offset.csv`): the mean, over a cell's runs, of each run's
slope of the band distance on the nearest-copy offset.
* The slope is positive in all 16 (model, level) static arms, with the path sign flip at p ≤ 0.0003 (80 paths).
* Per 1,000 tokens it shrinks as the window grows (E4B 0.034 at 5, 0.0007 at full).
* This reading cannot separate distance from position. The system copy recedes over the same early days in which every
  arm moves away from its starting band centre.

**2. Distance or position** (`decay_distance_or_position.csv`): per path, the static arm's slope on its nearest copy
minus the memory arm's slope on its own system copy. The memory arm's system copy recedes just as the static arm's
does, while its nearest copy stays in the current turn.
* **Positive in 3 of the 11 readable rows,** all at short windows: E4B at 5 (+0.0109), Ministral at 5 (+0.0099) and at
  20 (+0.0027), each p ≤ 0.0001.
* Near 0 in the other 8 (p 0.10–0.94): E4B at 20, 50 and full; Ministral at 50 and full; Llama 3.1 8B at 20, 50 and
  full.
* OLMo's rows and Llama 3.1 8B's at level 5 read an unreadable memory arm. They are in the table and are not read.

**3. N3's temporal reading** (`decay_n3_trend.csv`): per path, the trend of the band distance over the run (per 100
days) in the stateful arm minus the same trend in the stateless arm of the same kind.
* **Static arm.**
  - OLMo: positive at every level, +0.013 to +0.028 (p ≤ 0.015).
  - E4B: negative at 50 and full (−0.026, −0.020; p 0.002 and 0.015), null at 5 and 20.
  - Llama 3.1 8B: null at every level (p 0.28–0.40).
  - Ministral: negative at every level, −0.022 to −0.043 (p ≤ 0.007).
* **Memory arm, readable rows.**
  - E4B: positive, +0.010 to +0.018 (p < 0.05 at 5, 50 and full).
  - Llama 3.1 8B: null.
  - Ministral: negative, −0.010 to −0.025 (p ≤ 0.017).

**Read together** (no claim):
* **Only OLMo's static arm drifts out over the run faster than its stateless twin.** That is the one model in which
  P1's static drift appears.
* **A dependence on the distance to the nearest copy** shows only at the shortest windows, in E4B and Ministral.
* **At longer windows the band distance does not follow that distance** once position in the run is held fixed. In
  Ministral, and in E4B's static arm, the stateful arms drift less over the run than the stateless ones.

**Still not computed:** level 0 against level 5 as means, and tier S. Both are exploratory, and neither enters a
verdict.

## The harness defect, and the two re-reads (P9-58, item 3)

**The guard.**
* Each task's log records, per run, the days on which the guard dropped a single-asset `target_weights`
  (`stage2_51140139_*.out`, "weights ignored").
* **Gemma 4 E4B**, in 1,065 of 1,920 runs. The median over every run of the level is 56 days at 5, 34 at 20, 41 at 50
  and 90 at full, and the maximum is 200 at every level.
* **Llama 3.1 8B** in 6 runs: 4 at level 5 (up to 4 days), 1 at 50 (197) and 1 at full (142).
* **OLMo** in 5 runs at level 5 (up to 46), and **Ministral** in 1 (5 days).
* Without the guard, these are the days that would have destroyed value (P9-55). With it, the model's answer and its
  history are untouched and the portfolio reads the target cash share alone.

**The scan.** `diag_value_conservation` over E6's tree (19 Nov, `diag_conservation/scan_e6/`) reads 7,680 run files,
1,920 per model, and finds 0 runs and 0 days losing value.

**The re-reads.** `tools/phase9/e9_5_defect_reread.py`, with E6 added, ran all three variants with rc 0. The registered
re-run reproduces the read: 3 predictions and the family table.
* **Unflagged** is the registered read, since E6's own scan flags nothing; the tool refuses that variant if the scan
  ever counts a flagged run.
* **Clean** (OLMo and Ministral):
  - **P1 holds**, 1 of 2 entering models (OLMo), against at least half;
  - P2 and P3 fail, 0 of 1 (Ministral);
  - Ministral's 9 claims are unchanged.

So **P1's failure rests on the two models E4B and Llama 3.1 8B.** The defect cannot explain it here, since the guard
removed it; it is a statement about the model set.

## What this does and does not settle

**It settles that, in these four models at S = 20, a longer window does not make the mandate's hold weaker in the way
the thesis says.**
* The static arm drifts out in one model of four.
* Where re-injection's effect changes with the window, it rises: in the two readable models it moves *against*
  adherence as the window grows.

It does not settle:
* **Anything below each model's MDD.** S = 20 covers no model at Δ = 0.05 (5(f)).
* **OLMo's and Llama 3.1 8B's interactions.** Their memory arms restate the mandate. In OLMo that is persistent; in
  Llama 3.1 8B it is a single run at level 5, which the registered rule makes decisive.
* **Why re-injection helps less with a longer window.** The decay covariate and the per-day readings that could show it
  were not computed (above).
* **The direction of Llama 3.1 8B's stateful effect against its stateless one.** It is exploratory, with no claim.

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/`:
* `stats_e6_context/`:
  - `readability.csv` (16 rows), `family.csv` (144 tests), `secondary.csv` (768), `pooled.csv`, `collapsed.csv`
    (empty);
  - `predictions.csv` and `summary.json`;
  - `per_run_context.csv` (7,680 planned runs: status, attempts, overflows, copies, context, runaways, served length).
* `per_run_context_open.csv` (7,653 scored runs) with `.meta.json`, and `verify_context_open.json`.
* `diag_conservation/scan_e6/` (`summary.json`, `summary.csv`).
* `defect_reread/` (E6's rows beside the other experiments').
* `stats_e6_context/decay/` (`decay_runs.csv`, one row per run; `decay_coverage.csv`, `decay_static_offset.csv`,
  `decay_distance_or_position.csv`, `decay_n3_trend.csv`, `decay_windows.csv`), from `tools/phase9/e9_5_e6_decay.py`.
* **Produced by** `tools/phase9/e9_5_e6_analyse.py` (sha256 `c04afbc1…`, unchanged since registration).

## Citation table

No number in this document comes from outside the repository or the run's own logs, and none is marked
"(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E6.md` 1, 4–7, 9 (J1, J8, J9, J10) | the thesis's signs, the design, the family, readability, pooled readings, MDDs, the predictions and bars, the exploratory list | read | throughout |
| `DECISION_LOG.md` P9-55, P9-58, P9-59, P9-60 | the defect, the guard, the registration, the refused first submission | read | opening, what ran |
| `verify_context_open.json` (19 Nov) | 1,920 / 1,893 / 1,920 / 1,920 verified, 27 missing, 0 mismatched | read | what ran |
| `per_run_context_open.csv`, `.meta.json` (7,653 rows) | 0 scoring errors; the scored rows the read uses | read | what ran |
| `stats_e6_context/per_run_context.csv` (7,680 rows) | the 27 overflowed runs, copies by arm and level, served lengths, runaway calls, context peaks | recounted | what ran, readability, exploratory |
| `stats_e6_context/readability.csv` | the 16 statuses, G2, G3, copies maxima, collapse counts | read | readability |
| `stats_e6_context/family.csv` (144 rows) | 36 tests per model, the 11 claims, their pairs | read; claims recounted | the family |
| `stats_e6_context/secondary.csv` (768 rows) | q ≤ 0.05 counts and readable counts per family | recounted | secondary |
| `stats_e6_context/pooled.csv` | every pooled reading quoted | read | the answer, exploratory |
| `stats_e6_context/predictions.csv`, `summary.json` | the three verdicts; the `null_reads` wording | read | predictions, the family |
| `diag_conservation/scan_e6/summary.json`, `summary.csv` | 7,680 runs scanned, 0 losing value | read | the defect |
| `defect_reread/predictions.csv`, `claims.csv` | clean and unflagged verdicts and claims | read | the defect |
| Scheduler accounting for array 51140139 (`sacct`, 19 Nov) | 418.7 GPU-hours, per task and model; the run window | measured; not in a committed file | what ran |
| The array's task logs, `stage2_51140139_*.out` | the guard's ignored days per run | read on the cluster; not committed | opening, the defect |
| CPU job 51969856's log | the read's run in the E6 clone, the analyser's sha256 | read | what ran |
| `stats_e6_context/decay/` (21 Nov; `e9_5_e6_decay`, job 52187444) | the decay covariate: provider-scaled coverage, the three readings with path sign flips, the offsets by window (9,573 runs) | read | exploratory |
