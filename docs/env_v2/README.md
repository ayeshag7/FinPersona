# docs/env_v2 — the synthetic market environment, v2 and the v2.1 programme

Everything about the rebuilt environment lives here. The v2 design plan it implements is `docs/planning/FinPersona-Bench_Synthetic_Environment_v2_Plan_Aug2026.docx` (research notes in `docs/planning/env_v2_research/`). Code: generator `envs/v2/` with its fitted parameter files `envs/v2/params/*.json` (facade `envs/synthetic_market.py`, frozen v1 in `envs/v1/`), harness `agent/` + `simulation/` + `experiments/arms_v2.py`, evaluation `evaluation/`, one tool package per phase (`tools/phase1/` … `tools/phase9/`), cluster tooling `tools/cluster/`, tests `tests/`.

**Everything under `docs/` is tracked and pushed.** The git-ignore entries that name paths in here (`generated/v2_1/`, the compute guides, the model-cost files) stop *new* files appearing; the 1,535 files already tracked stay tracked. The only documentation that lives on disk alone is what `.gitignore` has always excluded: the downloaded reference papers and the third-party `datasets/` panel.

## Layout

| Folder | What is in it |
|---|---|
| `spec/` | v2 as built and as each phase rewrote it: `E1_V2_GENERATOR_SPEC.md` (blocks, parameters, calibration choices, deviations, validation table — the volatility, observables and validation sections carry the v2.1 rewrites inline), `IO_CONTRACT.md` (observation, portfolio, action, logging), `CALIBRATION_REPORT.md` (parameters in force, checklist, hazard grid, audit tables) |
| `preregistration/` | `PREREGISTRATION.md` (thresholds, feature sets, gates written before the v2 runs) and `PREREGISTRATION_AMENDMENTS.md` (every change after, with what was seen before it) |
| `decisions/` | `DECISIONS_13_1.md` (the eleven v2 plan decisions, signed) and `DECISION_LOG.md` — the single running record: the v2 addendum and review round, then one section per v2.1 phase, P0-1 … P9-19, each row giving the decision, its evidence, the alternative rejected and the file |
| `v1_baseline/` | The old environment frozen for comparison: `E0_SUMMARY.md` (freeze, Table 2, day-1 gate, re-scoring, v1 checklist and audit) and `E0_V1_GENERATOR_SPEC.md` |
| `status/` | `E1_E4_STATUS.md` and `PILOT_NOTES.md` — **dated snapshots of 23 Aug 2026**, kept as history with superseding notes inline. They describe v2 as it stood before the v2.1 programme, not the environment in force |
| `generated/` | Machine-written results, never hand-edited: the v1 and v2 checklists, leakage audits, sensitivities, calibration grids, Table 2, rendered prompts (see `generated/README.md`), and `generated/v2_1/` — 1,295 files of phase outputs, `e1_0` … `e9_4`, which the phase reports cite cell by cell |
| `reviews/` | The three independent reviews of v2 (`review_A_parameter_provenance.md`, `review_B_claims_vs_evidence.md`, `review_C_methodology_robustness.md`) and the consolidated list `V2_WEAKNESSES.md` (74 items). Every item is answered by a v2.1 phase or recorded as a residual |
| `v2_1/` | The improvement programme. `V2_1_IMPROVEMENT_PLAN.md` / `.docx` / `.pdf` is the governing document and `V2_1_ALTERNATIVES_REGISTER.md` the 18 open choices with the experiment that decides each; `PREREG_PHASE_k.md` (+ addenda), `PHASE_k_REPORT.md` and `PHASE_k_CHANGED_FILES.md` for k = 0 … 9; `E1_0_DATA_REPORT.md` (the shared data panel); `PREREG_PHASE_9_STAGE1_OPEN.md` and `..._B2.md` (the open-weight headline, both batches); `GRID_EXPERIMENT_PLAN.md` (the grid stages with their cell arithmetic); the execution prompts given to the agents; `reviews/` (the plan review, the verification log, the closing note, the review of Phase 0); `archive/` (the superseded first draft, for the audit trail only) |
| `history/` | **`SYNTHETIC_ENVIRONMENT_HISTORY.pdf` / `.docx` / `.md`**: the whole history of the environment in one document, v1 through v2 to the ten phases of v2.1, with what each version was, what was found wrong with it, what changed, the evidence behind every change and which positions are held by design rather than by a fit. 63 pages, 33 figures, every number carrying its sample size. Built by `tools/history_figures.py` (figures, from the generated result files) and `tools/history_docx.py` (document and PDF). The figure PNGs are not tracked: the blanket `figures/` rule in `.gitignore` excludes them, and the docx and PDF embed them |
| `slides/` | The v2 deck (`FinPersona_env_v2_slides.pdf`) and the speaker script (`SPEAKER_SCRIPT.md`, `.docx`, `.pdf`). **Both predate the v2.1 programme and several of their numbers are contradicted by it**; read `reviews/V2_WEAKNESSES.md` part 6 and `v2_1/DECK_CORRECTIONS_NOW.md` before presenting. Regenerating them from the generated files is Phase 10's work and has not been done; `tools/build_slides.py` and `tools/script_to_docx.py` are not in this checkout |

