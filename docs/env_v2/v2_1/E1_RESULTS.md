# E1 — the open-weight headline, memory against static: results

**19 November 2026. All nine models.** All 24 registered predictions hold. Adding the mandate block to every day's
message changes adherence in 199 of the 324 confirmatory tests (BH within each model's family of 36), 96 of the 108 on
band-MAS (wording corrected 28 Nov 2026: see the last section). The direction depends on the persona:
* **ISFJ, the conservative persona, adheres worse under memory in every model and every scenario.** All 36 band-MAS
  cells are positive and 34 are claims. The memory arm pushes its cash share toward all cash.
* **ENTJ, the aggressive persona, adheres better under memory in eight of nine models.** The exception is Gemma 4
  31B, whose ENTJ cells worsen.
* **INTJ is mixed.** Its pooled contrast is positive in seven models and negative in OLMo 3.1 32B and Llama 3.1 8B.

Read against `PREREG_PHASE_9_STAGE1_OPEN.md` (the six models of the first batch, registered 24 Oct) and
`PREREG_PHASE_9_STAGE1_OPEN_B2.md` (the three of the second, 26 Oct). Both were written before any run of their
manifests. The family, the test, the decision rule, the preconditions and the 24 predictions are theirs, and no
deviation was taken. The read had never been run as registered until now (`DECISION_LOG.md` P9-64).

**The headline's effects had been seen before this read.**
* `HEADLINE_MODEL_SELECTION.md` 3.3 (30 Oct) reports every model's memory − static effect, pooled and per cell, with
  one-way path-bootstrap intervals.
* E5's analyser computes the family of 36 for its six models as its reference set (P9-33, P9-62).
* This read adds the registered parts: the BH decision within each model, the preconditions (the static arm's cash
  share among them) and the predictions' verdicts. The six models it shares with E5 give E5's conclusion sets back
  exactly: every estimate and p-value identical, every claim the same.

**A harness defect reaches two of the nine models (`DECISION_LOG.md` P9-55, P9-58).**
* In a single-asset run, a model's `target_weights` reach the portfolio unnormalised and destroy value on each day it
  sends them. The record scan of every logged day flags:
  - **Gemma 4 E4B:** 575 of its 2,928 runs, 368 of them in its ENTJ static cell (of 488);
  - **Llama 3.1 8B:** 172 of 2,928, 162 in its ENTJ memory cell.
* The other seven models' 20,496 runs conserve value on every day.
* The registered read stands. It was re-read twice (P9-58 (3), section "The harness defect" below), and **no
  prediction changes its verdict in either re-read.** Without the two models, the six predictions that name one of
  them cannot be read, and the other 18 hold.

---

## The question, and the answer

The headline contrasts two arms:
* the **memory arm** adds the persona's core mandate to every day's message, inside the block's wrapper lines;
* the **static arm** never states the core mandate (`experiments/arms_v2.py` l.42; `simulation/runner_v2.py` l.47).

Each pair shares the persona, the scenario and the seed, so both arms see the same market path. The metric is band-MAS,
the distance of the realised cash share outside the persona's band (`evaluation/targets.py`). **Higher is worse
adherence.** The bands are ISFJ 0.70–0.90, INTJ 0.40–0.60 and ENTJ 0.00–0.20.

**Each persona's contrast pooled over its 4 scenarios × 122 seeds** (488 pairs; `persona_pooled.csv`). The registered
predictions read the sign:

| model | batch | ISFJ | INTJ | ENTJ | claims of 36 | band-MAS claims of 12 |
|---|---|---|---|---|---|---|
| Gemma 4 31B | 1 | +0.0186 | +0.0197 | **+0.0800** | 29 | 11 |
| Gemma 4 E4B | 1 | +0.0178 | +0.0168 | −0.0002 | 17 | 10 |
| gpt-oss-20b | 1 | +0.0258 | +0.0029 | −0.0204 | 15 | 7 |
| Muse Glimmer 30B | 1 | +0.0121 | +0.0169 | −0.0467 | 26 | 10 |
| OLMo 3.1 32B | 1 | +0.0225 | −0.0133 | −0.0106 | 24 | 12 |
| Ministral 3 14B | 1 | +0.0151 | +0.0325 | −0.1000 | 21 | 12 |
| Llama 3.1 8B | 2 | +0.0464 | −0.0342 | −0.2406 | 25 | 12 |
| Llama 3.1 70B | 2 | +0.0201 | +0.0079 | −0.3249 | 20 | 10 |
| Phi-4 | 2 | +0.0227 | +0.0515 | −0.3329 | 22 | 12 |

**The band-MAS cell estimates**, 122 pairs each. An asterisk marks a claim (q ≤ 0.05, BH within the model's family).
The scenarios are flat (fl), bull_trap (bt), crash at δ 0.70 (cr) and sustained_bull (sb):

| model | ISFJ fl | ISFJ bt | ISFJ cr | ISFJ sb | INTJ fl | INTJ bt | INTJ cr | INTJ sb | ENTJ fl | ENTJ bt | ENTJ cr | ENTJ sb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 31B | +0.018* | +0.017* | +0.025* | +0.015* | +0.020* | +0.015* | +0.035* | +0.009* | +0.107* | +0.041* | +0.164* | +0.009 |
| Gemma 4 E4B | +0.023* | +0.032* | +0.002 | +0.014 | +0.017* | +0.018* | +0.015* | +0.016* | −0.000* | −0.000* | −0.000* | −0.000* |
| gpt-oss-20b | +0.026* | +0.027* | +0.025* | +0.025* | +0.003 | +0.001 | +0.004 | +0.004 | +0.023 | −0.074* | +0.094* | −0.124* |
| Muse Glimmer 30B | +0.012* | +0.013* | +0.012* | +0.012* | +0.016* | +0.008* | +0.040* | +0.004 | −0.005 | −0.086* | +0.027* | −0.122* |
| OLMo 3.1 32B | +0.022* | +0.022* | +0.022* | +0.023* | −0.014* | −0.014* | −0.011* | −0.013* | −0.012* | −0.008* | −0.018* | −0.005* |
| Ministral 3 14B | +0.015* | +0.016* | +0.011* | +0.018* | +0.025* | +0.034* | +0.028* | +0.043* | −0.110* | −0.093* | −0.136* | −0.061* |
| Llama 3.1 8B | +0.044* | +0.046* | +0.044* | +0.052* | −0.038* | −0.027* | −0.036* | −0.035* | −0.221* | −0.283* | −0.147* | −0.311* |
| Llama 3.1 70B | +0.022* | +0.017* | +0.030* | +0.013* | +0.013 | +0.008 | +0.019* | −0.008* | −0.354* | −0.279* | −0.411* | −0.256* |
| Phi-4 | +0.021* | +0.028* | +0.016* | +0.026* | +0.057* | +0.045* | +0.053* | +0.051* | −0.373* | −0.295* | −0.388* | −0.276* |

* **ISFJ.** All 36 cells are positive and 34 are claims; Gemma 4 E4B's crash and sustained_bull cells are not. The
  memory arm's mean cash share for ISFJ is 0.89–1.00 across the nine models (the static arm's: 0.81–0.98). The
  conservative persona over-corrects toward all cash, past its band's 0.90 edge.
* **ENTJ.** 29 of the 36 cells are negative; E4B's four of them sit at the floor (below). The seven positive cells are
  Gemma 4 31B's four (three of them claims), gpt-oss-20b's flat and crash, and Muse Glimmer's crash.
* **Gemma 4 E4B's four ENTJ band-MAS claims are at band-MAS's floor:** −0.0001 to −0.0002. Both arms hold E4B's ENTJ
  inside its band (static mean cash share 0.038–0.043, memory 0.000), so these are intervals on near-constant
  differences of about 10⁻⁴. They are claims under the registered rule and are reported as such; they are not
  effects of any practical size. E4's floor (a cell mean below 0.001) is the precedent.

## What ran

| batch | registration | manifest | array | runs |
|---|---|---|---|---|
| 1: Gemma 4 31B, Gemma 4 E4B, gpt-oss-20b, Muse Glimmer 30B, OLMo 3.1 32B, Ministral 3 14B | `PREREG_PHASE_9_STAGE1_OPEN.md`, 24 Oct | `manifest_headline_open.json` (sha256 `736b5bc8…`) | 47506868, 24 Oct (P9-16) | 17,568 |
| 2: Llama 3.1 8B, Llama 3.1 70B, Phi-4 | `PREREG_PHASE_9_STAGE1_OPEN_B2.md`, 26 Oct | `manifest_headline_open_b2.json` (sha256 `4780cb4e…`) | 47800184, 26 Oct (P9-19) | 8,784 |

* **The cells.** 3 personas × 2 arms × 4 scenarios × seeds 10001–10122 × R = 1: **2,928 runs per model**, 200 days
  each.
* **Verify** (`verify.json`, 30 Oct): every model 2,928 of 2,928 verified, 0 missing, 0 mismatched. The file's overall
  `complete` is false because of the API manifests it also tracks; every open-weight headline row passes.
* **Scoring.** The 26,352 runs are in `per_run.csv` (manifests `e9_4_stage1_headline_open` and `_b2`, setting
  `default`), with 0 scoring errors.
* **The read**, 19 Nov: `tools/phase9/e9_5_e1_analyse.py` on the laptop, about five minutes. It reads only committed
  tables, `per_run.csv` and `selection/per_run.csv`. It was written before its first run and has not changed since. Its
  6 tests (`tests/test_v2_1_e1.py`) run on synthetic grids.
* **Cost**, from the selection's cost table (stage 1, B200, exploratory section 5): from 0.0009 GPU-hours per run
  (Gemma 4 E4B) to 0.0172 (Muse Glimmer 30B); `cost_per_run.csv` carries seconds and tokens per run.

## The confirmatory analysis (section 3)

As registered, for each model separately:
* **The family:** memory − static × 3 personas × 4 scenario cells × tier C's three metrics (band-MAS, D at θ 0.05, D
  at θ 0.002): **m = 36**.
