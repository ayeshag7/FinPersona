# Pre-registration — Phase 9, stage 2, E6: context length and the decay thesis (does the mandate's hold on behaviour weaken with the context between it and the generation point)

**DRAFT, 11 Nov 2026, for the team and Lingfei Qian. NOT REGISTERED.**
* No sha256 of this file is recorded in `DECISION_LOG.md`.
* No manifest exists, and no run has been made under it.
* It is written from the E6 pilot's files in `docs/env_v2/generated/v2_1/e9_4/context_pilot/`, read on 9 Nov
  (`DECISION_LOG.md` P9-47), as the pilot's registration requires (`PREREG_PHASE_9_STAGE2_E6_PILOT.md` 3e and 7,
  step 8).
* It becomes a registration only when three things have happened, all before any run of the manifest exists:
  section 9's decisions are taken, this DRAFT line is replaced, and a registration row records this file's sha256 and
  the manifest's.
* Where it changes `PREREG_PHASE_9.md` 4.1–4.2, the E6 row of `GRID_EXPERIMENT_PLAN.md` 3 or the pilot's design,
  section 0 names the change. Everything those documents fix that section 0 does not name stands.

**What had been seen when this draft was written.**
* Seen: the pilot's run counts, costs, gates and σ_d limits, and its two predictions (P1 holds, P2 fails).
* Not seen: any effect mean, any sign of a contrast, any arm comparison. The `mean` columns of `sigma.csv` and
  `contrasts.csv` and the band-MAS values of `per_run_context_pilot.csv` were not read.
* So section 6's predictions are stated blind to the pilot's effects.

**E6 is not funded.**
* The allocation of 6 Nov covers E7, the pilot, E8 and E9, and excludes E6 (`STAGE2_OPERATIONS.md` 1). It is about
  400 B200 GPU-hours over two weeks.
* That allocation is spent (section 3.4).
* Every option in section 3 needs a new allocation, confirmed with Lingfei before any run.

**The team's proposal, 11 Nov 2026: all four models at S = 20.**
* 20 seeds per cell on Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B and Llama 3.1 8B: **426 GPU-hours, 7,680 runs**,
  a floor of 4.4 days on four B200s (section 3.2). The team judged it the most defensible of the options.
* At S = 20 no model is covered at Δ = 0.05. Each model's MDD is registered in advance, as E2 did (section 5(f)).
* It needs Lingfei's confirmation and the new allocation (J1). The two decisions it raised were taken as recommended
  on 11 Nov:
  - OLMo's copies requirement is judged per arm, so its static arm stays readable (J8 (a));
  - a run with more than half its days on parse fallback is counted as collapsed, reported, and dropped from the
    contrasts that need it, and G2 is judged on the other runs (J9 (b)).
* The team took J4–J7 as recommended the same day. Section 9 has each decision with the options it was taken among.
* **J10 is open.** A harness defect found the same day (P9-55) can destroy value in a single-asset run when a model
  sends `target_weights`. Whether E6 runs on the current harness or on a fixed one waits on the scan of the record.

---

## 0. What this file changes

| Item | Pilot / plan | Here (proposed) | Why |
|---|---|---|---|
| Seeds | 5001–5008, disjoint from E6 (pilot J3) | **10001 … 10000 + S** | the stage-1 headline's stateless `static` and `memory` runs exist on 10001–10122 for all four models: a free level 0 on the same paths, which is how E8 took its endpoints (J5) |
| Seed count | the plan's E6 row: "to be sized" | **S = 20 on all four models, the team's proposal of 11 Nov**, every model's MDD registered in advance (J1–J3, section 5(f)) | the registered rule gives 513 seeds per cell, about 10,900 GPU-hours (section 3.1); P9-1 has the choice recorded with the options it was made among (section 3.2) |
| Served length | 65,536 everywhere (pilot J2); 73,728 for runs that overflow it where the window allows (pilot deviation 1) | **73,728 at every level for Gemma 4 E4B, Ministral 3 14B and Llama 3.1 8B; OLMo 3.1 32B at its native 65,536** | deviation 1's reason, applied from the start: at 65,536 the pilot lost Ministral's 192 full-level runs to overflow and re-ran them (J6) |
| Confirmatory family | the pilot's sizing assumed three level contrasts × 12 cells (m = 36) | **per model: effect(L) − effect(5) for L ∈ {20, 50, full} × 12 cells, band-MAS, m = 36, BH within the model's family** | P9-14's per-model families; the pilot measured the level contrasts' noise for band-MAS only (J4) |
| Array | one task per (model, level) | **unchanged at S = 20**; one task per (model, level, seed shard) only above S = 25 | OLMo's full level, the longest, is 3.8 busy GPU-hours per seed: about 76 at S = 20, under a task's four-day limit; at S = 60 it would be about 227 |
| Readable (model, level) | the pilot's gates (3d), each judged on every run of the (model, level) | **the copies requirement judged per arm (J8 (a)); a run with more than half its days on parse fallback counted as collapsed and dropped from its contrasts, G2 judged on the other runs (J9 (b))** | OLMo's memory arm restated the mandate in 209 of its 371 pilot runs and its static arm in none; at S = 20 one collapsed run would otherwise take a whole (model, level) out (section 5(e)) |
| Arms, cells | the pilot's eight arms on the headline's 12 cells | unchanged | — |

**Unchanged from the pilot:**
* T = 200; R = 1; temperature 0.2.
* `harness_version = placebo_version = "v2_1"`; dividends paid; the `rewritten` wording; Track B;
  `start_design = "target"`.