## Reading order

For the whole story in one place, read `history/SYNTHETIC_ENVIRONMENT_HISTORY.pdf`: it covers v1, v2 and every v2.1 phase and ends with the environment as it stands. The phase reports remain the primary sources it cites. Otherwise:

1. What was wrong with v1 and what v2 changed: `v1_baseline/E0_SUMMARY.md`, then `spec/E1_V2_GENERATOR_SPEC.md`.
2. What was found wrong with v2: `reviews/V2_WEAKNESSES.md` (start with Part 1), then the three reviews.
3. The programme that answered them: `v2_1/V2_1_IMPROVEMENT_PLAN.md` (the governing rule, the phase map, the team decisions D1–D17) with `v2_1/V2_1_ALTERNATIVES_REGISTER.md`.
4. What each phase did: `v2_1/PHASE_k_REPORT.md` with its `PREREG_PHASE_k.md` and addendum, k = 0 … 9. Every decision is in `decisions/DECISION_LOG.md` under its phase.
5. The environment in force: `history/SYNTHETIC_ENVIRONMENT_HISTORY.md` section 17, and the parameter files themselves.
6. What runs on it next: `v2_1/GRID_EXPERIMENT_PLAN.md` and `v2_1/PREREG_PHASE_9_STAGE1_OPEN.md`.

## Status (31 October 2026)

**The environment is complete and frozen.** `Env_Code_Hash` is **1d689aaf82a33a2e**, the first 16 characters of the manifest hash over 30 files (`tests/v2_freeze_manifest.json`, written 17 Sep 2026), and every run row carries it. Phases 7, 8 and 9 and the pre-grid build each moved **0 of 95** path configurations. Every parameter in force carries a provenance label (LIT / FIT / CAL / DESIGN / DERIVED), its interval and its n; the table is `history/SYNTHETIC_ENVIRONMENT_HISTORY.md` section 17.1, and the loader fails loudly on a missing or malformed parameter file.

**The known-defect registry is empty.** `V2_DEFECTS = []` in `tests/known_defects.py` — the programme's acceptance criterion. Two derived leakage gates that the environment does not meet were moved on 16 Sep to permanent **v2.1 residuals**: the shown fields add about **+0.109** of calm-trained R² for the mispricing over a level-free reading of the price path, against a derived margin of +0.038, and the macro-phase clock adds **+0.030** of selectivity against +0.011. Both were closed by the team's Phase 7 decision to **restrict the benchmark's claim to a one-shot mandate-conflict benchmark** rather than by re-tuning the generator or re-specifying the gate, and each is owed one sentence in the paper's limitations.

**Checkpoint 16A was not met** (Phase 6, 9 Sep 2026): G1, G2, G4a and G4b fail 0 of 4 — a constant band edge matches or beats the level-free observables oracle — and G3 passes θ-conditionally (at θ up to 0.05, failing from 0.066). Phase 7 re-stated 16A on MCR, on its band-violation and directional components and per window, and no admissible scoring flips a gate. The team's answer is D17 above.

### The ten phases

Phases 0 to 9 ran from 29 August to 12 September 2026 under one rule — *every generator parameter is fitted or tested on data, never stipulated* — and the six-step protocol of the plan: a literature review with a citation table, a pre-registration written before any run and never edited afterwards, an addendum recording every disconfirmation, runs saved with their seeds and generator hash, decisions recorded with the alternatives rejected, and regression tests locking each decision in.

