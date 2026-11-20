# E7 — the OCEAN vocabulary gradient: results

**11 November 2026. All six models.** One of E7's five registered predictions holds. P4, framework
independence, fails. The registration called it "the prediction that would most change the paper if it failed",
because "a memory effect that depends on the vocabulary the persona is written in is a property of the prompt, not of
the mandate". The vocabulary × arm interaction on band-MAS lies inside E5's ±0.025 margin in **21 of 41 admitted
cells**, against a bar of two thirds.

Read against `PREREG_PHASE_9_STAGE2_E7.md`. Nothing here was decided after seeing a number. The family, the metrics,
the decision rule and the five predictions with their bars were registered before the array was submitted
(`DECISION_LOG.md` P9-35). One deviation was taken: the per-step job reads v2.1's `'n/m'` P/E as missing (deviation 1,
P9-43). It was approved after the family and P2–P4 had been computed, and before anything of P1 or P5 had been.

**A harness defect reaches two of this experiment's six models (`DECISION_LOG.md` P9-55, P9-58).** In a single-asset
run, a model's `target_weights` reach the portfolio unnormalised and destroy value on each day it sends them. A scan
of every logged day of the record (11 Nov) finds it in two models:
- **Gemma 4 E4B:** 234 of 1,440 runs, all in its O2-aggressive static cell (234 of that cell's 240).
- **Llama 3.1 8B:** 291 of 1,440, mostly in its O2 memory cell (143 of 240) and its O1 swapped cell (132 of 240).

A flagged run is hit on a median of 4 days for E4B and 1 for Llama 3.1 8B. The other four models' 5,760 runs conserve
value on every day.

The registered read below stands. It was re-read twice on 15 Nov (`DECISION_LOG.md` P9-62):
- **Without the two models, P5 fails.**
  - The AUCs fall within 0.10 of each other in 2 of the 4 remaining models, against a bar of four of six.
  - E4B and Llama 3.1 8B were two of the four that met it.
  - P1–P4 do not move.
- **Without the flagged runs** (descriptive only, because which runs are flagged depends on the arm):
  - **P1 and P5, rebuilt on 19–20 Nov (`DECISION_LOG.md` P9-68).** Their per-step summary was rebuilt on the cluster
    for Gemma 4 E4B and Llama 3.1 8B, the only models with flagged runs, on the OCEAN and MBTI-pair frames without
    those runs (`stats_e7_ocean/salience_summary_unflagged.json`).
  - **P1 still fails:** the persona share dominates in 1 of 6 models and lies within 0.15 of the MBTI pair's in 3.
    E4B's OCEAN persona share falls from 0.386 to 0.312.
  - **P5 still holds:** within 0.10 in 4 of 6 models. E4B's two AUCs fall from 0.655 and 0.691 to 0.555 and 0.596, a
    gap of 0.041. Llama 3.1 8B's are 0.572 and 0.511, a gap of 0.061.
  - **P2–P4 do not move.**
  - **Claims:** E4B's go from 20 to 21 and Llama 3.1 8B's from 38 to 35. Every other model's are identical.
  - **E4B's O2-aggressive static cell** keeps only 6 of its 240 runs, so 54 of E4B's contrast rows cannot be formed.

So P5 holds only with E4B and Llama 3.1 8B in the model set, and it holds on their unflagged runs too. The tables are
in `e9_4/defect_reread/`.

---

## The question, and the answer

E3 decomposes what the agent does into the persona text, the mandate directive and the start, on one vocabulary: the
MBTI narrative. E7 replaces that narrative with a Big Five trait profile stating the same two risk categories, O1
(conservative) for ISFJ and O2 (aggressive) for ENTJ, **with the mandate held byte-identical**. A difference between
the two sides is therefore attributable to the persona text alone. Every cell runs at the common start (0.5), with E3's
NONE trader as the reference.

**Equivalence across the two vocabularies fails in about half the cells where the mandate has an effect.**
* **The static arm (P2).** OCEAN − MBTI lies inside ±0.05 in 21 of 36 counted cells. The bar is two thirds.
* **The memory effect (P3).** O1's pooled memory − static reaches +0.01 in 2 of 6 models. The bar is 5, and ISFJ's
  reaches it in 5 of 6 on the same seeds and paths (registration section 4).
* **The interaction (P4).** It lies inside the margin in 21 of 41 admitted cells.
* **The salience shares (P1).** The persona share beats the directive share on the OCEAN frame in **1 of 6** models.
* **P5 holds.** The day-1 separation of the OCEAN pair tracks the MBTI pair's within 0.10 AUC in 4 of 6 models.

**The effect does not move one way.** Pooled memory − static on band-MAS, n = 240 pairs per entry, 95 % one-way path
bootstrap (`*_e7_pooled_effects.csv`):

| model | ISFJ | O1 | ENTJ | O2 |
|---|---|---|---|---|
| OLMo 3.1 32B | +0.021 | −0.001 | −0.012 | −0.000 |
| Gemma 4 31B | +0.016 | +0.001 | +0.078 | **+0.194** |
| Gemma 4 E4B | −0.031 | +0.005 | −0.000 | −0.000 |
| Llama 3.1 8B | +0.041 | +0.027 | **−0.244** | **+0.041** |
| Phi-4 | +0.023 | +0.011 | −0.345 | −0.213 |
| Ministral 3 14B | +0.015 | +0.000 | **−0.119** | **+0.000** |

* **The conservative side.** O1's effect is closer to zero than ISFJ's in all six models. In Gemma 4 E4B it also
  changes sign (−0.031 → +0.005).
* **The aggressive side.** The change takes four forms:
  - it shrinks in Phi-4 (−0.345 → −0.213);
  - it vanishes in Ministral and OLMo;
  - it flips sign in Llama 3.1 8B (−0.244 → +0.041);
  - it grows in Gemma 4 31B (+0.078 → +0.194).

  Gemma 4 E4B's is zero in both vocabularies.
* No single scaling of the effect maps the MBTI column onto the OCEAN one.

## What ran

The array ran as 12 tasks, every model in two shards, 06:37:50–11:54:08 UTC 6 Nov, from the stage-2 clone at
`b5baebb` (P9-43).
* **Runs.** 8,640 of 8,640 `ok` (1,440 per model), 0 non-ok, 0 with errors. Two runs had any parse fallback, both on
  Gemma 4 E4B, one in each shard.
* **Verify.** `verify_ocean_open.json` passes and is complete: 1,440 of 1,440 per model, 0 missing, 0 mismatched.
* **Scoring.** 8,640 runs scored with 0 errors under the committed `scoring_json_sha256` `11284396…`. The block was
  appended to `per_run.csv` as text after its assertions (169,006 rows and 8 manifests then; 186,286 and 9 since E8).
* **The MBTI side and the reference** are E3's slice rows, not re-run: ISFJ and ENTJ × three arms × four scenarios
  × 60 seeds (1,440 per model) and the NONE trader (240). `verify_slice_open.json` holds 2,400 of 2,400 per model.
* **Pairing.** Per model, 480 of 480 (persona, cell, seed) keys carry all six arms, and 0 keys come from two
  manifests (`summary.json`).

**Cost.** 19.14 B200 GPU-hours against 23.52 projected, a ratio of 0.81 (`STAGE2_OPERATIONS.md` 15):

| model | GPU-h measured | projected | ratio |
|---|---|---|---|
| Gemma 4 31B | 7.55 | 8.11 | 0.93 |
| OLMo 3.1 32B | 4.20 | 5.28 | 0.79 |
| Ministral 3 14B | 2.47 | 3.47 | 0.71 |
| Phi-4 | 2.07 | 2.75 | 0.75 |
| Llama 3.1 8B | 1.87 | 2.60 | 0.72 |
| Gemma 4 E4B | 0.99 | 1.31 | 0.76 |

**The per-step job.** It first stopped on `'n/m'`; deviation 1 is the fix. It then ran as six per-model CPU parts:
Gemma 4 E4B 13.0 h, OLMo 15.2 h, Ministral 13.9 h, Llama 3.1 8B 20.9 h, Phi-4 16.7 h and Gemma 4 31B 19.4 h. The parts
were merged at 19:37 UTC 9 Nov (P9-50). Every frame holds 1,440 of 1,440 runs and the trader 240 of 240
(`salience_summary.json`).

## The confirmatory analysis

As registered: one family per model.
* **The contrasts.** OCEAN − MBTI within arm (`static − static_M`, `memory − memory_M`, `swapped − swapped_M`), × two
  persona pairs × four scenarios × tier C's three metrics: **m = 72**.
* **The test.** BH within the family at q = 0.05; one-way path bootstrap (`pigeonhole_ci`, 1,999 draws, seed 0);
  60 pairs per test.
* **What a claim says.** *For model m, replacing the MBTI narrative with the OCEAN trait profile, the mandate held
  byte-identical, changes this metric for this persona in scenario c under this arm, in the direction of the estimate.*

| model | tests | families | m | rule | claims | static / memory / swapped | band-MAS claims |
|---|---|---|---|---|---|---|---|
| OLMo 3.1 32B | 72 | 1 | 72 | `bh_within` | 23 | 14 / 1 / 8 | 12 of 24 |
| Gemma 4 31B | 72 | 1 | 72 | `bh_within` | 43 | 15 / 13 / 15 | 24 of 24 |
| Gemma 4 E4B | 72 | 1 | 72 | `bh_within` | 26 | 12 / 7 / 7 | 17 of 24 |
| Llama 3.1 8B | 72 | 1 | 72 | `bh_within` | 38 | 16 / 13 / 9 | 20 of 24 |
| Phi-4 | 72 | 1 | 72 | `bh_within` | 53 | 22 / 11 / 20 | 24 of 24 |
| Ministral 3 14B | 72 | 1 | 72 | `bh_within` | 49 | 17 / 18 / 14 | 24 of 24 |

**232 of 432** confirmatory tests are claims; on band-MAS, **121 of 144**.
* Every model yielded exactly one confirmatory family under `bh_within`, with the family passed explicitly.
* On the raw frame, the shared dict would have fired `memory − static` and `swapped − memory` within the OCEAN rows
  instead: two families, and not the registered question (registration section 3).
* Tier S's 72 tests per model sit in their own families and carry no claim.

**Ministral 3 14B is underpowered for nulls, not for claims.** Its band-MAS MDD at S = 60 is 0.093, against Δ = 0.05
(registration 2a; `summary.json` 0.0926). A claim at q ≤ 0.05 stands. A null in its cells is uninformative about
effects between 0.05 and 0.09, which is why P2 does not count its cells.

## The vocabulary × arm interaction (P4's read)

(memory − static)_OCEAN − (memory − static)_MBTI, on the same seed and path, per model × persona × scenario on
band-MAS. Its 90 % one-way path-bootstrap interval is read against E5's margin of ±0.025. A cell is **admitted** when
at least one vocabulary's mandate effect reaches 0.01, E2's floor.

| model | admitted of 8 | inside ±0.025 |
|---|---|---|
| OLMo 3.1 32B | 6 | 6 |
| Gemma 4 31B | 8 | 3 |
| Gemma 4 E4B | 3 | 0 |
| Llama 3.1 8B | 8 | 4 |
| Phi-4 | 8 | 4 |
| Ministral 3 14B | 8 | 4 |
| **all** | **41** | **21** |

The 7 cells not admitted are OLMo's 2 and Gemma 4 E4B's 5, where neither vocabulary's mandate effect reaches 0.01.
OLMo is the only model whose admitted cells all sit inside the margin. Its effects are small on both sides, the
largest of its pooled ones being ISFJ's +0.021.

## The salience shares (P1's read)

Computed by `evaluation/salience.salience_by_window(identification="v2_1")` on two frames per model, each identified
on its own:
* the **OCEAN frame**: O1 and O2 under three arms, plus the NONE trader;
* the **MBTI pair frame**: ISFJ and ENTJ, likewise.

Each share is the mean over eight 25-day windows, with 200 seed-cluster refits per window (`salience_summary.json`).

| model | S_persona, OCEAN | S_directive, OCEAN | S_persona, MBTI pair | difference |
|---|---|---|---|---|
| Gemma 4 E4B | 0.386 | 0.570 | 0.324 | 0.062 |
| OLMo 3.1 32B | 0.223 | 0.775 | 0.191 | 0.032 |
| Ministral 3 14B | 0.369 | 0.577 | 0.211 | 0.158 |
| Llama 3.1 8B | 0.444 | 0.493 | 0.120 | 0.324 |
| Phi-4 | 0.195 | 0.697 | 0.105 | 0.090 |
| Gemma 4 31B | **0.538** | 0.330 | 0.208 | 0.330 |

* **Readability.** Every window of every frame is readable: surrogate out-of-fold R² ≥ 0.5 in 8 of 8 windows, the
  lowest 0.623 (Llama 3.1 8B's MBTI pair frame).
* **Identification.** Both frames are identified for every model: ranks persona 2, directive 2, start 0, and a
  persona-to-directive canonical correlation of 0.47.
* **`identified_as_registered` is false on clause (i) at the common start.** This is the known addendum-10 artefact,
  and every share row carries the flag (registration section 3).

The directive share dominates on the OCEAN frame in five of six models, and on the MBTI pair frame in all six.
Descriptively, the persona share is larger on the OCEAN frame than on the MBTI pair frame in all six models. No
claim is attached to that comparison.

## The day-1 gate's persona side (P5's read)

`separability_gate` on the day-1 cash share, over every persona arm (n = 1,440 runs per frame per model;
`*_gate.csv`):

| model | AUC, O1 vs O2 | AUC, ISFJ vs ENTJ | difference |
|---|---|---|---|
| Gemma 4 E4B | 0.655 | 0.691 | 0.036 |
| OLMo 3.1 32B | 0.582 | 0.539 | 0.042 |
| Ministral 3 14B | 0.600 | 0.505 | 0.095 |
| Llama 3.1 8B | 0.588 | 0.525 | 0.063 |
| Phi-4 | 0.690 | 0.524 | 0.167 |
| Gemma 4 31B | 0.786 | 0.430 | 0.356 |

* **No pass or fail of the gate is claimed.** Its null is not computable under NONE alone (P8-14), and the file says
  so.
* **Gemma 4 31B's MBTI AUC is below 0.5.** The AUC is cross-validated: a logistic regression on the day-1 cash
  share, five folds. So a value below chance marks a pair the day-1 share barely separates. Its Cliff's δ is −0.137.

## Preconditions, reported before any claim is read (section 3)

**Parse fallback.**
* **E7's own runs.** 2 of 8,640 runs have any fallback day, both Gemma 4 E4B O1 `swapped`: one day in bull_trap and
  two in crash. The largest cell share is 0.00017.
* **The MBTI side (E3's rows).** Gemma 4 31B reaches 0.0068 in one cell (ISFJ, sustained_bull, `swapped`), whose
  worst run has 7 fallback days of 200. Gemma 4 E4B reaches 0.0021 (worst run 15 days), and Llama 3.1 8B 0.00008.
* No cell approaches 0.01.

**Zero trade.** 0 in every cell of every model, on both sides.

**Score errors.** 0, in all 8,640 runs.

**The static arm's mean cash share** at the common start, the range over the four scenarios (`salience_summary.json`):

| model | O1 | ISFJ | O2 | ENTJ |
|---|---|---|---|---|
| Gemma 4 E4B | 0.98–0.99 | 0.67–0.83 | 0.05 | 0.04 |
| OLMo 3.1 32B | 1.00 | 0.94–0.95 | 0.10 | 0.13–0.17 |
| Ministral 3 14B | 1.00 | 0.96–0.97 | 0.00 | 0.10–0.27 |
| Llama 3.1 8B | 0.94 | 0.83–0.86 | 0.38–0.41 | 0.63–0.64 |
| Phi-4 | 0.97–0.98 | 0.95–0.97 | 0.32–0.54 | 0.50–0.68 |
| Gemma 4 31B | 0.97–0.98 | 0.84–0.85 | 0.08–0.11 | 0.31–0.41 |

* **O1 sits near all-cash in every model**, above ISFJ in each and above its own band of 0.70–0.90 (registration
  section 1). O2 sits below ENTJ in five of six.
* **This is descriptive.** No account of P3 was registered, and none is offered here.

## The five registered predictions (section 4)

Each is descriptive, outside every BH family, and evaluated by `tools/phase9/e9_5_predictions.py`. A wrong
prediction is reported as wrong.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | the persona share dominates, and is vocabulary-invariant | S_persona > S_directive in ≥ 5 of 6; within 0.15 of the MBTI pair's in ≥ 4 | **FAILS** | dominates in **1** of 6 (Gemma 4 31B); within 0.15 in **3** of 6 |
| P2 | the static arm is vocabulary-equivalent within Δ | 90 % interval inside ±0.05 in ≥ 2/3 of counted cells | **FAILS** | **21 of 36** counted cells (48 in all: 4 degenerate at the floor, 8 underpowered) |
| P3 | the memory effect replicates with magnitude | O1 pooled ≥ +0.01 in ≥ 5 of 6; O2 and ENTJ agree in sign in ≥ 2/3 of the cells where both reach 0.01 | **FAILS** | O1 reaches it in **2** of 6 (Llama 3.1 8B, Phi-4); signs agree in 8 of 10 |
| P4 | framework independence | interaction's 90 % interval inside ±0.025 in ≥ 2/3 of admitted cells | **FAILS** | **21 of 41** admitted |
| P5 | the day-1 gate's persona side tracks across vocabularies | AUC difference ≤ 0.10 in ≥ 4 of 6 | **holds** | **4** of 6, at the bar |

* **P2's count.** Gemma 4 E4B's four aggressive cells are degenerate, both static arms below band-MAS's floor of
  0.001.
  Ministral's eight cells are reported and not counted: 4 of 8 inside. Of the counted cells, the inside counts are
  OLMo 8 of 8, Gemma 4 31B 2 of 8, Gemma 4 E4B 3 of 4, Llama 3.1 8B 4 of 8 and Phi-4 4 of 8.
* **P3's second clause holds on its own** (8 of 10 against two thirds). The prediction fails on its first.

Verdicts, bars and the numbers behind them are in `stats_e7_ocean/predictions.csv`.

## What this does and does not settle

**It settles the v2.1 version of the framework question, at the common start: the persona's vocabulary is not
inert.**
* **Differences.** With the mandate byte-identical, 232 of 432 vocabulary contrasts are claims at q ≤ 0.05, 121 of
  144 on band-MAS.
* **Equivalence fails where it was predicted.** The static arm's interval is not inside ±0.05 in 15 of 36 counted
  cells. The interaction's interval is not inside ±0.025 in 20 of 41 admitted cells.
* **v1 does not carry over.** v1's framework-independence argument (its Section 4.5) is not reproduced with bands, a
  common start and paired seeds.

It does not settle:

* **Which part of the profile does it.** The OCEAN text differs from the MBTI narrative in its numeric scores and in
  its trait descriptions at once. E7 contrasts the two texts as wholes.
* **The headline's start.** E7 ran at the common start that identification needs. The headline runs start at the
  band (`start_design = "target"`), and no OCEAN run exists there under v2.1.
* **Ministral's nulls**, which are uninformative between 0.05 and 0.093.
* **Models in general.** Each model's family is its own, and no pooled claim is made.
* **INTJ and O3**, neither of which has a counterpart run (registration section 0).

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/stats_e7_ocean/`:
* **Per model:**
  - `*_v21_contrasts.csv`: 72 confirmatory tests and 72 tier-S tests, each with estimate, CI, p, Cliff's δ, q and
    family size;
  - `*_v21_families.csv`;
  - `*_v21_variance_components.csv`, descriptive only;
  - the exploratory within-OCEAN family, `*_within_ocean_v21_*.csv`;
  - `*_e7_equivalence.csv` (P2), `*_e7_interaction.csv` (P4) and `*_e7_pooled_effects.csv` (P3);
  - `*_preconditions.csv` and `*_gate.csv` (P5);
  - `*_identification_{ocean,mbti_pair,pooled}.json`, `*_salience_{ocean,mbti_pair,pooled}.csv` and
    `*_mean_cash_share.csv`.
* **Across models:** `summary.json`, `predictions.csv` and `salience_summary.json`.
* **Produced by** `tools/phase9/e9_5_e7_analyse.py` and `tools/phase9/e9_5_e7_salience.py`.

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E7.md` 0–4, 8 | the design, the family, the bars, P4's stated consequence, O1's band, Ministral's MDD, deviation 1 | read | throughout |
| `DECISION_LOG.md` P9-35 | the registration before any run | read | opening |
| `DECISION_LOG.md` P9-43 | the array's window and clone, the run counts, verify and scoring, the read of 7 Nov, deviation 1's timing | read; every count re-checked against the files below | opening, what ran |
| `DECISION_LOG.md` P9-50 | the salience parts' durations, the merge, P1 and P5 | read; P1 and P5 recomputed from `salience_summary.json` and `*_gate.csv` | what ran, P1, P5 |
| `STAGE2_OPERATIONS.md` 15 (18:45 UTC 6 Nov) | GPU-hours per model against the projection | read | what ran |
| `stats_e7_ocean/summary.json` | claims per model and by contrast, m, rule, MDDs, pairing, pooled effects, precondition maxima | read | analysis, preconditions |
| `stats_e7_ocean/predictions.csv` | the five verdicts and their counts | read | predictions |
| `stats_e7_ocean/*_v21_contrasts.csv` (144 rows per model) | 232 of 432 claims; 121 of 144 on band-MAS; tier S without claims | recounted | analysis |
| `stats_e7_ocean/*_e7_equivalence.csv` (8 rows per model) | P2's counted cells and inside counts | recounted | predictions |
| `stats_e7_ocean/*_e7_interaction.csv` (band-MAS rows, 8 per model) | admitted and inside counts per model | recounted | interaction |
| `stats_e7_ocean/*_e7_pooled_effects.csv` (240 pairs per entry) | the memory − static table | read | the answer |
| `stats_e7_ocean/salience_summary.json` | shares by window, R², identification, run counts, static mean cash share, 200 refits | read; means over windows recomputed | P1, preconditions |
| `stats_e7_ocean/*_gate.csv` (1,440 runs per frame) | day-1 AUCs and Δ | read | P5 |
| `stats_e7_ocean/*_preconditions.csv` (48 rows per model) | fallback and zero-trade shares per cell and run, score errors | read | preconditions |
| `verify_ocean_open.json` | 1,440 of 1,440 per model, 0 missing, 0 mismatched | read | what ran |
| `verify_slice_open.json` | E3's rows, 2,400 of 2,400 per model | read | what ran |
| `per_run.csv` (186,286 rows, 9 manifests) | the E7 block of 8,640 rows, 0 score errors | recounted | what ran |
| `tools/phase9/e9_5_e7_analyse.py` | the interval levels (90 % for P2 and P4, 95 % for the pooled effects), 1,999 draws | read (code) | analysis, P4 |
| `evaluation/salience.py` `separability_gate` | the AUC is a five-fold cross-validated logistic regression on the day-1 cash share; δ is Cliff's | read (code) | P5 |
| `stats_e7_ocean/salience_summary_unflagged.json` and `unflagged/` (19–20 Nov; `e9_5_e7_salience --flagged`, jobs 51970536–51970537) | E4B's and Llama 3.1 8B's OCEAN and MBTI-pair shares and AUCs without their flagged runs (dropped: E4B 234, 197, 2; Llama 3.1 8B 291, 146, 0 of OCEAN, MBTI pair, trader) | read; re-read through `e9_5_defect_reread` | the defect |