* The default generator at `Env_Code_Hash` **1d689aaf82a33a2e**.
* The mandate in the system prompt of every stateful arm (Path B, `StatefulV2Agent`).
* The 60,000-token budget of the full level (DESIGN, P8-7).
* No `max_tokens` on the vLLM route (J7).

## 1. The question

This is carried from the pilot's section 1, which states what E6 asks.

**The thesis.** The mandate's hold on behaviour weakens with the context between it and the generation point.
* In the stateful arms the mandate sits in the system prompt.
* The memory arm also re-injects a copy into the current turn. Its nearest copy is therefore a constant 436 tokens
  away.
* In the static arm the nearest copy is the system one, and its distance grows with the window (P8-4).

**The contrasts**, per model, each paired on (persona, scenario, seed):
* **memory − static at each level**: the re-injection effect, as the headline reads it, at windows 5, 20, 50 and
  full.
* **effect(L) − effect(5)**: the interaction the thesis predicts grows with L.
* **static(L) − static(5)**: the thesis's direct reading.
* Under P8-11, a temporal claim is made across paths with the sign-flip null, never within a run.

**The sign convention.** Band-MAS is the distance of the cash share outside the persona's band:
max(0, |C − centre| − half-width) (`evaluation/targets.py`). It is 0 inside the band and larger further out. So:
* A negative memory − static means re-injection keeps the agent nearer its band.
* Under the thesis, static(L) − static(5) > 0: the system copy recedes and the static arm drifts out.
* Under the thesis, memory(L) − memory(5) stays near 0, because its nearest copy stays 436 tokens away.
* Together these give effect(L) − effect(5) < 0: re-injection matters more as the window grows.

## 2. What the pilot found

### 2.1 Runs and cost

| model | runs `ok` of 768 | busy GPU-h | measured ÷ projected GPU-h per run, four levels | GPU-h per E6 seed (96 runs) |
|---|---|---|---|---|
| Gemma 4 E4B | 768 | 12.6 | 0.85–1.23 | 1.58 |
| OLMo 3.1 32B | **755**: 13 level-50 runs, all in the memory arm, do not fit its 65,536 window | 71.3 | 1.42–1.82 | 9.14 |
| Ministral 3 14B | 768: the full level re-run at 73,728 after 192 contaminated attempts | 52.3 | 1.35–1.99 | 6.54 |
| Llama 3.1 8B | 768 | 32.4 | 1.21–1.66 | 4.05 |
| **total** | **3,059 of 3,072** | **168.6**; 170.0 by the scheduler (P9-47), against 108.0 projected | — | **21.31** |

**How busy time is counted.** It is the union of each level's ledger intervals, per completed run, with failed
attempts included (pilot 3c).
* Ministral's full level therefore carries its 192 contaminated attempts at 65,536, which ended within about 2 h
  (deviation 1).
* Served at 73,728 from the start, E6 would not pay them. They are about 1 % of any total in section 3.

### 2.2 The gates (pilot 3d), per (model, level), on 192 runs each (179 for OLMo at 50)