| Phase | What it settled |
|---|---|
| **0** Verification and freeze | 149 reproduction rows on fresh seeds (97 reproduced, 5 in substance, 16 not, 31 documentary); **every headline review finding held**; the analyst `sqrt(5)` bug fixed, the silent overrides removed, the generator frozen under a hash manifest, the known-defect registry created |
| **E1.0** The shared data panel | The free substitutes downloaded (`datasets/`, git-ignored, re-downloadable via `tools/e1_0_data/`): **set A = 417** flag-free US names with full 2000–2024 histories, set B = 155 shorter. Ticker reuse flagged 86 of 673 series; only 4.7 % of departed names survive both screens, so every tail statistic in the programme is survivor-based |
| **1** Value and price structure | The start-price answer key removed — mechanism **C** (a hidden start of 100 plus a per-seed render scale on \$7.47–240.02); the team's provisional mechanism B **failed both registered rules**. Mean-zero jumps in x; burn-in 260 → **750 days**; μ_V 0.000228/day FIT; estimator C adopted alone after a recovery study rejected the other two |
| **2** Mispricing engine | Franke–Westerhoff reproduced from its paper and the units settled at source (**price scale 1**, a literature bug fix). SMM on 17 moments over 417 stocks: **no engine accepted**, and no FW engine beat the AR(1) out of sample, so **AR(1) + GJR-GARCH-t** was adopted under the pre-registered asymmetric rule. The flat-bias defect closed on the new engine |
| **3** Volatility | The whole block FIT: GJR **α 0.027, γ 0.058, β 0.932**, diffusive ν **6.65**, `sbar` **0.01509** by an exact variance-accounting identity to the panel's 0.0218; jumps **0.000583/day at σ_J 0.230** (v2 had 0.010/day at 0.03); phase multipliers from 1,592 drawdowns and 3,125 run-ups, realised closed-loop. IV rebuilt as a past-only filter with a FIT premium — the one-day panic step fell from z ≈ 7.7 to **0.12**. The engine refit gives **half-life 22.38 d [18.75, 32.64]** |
| **4** Events, schedule, controls, calendar | Durations, depths, front-loading, recovery and the post-top leg drawn from fitted quantile grids over **642 fast crashes** and **3,201 run-ups**; the earnings-quarter grid randomised per seed (93 % of the clock's excess removed); the sustained-bull control replaced by **definition A**, which repaired that scenario's coverage (0.044 → 0.374). The hazard's adoption was **withdrawn** when it was shown to have been measured against a state that did not exist, and the topped-share and rise-time criteria were retired as horizon- and template-dominated |
| **5** Observables | Every field re-anchored: the P/E multiple on 411 stocks and 61,843 stock-months, EPS and losses on 27,515 quarters, announcement lags on 27,242 filings, dividends on 10,666 stock-years, sentiment on a deconvolved news index, volume on 417 stocks. **The eighteen shown fields add +0.026 of R² for the mispricing where they added +0.39 — a 93 % reduction** — and the macro-phase clock's selectivity fell from +10.4 points to +1.8 |
| **6** Audits, checklist methodology, **16A** | Every checklist threshold given an empirical reference from **12,927 real 200-day windows**; every leakage gate derived from a permutation null or a Kalman bound; 30 known-answer tests; the criteria's own size and power measured (criterion B has no size at 200 paths, so the final checklist runs at 500 seeds per scenario). **16A not met**; the programme stopped for the team |
| **7** Targets, action, metrics | θ derived three ways — **θ_info 0.05**, **θ_cost 0.0020**, θ_var 0.0463 — with the first two co-primary; MCR decomposed into **B + D** against a realised ceiling of 0.0028 and a floor from six trivial policies; the bands checked against the environment's own risk and return (a Merton reading would collapse the three personas into one band, so the practitioner bands stay scored and Merton is reported); dividends paid into cash; the day-1 gate re-specified to the common start |
| **8** Harness and statistics | The stateful arm's four defects corrected (the mandate-offset covariate was **37–40× too large**); context length made a factor; **the v2 nested mixed model rejects a true null 36–58 %** of the time once the arm effect varies by model, so the two-way cluster bootstrap decides and the crossed model is descriptive; BY across families, BH within one; only the path-level sign flip holds size as a temporal null; the paid variance pilot (720 runs, \$144.66) sized the grid |
| **9** Sensitivity through the LLM harness | The roster timed, smoked and piloted; the reference distribution for model-level contrasts simulated and **R5** chosen; the three robustness criteria simulated before the stage produced a number (two do not behave as the plan assumes); the parameter ranking computed, selecting the **data-driven six** (the GARCH set, `sbar`, μ_V, the half-life, σ_V, the jump rate). The grid was specified and sized; **E9.4 was not run in the phase itself** |
| **10** Documentation | **Not done.** The claims ledger (`v2_1/CLAIMS_LEDGER.md`) does not exist, the deck and speaker script have not been regenerated, and `status/` still carries its 23 Aug snapshots. The history document is the part of it that landed |

### The main grid: the open-weight headline, stage 1

Phase 9's API roster was set aside — stage 1 as first designed priced at \$126,000, the Anthropic credit ran out mid-pilot, and the remaining budget was \$184.73 of OpenRouter credit. **Stage 1 of the headline instead ran on open weights served by our own vLLM 0.29.0 on HiPerGator B200s** (DECISION_LOG P9-11 … P9-19), at 64 in-flight calls per model, each configuration pinned by Hugging Face revision.

- **Nine models × 2,928 runs each = 26,352 runs** of 200 simulated days: 3 personas × (static, memory) × 4 scenarios × **122 seeds** (10001–10122, the same paths for every model), R = 1, T = 200, `Env_Code_Hash` 1d689aaf82a33a2e.
- Batch 1, submitted 24 Oct as SLURM array 47506868: Gemma 4 31B, Gemma 4 E4B, gpt-oss-20b, Muse Glimmer 30B, OLMo 3.1 32B, Ministral 3 14B. Batch 2, submitted 26 Oct as array 47800184 on the same cells: Llama 3.1 8B, Llama 3.1 70B, Phi-4, chosen as the models the comparable published studies run.
- The seed count is the paired-correct count at the plug-in σ_d — gpt-oss-20b's band-MAS 90 % limit of 0.1364 — giving power of at least 0.803 at Δ = 0.05 for every model in batch 1 and above 0.999 for batch 2.
- **`e9_4 --stages verify` passes: 2,928 of 2,928 present for all nine, 0 missing, 0 mismatched.** Seven models pass all 19 validation checks; Gemma 4 31B (38 parse fallbacks in 585,600 decisions) and Muse Glimmer 30B (2) fail only the zero-fallbacks check and keep them as model behaviour.
- The per-run CSVs are **not in this working tree**: they live on the cluster and in the private Kaggle dataset `finpersona-open-headline-stage1` (81,194 files, 7.6 GB — see `docs/KAGGLE_DATASETS.md`). What is tracked here is the manifests, the nine ledgers (one JSON row per run), the verification and validation reports, the sizing and the cluster logs, under `generated/v2_1/e9_4/`.

**Stage 1 is scored.** `generated/v2_1/e9_4/per_run.csv` holds **27,166 scored runs with 0 scoring errors**, and the confirmatory analysis registered in `v2_1/PREREG_PHASE_9_STAGE1_OPEN.md` §3 has been run: BH within each model's own family of 36 (3 personas × 4 scenarios × 3 tier-C metrics) through `tools/stats_v2.run_stats_v21`, preconditions clean (maximum parse-fallback share 0.0002; zero-trade 0 except Llama 3.1 70B at 6.2 %). **The memory effect's sign flips across models and within them**: Gemma 4 31B is worse under memory in 11 of its 12 cells (+0.0394 on band-MAS), Llama 3.1 70B better (−0.0990), and Llama 3.1 8B and OLMo 3.1 better in half their cells. **The one effect common to all nine is that memory raises ISFJ band-MAS**, |t| from 5.00 to 108.62 — the conservative persona conforms *less* when its mandate is re-injected. That is the load-bearing prediction in all four stage-2 pre-registrations.

### What runs after it

`v2_1/GRID_EXPERIMENT_PLAN.md` holds the stages with their cell arithmetic. Its state table and backlog are written as of 17 Sep and are overtaken on two points: the E0 dress rehearsal has run, and the `fingerprint()` keying bug it describes is fixed (the probe is built from a real manifest cell, so Track A verifies).

**Stage 2 opened on 30 October 2026** under four pre-registrations (`PREREG_PHASE_9_STAGE2_E2.md` … `_E5.md`), on four B200s for the week from 29 Oct, one SLURM array at a time so the four GPUs are never exceeded (`DECISION_LOG.md` P9-24 … P9-29). Each stage's array is sharded from the measured per-model cost in `e9_4/selection/cost.csv`, which took E2 from 72.5 % to 89.5 % of the allocation and sizes E3, E4 and E5 at 96.9 %, 94.4 % and 99.1 %.

| Stage | State |
|---|---|
| E1 headline | stage 1 done on nine open-weight configurations and **scored**; the API roster is set aside |
| E2 causal package (declarative and directive placebos, wrapper-only) | **ran 30 Oct** as array 48276232. **Five of six models complete**: 5,400 runs, verify 1,080/1,080 each with 0 missing and 0 mismatched, 86 parse fallbacks in 1,080,000 calls (all Gemma 4 31B, 0.0398 %). **Llama 3.1 8B stopped at the parse preflight** — 4 of its 6 `placebo_directive` calls fell back, because that placebo instructs *“State the date first … in full sentences”* and the model obeys it over the JSON contract. Re-running under deviation 1 of its pre-registration |
| E3 common-start slice | manifest built and pre-registered at 60 seeds; **queued behind E5**, 12 tasks, 39.2 GPU-h. It is the only design in which the salience shares are identified |
| E4 Track A (stated vs unstated target) | manifest built, keying fixed, pre-registered; **queued**, 10 tasks, 18.8 GPU-h |
| E5 parameter sensitivity, the data-driven six | **running** as array 48312120 since 30 Oct 12:50 UTC: 12 tasks, 103,680 runs over 12 levels, 225 GPU-h budgeted. Its default level is read from the 122 stage-1 seeds rather than re-run (P9-21), and every cell carries an `env_config` checked per run against a `Gen_Config_Hash`. This is Phase 9's actual purpose, and the robustness table (E9.5) needs it together with E1 |
| E6 context length, the decay thesis | **sizing pilot designed, built and REGISTERED 4 Nov** (`PREREG_PHASE_9_STAGE2_E6_PILOT.md`, P9-37): the factor's eight stateful arms × the headline's 12 cells × 8 seeds on the plan's four models (Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 8B, their windows now read), 3,072 runs, 108 GPU-h projected; E6 itself is sized from it; **not run** |
| E7 OCEAN vocabulary gradient | **designed, built and REGISTERED 4 Nov** (`PREREG_PHASE_9_STAGE2_E7.md`, P9-35): O1/O2 under static, memory and swapped at common start on the six E3 models, 1,440 runs each, manifest written, 23.5 GPU-h projected; the OCEAN mandates were not content-identical to the MBTI ones under v2.1 and are now (`agent/v2_prompts.MANDATE_COUNTERPART`); **not run** |
| E8 re-injection frequency k-sweep | **designed, built and REGISTERED 4 Nov** (`PREREG_PHASE_9_STAGE2_E8.md`, P9-39): the mandate injected every k-th day, k in {2, 5, 10, 20}, on the headline's cells and seeds with its memory and static runs as the endpoints, on the six of E2, E3 and E7, 2,880 runs each, 47.0 GPU-h projected; a replication of Li et al. (COLM 2024) on the design axis, stateless so the cadence acts through the portfolio state; **not run** |
| E9 mechanistic M2 / M3 | greenfield; see `MECH_INTERP_BRIEF.md` at the repo root. Gated on E2 |
| E10 the mandate stated once | **designed, built and REGISTERED 28 Nov** (`PREREG_PHASE_9_STAGE2_E10.md`, P9-71): the mandate in the system prompt with and without the daily block (`path_b_static`, `path_b_memory`) on E1's nine models, cells and 122 seeds, 26,352 runs, with guarded twins of E1's two arms for Gemma 4 E4B and Llama 3.1 8B and a ten-seed batch check on the other seven; 144.92 GPU-h projected; **submitted 2 Dec**: the batch check passed for all seven (P9-75), so no extra twins; **read 4 Dec** (P9-77, `E10_RESULTS.md`): the registered reading is **presence**. Stating the mandate once in the system prompt gives 0.48 to 1.32 of E1's band-MAS effect in all nine models, and the daily block then adds under half (in three it moves adherence back); stating once carries at least half of the block's corner rise in 7 of 11 collapsing pairs. 7 of 8 predictions hold, P6 fails; 128.43 GPU-h measured |
| E11 the reminder's wording | **designed, built and REGISTERED 28 Nov** (`PREREG_PHASE_9_STAGE2_E11.md`, P9-72): E1's memory arm with the block's mandate text without its action clause, in lower case, and as the band's numbers only, on the six of E2, E3, E7 and E8 at 60 seeds, 12,960 runs, 35.28 GPU-h projected; **submitted 2 Dec**, ran 03:52-12:37 UTC 4 Dec; **read 5 Dec** (P9-78, `E11_RESULTS.md`): all four predictions hold, so as registered the collapse is over-compliance in the strong sense and the recommendation is to remind with numbers. Without its action clause the block keeps 0.90 to 1.05 of E1's band-MAS effect in four of six models and the corner rise in 7 of 8 collapsing pairs (57.7 % of conservative runs at all cash, against 56.7 % under the default block); in lower case it keeps at least 0.62 in all six; stating only the band's numbers keeps every run off both corners and lowers band-MAS in all 72 cells. Two preconditions fail under the numbers (Llama 3.1 8B's fallback, Gemma 4 31B's zero trade) and are reported beside the claims; 29.64 GPU-h measured |
| The collapse read | **REGISTERED 28 Nov** (`PREREG_PHASE_9_COLLAPSE_READ.md`, P9-73): corner runs in the 89,472 runs of E1-E4 and E6-E8, secondary and descriptive, CPU only; **read 3 Dec** (P9-76, `COLLAPSE_READ_RESULTS.md`): C1 (the dose) and C2 (the content) hold in all three variants |

## The grid runner branch

The finalised environment also lives on the branch `synthetic-env-grid`, cut from `main` by deleting everything the main grid does not need: no phase reports, no pre-registrations, no decision log, no analysis tools, no v1 generator, no old results, no data panel. What stays is the generator and its fitted parameters, the harness, the scoring layer, the grid tooling, the tests and a README of its own. It exists so that a long run happens against a small, reviewable surface, with no doubt about which code produced it. It is a branch of this repository and not a fork, and **the two branches are level**: the pre-grid freeze and the pre-grid build were both ported (`d01eda7`, `2151cb5`), so the freeze manifest reports the same `Env_Code_Hash` **1d689aaf82a33a2e** over the same 30 files on both, and the 95 path configurations reproduce the frozen reference with 0 changed. Nothing is developed there that is not also here.

```
git checkout synthetic-env-grid     # the runner branch
git checkout main                   # back to the full project
```

## Regenerating results

```
python -m tools.freeze_manifest --check                             # the v2.1 freeze (tests/v2_freeze_manifest.json)
python -m tools.path_hashes --out ph.json                           # the 95-configuration fixture
python -m pytest tests/ -q                                          # test_leakage_ci.py is slow; the registry prints at the end
python -m tools.gen_table2 --env v2                                 # generated/table2_v2_from_code.*
python -m evaluation.stylized_facts --env v2 --seeds 500 --T 200    # the checklist at the Phase-6 seed count
python -m evaluation.leakage_audit  --env v2 --seeds 50  --T 200    # generated/leakage_audit_v2.md
python -m tools.l5_report                                           # generated/l5_observables_oracle.*
python -m tools.verify_v2_findings                                  # generated/v2_1/findings_reproduction.md (Phase 0, ~11 min)
python -m tools.regen_checklist_md --check                          # checklist .md footers vs CSVs
python -m tools.history_figures && python -m tools.history_docx      # the history document and its 33 figures
```

The grid, against the frozen environment:

```
python -m tools.phase9.e9_4_grid --stages manifest_open             # or manifest, manifest_open_b2
python -u -m tools.phase9.e9_launch --manifest docs/env_v2/generated/v2_1/e9_4/manifest_headline_open.json
python -m tools.phase9.e9_4_grid --stages verify,score,status       # score needs results_v2/ present
python -m tools.stats_v2                                            # the registered contrasts
```

Each phase's own experiments are re-run from its tool package: `python -m tools.phase<k>.<experiment>`, named in that phase's report beside every number it produced.