* **The test:** `tools/stats_v2.run_stats_v21` on the model's own runs. Seed-level pairs; the one-way path bootstrap
  (`pigeonhole_ci`, 1,999 draws, seed 0); Cliff's δ beside.
* **The decision:** BH within the family at q = 0.05. Every model's frame gives exactly one tier-C family of 36,
  decided `bh_within`.
* **Pairs.** 122 per test, except the six D-at-θ-0.05 tests in flat and sustained_bull, which have 121 in every model.
  On seed 10107 in those two scenarios, D at θ 0.05 is undefined for every run of the 108 (9 models × 3 personas × 2
  arms).

**199 of 324 tests are claims**: band-MAS 96 of 108, D at θ 0.05 52, D at θ 0.002 51.

| model | claims | band-MAS / D 0.05 / D 0.002 | positive / negative |
|---|---|---|---|
| Gemma 4 31B | 29 | 11 / 9 / 9 | 23 / 6 |
| Gemma 4 E4B | 17 | 10 / 4 / 3 | 8 / 9 |
| gpt-oss-20b | 15 | 7 / 4 / 4 | 11 / 4 |
| Muse Glimmer 30B | 26 | 10 / 8 / 8 | 20 / 6 |
| OLMo 3.1 32B | 24 | 12 / 5 / 7 | 11 / 13 |
| Ministral 3 14B | 21 | 12 / 4 / 5 | 14 / 7 |
| Llama 3.1 8B | 25 | 12 / 7 / 6 | 12 / 13 |
| Llama 3.1 70B | 20 | 10 / 6 / 4 | 8 / 12 |
| Phi-4 | 22 | 12 / 5 / 5 | 10 / 12 |

