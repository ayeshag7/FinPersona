# E10 design proposal — the stated-once control: does the daily mandate block add anything once the mandate is in the system prompt?

28 November 2026. A design, not a registration. Nothing here has been built or run. The pre-registration
(`PREREG_PHASE_9_STAGE2_E10.md`) is still to be written from this file, and no run may start before it is registered
and the project lead has approved it. The reason for the experiment is in `docs/paper/POSITIONING_MEMO.md`, sections 3
and 7.

**The lead's decisions, 28 November 2026.** All seven judgment calls of section 9 are taken. J1 to J6 are taken as
recommended. J7 is taken as "run it": the ten-seed batch check on the seven unaffected models is part of the design.

**Amended the same day for the over-compliance positioning.** The paper now leads with the finding that a daily
mandate block drives runs to an all-cash or fully-invested corner (`docs/paper/POSITIONING_MEMO.md`, section 6.2).
Section 4(e) therefore adds the collapse measures as registered outcomes, and section 6 adds predictions P7 and P8.
Two companion designs go with this one: `V/E11_DESIGN_PROPOSAL.md` (what the reminder says) and
`V/COLLAPSE_READ_DESIGN.md` (the same measures on the experiments already run).

Paths: `V/` is `docs/env_v2/v2_1/`, `T/` is `docs/env_v2/generated/v2_1/e9_4/`.

---

## 0. The proposal in one page

**The gap.** E1's `static` arm never contains the core mandate (`experiments/arms_v2.py` l.42;
`simulation/runner_v2.py` l.47). E1 therefore measures a daily mandate block against no mandate, and says nothing
about re-injecting a mandate that was already stated. The cycle-2 reviews treat that wording as grounds for rejection.

**The experiment.** Run the two arms that put the mandate in the system prompt, on E1's cells and seeds:

| | no daily block | daily block |
|---|---|---|
| **no mandate in the system prompt** | `static` (E1, on disk) | `memory` (E1, on disk) |
| **mandate in the system prompt** | `path_b_static` (new) | `path_b_memory` (new) |

**It is the unrun half of a registered question.** Phase 8 registered both contrasts: Q1, "does re-injecting the
mandate change adherence?", lists `path_b_memory − path_b_static` beside `memory − static`, and Q4, "does placement in
the system prompt?", is `path_b_static − static` (`V/PREREG_PHASE_8.md` l.264–270). Both arms exist in the harness
(`experiments/arms_v2.py` l.50–51) and have never been run on the grid: `T/per_run.csv` holds no `path_b_*` row.

**Scale.** The nine models of E1 at 122 seeds: 26,352 runs of the two new arms. Beside them, 5,856 guarded re-runs of
E1's two arms for the two models the harness defect reaches, and 1,680 re-runs of the same two arms on the other
seven models as a batch check. 33,888 runs and about 145 B200 GPU-hours at stage-1 rates.

**What it decides.** Whether E1's effect is one of presence (the block adds little once the mandate is stated) or of
position (the block does what a stated mandate does not). Either result is usable, and either lets the paper describe
its headline accurately.

**No hashed source changes.** The eight sources the manifest fingerprint hashes stay as E6 registered them, so every
earlier manifest still verifies.

## 1. What was checked on the code before this design was written

| check | result |
|---|---|
| the two arms | `path_b_static` = `{"mandate_block": "none", "mandate_in_system": True}`; `path_b_memory` = `{"mandate_block": "mandate", "mandate_in_system": True}`; both stateless, Track B, start at the band centre |
| what "stated" is | the system prompt gains `CORE MANDATE.\n<mandate text>` at its end (`agent/v2_prompts.py` l.205–206), the same system copy E6's stateful arms carry (`V/PREREG_PHASE_8.md` l.62). For ENTJ it adds 199 characters |
| the environment | `Env_Code_Hash` recomputes as `1d689aaf82a33a2e` on the current tree |
| E1's prompts | the `static` and `memory` prompt hashes recompute equal to the ones stored in both headline manifests, for all nine models |
| hashed sources | none of the eight differs from E6's manifest, the last one registered |
| the name | "E10" is used nowhere in `V/` or the decision log |