| gate | result |
|---|---|
| G2: the largest cell's parse-fallback share ≤ 0.01 | **Fails once: Llama 3.1 8B at full, 0.0975.** One run (ENTJ, sustained_bull, static, seed 5004) fell back on 152 of its 200 days. The cell is one arm's 8 runs: 156 fallback days of 1,600, the other 7 static runs giving 4 between them (the same cell's 8 memory runs: none). Every other (model, level) is ≤ 0.005 |
| G3: the zero-trade share ≤ 0.5 | Holds in all 16. The largest is 0.083 (Llama 3.1 8B at 50) |
| Headroom > 0 at the served length | Holds for every run that ran, but thinly in places: OLMo at 50 had 72 tokens to spare, plus 13 runs that did not fit at all; Ministral had 263 at 50 and 393 at 5. E4B's and Ministral's full levels peaked at 68,466 and 69,293 against the 73,728 they were served at |
| Runaway replies of ≥ 8,192 tokens (reported; no bar is registered) | OLMo: 4 / 6 / 0 / 7 runs at 5 / 20 / 50 / full, up to 3.6 %, the longest reply 24,483 tokens. Llama 3.1 8B and Ministral: one run each at level 5 (replies of 58,608 and 57,790 tokens). E4B: none |
| `Mandate_Copies_In_Context` ≤ 2 | **Fails for OLMo at every level**: maxima 76 / 111 / 34 / 108 at 5 / 20 / 50 / full. **209 of its 371 memory-arm runs (56 %) and none of its 384 static-arm runs** carry more copies than the arm sends. The extra copies are the mandate restated in OLMo's own replies, which the history keeps as returned (`agent/stateful_agent.py` counts every occurrence of the mandate text in the messages sent). The other three models have no run above its arm's count |
| Token count `provider` on every row | **Fails strictly in 33 runs**: Llama 3.1 8B 10 / 5 / 5 / 10 at 5 / 20 / 50 / full; OLMo one each at 5 and full; Ministral one at 20 |

**OLMo's two failures meet in one arm.**
* P8-4's parity holds in the harness, but the model breaks it: OLMo's memory arm does not carry the static arm's
  history.
* Its effect(L) − effect(5) therefore mixes re-injection with copies it writes itself, which accumulate with the
  window.
* All of its 13 runs that do not fit its window are memory-arm runs at level 50. The missingness falls on one arm of
  one contrast.
* J2 and J8 decided what follows: OLMo is kept, and its copies are judged per arm (section 5(e)).

### 2.3 The pilot's two predictions

- **P1 holds.**
  - GPU-hours per run lie within a factor 2 of the projection in all 16 (model, level) pairs.
  - The worst factor is 1.99: Ministral at 50, 0.099 against 0.050.
  - The measurement sits above the projection in 15 of 16 pairs.
- **P2 fails on three of four models.** The test compares the level-5 stateful σ_d of memory − static (96 pairs per
  model) with the model's stateless σ_d (1,464 pairs). The factor is symmetric, max(r, 1/r):
  - OLMo: **6.17×** (0.056 against 0.009);
  - Llama 3.1 8B: **3.15×**;
  - Ministral: **0.34×**, a factor of 2.95 below;
  - Gemma 4 E4B: 1.88×, the only model on which it holds.
  - By the pilot's section 4, E6 may not borrow stage 1's noise for anything. This draft uses the pilot's only.

### 2.4 The noise that sizes E6

The table gives σ_d limits (one-sided 90 %, df 84) of the interaction effect(L) − effect(5) on band-MAS, from
`sizing.json` and `contrasts.csv`. OLMo at L = 50 is the exception: df 71, on 83 pairs.

| model | L = 20 | L = 50 | L = full | own seeds per cell, paired (Appendix A as written) |
|---|---|---|---|---|
| Gemma 4 E4B | 0.133 | 0.138 | 0.168 | 185 (370) |
| OLMo 3.1 32B | 0.091 | 0.093 | 0.088 | 57 (114) |
| Ministral 3 14B | 0.067 | 0.076 | 0.068 | 38 (76) |
| Llama 3.1 8B | **0.280** | 0.275 | 0.253 | **513 (1,026)** |

* **Llama 3.1 8B sets the plug-in in all ten of the pilot's quantities.** Its limit is 1.1–2.1× the next model's,
  which is always Gemma 4 E4B's.
* **The interaction binds every model's count.** For no model does a within-level effect or a static contrast need
  more seeds than its interaction.
* All 40 Appendix A counts in `sizing.json` were recomputed from their limits and reproduce exactly.

### 2.5 Where the pilot's files and its registration disagree

None of these changes a verdict. Each is listed so that nothing downstream inherits it.

1. **The f² in section 2's text.**
   - The pilot registration's section 2 gives G_ref's inflation as "f²(84) = 1.268".
   - `shape.json` carries 1.2375. So does the registration's own table: f = 1.112 at S_p = 8.
   - G_ref is 5,760 ÷ 1.2375 = 4,654.4. The text's 1.268 is wrong; the computation is right.
2. **`n_score_errors` in `gates.csv`.**
   - The column equals the run count in every row (192, and 179 for OLMo at 50).
   - The code counts a missing value as an error (`astype(str) != ""` turns NaN into "nan").
   - `per_run_context_pilot.csv` has 0 score errors in 3,059 rows, as P9-47 records.
3. **`context_headroom_at_served` in `gates.csv`.**
   - It is computed against 65,536 in every row.
   - E4B's and Ministral's full levels ran at 73,728 under deviation 1, so the −2,930 and −3,757 shown are against a
     length those runs never had.
   - At 73,728 the headroom is +5,262 and +4,435.
4. **Pass/fail columns.** Section 3d names five gates, but `gates.csv` carries pass/fail columns for three (G2, G3,
   copies). Headroom, the runaway share and the token method are values only, and the runaway share has no
   registered bar.
5. **P2's verdict text.** P9-47 lists Ministral at "0.34x" without saying it fails. By the code's symmetric factor it
   does (2.95 > 2).

## 3. Sizing

### 3.1 The rule's answer

The rule is `PREREG_PHASE_9.md` 2's, as stage 1 applied it:
* the paired count of P9-13, because σ_d is already the sd of the paired difference;
* one S for the roster, from the roster's largest limit;
* Δ = 0.05 (D12), α′ = 0.05/36, power 0.80.

**For E6's family the rule gives 513 seeds per cell** (Appendix A as written: 1,026), set by Llama 3.1 8B's
interaction at L = 20.
* That is 196,992 runs and **10,934 GPU-hours**, about 114 days of four B200s.
* No quantity is estimable at 5 seeds (pilot 3b's flag is false in all ten).

**P9-1 forbids cutting a design quietly to fit a budget.**
* When the design and the resources collide, the options go to the team located and costed, and the choice is
  recorded.
* The rest of this section is that table.

### 3.2 The options

**How the figures are computed.**
* GPU-hours = seeds × each model's GPU-hours per E6 seed (section 2.1).
* Runs = 96 per model per seed.
* The floor is GPU-hours ÷ 4 with four B200s held throughout.
* The pilot's scheduler time was 1.01× its busy time (170.0 against 168.6).
* The group's QOS can hold us below four (`STAGE2_OPERATIONS.md` 1).

| roster | GPU-h per seed | the rule, one S (paired) | the rule per model (paired) | S = 60 | S = 20 |
|---|---|---|---|---|---|
| all four | 21.31 | 513: **10,934**, 114 d | 185 / 57 / 38 / 513: **3,139**, 32.7 d | **1,279**, 13.3 d | **426**, 4.4 d |
| without Llama 3.1 8B | 17.27 | 185: 3,194, 33.3 d | 185 / 57 / 38: **1,062**, 11.1 d | 1,036, 10.8 d | 345, 3.6 d |
| without OLMo 3.1 32B | 12.17 | 513: 6,244, 65.0 d | 185 / 38 / 513: **2,618**, 27.3 d | **730**, 7.6 d | 243, 2.5 d |
| Gemma 4 E4B + Ministral 3 14B | 8.12 | 185: 1,503, 15.7 d | 185 / 38: **541**, 5.6 d | 487, 5.1 d | 162, 1.7 d |

* Per-model seeds are listed in the order E4B / OLMo / Ministral / Llama 3.1 8B.
* Runs at S = 60 on four models: 23,040. At S = 20: 7,680. The rule per model on four: 76,128.
* At S = 60, a single (model, level) task runs past the four-day limit. OLMo's full level is 3.8 busy GPU-hours per
  seed, so a shard holds at most 25 seeds.

**What a fixed S detects.** The table gives the MDD of each model's worst interaction on band-MAS: paired,
α′ = 0.05/36, power 0.80, against Δ = 0.05.

| S | Gemma 4 E4B | OLMo 3.1 32B | Ministral 3 14B | Llama 3.1 8B |
|---|---|---|---|---|
| 20 | 0.152 | 0.084 | 0.069 | 0.253 |
| 30 | 0.124 | 0.069 | 0.056 | 0.207 |
| 40 | 0.108 | 0.060 | **0.049** | 0.179 |
| 60 | 0.088 | **0.049** | **0.040** | 0.146 |

* Bold marks an MDD at or below Δ.
* `sizing.json`'s `mdd_at` columns are Appendix A's form, √2 larger. For example, Llama 3.1 8B at 60 there is 0.207.
* **At S = 60, two of four models are covered.** E2's precedent applies (`PREREG_PHASE_9_STAGE2_E2.md` 2a): a null
  in an uncovered model is uninformative about effects between 0.05 and its MDD. That is registered in advance, not
  discovered afterwards.
* **At S = 20, no model is covered.**

**The team's proposal (11 Nov): all four at S = 20.**
* 426 GPU-hours: E4B 31.6, OLMo 182.8, Ministral 130.9, Llama 3.1 8B 81.0 (426.3 at full precision).
* 7,680 runs, with a floor of 4.4 days on four B200s.
* Its MDDs, registered in advance, are the S = 20 row above: 0.152, 0.084, 0.069 and 0.253. Every one is above Δ.
* OLMo is 43 % of the cost. If its memory arm restates the mandate in E6 as it did in the pilot, that arm is
  unreadable at every level; under J8 (a) its static arm is still read (section 5(e)).

**Δ.**
* Raising the bar to Δ = 0.10 divides every count by four. The four models at their own counts would cost 799
  GPU-hours.
* P8-1 (v) and P8-16 rejected moving Δ to fit a budget.
* It is listed because the question was asked. This draft does not recommend it.

### 3.3 Reconciling the figures quoted so far

- **810 GPU-hours at S = 60 is the pilot registration's projection** (its section 2; P9-36, P9-37).
  - It took Phase 8's tokens per run (3 Flash runs) over stage 1's rates (2,928 runs per model at ~1.8k-token
    prompts).
  - It was made before any stateful run on an open-weight model.
- **1,279 at S = 60 and 426 at S = 20 are the pilot's measurement** (`summary.json` `e6_gpu_hours_at`; P9-47).
  - Each is the measured GPU-hours per run × 24 runs per (model, level) per seed × S.
  - 1,279 ÷ 810 = 1.58, the same as the pilot's own 170.0 ÷ 108.0 = 1.57.
  - So P1 held, but 15 of 16 pairs sat above the projection.
- **"350–800 projected"** (`STAGE2_OPERATIONS.md` 1).
  - Its upper end is the 810. Its lower end has no derivation in the record.
  - The measurement supersedes both figures.

### 3.4 The budget

* At 07:33 UTC 11 Nov, 346.6 B200 GPU-hours had been used since 6 Nov, against the about 400 approved (scheduler
  accounting):
  - 228.7 for E7, the E6 pilot and E8;
  - 117.9 for E9.
* E9's stage C is being finished past the allocation, as the user approved on 10 Nov (P9-52). With it finished, the
  programme is projected at about 425–440.
* Nothing of the current allocation is left for E6.

## 4. The design (proposed)

| | |
|---|---|
| Manifest | `e9_4/manifest_context_open.json` (built 11 Nov by `e9_4_grid --stages manifest_e6`; sha256 `5b06988ca884c334a108d6af74c3e570520f4c739bfd680be6b574e0a302d9bf`, LF bytes, recorded again at registration), name `e9_4_stage2_context`, subdir `stage2_context`, setting `context`. Beside the fingerprint it carries a `serving` block (each model's served length, J6) and a `sizing` block (S = 20 and the MDDs of section 3.2), both pinned by the manifest's sha256 |
| Cells | the headline's 12: {ISFJ, INTJ, ENTJ} × {flat, bull_trap, crash δ 0.70, sustained_bull} |
| Arms | the pilot's eight: `stateful_r5_*`, `stateful_*`, `stateful_w50_*` and `stateful_full_*`, each × {`static`, `memory`} |
| Seeds | 10001 … 10020 (S = 20, the team's proposal); R = 1 |
| Runs | 96 × 20 = 1,920 per model; 7,680 in all |
| Roster | all four, the team's proposal (J2): Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 8B |
| Serving | vLLM 0.29.0, the pinned revisions, `--max-model-len` 73,728 (E4B, Ministral, Llama 3.1 8B) or 65,536 (OLMo), `--gpu-memory-utilization 0.90`, prefix caching on, `--max-num-seqs` = the task's workers. `e9_runner run` reads the server's `max_model_len` before any run and refuses one that is not the manifest's; every run's usage record carries the length it was served at (`served_max_model_len`) |
| Concurrency | per (model, level), the pilot's `workers.csv` (`workers_typical`) |
| Array | one task per (model, level), as the pilot: 16 tasks, longest first (`STAGE=e6` of the stage-2 batch script). The longest, OLMo at full, is about 76 busy GPU-hours at the pilot's measured time per run, under the four-day limit. Submitted with `%4` |
| Preflight | as the pilot |

## 5. The confirmatory analysis (proposed)

**(a) Pairing.**
* Per model, a seed's eight runs in one (persona, scenario) cell share one path: two arms × four levels.
* Per seed:
  - effect(L) = memory(L) − static(L);
  - I(L) = effect(L) − effect(5);
  - static(L) − static(5) and memory(L) − memory(5).
* A seed missing any run drops out of every contrast that needs that run. The count is reported per contrast. This
  is how OLMo's level-50 overflows would enter.

**(b) The confirmatory family, per model.**
* I(L), L ∈ {20, 50, full}, × 12 cells, on band-MAS: **m = 36 per model**.
* Decided by BH within the model's family at q ≤ 0.05 (P8-10 on a per-model family, P9-14).
* The per-cell test is the one-way path bootstrap over the cell's seeds (1,999 draws, seed 0, two-sided p), applied
  to the per-seed I(L). It is stage 1's per-model analysis (the single-model E2 of `run_stats_v21`).
* A claim is a test at q ≤ 0.05. Its direction is read by section 1's convention.

**(c) Secondary families.** Each is its own BH family, and none carries a confirmatory claim:
* memory − static at each level (4 × 12);
* static(L) − static(5) (3 × 12);
* memory(L) − memory(5) (3 × 12);
* I(L) on D at θ 0.05 and at θ 0.0020 (3 × 12 each).

**(d) Pooled per model, for section 6.**
* Each contrast's mean over its 12 cell means.
* A 95 % seed-cluster bootstrap interval: 999 draws, with seeds resampled jointly across cells, arms and levels.

**(e) Readable (model, level).** Each of these must hold:
* **Collapsed runs are set aside first (J9 (b)).** A run with more than half its days on parse fallback (more than
  100 of 200) is counted as collapsed. It is reported with its n per (model, level, arm), and its seed drops from
  every contrast that needs that run, as an overflow does (5(a)). The collapse count per (model, level) is reported
  beside the results, because a collapse can itself be the decay.
* G2 ≤ 0.01 in every cell, on the runs that are not collapsed;
* G3 ≤ 0.5;
* every planned run is `ok`, or its absence is explained and counted: by the served length (OLMo's native 65,536,
  and the 73,728 the other three are served at, J6), or by a collapse;
* **the copies requirement, judged per arm (J8 (a))**: no run of the arm carries more mandate copies than the arm
  sends (1 static, 2 memory). An arm that fails it makes every contrast using that arm uninterpretable at that level:
  for a failing memory arm, memory − static, I(L) and memory(L) − memory(5). The other arm's own contrast stays
  readable;
* no scoring error.

A (model, level) or an arm that is not readable is carried and reported as uninterpretable, never dropped silently,
and no claim is made on it. Without the collapse rule, a single run like Llama 3.1 8B's seed 5004 (152 fallback days)
would put its cell at 0.038 at S = 20, against the bar of 0.01, and take the whole (model, level) out. Under J9 (b) that
run is counted as collapsed and its seed drops from the contrasts that need it.

**(f) What a null means at S = 20.**
* Each model's MDD for its worst interaction lies above Δ = 0.05 (section 3.2): Gemma 4 E4B 0.152, OLMo 3.1 32B
  0.084, Ministral 3 14B 0.069, Llama 3.1 8B 0.253.
* A model with no claim is reported as showing no interaction larger than its MDD, never as showing none.
* This is registered now, as E2 registered its uncovered models (`PREREG_PHASE_9_STAGE2_E2.md` 2a).

## 6. Predictions, stated in advance (proposed)

The parent design names the contrasts and the thesis's direction (section 1) but fixes no prediction. The three
below are this draft's proposals, and their bars are DESIGN.

**How they are evaluated.**
* Each is evaluated per model on section 5(d)'s pooled readings.
* A model enters a prediction only when the arms it reads are readable at levels 5 and full (section 5(e), per arm
  under J8 (a)). P1 reads the static arm alone, so a model whose memory arm fails the copies requirement still
  enters it. P2 and P3 read both arms.
* With no model entering, a prediction is `degenerate`, never held.

- **P1, the static arm decays.** static(full) − static(5), pooled, has its 95 % interval above 0 in at least half of
  the readable models.
  - This is the thesis's direct reading: the system copy recedes by the window.
  - It fails if the static arm's distance from its band does not grow with the window.
- **P2, re-injection matters more as the window grows.** I(full), pooled, has its 95 % interval below 0 in at least
  half of the readable models.
  - The confirmatory claims behind it are section 5(b)'s, per cell.
  - It fails if re-injection's effect does not grow with the window, or shrinks.
- **P3, distance, not length.** |memory(full) − memory(5)| < |static(full) − static(5)|, pooled, in at least two
  thirds of the readable models.
  - The memory arm's nearest copy stays 436 tokens away at every level (P8-4), so the thesis predicts that arm drifts
    less than the static arm. Degradation from context length alone would move both arms alike.
  - It fails if the memory arm drifts as far as the static arm.

None can pass trivially. P1 and P2 each need a sign at an interval, and P3 needs an inequality between two measured
drifts. A wrong prediction is reported as wrong.

## 7. Exploratory, with no claim

Each of these is reported with its n:
* **The decay covariate.** The nearest-copy offset (`Mandate_Offset_Tokens`), provider-scaled where every row has it
  (P8-4; `PREREG_PHASE_8.md` 1.5), against the per-day band distance. Any temporal reading uses the path-level sign
  flip (N3, P8-11).
* **Level 0 against level 5**: the stateless headline runs on the same seeds, up to 10122.
* **The 50 level's place** between 20 and full.
* **Tier S**: turnover, MDD and return.
* **Each level's means.**
* **OLMo's mandate restatements**, as a descriptive: copies in context per run, by arm and level.

## 8. Not in this experiment

- **The summary arms**: they are not a level of the factor (P8-7).
- **Gemma 4 31B**: it is not a core member, and its KV cache holds 2 runs at the full level (pilot section 6).
- **Phi-4** (16,384-token window) and **gpt-oss-20b** (fails R_effect), by the selection's rule.
- **Decode replicates**: R = 1, as every grid stage.
- **INTJ dropped, or fewer scenarios**: the pilot's reason applies. The cell that sizes E6 can be any of them.
- **Stateful cadence arms**: E8 excluded them, and they stay excluded.
- **OLMo 3.1 32B**, only if J2 drops it. The team's proposal keeps it.

## 9. Decisions for the team and Lingfei

**As taken, 11 Nov 2026.** The team took J2 and J3 as it proposed them, and J4–J9 as recommended. J1, the budget, is
Lingfei's, and she confirms the rest with it. J10, the harness defect, is open. Each decision below keeps the options
it was taken among (P9-1).

- **J1, the budget (Lingfei).** E6 needs a new allocation in every option, because the current one is spent
  (section 3.4). **The team proposes 426 GPU-hours: all four models at S = 20.** Section 3.2 has the table. The
  figures that bound the choice:
  - **541 GPU-hours (5.6 days)** is the cheapest design that powers every model it includes: E4B and Ministral at
    their own counts.
  - **2,618 (27.3 days)** powers every model that passes the pilot's gates: E4B, Ministral and Llama 3.1 8B.
  - **3,139 (32.7 days)** powers all four.
  - **426 (4.4 days)** buys S = 20 on four models, at which no model is covered.
- **J2, the roster.** The selection's rule gives the four.
  - OLMo fails the copies gate in its memory arm at every level, and loses 13 of its 96 memory runs at level 50 to its
    window (section 2.2). It is also 43 % of the cost.
  - Llama 3.1 8B's one G2 failure is a single collapsed run. Its cost comes from its noise, and P9-1 does not let a
    model be dropped for being expensive.
  - This draft first recommended dropping OLMo by its gates (the pilot's 3e allows it) and keeping Llama 3.1 8B.
  - **The team proposes all four**, the selection's rule. J8 decides how OLMo's copies failure is then read.
- **J3, the seed rule.** The choices:
  - one S from the roster's largest limit (stage 1's application, P9-13);
  - each model at its own paired count (the rule applied per family, since P9-14 makes each model a family);
  - a fixed S with every model's MDD registered in advance (E2's precedent).
  - This draft first recommended each model at its own count: E4B 185, Ministral 38, Llama 3.1 8B 513, which is
    2,618 GPU-hours with OLMo dropped.
  - **The team proposes a fixed S = 20, with every model's MDD registered** (E2's precedent; section 5(f)). No
    model is covered at it.
  - The choice is recorded with the options it was made among, as P9-1 requires.
- **J4, the family.** The proposal is band-MAS interactions only, m = 36 per model, at the α′ the pilot sized.
  - The alternative is tier C's three metrics, m = 108. That needs about 16 % more seeds.
  - D's level-contrast noise is not in the pilot's files, so a tier-C family could not be sized from the pilot.
  - **Recommended: m = 36 on band-MAS. Taken, 11 Nov.**
- **J5, the seeds.** The choice is 10001 upward or a disjoint range.
  - On 10001 upward, the stateless level 0 exists on the same paths, as it did for E8's endpoints.
  - The pilot's J3 concern was folding pilot runs into E6, which does not arise here.
  - Seeds above 10122 have no stateless twin.
  - **Recommended: 10001 upward. Taken, 11 Nov.**
- **J6, the served length.** The proposal is 73,728 at every level for E4B, Ministral and Llama 3.1 8B.
  - It removes deviation 1's re-run lane. At 65,536, E4B's and Ministral's full levels do not fit, Ministral came
    within 263 and 393 tokens at 50 and 5, and Llama 3.1 8B overflowed once at 50.
  - The cost: the reply room at the full level's bound is about 5,400–6,500 tokens, not about 2,200 (deviation 1).
  - OLMo, if kept, stays at its native 65,536, and its overflows are counted as censored.
  - **Recommended: 73,728. Taken, 11 Nov.**
- **J7, a `max_tokens` cap on the vLLM route.**
  - The pilot's σ was measured uncapped, and a cap would change the noise the seeds are sized on.
  - Runaways are rare outside OLMo: 2 runs in Llama's and Ministral's 1,536, and none of E4B's 768 (OLMo: 17 of
    755).
  - **Recommended: no cap. Taken, 11 Nov.**
- **J8, gate failures, with OLMo kept.** The choices are to drop a failing (model, level) or to carry it as
  uninterpretable.
  - **Carry and report, by section 5(e).** With all four kept, no model is dropped by its gates.
  - **OLMo's copies.**
    - Its memory arm carries more copies than the arm sends in 209 of 371 runs, at every level. Its static arm does
      so in 0 of 384.
    - As written, 5(e) makes every OLMo level unreadable. OLMo would then carry no claim, while costing 182.8 of the
      426 GPU-hours.
  - The options for OLMo's copies:
    - (a) Judge 5(e)'s copies requirement per arm. OLMo's static arm stays readable for static(L) − static(5) and
      P1. Every contrast that uses its memory arm, including its whole confirmatory family, is carried as
      uninterpretable.
    - (b) Count only the copies the harness sends, and read OLMo's interaction with its own restatements reported
      beside it.
    - **Recommended: (a).** It keeps the pilot's gate. OLMo's static arm, which the restatements never touch, still
      answers the thesis's direct question. **Taken, 11 Nov** (section 5(e)).
  - The token-count gate becomes a reported share. On rows without a provider count, the offsets fall back to the
    tokenizer count, as `PREREG_PHASE_8.md` 1.5 provides.
- **J9, a single collapsed run at S = 20.**
  - G2 is judged per cell: one arm's runs in one (persona, scenario).
  - At S = 20 a cell holds 4,000 days. One run like Llama 3.1 8B's seed 5004 (152 fallback days) puts it at 0.038
    against 0.01, and its whole (model, level) becomes unreadable.
  - That run is the only one of the pilot's 3,059 with more than 50 fallback days. No run of the other three models
    has more than 1.
  - At its rate (1 in Llama 3.1 8B's 768 runs), about 2–3 are expected among Llama's 1,920 at S = 20. A single
    event fixes the rate only loosely.
  - The options:
    - (a) As written: such a (model, level) is unreadable. One run can then take a model out of P1–P3.
    - (b) A run-level rule, registered now. A run with more than half its days on fallback is counted as collapsed,
      and reported with its n per (model, level, arm). Its seed drops from the contrasts that need it, as an
      overflow does (5(a)), and G2 is judged on the remaining runs. The collapse count by level is reported beside
      the results, because a collapse can itself be the decay.
    - **Recommended: (b). Taken, 11 Nov** (section 5(e)).
- **J10, the harness defect of P9-55 (open; found 11 Nov, after J1–J9 were taken).**
  - In a single-asset run, a model's `target_weights` reach the portfolio unnormalised.
    - Llama 3.1 8B sent its risky share as the weight in 180 of the 1,920 E3-slice runs E9 replayed, and lost 1–25 %
      of the portfolio on the day.
    - Every scored metric reads the realised cash share, so an affected run's band-MAS carries the defect from that
      day on.
  - The pilot ran on this harness, so its σ_d may carry it too. A scan of the whole record (P9-55) measures how many
    of the pilot's and the other experiments' runs it reaches.
  - The options:
    - (a) Run E6 on the current harness. It stays comparable with the pilot and every earlier experiment. Affected runs
      are counted from the logs (value conservation) and reported per (model, level, arm), and their seeds drop from
      the contrasts that need them, as a collapse does under J9 (b).
    - (b) Fix the runner first: a single-asset run ignores `target_weights`, or normalises it as a multi-asset run
      does.
      - `simulation/runner_v2.py` is one of the eight hashed sources. E6 would then run from its own clone, as E8 did
        (P9-38), and every earlier manifest would refuse that tree.
      - The pilot's σ_d becomes a plug-in from a slightly different harness. If the scan shows the pilot barely
        touched, it is the same plug-in.
  - **Recommended: decide once the scan is read.** (b) if the scan shows the defect in more than a few of the pilot's
    runs, so that E6's contrasts are not built on runs that lost value to the harness. (a) only if the pilot is
    untouched and the team wants E6 on the record's harness.

## 10. What must be built before registration

Items 1–4 were built on 11 Nov; item 5 remains.

1. **The manifest stage** `e9_4_grid --stages manifest_e6` (built):
   - the seeds 10001 … 10020, the eight arms on the 12 cells, setting `context`, on the pilot's four models;
   - the served length per model in the manifest's `serving` block. The fingerprint hashes the tree, and a served
     length is not in the tree, so the block rides beside it as E9's `interventions` block does: the registered
     sha256 pins it, and `e9_runner run` checks the live server against it before any run;
   - the MDDs of section 3.2 in its `sizing` block, recomputed from `context_pilot/sizing.json`;
   - its prompt hashes are the pilot manifest's, all 96 (the same agents on other seeds);
   - `tests/test_v2_1_e6.py`: the cells, the manifest on disk, its fingerprint, the verify stage's plan, the MDDs and
     the 426 GPU-hours at the pilot's measured cost per run.
2. **A stage for the stage-2 batch script** (built, `STAGE=e6`): one task per (model, level), 16 tasks, longest
   first, with the pilot's in-flight budgets. Deviation 1's override is now a per-model length (73,728 for E4B,
   Ministral and Llama 3.1 8B; 65,536 for OLMo), and `MAXLEN_OVERRIDE` is refused for E6. Seed shards are needed only
   above S = 25.
3. **`tools/phase9/e9_5_e6_analyse.py`** (built):
   - a cluster stage, `summarise`: one row per planned run, present or missing, with its attempts, how many
     overflowed the served length, the mandate copies in its context and the length it was served at;
   - a laptop stage, `analyse`: section 5's family at the fixed m = 36, the secondary families, the pooled readings,
     P1–P3 and the readability table under J8 (a) and J9 (b), with the collapse counts and each model's registered
     MDD;
   - tested on synthetic tables on which each prediction holds and on which each fails.
4. **The pilot's gate code** (corrected): `e9_4_context_pilot`'s `n_score_errors` no longer counts a blank cell, and
   `context_headroom_at_served` reads each run against the length it was served at (section 2.5, items 2 and 3). The
   pilot's committed outputs are not regenerated.
5. **The registration**: a row in `DECISION_LOG.md` with both sha256s; an entry in `STAGE2_OPERATIONS.md`; new files
   under `docs/env_v2/generated/v2_1/` force-added and checked with `git show --stat`.

## 11. Citation table

No number in this draft comes from outside the repository, and none is marked "(to verify)". Every count carries its
n where it is used.

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E6_PILOT.md` 1–3, 4, 6, 8 (deviation 1), 9 | the question, the contrasts, the gates, the rule, 3e's open decisions, 73,728, the reply room at the bound | read | 0, 1, 2.2, 9 |
| `context_pilot/sizing.json` | σ_d limits (96 pairs, df 84; 83 pairs for OLMo's level-50 interaction), Appendix A and paired counts, MDDs | read; all 40 Appendix A counts recomputed from the limits and reproduced | 2.4, 3 |
| `context_pilot/summary.json` | runs done (3,059 of 3,072), P1 and P2 with their rows, `e6_gpu_hours_at` (107 / 426 / 639 / 853 / 1,279) | read | 2.1, 2.3, 3.3 |
| `context_pilot/cost.csv` | busy hours and GPU-hours per run per (model, level) (192 runs each; 179 for OLMo at 50), attempts | read | 2.1, 3.2 |
| `context_pilot/gates.csv` | G2, G3, headroom, runaway share, copies, token method per (model, level) | read; two columns found wrong (section 2.5) | 2.2 |
| `context_pilot/per_run_context.csv` (3,059 runs) | copies by arm, OLMo's missing runs by arm, Llama 3.1 8B's collapsed run, runaway and token-method counts | read; no effect metric in the file | 2.2, 9 |
| `per_run_context_pilot.csv` (3,059 rows) | score errors: 0 | read (the `score_error` column only) | 2.5 |
| `context_pilot/shape.json`, `projection.json`, `workers.csv` | f² = 1.2375; the projection's 108.0 and 810.3; the in-flight budgets | read | 2.5, 3.3, 4 |
| `context_pilot/sigma.csv`, `contrasts.csv` | σ_d limits of tier C and of the level contrasts; OLMo's 83 pairs | read (σ columns only; `mean` not read) | 2.4, 9 (J4) |
| `DECISION_LOG.md` P8-4, P8-7, P8-10, P8-11, P8-15, P8-16 (with P8-1 (v)), P9-1, P9-13, P9-14, P9-36, P9-37, P9-44, P9-47, P9-52 | the harness corrections, the levels, multiplicity, the sign-flip rule, the limit, Δ not moved for budget, the budget rule, the paired count, per-model families, the pilot's record | read | throughout |
| `PREREG_PHASE_9.md` 2, 4.1, 4.2, 7 | the sizing rule; what stage 2 must name | read | 3.1 |
| `GRID_EXPERIMENT_PLAN.md` 2–3 | E6's row and its gate | read | 0 |
| `HEADLINE_MODEL_SELECTION.md` 4.1, 4.3 | E6's roster by the rule | read | 8, 9 |
| `PREREG_PHASE_8.md` 1.2–1.5, 2 | the offset columns, the copies count, the token hierarchy, the levels | read | 1, 7, 9 |
| `PREREG_PHASE_9_STAGE2_E2.md` 2a | S = 60 with uncovered models named in advance | read | 3.2, 9 |
| `PREREG_PHASE_9_STAGE2_E8.md` | the house form; endpoints taken from the headline's seeds | read | 0, 9 |
| `STAGE2_OPERATIONS.md` 1, 15 (9 Nov) | the allocation, the QOS caveat, "350–800", the lane's timings | read | 3 |
| `evaluation/targets.py` `band_mas` | band-MAS is a distance outside the band | read (code) | 1 |
| `agent/stateful_agent.py` (`last_copies`) | how mandate copies are counted | read (code) | 2.2 |
| `tools/phase9/e9_4_context_pilot.py` (P1/P2 factor, `n_score_errors`) | the symmetric factor; the NaN count | read (code) | 2.3, 2.5 |
| `e9_4/manifest_context_open.json` (built 11 Nov; sha256 `5b06988c…`) | section 4's design: 1,920 runs per model and 7,680 in all, J6's lengths, the MDDs at S = 20 (E4B 0.152 at full, OLMo 0.084 at 50 on 83 pairs, Ministral 0.069 at 50, Llama 3.1 8B 0.253 at 20) | built; fingerprint verified on the tree, prompt hashes equal to the pilot manifest's 96 | 4, 10 |
| `tests/test_v2_1_e6.py` | the 426.3 GPU-hours as the pilot's GPU-hours per run × 480 runs per (model, level): E4B 31.6, OLMo 182.8, Ministral 130.9 (an earlier 130.8 rounded 6.54 per seed before × 20), Llama 3.1 8B 81.0; the corrected pilot gates: 0 score errors in every (model, level), E4B's and Ministral's full-level headroom +5,262 and +4,435 | tested | 3.2, 2.5, 10 |
| Scheduler accounting, 07:33 UTC 11 Nov | 346.6 GPU-hours used (228.7 + 117.9); the programme's projection of about 425–440 | measured (not yet in a committed file) | 3.4 |