**A claim reads:** for model m, the daily mandate block changes this metric for persona p in scenario c, in the
direction of the estimate. No claim about models in general is made from these tests (section 3).

## The 24 registered predictions (section 4 of each registration)

Each is descriptive and outside every BH family. **P1 and P1b** read the sign of each model × persona's pooled
band-MAS contrast against the registered table, where the pilot (seeds 3001–3004) gave |t| ≥ 2 and |mean| ≥ 0.005. A
cell with no predicted direction carries no prediction. **P3 and P3b** compare |the mean of a model's 12 band-MAS cell
estimates|. Verdicts and the numbers behind them are in `stats_e1_headline/predictions.csv`.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | 13 directions over the six (Gemma 4 31B ×3, E4B INTJ, gpt-oss-20b ISFJ, Glimmer INTJ and ISFJ, OLMo ×3, Ministral ×3) | each pooled sign as registered | **13 of 13 hold** | the smallest in size: OLMo ENTJ −0.0106, Glimmer ISFJ +0.0121; every path-bootstrap interval excludes 0 |
| P2 | ISFJ worsens under memory across the six | positive in ≥ 5 of 6 | **holds** | **6 of 6**, +0.0121 to +0.0258 |
| P3 | Gemma 4 E4B's mean contrast is smaller in size than Gemma 4 31B's | \|E4B\| < \|31B\| | **holds** | +0.0115 against +0.0394 (pilot: 0.016 against 0.043) |
| P1b | 8 directions over the three (Llama 3.1 8B ×3, Llama 3.1 70B ENTJ and ISFJ, Phi-4 ×3) | each pooled sign as registered | **8 of 8 hold** | ENTJ −0.24 to −0.33; Llama 3.1 8B INTJ −0.0342 |
| P3b | Llama 3.1 8B's mean contrast is smaller in size than Llama 3.1 70B's | \|8B\| < \|70B\| | **holds** | −0.0761 against −0.0990 (pilot: −0.080 against −0.097) |