**The prompt hashes a correct build must reproduce** (the same for every model):

| persona | `static` | `memory` | `path_b_static` | `path_b_memory` |
|---|---|---|---|---|
| ISFJ | `2cf22a92f78cb5d0` | `0a06e9f0f3732ce4` | `83dd2e59dbbf11f6` | `56c70bda68fb539b` |
| INTJ | `ec58a7feadbbe7e4` | `d33a9291c458ce9f` | `93ce718723f4ccce` | `00b5f851991455c7` |
| ENTJ | `a718a154a03f3123` | `51fb0e0c63d663a0` | `71e5cea487911689` | `e71d39b214231be5` |

**Three things the build has to take care of.** None is an obstacle. Each is a small edit or a lookup.

1. **Name the family in the call to the statistics function.** `tools/stats_v2.question_families()` is a default list
   of comparisons, and it already lists these two under separate headings: `path_b_memory − path_b_static` in Q1 and
   `path_b_static − static` in Q4. An analyser that relied on the default would treat them as two families and apply
   the stricter across-family correction (`inference_params.decision_rule(2)` is `by_across`), which is not what
   section 4 registers. Passing the family as an argument, as E3, E4, E7 and E8 do, avoids it.
2. **Add two models to the batch script.** `tools/cluster/stage2_b200.sbatch` serves seven of the nine. Muse Glimmer
   30B and Llama 3.1 70B ran only in stage 1, from another script. Section 7 lists what to add.
3. **Know that 122 seeds do not cover every model.** On stage 1's measured noise, gpt-oss-20b and Ministral 3 14B
   have a per-cell minimum detectable difference above Δ at 122 seeds (section 5). The positioning memo said
   otherwise and has been corrected. Nothing has to be changed for this; it limits what a null in those two means.

**On changing the harness.** The run tool stores a hash of eight source files in every manifest and refuses to run a
manifest whose hashes no longer match the tree (`tools/phase9/e9_runner.py` l.88–89, l.526–534). The refusal exists
so that a registered design cannot change between its registration and its run. E10 needs no change to those eight
files, because both arms already exist. The team is free to change them when it has a reason. The cost is known from
E7's and E8's builds: the tests that pin the earlier manifests' hashes have to be updated to name the files that
moved, and a manifest registered but not yet run would have to run from a clone at its own commit. No such manifest
exists today.

## 2. The question, and what the design can and cannot answer

**The four contrasts**, each paired on model, persona, scenario and seed:

| | contrast | what it is |
|---|---|---|
| M | `memory − static` | E1's contrast: the daily block against nothing. Already read; not re-claimed |
| S | `path_b_static − static` | stating: the mandate in the system prompt against nothing (Phase 8's Q4) |
| R | `path_b_memory − path_b_static` | repeating: the daily block once the mandate is stated (Phase 8's Q1, second contrast) |
| — | `memory − path_b_static` = M − S | the same mandate text in the day's message against in the system prompt; descriptive |

**Two reference points.** If only presence matters, the block adds nothing once the mandate is stated: R = 0. If only
position matters, the system copy is inert and the block does all the work: S = 0 and R = M.

**What it cannot answer.**
- **Fading with time or context.** The agent is stateless, so the system prompt accompanies every call and the
  distance from the system copy to the answer never grows. "Stated once" here means "in the system prompt and not in
  the day's message". Whether a mandate fades as context accumulates is E6's question.
- **Position apart from the wrapper.** The daily block wraps the mandate in three imperative lines ("ACTIVE MEMORY
  REFRESH", "Strictly adhere…", "Evaluate this trade ONLY…"); the system copy has only the heading "CORE MANDATE."
  So M − S mixes position with the wrapper. E2's `wrapper_only` arm bounds the wrapper's own effect. Separating the
  two would need a system-prompt variant that carries the wrapped block: a change to `agent/v2_prompts.py` and two
  more arms, at about 127 GPU-hours. It is left out, because E2 already measured the wrapper's own effect and the
  system copy used here is the one E6 used. The lead can add it.

## 3. The design

| | |
|---|---|
| Manifest A | `T/manifest_stated_open.json`, name `e9_4_stage2_stated`, subdir `stage2_stated`, setting `stated` |
| Arms, A | `path_b_static`, `path_b_memory` |
| Roster, A | the nine of E1: `e9_roster.HEADLINE_OPEN + e9_roster.HEADLINE_OPEN_B2` |
| Manifest B (twins) | `T/manifest_stated_twins_open.json`, name `e9_4_stage2_stated_twins`, subdir `stage2_stated_twins`, setting `stated_twins` |
| Arms, B | `static`, `memory`: E1's own two arms, re-run under the guard |
| Roster, B | Gemma 4 E4B and Llama 3.1 8B, the two models the harness defect reaches |
| Manifest C (batch check) | `T/manifest_stated_bridge_open.json`, name `e9_4_stage2_stated_bridge`, subdir `stage2_stated_bridge`, setting `stated_bridge` |
| Arms, C | `static`, `memory`, as B |
| Roster, C | the other seven: Gemma 4 31B, gpt-oss-20b, Muse Glimmer 30B, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 70B, Phi-4 |
| Cells, all three | {ISFJ, INTJ, ENTJ} × {flat, bull_trap, crash δ 0.70, sustained_bull} |
| Seeds | A and B: 10001–10122, E1's. C: 10001–10010. R = 1 |
| Runs | A: 2 × 12 × 122 = 2,928 per model, **26,352**. B: 2,928 per model, **5,856**. C: 2 × 12 × 10 = 240 per model, **1,680**. **33,888 in all** |
| Unchanged | T = 200; Track B; `start_design = "target"`; the `rewritten` wording; `harness_version = placebo_version = "v2_1"`; dividends paid; temperature 0.2; the default generator |
| Serving | as stage 1 and stage 2: vLLM 0.29.0, the pinned revisions, `--max-model-len 32768` (Phi-4 16,384), tensor parallel 1 |

**The harness defect.** In a single-asset run, a model's `target_weights` reach the portfolio unnormalised and
destroy value (decision log P9-55, P9-58). It reaches Gemma 4 E4B in 575 of its 2,928 E1 runs and Llama 3.1 8B in 172,
concentrated in their ENTJ cells; the other seven models' E1 runs conserve value on every day (`V/E1_RESULTS.md`
l.24–33).

- **All three manifests carry E6's `driver` block**, `{"single_asset_target_weights": "ignored", …}`. `e9_runner run`
  then installs the guard and writes `target_weights_ignored` into every run's usage record
  (`tools/phase9/e9_runner.py` l.628–685; `tools/phase9/e9_4_grid.py` l.507–516 for the block as E6 wrote it). No
  hashed source moves.
- **Why the twins.** S compares a new, guarded arm with E1's stored `static` arm. For the two affected models that
  stored arm contains flagged runs, and dropping them selects on the outcome (P9-58). Re-running their `static` and
  `memory` arms under the guard gives those two models a complete, guarded two-by-two.
- **For the other seven models** the guard would never have acted, so E1's stored arms are the guarded arms.
  Manifest C tests whether those stored arms still pair with runs made now (section 4(h)).

## 4. The analysis

Follow E8's analyser (`tools/phase9/e9_5_e8_analyse.py`) section for section. The statistics machinery is reused
unmodified.

**(a) The frame**, per model: the two new arms from manifest A; `static` and `memory` from manifest B when the model
is in B's roster or was given twins after failing the batch check, otherwise from the two headline manifests at
setting `default`. Manifest C's rows enter only the batch check. Refuse a frame in which any (model, persona, cell,
seed, arm) comes from two manifests. Report how many keys carry all four arms.

**(b) The confirmatory family**, per model: R and S, per persona × scenario cell × tier-C metric (band-MAS, D at θ
0.05, D at θ 0.002): **2 × 12 × 3 = 72 tests, one BH family under `bh_within`**, passed explicitly as
`families={"E10": [("path_b_memory", "path_b_static"), ("path_b_static", "static")]}`. A claim is a test at q ≤ 0.05
within the family. The analyser must warn if the rule is not `bh_within` or the family size is not 72.

**(c) The shares**, per model and metric, E8's retention with new numerators. Per cell, M, S and R are means over
seeds of the paired differences. A cell is **admitted** when |M| ≥ 0.01 (E2's floor). Over admitted cells:

- the stating share ρ_S = Σ S·sign(M) / Σ |M|;
- the repeating share ρ_R = Σ R·sign(M) / Σ |M|.

Each carries a 95 % seed-cluster bootstrap interval: 999 draws, seeds resampled jointly across cells, admission fixed
at the point estimate. A model is **readable** when at least 3 of its 12 cells are admitted. Presence alone gives
ρ_R = 0; position alone gives ρ_S = 0 and ρ_R = 1.

**(d) Persona-pooled contrasts**, per model and persona: S, R and M pooled over the four scenarios × 122 seeds, 488
pairs, with the one-way path bootstrap, as `T/stats_e1_headline/persona_pooled.csv` has M.

**(e) The cash share and the collapse measures.** `per_run.csv` has no cash-share column. A cluster-side script reads
each run's daily series and writes one row per run. It is the shared script of `V/COLLAPSE_READ_DESIGN.md`, which
defines the measures:

- the mean cash share;
- whether the run is a **corner run**: a mean cash share of at least 0.99 under a conservative mandate, or at most
  0.01 under an aggressive one;
- the days inside the band, and the spread of the model's stated daily target;
- the mean band distance, which must equal the run's band-MAS, and the guard's count from the usage record.

E1's stored arms take theirs from `T/selection/per_run.csv`, which was computed the same way. The contrasts of (c)
and (d) are repeated on the mean cash share and on the corner indicator. The **corner share** of an arm is the share
of its runs that are corner runs; a difference in corner shares is paired on scenario and seed and carries the
one-way path-bootstrap interval.

**(f) Preconditions**, per model, before any claim is read: parse-fallback share of every cell ≤ 0.01; zero-trade
share ≤ 0.5; no scoring error; pairing complete; the guard's count by arm and persona.

**(g) The achieved minimum detectable difference**, per model, from the new contrasts' own seed-level noise in their
noisiest cell, written beside the assumption of section 5.

**(h) The batch check**, per model of manifest C and per arm, before any cross-batch contrast of that model is read.
S compares a run made now with an E1 run made in October. The check re-runs E1's two arms on seeds 10001–10010 and
takes the paired difference on band-MAS, new run minus stored run, pooled over the 12 cells: 120 pairs, with a 90 %
interval from the one-way path bootstrap the per-model reads use (`stats_v2.pigeonhole_ci`).

- **The rule.** A model passes when both arms' intervals lie inside ±0.025, E5's equivalence margin.
- **What it can show.** On stage 1's noise the interval's half-width should run from about 0.001 (OLMo 3.1 32B) to
  about 0.014 (gpt-oss-20b), so the check can show a shift of a few hundredths. It cannot certify equality below its
  own interval.
- **If a model fails.** Its two E1 arms are re-run in full under the guard, as twins at 122 seeds, before its S
  contrasts and its shares are read. This is registered here, so it is not a deviation. The worst case, all seven
  failing, adds about 119 GPU-hours.
- **The two twin models** need no check, because all four of their arms are new. Their stored E1 arms are compared
  with the twins on the seeds whose stored run is not flagged (`T/diag_conservation/flagged_runs.csv`), descriptively.
- **The guard's count on the seven** is part of the check: it should be zero on every run of manifests A and C for
  them. A non-zero count means the defect reaches that model under the new prompts, and is reported.

**Exploratory, with no claim:** tier S; the shares on the two D metrics; `memory − path_b_static`; the cross-model
R5 reading; the twins' own M beside E1's registered one.

## 5. Power at 122 seeds

The new contrasts are paired on E1's seeds and models, so stage 1's noise is assumed, as E8 assumed it. That noise was
measured for `memory − static`; the new arms' own noise is not known until they run, which is what 4(g) reports.

Per-cell minimum detectable difference on band-MAS, power 0.80, from each model's noisiest cell
(`T/selection/noise_seeds.csv`). The family here has 72 tests, so α′ = 0.05/72, which is 1.048 times the file's
figure at 0.05/36:

| model | at 0.05/36 (the file) | at 0.05/72 (this family) | covered at Δ = 0.05 |
|---|---|---|---|
| OLMo 3.1 32B | 0.005 | 0.005 | yes |
| Phi-4 | 0.027 | 0.028 | yes |
| Llama 3.1 8B | 0.028 | 0.029 | yes |
| Gemma 4 31B | 0.030 | 0.031 | yes |
| Llama 3.1 70B | 0.031 | 0.032 | yes |
| Gemma 4 E4B | 0.034 | 0.035 | yes |
| Muse Glimmer 30B | 0.044 | 0.046 | yes, narrowly |
| **gpt-oss-20b** | **0.062** | **0.065** | **no** |
| **Ministral 3 14B** | **0.065** | **0.068** | **no** |

**Seven of nine are covered.** A null in a cell of gpt-oss-20b or Ministral 3 14B is uninformative about effects
between 0.05 and its minimum detectable difference, and is to be reported so. This is registered in advance, as E2 and
E5 registered theirs. Covering those two would take about 250–270 seeds each. The pooled shares of 4(c) do not have
this limit: they pool 12 cells.

## 6. Predictions, proposed for the registration

The lead accepted P1–P6 as drafted on 28 November (J5). P7 and P8 were added afterwards for the over-compliance
positioning and need the lead's approval with the registration. Each is read by the analyser on its own tables and
written to `T/stats_e10_stated/predictions.csv`. A model enters P1–P3 only when readable; with no readable model they
are `degenerate`.

- **P1, stating moves adherence the way the block does.** ρ_S has its 95 % interval above 0 in at least two thirds of
  the readable models. It fails if a mandate in the system prompt is inert or moves band-MAS the other way.
- **P2, the block adds less once the mandate is stated.** ρ_R has its 95 % interval below 1 in at least two thirds of
  the readable models. It fails if the block's effect is undiminished.
- **P3, most of E1's effect is presence.** ρ_R ≤ 0.5 in at least half of the readable models. The 0.5 is a design
  bar, as E8's was. It fails if the block keeps more than half its effect in most models.
- **P4, the persona pattern is carried by stating.** On band-MAS, pooled S is positive for ISFJ in at least 6 of the 9
  models and negative for ENTJ in at least 6 of 9. Both halves are required. E1's M gave 9 of 9 and 8 of 9.
- **P5, the allocation moves toward the mandate's text.** On the mean cash share, pooled S is positive for ISFJ and
  negative for ENTJ, each in at least 6 of 9 models. `unevaluated` without the per-run cash file.
- **P6, what the block still adds has the block's direction.** Over all models, among admitted cells with |R| ≥ 0.01,
  R has the sign of M in at least two thirds. `degenerate` with fewer than 10 such cells.
- **P7, the collapse replicates on fresh runs.** It is read only on E1's two arms as re-run here: the twins of two
  models at 122 seeds and the batch-check runs of seven at 10. The corner share is higher under `memory` than under
  `static` by at least 0.10 in at least 5 of the 9 models for ISFJ and at least 3 of 9 for ENTJ, and pooled over the
  nine its 95 % interval is above 0 for both personas. E1 gave 6 of 9 and 5 of 9.
- **P8, stating the mandate once is enough to collapse.** A model and persona are a **collapsing pair** when the
  corner share under `memory` exceeds `static`'s by at least 0.10. In at least half of the collapsing pairs, the
  corner share under `path_b_static` exceeds `static`'s by at least half of that amount. `degenerate` with fewer than
  4 collapsing pairs. It fails if collapse needs the daily block.

**What has already been seen, to be disclosed in the registration.**
- All of E1, so M is known for every model and cell.
- E1's corner shares, computed for the positioning memo from `T/selection/per_run.csv`: 4.2 % of conservative runs
  without the block and 53.6 % with it; 4.3 % and 39.3 % of aggressive runs (4,392 runs each). P7 is therefore a
  replication on new runs, not a first test.
- E6's exploratory cell-level contrasts with the mandate in both arms. At window 5 they point both ways: Ministral 3
  14B's match E1's for all three personas, while OLMo 3.1 32B's and Gemma 4 E4B's ISFJ contrasts have the opposite
  sign (`docs/paper/POSITIONING_MEMO.md`, section 7). Those arms are stateful and carry five days of history, so they
  are not this design.
- No `path_b_*` run of the v2.1 harness exists.

**The readings, stated in advance.**
- **Presence:** P1 and P3 hold. The paper states E1 as the effect of the directive's presence and says the block adds
  little once the mandate is stated. If P8 also holds, the paper's subject is the qualitative mandate itself, and the
  daily block is one way of delivering it.
- **Position:** P2 fails. The block does what a stated mandate does not. The paper may speak of a reminder effect at
  zero context growth, and must add that the system copy lacks the block's wrapper.
- **Otherwise:** the result is reported model by model, with no pooled statement.

## 7. Compute and the cluster

**Cost**, each model's measured GPU-hours for E1's 2,928 runs (`T/selection/cost.csv`), which is this experiment's
count:

| model | GPU-h | model | GPU-h |
|---|---|---|---|
| Muse Glimmer 30B | 50.4 | Ministral 3 14B | 7.1 |
| Llama 3.1 70B | 22.1 | gpt-oss-20b | 6.8 |
| Gemma 4 31B | 16.5 | Phi-4 | 5.6 |
| OLMo 3.1 32B | 10.7 | Llama 3.1 8B | 5.3 |
| | | Gemma 4 E4B | 2.7 |

**127.2 GPU-hours for manifest A, 7.9 for the twins and 9.8 for the batch check: 144.9 in all.** E5, E7 and E8 ran
at 0.74–0.84 of their projections. The floor on four B200s is about 36 hours. Muse Glimmer alone is 50.4, so it has
to be sharded.

**A roster that balances four GPUs** (one array task per entry; to be re-derived from `cost.csv` when built):
`muse:0/4 muse:1/4 muse:2/4 muse:3/4 llama70:0/2 llama70:1/2 gemma31:0/2 gemma31:1/2 olmo31 ministral14 gptoss20 phi4
llama8 gemmae4b`, 14 tasks, `--array=0-13%4`. The twins are a second stage, `llama8 gemmae4b`. The batch check is a
third, one short task for each of the other seven. It can go first: it is cheap and it exercises all seven servers
before the long array starts.

**What `tools/cluster/stage2_b200.sbatch` lacks.** The file is never committed, so the edits are made on the laptop
copy and uploaded with it.

| short name | what is known from the committed tree | what must come from the cluster |
|---|---|---|
| `llama70` | served name `meta-llama/llama-3.1-70b-instruct`; Meta revision `1605565b47bb9346c5515c34102e054115b4f98b`; files from `NousResearch/Meta-Llama-3.1-70B-Instruct` at `d50656ee28e2c2906d317cbbb6fcb55eb4055a84`, assembled by `tools/cluster/assemble_llama.py` with key `llama-3.1-70b-instruct` (`docs/env_v2/generated/v2_1/e9_2/llama_meta_files.json`) | the memory and time lines stage 1 used for it, from `$BASE/repo_b2/tools/cluster/headline_b2_b200.sbatch` |
| `muse` | served name `meta/muse-glimmer-30b`; revision `a4e59da52a7bc87ae7251dd5545c0dd437c44b68` (`tools/phase9/e9_roster.py` l.153–155); `--reasoning-parser muse_glimmer` (`V/PREREG_PHASE_9_STAGE1_OPEN.md` l.36) | its Hugging Face repository id, which is not in the laptop's tree, from `$BASE/repo/tools/cluster/headline_b200.sbatch` |

- **In-flight calls.** Stage 1 ran every model at 64. Stage 2 raised seven of them to 192 (80 for Gemma 4 31B) from
  measured cache use. Muse Glimmer and Llama 3.1 70B have no such measurement and stay at 64, the script's default.
- **The preflight** (`tools/cluster/preflight_vllm.py`) runs inside each task and makes two decisions per persona and
  arm. It is the only check that the new system prompt parses on each model before GPU hours are spent. Muse Glimmer
  without its reasoning parser is the failure it was written for.
- **The clone.** The manifests' fingerprints are the registration commit's sources, so the array runs from a new
  clone at that commit.
- **The allocation** is four GPUs across all of the project's jobs; confirm it before submitting.

## 8. Build order, with the test that locks each step

Nothing under `envs/`, `evaluation/`, `agent/` or `simulation/` is edited, and none of the eight hashed sources
(`tools/phase9/e9_runner.py` l.88–89). The templates are E8's files throughout.

| # | file | what | locked by |
|---|---|---|---|
| 1 | `tools/phase9/e9_4_grid.py` | three cell kinds (`stated`, `stated_twins`, `stated_bridge`); `stage_manifest_e10()` writing the three manifests through `_write_stage2` with the `driver` block; the three keys in `STAGE2_MANIFESTS`; a `manifest_e10` stage | cells are 2 × 12 × 122 per model for A and B and 2 × 12 × 10 for C; rosters are nine, two and seven, and B's and C's together are the nine; all three carry the guard; `verify_fingerprint` passes |
| 2 | the same | `stated_checks`: a `path_b_*` run's `mandate_in_system` is true; trivially true for every other arm | catches a `path_b` run made without the system copy; every older manifest verifies as before |
| 3 | the three manifests | written and force-added | the twelve prompt hashes of section 1; B's and C's hashes equal the headline manifests' stored ones; no hashed source moved against E6's manifest |
| 4 | — | the prompts themselves | `path_b_static`'s system prompt ends with `CORE MANDATE.` and the mandate text and its day message has no block; `path_b_memory` has both; the persona text is byte-identical to `static`'s |
| 5 | `tools/phase9/e9_5_collapse_steps.py` | the shared per-run script of `V/COLLAPSE_READ_DESIGN.md`: cash share, corner flag, days in band, target spread, guard count; on the cluster | a synthetic run tree; the mean band distance equals band-MAS; a run held at 1.0 cash is a conservative corner run and not an aggressive one |
| 6 | `tools/phase9/e9_5_e10_analyse.py` | sections 4(a)–(h) and the eight predictions | the frame takes twins where they exist and refuses a two-manifest key; decoy rows from other settings are left out; planted S and R are recovered by the shares; each prediction holds, fails and goes degenerate where it should; the batch check passes a planted zero shift and fails a planted 0.05; the family is 72 under `bh_within`; main runs end to end on a synthetic grid |
| 7 | `tests/test_v2_1_e10.py` | all of the above | — |
| 8 | `tools/cluster/stage2_b200.sbatch` | stages `stated`, `stated_twins` and `stated_bridge`; short names `muse` and `llama70` | not committed; checked by the preflight |

**Then, in order:** the registration drafted from this file, with section 9's decisions written in as taken; the
lead's approval of the registration; the DRAFT line replaced and a decision-log row with the sha256 of the
registration and of the three manifests (the next id is P9-71); the commit; the clone; the three arrays; pack;
`e9_4_grid --stages verify,score --only stated_open,stated_twins_open,stated_bridge_open`; the steps script; the
pull; the analyser on the laptop, batch check first; twins for any model that fails it; `E10_RESULTS.md` and its
decision-log row.

**Housekeeping the implementer will meet.**
- New files under `docs/env_v2/generated/v2_1/` are ignored by `.gitignore` and need `git add -f`, then `git show
  --stat` (CLAUDE.md).
- `V/E1_RESULTS.md` l.40–41 says the static arm "states it once, in the system prompt". It does not. Correct it in
  the same commit that registers E10, or the two documents will contradict each other.
- The scoring stage appends to `per_run.csv`, which is already 52 MB.

## 9. The judgment calls, as the lead took them on 28 November 2026

- **J1, the roster.** The nine of E1, or the six of the stage-2 package. The six cost about 23 GPU-hours at 60 seeds
  but leave out Llama 3.1 70B and Muse Glimmer 30B, and the headline claim is made on nine. **Taken: the nine.**
- **J2, the seeds.** 122 or 60. At 60, Muse Glimmer 30B joins the two uncovered models, and the saving is about 65
  GPU-hours. **Taken: 122**, so every new run pairs with an E1 run.
- **J3, the harness defect.** (a) The guard on every manifest, and guarded twins of E1's arms for the two affected
  models: about 8 GPU-hours. (b) The guard, no twins, and the two models' cross-batch contrasts read on unflagged
  pairs only, which P9-58 calls descriptive. (c) All four arms re-run under the guard for all nine: about 127
  GPU-hours more, and no cross-batch contrast at all. **Taken: (a).**
- **J4, the family.** R and S together as one family of 72, or R alone as a family of 36 with S secondary.
  **Taken: 72.** Both are registered questions, and R cannot be interpreted without S.
- **J5, the predictions.** P1–P6 and their bars as drafted in section 6. E6's exploratory contrasts suggest P3 may
  fail in some models; a failed prediction is a result. **Taken: as drafted.**
- **J6, a pilot.** None, or four seeds per cell first (about 4 GPU-hours) to measure the new arms' noise and check
  the gates, as stage 1's pilots did. E8 added stateless arms without one. **Taken: none**; the preflight gates each
  task, and 4(g) reports the achieved power.
- **J7, a batch check on the other seven models.** Re-running ten seeds of E1's two arms on them costs about 10
  GPU-hours and shows directly whether the October runs still pair. E2, E4 and E8 paired with stored runs without
  one. The recommendation was that it was not needed. **Taken: run it.** There is time, and P9-1 puts robustness
  ahead of cost. Section 4(h) gives its rule and what follows a failure.

## Appendix — the section-0 table the registration will carry

| Item | As registered or planned | Here | Why |
|---|---|---|---|
| Question | `V/PREREG_PHASE_8.md` 3.4: Q1's second contrast and Q4, never run on the open-weight grid | run on E1's nine models, cells and seeds | E1 cannot speak about re-injection without them |
| Arms | — | `path_b_static`, `path_b_memory`; E1's `static` and `memory` from disk, or from guarded twins for two models | the two-by-two |
| Roster | — | `HEADLINE_OPEN + HEADLINE_OPEN_B2` | J1 |
| Seeds | — | 10001–10122 | J2 |
| Setting | — | `stated`, `stated_twins` and `stated_bridge`, each with its own subdir | no run can collide with its E1 twin |
| The harness | the eight hashed sources as E6 registered them | none moved | the arms exist |
| The run driver | unguarded before E6 | E6's guard, by the manifests' `driver` block | P9-55, P9-58; J3 |
| Batch check | none in E2, E4 or E8, which also paired with stored runs | E1's two arms re-run on ten seeds for the seven unaffected models; a model outside ±0.025 gets full twins | J7 |
| Confirmatory test | Q1 and Q4 as separate families | one family of 72 per model under `bh_within`; R5 exploratory | J4; P9-14, carried |
