# E8 — the re-injection cadence: results

**11 November 2026. All six models.** All four registered predictions hold, two of them exactly at their bar.
In four of six models, the memory effect survives sparse injection by more than the injected share: an allocation set
under the mandate persists on the days the mandate is absent. In OLMo 3.1 32B the retention sits close to the injected
share. In Gemma 4 31B it falls below it at every cadence.

Read against `PREREG_PHASE_9_STAGE2_E8.md`. Nothing here was decided after seeing a number. The cadence levels, the
family, the retention ratio with its admission floor, and the four predictions with their bars were registered before
the array was submitted (`DECISION_LOG.md` P9-39). No deviation was taken.

E8 is, by the plan's instruction, **a replication, not a contribution**. Li et al. (COLM 2024) swept the injection
probability; this experiment is run small, cited, and not headlined (`GRID_EXPERIMENT_PLAN.md` 3, carried in the
registration).

**A defect in the registered read was found while writing this document** (section "The four registered
predictions"). P4 was counted without the crash cells. The join was corrected and the read re-run on 11 Nov
(`DECISION_LOG.md` P9-56). With the crash cells counted, P4 still holds.

**A harness defect reaches two of this experiment's six models (`DECISION_LOG.md` P9-55, P9-58).** In a single-asset
run, a model's `target_weights` reach the portfolio unnormalised and destroy value on each day it sends them. A scan
of every logged day of the record (11 Nov) finds it in two models:
- **Gemma 4 E4B:** 548 of 2,880 runs. Its share rises with the cadence: 87, 124, 155 and 182 of 720 at k = 2, 5, 10
  and 20.
- **Llama 3.1 8B:** 23 of 2,880.

A flagged run is hit on a median of 1 day. The other four models' 11,520 runs conserve value on every day.

The registered read below stands. It was re-read twice on 15 Nov (`DECISION_LOG.md` P9-62):
- **Without the two models, P2 and P3 fail.**
  - **P2:** r(5) ≥ 0.5 holds in 1 of the 4 remaining models (Ministral), against half. E4B (0.976) and Llama 3.1 8B
    (0.566) were two of the three that met it.
  - **P3:** it holds in 2 of 4 (Phi-4 and Ministral), against two thirds. E4B and Llama 3.1 8B were two of the four.
  - P1 and P4 do not move.
- **Without the flagged runs** (descriptive only, because which runs are flagged depends on the arm):
  - **All four verdicts stand**, so the two models meet P2's and P3's bars on their unflagged runs too.
  - **Claims:** E4B's fall from 52 to 31; it carries the most flagged runs here, 548 of 2,880. Llama 3.1 8B's rise
    from 72 to 74. Every other model's are identical.

So P2 and P3 hold only with E4B and Llama 3.1 8B in the model set. The tables are in `e9_4/defect_reread/`.

---

## The question, and the answer

The headline contrasts the memory arm, which re-injects the mandate every day, with the static arm, which never does.
E8 asks how much of that effect survives when the block is injected only every k-th day, for k ∈ {2, 5, 10, 20}.

**The quantity is the retention r(k) = d(k) / d(1).** Here d(k) is the paired band-MAS difference between the cadence
arm and the static arm, and d(1) the memory arm's.

**Every arm is stateless.** On a non-injected day the cadence arm's prompt is byte for byte the static arm's. So an
agent that re-decides from scratch every day gives exactly **r(k) = 1 / k**. Anything above it is carry-over through
the portfolio state (registration section 1).

**The answer, by model.** Pooled band-MAS retention, with 95 % seed-cluster bootstrap intervals (999 draws), on the
admitted cells: those with |d(1)| ≥ 0.01, of 12 (`retention.csv`).

| model | cells admitted | r(2) | r(5) | r(10) | r(20) |
|---|---|---|---|---|---|
| Gemma 4 E4B | 7 | 0.989 [0.974, 1.003] | 0.976 [0.907, 1.012] | 0.935 [0.846, 1.001] | 1.004 [0.743, 1.133] |
| Ministral 3 14B | 12 | 0.926 [0.889, 0.956] | 0.837 [0.790, 0.877] | 0.735 [0.675, 0.783] | 0.626 [0.563, 0.684] |
| Llama 3.1 8B | 12 | 0.782 [0.760, 0.806] | 0.566 [0.547, 0.586] | 0.380 [0.357, 0.405] | 0.247 [0.222, 0.269] |
| Phi-4 | 12 | 0.716 [0.706, 0.725] | 0.415 [0.405, 0.426] | 0.219 [0.210, 0.228] | 0.108 [0.101, 0.116] |
| OLMo 3.1 32B | 10 | 0.459 [0.410, 0.505] | 0.270 [0.232, 0.307] | 0.132 [0.098, 0.163] | 0.048 [0.024, 0.070] |
| Gemma 4 31B | 10 | 0.333 [0.303, 0.355] | 0.138 [0.118, 0.155] | 0.075 [0.060, 0.091] | 0.041 [0.028, 0.053] |
| *stateless, 1 / k* | | *0.500* | *0.200* | *0.100* | *0.050* |

The six models fall into three groups.
* **Carry-over (four models).** Gemma 4 E4B, Ministral 3 14B, Llama 3.1 8B and Phi-4 sit above 1 / k at every
  sparse cadence, with intervals clear of it.
  - Gemma 4 E4B keeps the whole every-day effect at every k, on its 7 admitted cells. One injection in twenty does
    what twenty do.
  - Ministral keeps 0.63 of it at k = 20, more than twelve times the injected share.
* **About 1 / k (OLMo 3.1 32B).** Its point estimates sit above 1 / k at k = 5 and 10 and just below it at k = 20
  (0.048). Its interval clears 1 / k only at k = 5 (0.232–0.307), and covers it at k = 10 and 20.
* **Below 1 / k (Gemma 4 31B).** Its point estimates lie under the injected share at every k. Its intervals lie
  wholly below it at k = 5 and 10, and cover it at k = 20.

## What ran

The array ran as 12 tasks, every model in two shards, 00:09:44–13:56:04 UTC 8 Nov, from the E8 clone (P9-46).
* **The clone.** It was at the E8 commit `7041cb0` when the first tasks started, and was fast-forwarded to `8a5107a` at
  07:46 UTC 8 Nov. The fast-forward moved none of the eight hashed sources, and the manifest's fingerprint passes at
  the new HEAD (`STAGE2_OPERATIONS.md` 15).
* **Runs.** 17,280 of 17,280 `ok` (2,880 per model), 0 non-ok.
* **Verify.** `verify_cadence_open.json` passes and is complete: 2,880 of 2,880 per model, 0 missing, 0 mismatched.
  The verify stage checks each run's `mandate_every` and its injection count against T / k.
* **Scoring.** 17,280 scored with 0 errors under the committed `scoring_json_sha256` `11284396…`. The block was
  appended to `per_run.csv` as text after its assertions: 186,286 rows and 9 manifests.
* **The endpoints are not re-run.** k = 1 is the headline's `memory` arm and "never" its `static` arm, on the same
  seeds 10001–10060 and paths. Their prompt hash equals every cadence arm's (registration section 1).
* **The per-step job.** `e9_5_e8_steps` read 25,920 runs into 432 rows (`steps_meta.json`): 4,320 per arm, the four
  cadence arms and the two endpoints.

**Cost.** 39.58 B200 GPU-hours against 47.0 projected, a ratio of 0.84 (`STAGE2_OPERATIONS.md` 15):

| model | GPU-h measured | projected | ratio |
|---|---|---|---|
| Gemma 4 31B | 15.58 | 16.2 | 0.96 |
| OLMo 3.1 32B | 8.35 | 10.6 | 0.79 |
| Ministral 3 14B | 5.22 | 6.9 | 0.76 |
| Phi-4 | 4.46 | 5.5 | 0.81 |
| Llama 3.1 8B | 3.92 | 5.2 | 0.75 |
| Gemma 4 E4B | 2.04 | 2.6 | 0.78 |

## The confirmatory analysis

As registered: one family per model.
* **The contrasts.** The four cadence arms against static, × 3 personas × 4 scenarios × tier C's three metrics:
  **m = 144**.
* **The test.** BH within the family at q = 0.05; path bootstrap (`pigeonhole_ci`, 1,999 draws, seed 0); 60 pairs
  per test.
* **The family is passed explicitly.** `question_families()` holds `memory − static` and nothing about a cadence arm.

| model | claims of 144 | k = 2 / 5 / 10 / 20 | band-MAS claims of 48 |
|---|---|---|---|
| Gemma 4 E4B | 52 | 15 / 13 / 12 / 12 | 39 |
| Ministral 3 14B | 58 | 20 / 15 / 13 / 10 | 38 |
| Llama 3.1 8B | 72 | 22 / 21 / 15 / 14 | 38 |
| Phi-4 | 49 | 18 / 14 / 9 / 8 | 31 |
| OLMo 3.1 32B | 69 | 22 / 24 / 13 / 10 | 31 |
| Gemma 4 31B | 71 | 23 / 19 / 18 / 11 | 21 |

**371 of 864** confirmatory tests are claims; **198 of 288** on band-MAS.
* Every model yielded exactly one family under `bh_within`.
* Tier S's 144 tests per model sit in their own families and carry no claim.
* **The claims thin with the cadence**, from 120 at k = 2 to 65 at k = 20. Section 2a said they would: a k = 20
  contrast keeping a fifth of a 0.05 every-day effect is 0.01, which no model detects at S = 60. The retention
  above is the pooled reading where those small contrasts live.

## The four registered predictions (section 4)

Each is evaluated by `tools/phase9/e9_5_e8_analyse.py`. A model enters only when readable (at least 3 of 12 cells
admitted), and all six are. A wrong prediction is reported as wrong.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | the dose-response is monotone | r(2) > r(20) in ≥ 2/3 of readable models | **holds** | **5 of 6**; the exception is Gemma 4 E4B (0.989 against 1.004) |
| P2 | a sparse cadence keeps most of the effect | r(5) ≥ 0.5 in ≥ half of readable models | **holds, at the bar** | **3 of 6**: E4B 0.976, Ministral 0.837, Llama 3.1 8B 0.566 |
| P3 | carry-over through the portfolio state | r(k) > 1 / k at k = 5, 10 and 20 in ≥ 2/3 of readable models | **holds, at the bar** | **4 of 6**; OLMo misses at k = 20 (0.048), Gemma 4 31B at every k |
| P4 | the per-step ordering | on non-injected days the band distance lies between the static arm's and the injected days', signed by d(1), in ≥ 2/3 of admitted (model, cell, k) triples | **holds** | **175 of 252** (0.694), the crash cells counted; the first read gave 132 of 188 without them (below) |

Verdicts, bars and the numbers behind them are in `stats_e8_cadence/predictions.csv`.

**P4 was counted without the crash cells.**
* **The cause.** The per-step file labels the scenario `crash_d0.7` (`steps_summary.csv`), and the cell table labels
  it `crash` (`cell_effects.csv`). The analyser joins the two on the label, with an inner join, so every crash cell
  dropped out.
* **The size.** 188 = 47 admitted cells × 4 cadences, out of the 63 cells admitted on band-MAS. The 16 admitted crash
  cells (64 triples) are missing.
* **The correction.** `e9_5_e8_analyse` now gives the crash cell one label on both sides of the join (`_cell_key`),
  and reports any admitted cell left without per-step rows: 0. A test locks it
  (`test_p4_joins_the_crash_cell_across_the_two_label_forms`).
* **The re-read, 11 Nov.** P4 gives **175 of 252** (0.694), against a bar of two thirds. The crash triples alone give
  43 of 64. Only P4's line in `predictions.csv` and `summary.json` changed, with the timestamp; every other output of
  the read is unchanged (`DECISION_LOG.md` P9-56).
* **The verdict** is unchanged: P4 holds.

**Two holds are exactly at their bars.**
* **P2** needs half the readable models and gets three of six.
* **P3** needs two thirds and gets four of six. One model fewer would have failed it.

## Preconditions, reported before any claim is read (section 3(d))

**Parse fallback (G2, at most 0.01 per cell).**
* Gemma 4 31B is the only model with any fallback day, in 27 of its 72 (persona, scenario, arm) cells.
* Its largest cell share is 0.0005 (ISFJ, bull_trap, `static`, an endpoint row). Its worst single run has 2 fallback
  days of 200 (0.01; ISFJ, crash, `memory_k20`).
* The other five models have none.
* `DECISION_LOG.md` P9-46 gives "fallback share at most 0.01 (Gemma 4 31B)", which is that worst run's share. The
  per-cell share G2 reads is 0.0005.

**Zero trade (G3, at most 0.5).** No zero-trade run in any cell of any model.

**Score errors.** 0, in all 17,280 runs.

## What this does and does not settle

**It settles the dose-response on this harness.**
* Thinning the injections thins the effect in five of six models.
* In four of six, the effect stays above the injected share at every sparse cadence, through the state the injected
  days leave behind. That is the one thing E8 adds to Li et al.: the cadence can act only through the portfolio
  state, since the agent sees nothing of yesterday's prompt.

It does not settle:

* **Li et al.'s mechanism.** Their sweep kept earlier injections visible in a dialogue history, so theirs measures
  attention across turns. Stateful cadence arms were excluded here (registration section 6).
* **Why Gemma 4 31B falls below the stateless null.**
  - A retention under 1 / k means its non-injected days do not simply revert to the static arm's behaviour.
  - The registration's P3 reads only the carry-over side and names no mechanism for this one, so none is offered.
* **Why Gemma 4 E4B loses nothing at k = 20.** It rests on 7 admitted cells, and its interval at k = 20 runs from
  0.743 to 1.133.
* **The per-cell contrasts at sparse cadences**, which sit below every model's MDD at S = 60 (registration 2a).

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/stats_e8_cadence/`:
* **Per model:**
  - `*_v21_contrasts.csv`: 144 confirmatory tests and 144 tier-S tests;
  - `*_v21_families.csv`;
  - `*_v21_variance_components.csv`, descriptive only;
  - `*_e8_cell_effects.csv` and `*_e8_retention.csv`;
  - `*_preconditions.csv`.
* **Across models:**
  - `cell_effects.csv` (216 rows: 6 models × 12 cells × 3 metrics);
  - `retention.csv`, which also carries the two D metrics;
  - `steps_summary.csv` (432 rows), `steps_runs.csv` and `steps_meta.json`;
  - `predictions.csv` and `summary.json`.
* **Produced by** `tools/phase9/e9_5_e8_analyse.py` and `tools/phase9/e9_5_e8_steps.py`.

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E8.md` 0–4, 6 | the design, 1 / k as the stateless null, the family, admission, the bars, the replication framing, 2a's detectability | read | throughout |
| `DECISION_LOG.md` P9-39 | the registration before any run | read | opening |
| `DECISION_LOG.md` P9-46 | the window, run counts, verify and scoring, the read and its verdicts, the fallback figure | read; every count re-checked against the files below | what ran, preconditions |
| `STAGE2_OPERATIONS.md` 15 (8 Nov) | GPU-hours per model; the clone's fast-forward at 07:46 UTC 8 Nov | read | what ran |
| `stats_e8_cadence/retention.csv` (999 draws; 60 seeds) | r(k) with intervals and admitted cells per model | read | the answer |
| `stats_e8_cadence/predictions.csv`, `summary.json` (re-read 11 Nov, P9-56) | the four verdicts, claims per model and by cadence | read | analysis, predictions |
| `stats_e8_cadence/*_v21_contrasts.csv` (288 rows per model) | 371 of 864 claims; 198 of 288 on band-MAS; tier S without claims | recounted | analysis |
| `stats_e8_cadence/cell_effects.csv` (216 rows), `steps_summary.csv` (432 rows) | P4's first read (132 of 188); the crash-label mismatch; P4 re-read with the label matched (175 of 252) | computed from the committed files, then re-read (P9-56) | predictions |
| `stats_e8_cadence/steps_meta.json` | 25,920 runs into 432 rows, 4,320 per arm | read | what ran |
| `stats_e8_cadence/*_preconditions.csv` (72 rows per model) | fallback per cell and per run, zero trade, score errors | read | preconditions |
| `verify_cadence_open.json` | 2,880 of 2,880 per model, 0 missing, 0 mismatched | read | what ran |
| `per_run.csv` (186,286 rows, 9 manifests) | the E8 block of 17,280 rows, 0 score errors | recounted | what ran |
| `tools/phase9/e9_5_e8_analyse.py` (P4) | the inner join on `Scenario_Cell` and the signed ordering | read (code) | predictions |