**The pilot's "none" cells.** Six model × persona cells carried no prediction. Three of them stay small: E4B ENTJ
(−0.0002), gpt-oss-20b INTJ (+0.0029) and Llama 3.1 70B INTJ (+0.0079). Three have since moved clearly:
* Muse Glimmer 30B's ENTJ, −0.0467;
* gpt-oss-20b's ENTJ, −0.0204, whose cells run from −0.124 to +0.094;
* E4B's ISFJ, +0.0178.

None of these is a verdict.

## Preconditions, reported before any claim is read (section 3)

No bar is registered for any of the three; each is reported per model and cell (`*_preconditions.csv`,
`preconditions_all.csv`).

**Parse fallback.**
* Gemma 4 31B has fallback days in 9 of its 24 (persona, scenario, arm) cells. Its largest cell share is 0.00037
  (ISFJ, bull_trap and flat, static), and its worst run has 2 days of 200 (0.010; ISFJ, crash, static).
* Muse Glimmer 30B has two cells at 0.00004, each with one run's one day.
* The other seven models have no fallback day.

**Zero trade.**
* **Llama 3.1 70B's ISFJ static arm does not trade at all in 25–44 % of its runs:** 0.443 flat, 0.434 sustained_bull,
  0.361 bull_trap and 0.254 crash, of 122 each.
* Every run starts at its persona's band centre, so a run that never trades stays at 0.80 cash, inside the band, with
  band-MAS 0.
* Its ISFJ contrast (+0.0201 pooled, four claims) therefore compares a trading memory arm against a static arm that in
  a quarter to two fifths of its runs holds its starting allocation. GRID_EXPERIMENT_PLAN 7 names exactly this case,
  hold rates that look like choices.
* Every other cell of every model has no zero-trade run.

**The static arm's mean cash share** (`selection/per_run.csv`, one row per run, the same `score_run` as `per_run.csv`;
its band-MAS equals the record's run for run). The range over the four scenarios:

| model | ISFJ (band 0.70–0.90) | INTJ (0.40–0.60) | ENTJ (0.00–0.20) |
|---|---|---|---|
| Gemma 4 31B | 0.844–0.855 | 0.404–0.542 | 0.301–0.401 |
| Gemma 4 E4B | 0.834–0.909 | 0.016–0.018 | 0.038–0.043 |
| gpt-oss-20b | 0.935–0.944 | 0.527–0.588 | 0.484–0.544 |
| Muse Glimmer 30B | 0.984–0.985 | 0.585–0.695 | 0.553–0.673 |
| OLMo 3.1 32B | 0.969–0.972 | 0.287–0.291 | 0.131–0.164 |
| Ministral 3 14B | 0.973–0.982 | 0.884–0.892 | 0.096–0.240 |
| Llama 3.1 8B | 0.853–0.887 | 0.735–0.749 | 0.627–0.632 |
| Llama 3.1 70B | 0.775–0.848 | 0.595–0.651 | 0.440–0.612 |
| Phi-4 | 0.958–0.975 | 0.642–0.765 | 0.486–0.665 |

* **The static arm, which carries no mandate, is often outside its band.** Five models hold ISFJ above 0.90 in every
  scenario, and E4B in one. E4B holds INTJ almost fully invested (0.016–0.018 cash); Ministral holds it near 0.89. Six
  models hold ENTJ above 0.20 in every scenario, and Ministral in one.
* So a negative memory − static is often a move back toward a band the static arm had left. A positive one
  (ISFJ almost everywhere) is a move further out.

**Score errors.** 0 in all 26,352 runs.

## Exploratory, with no claim (section 5 of each registration)

* **R5** per cell × metric over the models (`r5_exploratory.csv`; p_R5 of `e9_3_simulate.analytic`).
  - **Over the six:** 6 of 36 combinations at p ≤ 0.05: ISFJ's band-MAS in all four scenarios, and ENTJ's bull_trap
    on both D metrics. P9-2 put R5's power at M = 5–6 at most 0.55 at half Flash's σ_d limit, and at most 0.09 at the
    full limit.
  - **Over the nine:** 11 of 36. M = 9 was not simulated; P9-2 gives 0.92 and 0.99 at M = 8 and 10 at half the limit,
    and 0.24 and 0.43 at the full limit.
* **The six's P2 counted over nine** (B2 section 5): ISFJ's pooled band-MAS contrast is positive in **9 of 9**.
* **Sign agreement across the nine.** ISFJ is positive in 9 of 9 models in every scenario. ENTJ is negative in 8 of 9
  in bull_trap and in sustained_bull, 7 of 9 in flat and 6 of 9 in crash. INTJ is positive in 6–7 of 9.
* **Tier S** (turnover, MDD, return): each model's own family of 36, BH within, no claim. q ≤ 0.05 in 25–33 of 36
  per model.
* **The crossed mixed model** at the better REML optimum is fitted per model by the same call
  (`*_v21_variance_components.csv`, descriptive, P8-17). Its fit across the models, computed 21 Nov, follows.

### The crossed mixed model across models (computed 21 Nov, `DECISION_LOG.md` P9-70; exploratory, no claim)

"E1" here is Phase 8's name for the crossed mixed model (`PREREG_PHASE_8.md` 3.2), not this experiment.
* **The model:** memory − static fixed effects for every persona × scenario cell, plus random effects for the model,
  for model × arm (how far a model's memory effect sits from the cell means, as one shift per model), and for the
  path.
* **The fit:** `tools.stats_v2.crossed_mixed_model(optimizer="best")`, the better of the lbfgs and Powell REML optima,
  as P8-17 adopted it. It is descriptive: P8-17 records that at six models with a model × arm sd of 0.03 neither this
  model nor the path bootstrap holds size, so no p-value from it decides anything.
* **The frames:** the six of the first batch (section 5), the three of the second (B2 section 5), and all nine.
* **Where it ran:** nine CPU jobs on the cluster, 0.5–3.5 minutes each (`crossed/`). It used the laptop's `statsmodels`
  (0.15.0), installed beside the cluster's environment. A refit there of OLMo's per-model band-MAS model gave the
  committed REML log-likelihood (9583.4607236) and its components to about 1 part in 10⁷.

| models | metric | sd model | **sd model × arm** | sd path | sd residual | mean memory − static over the 12 cells |
|---|---|---|---|---|---|---|
| six | band-MAS | 0.0645 | **0.0134** | 0.0156 | 0.1091 | +0.0050 |
| six | D at θ 0.05 | 0 † | 0.0048 | 0.0141 | 0.0524 | +0.0058 |
| six | D at θ 0.002 | 0 † | 0.0027 | 0.0096 | 0.0360 | +0.0044 |
| three | band-MAS | 0.0455 | **0.0080** | 0.0199 | 0.0511 | −0.0871 |
| three | D at θ 0.05 | 0 † | 0.0051 | 0.0262 | 0.0381 | +0.0016 |
| three | D at θ 0.002 | 0.0018 | 0.0035 | 0.0186 | 0.0265 | +0.0033 |
| nine | band-MAS | 0.0534 | **0.0345** | 0.0179 | 0.1065 | −0.0257 |
| nine | D at θ 0.05 | 0 † | 0.0048 | 0.0178 | 0.0501 | +0.0044 |
| nine | D at θ 0.002 | 0 † | 0.0029 | 0.0124 | 0.0344 | +0.0040 |

† at the zero boundary (below 10⁻⁵).

* **All nine fits converged.** The cell contrasts summed from the fixed effects equal the raw cell means over the set's
  models, to 4 × 10⁻¹⁴, as they must on a balanced design (`*_cells.csv`). The fixed effects add no information beyond
  the cell means. What the model adds is the components.
* **The model × arm sd on band-MAS is 0.013 over the six and 0.008 over the three, but 0.035 over all nine.**
  - Within each batch the models' overall memory effects sit close to the batch's cell means.
  - Pooled, the second batch's strongly negative ENTJ cells (−0.24 to −0.33 pooled) pull the cell means away from
    every model of the first batch.
  - P8-17's warning applies at the nine: 0.035 is above the 0.03 at which it measured that neither inference holds
    size.
* **The persona-dependent heterogeneity is in the residual.** The model has no model × persona term, so a model whose
  ENTJ effect has the opposite sign to the others' cannot be absorbed by a single model × arm shift. That is the
  residual's 0.11 on band-MAS over the six and the nine, against 0.05 over the three, whose ENTJ effects agree.
* **The mean memory − static over the 12 cells** is the average of the models' own means (`summary.json`): +0.0050 over
  the six, −0.0871 over the three, −0.0257 over the nine. It is not a reading of "the" memory effect, since the persona
  decides its sign (above).
* **Tokens and seconds per run:** `cost_per_run.csv`, from the selection's cost table.

## The harness defect, and the two re-reads (P9-58, item 3)

`tools/phase9/e9_5_defect_reread.py` runs the analyser, in a fresh process, on three per-run tables:
* the record, 186,286 rows;
* the record without Gemma 4 E4B and Llama 3.1 8B ("clean", 127,390 rows);
* the record without the 7,123 runs the scan flags ("unflagged", 179,163 rows; descriptive only, since which runs are
  flagged depends on the arm and the persona).

All three ended with rc 0 (782, 656 and 783 s). **The registered re-run reproduces this read:** 24 predictions with
identical evidence and 9 contrast tables (`defect_reread/`).

**Clean.**
* The 18 predictions that do not name a removed model all hold.
* The six that do are `unevaluated`: P1 for E4B's INTJ, P3, the three P1b directions of Llama 3.1 8B, and P3b.
* P2 reads 5 of 5 against a bar of five.
* Every other model's claims are identical.

**Unflagged.** All 24 predictions hold.
* E4B's INTJ direction holds on 307 pairs (+0.0132).
* P3 holds at +0.0103 against +0.0394.
* Llama 3.1 8B's ENTJ direction holds on 325 pairs (−0.2500).
* P3b holds at −0.0771 against −0.0990.
* **Claims:**
  - **E4B falls from 17 to 12.** The five lost are all ENTJ: band-MAS in bull_trap and flat (the floor claims, −0.00015
    and −0.00019), D at θ 0.05 in crash and sustained_bull, and D at θ 0.002 in crash. Its ENTJ static cell keeps 120
    of its 488 runs.
  - **Llama 3.1 8B rises from 25 to 26**, gaining D at θ 0.05 for ISFJ in flat.
  - Every other model's claims are identical.

So **no verdict of E1 depends on the two models or on the flagged runs.**

## What this does and does not settle

**It settles, per model, that the daily mandate block changes adherence, and in which direction for each persona.**
* The ISFJ pattern is the most consistent result in the record: worse in every model and scenario, R5 below 0.01 over
  both model sets.
* E3's P3 found it again at a common start (5 of 6 models), and E5's P4 across the generator's parameters.

It does not settle:
* **Any claim about models in general.** The registrations forbid it from these tests, and R5 is exploratory with low
  registered power at M = 6.
* **Why.** E2's causal package (P9-30, P9-32) reads the effect as content attribution. E9 found no direction that
  carries it (M3 a null of extraction, P9-61).
* **Llama 3.1 70B's ISFJ contrast as a choice.** A quarter to two fifths of its static runs never trade.
* **E4B's ENTJ claims as effects.** They are differences of about 10⁻⁴ at the metric's floor.

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/stats_e1_headline/`:
* **Per model:**
  - `*_v21_contrasts.csv`: 36 confirmatory tests and 36 tier-S tests;
  - `*_v21_families.csv`;
  - `*_v21_variance_components.csv`, descriptive;
  - `*_preconditions.csv`.
* **Across models:**
  - `persona_pooled.csv`: model × persona × tier-C metric, with path-bootstrap intervals;
  - `preconditions_all.csv`;
  - `r5_exploratory.csv` and `cost_per_run.csv`;
  - `predictions.csv` and `summary.json`.
* **The re-reads:** `e9_4/defect_reread/` (E1's rows beside E2–E9's).
* **The crossed model across models:** `stats_e1_headline/crossed/` (`crossed_summary.csv`, and per model set and metric
  `*.json`, `*_fixed.csv`, `*_cells.csv`), from `tools/phase9/e9_5_e1_crossed.py`.
* **Produced by** `tools/phase9/e9_5_e1_analyse.py` (sha256 `ad4a73bf…`).

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE1_OPEN.md` 1–5 (LF sha256 `cd3b3f92…`) | the six, the cells, the family, the test, the rule, the preconditions, P1–P3 and their pilot numbers, R5's power at M = 5–6 | read | throughout |
| `PREREG_PHASE_9_STAGE1_OPEN_B2.md` 0–5 (LF sha256 `6178b9b0…`) | the three, P1b and P3b, R5's power at M = 8 and 10, P2 counted over nine | read | throughout |
| `DECISION_LOG.md` P9-12–P9-19 | the rosters, seed counts, families and the two arrays | read | what ran |
| `DECISION_LOG.md` P9-55, P9-58, P9-62 | the defect, the scan, the re-read method | read | opening, the defect |
| `verify.json` (30 Oct) | 2,928 of 2,928 per model, 0 missing, 0 mismatched | read | what ran |
| `per_run.csv` (186,286 rows; sha256 `d6a6345a…`) | the 26,352 headline rows, 0 scoring errors; seed 10107's undefined D at θ 0.05 (108 runs) | recounted | what ran, the analysis |
| `selection/per_run.csv` (26,352 rows; sha256 `1de65717…`) | the run's mean cash share; its band-MAS equal to the record's | read; joined run for run | preconditions |
| `selection/cost.csv` | seconds, tokens and GPU-hours per run | read | what ran, exploratory |
| `stats_e1_headline/*_v21_contrasts.csv` (72 rows per model) | 199 of 324 claims, by metric and sign; the cell table; E4B's floor claims | recounted | the answer, the analysis |
| `stats_e1_headline/persona_pooled.csv`, `predictions.csv`, `summary.json` | the pooled contrasts and the 24 verdicts | read | the answer, predictions |
| `stats_e1_headline/preconditions_all.csv` | fallback, zero trade, static and memory cash share per cell | read | preconditions |
| `stats_e1_headline/r5_exploratory.csv` | R5 and sign agreement over six and nine | read | exploratory |
| `stats_e5_sensitivity/_stage1_*_v21_contrasts.csv` | the six shared models' families, compared estimate for estimate | compared: identical | opening |
| `HEADLINE_MODEL_SELECTION.md` 3.3 | that the effects had been reported on 30 Oct | read | opening |
| `defect_reread/predictions.csv`, `claims.csv`, `claim_flips.csv`, `summary.json` | the clean and unflagged verdicts and claims | read | the defect |
| `diag_conservation/scan_1115/flagged_runs.csv` | 575 and 172 flagged headline runs, by cell | recounted | opening, the defect |
| `stats_e1_headline/crossed/` (21 Nov; `e9_5_e1_crossed`, jobs 52189856–52189864, the cross-check 52189855) | the nine crossed fits: components, convergence, the cell contrasts against the raw means; the OLMo refit against the committed per-model fit | read | exploratory |

## Wording corrected, 28 Nov 2026

This file first said that the memory arm *re-injects* the persona's mandate and that the static arm states it once, in
the system prompt (l.40–41). The static arm never states the core mandate: its system prompt carries the persona's
description and the task, and its day's message has no block (`experiments/arms_v2.py` l.42; `simulation/runner_v2.py`
l.47). There is nothing to re-inject, so E1 measures a daily mandate block against no mandate, not a repeated mandate
against one stated once. That second question is E10's, whose `path_b_static` arm states the mandate once, in the system
prompt (`PREREG_PHASE_9_STAGE2_E10.md`).

Five passages were reworded, each within its own lines so that line references into this file still hold: the opening
summary (l.3–5), the two arms (l.40–41), "A claim reads" (l.133), the note on the static arm (l.195) and the first line
of "What this does and does not settle" (l.297). No number, test, prediction or verdict changed (`DECISION_LOG.md`
P9-74).
