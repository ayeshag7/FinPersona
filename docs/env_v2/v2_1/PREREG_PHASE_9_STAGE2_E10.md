# Pre-registration — Phase 9, stage 2, E10: the stated-once control (does the daily mandate block add anything once the mandate is in the system prompt?)

**REGISTERED 28 Nov 2026** (`DECISION_LOG.md` P9-71), from the draft of the same day.
* P9-71 records this file's sha256 and the three manifests' of section 2, before any run of the manifests exists.
* It is written from `E10_DESIGN_PROPOSAL.md` as amended on 28 Nov 2026, with the lead's seven decisions of that day
  (J1–J7) written in as taken (section 9).
* **Approved by the lead with this file, 28 Nov 2026:** predictions P7 and P8 (section 4), and the eight readings the
  build had to fix where the design left a choice (section 9, B1–B8). Registration changed no design choice of the draft.
* **It starts when the lead says so.** Nothing has been submitted (section 7).
* Where it changes `PREREG_PHASE_8.md` 3.4 or `PREREG_PHASE_9.md` 4.1, section 0 names the change. Everything those
  documents fix that section 0 does not name stands.

**What has been seen.**
* All of E1, so M = memory − static is known for every model and cell (`E1_RESULTS.md`).
* E1's corner shares, computed for the positioning memo from `e9_4/selection/per_run.csv` (4,392 runs per persona and
  arm): 184 conservative runs of 4,392 at the corner without the block (4.2 %) and 2,355 with it (53.6 %); 188 aggressive
  runs (4.3 %) and 1,725 (39.3 %). **P7 is therefore a replication on new runs, not a first test.**
* E6's exploratory cell-level contrasts with the mandate in both arms. At window 5 they point both ways: Ministral 3
  14B's match E1's for all three personas, while OLMo 3.1 32B's and Gemma 4 E4B's ISFJ contrasts have the opposite sign
  (`docs/paper/POSITIONING_MEMO.md` 7). Those arms are stateful and carry five days of history, so they are not this
  design.
* No `path_b_*` run of the v2.1 harness exists: `e9_4/per_run.csv` holds none.

Paths: `V/` is `docs/env_v2/v2_1/`, `T/` is `docs/env_v2/generated/v2_1/e9_4/`.

---

## 0. What this file changes

| Item | As registered or planned | Here | Why |
|---|---|---|---|
| Question | `V/PREREG_PHASE_8.md` 3.4: Q1's second contrast (`path_b_memory − path_b_static`) and Q4 (`path_b_static − static`), never run on the open-weight grid | run on E1's nine models, cells and seeds | E1 cannot speak about re-injection without them |
| Arms | — | **`path_b_static`, `path_b_memory`**; E1's `static` and `memory` from disk, or from guarded twins for two models | the two-by-two of section 1 |
| Roster | — | `e9_roster.HEADLINE_OPEN + HEADLINE_OPEN_B2`, the nine of E1 | J1 |
| Seeds | — | 10001–10122, E1's | J2 |
| Settings | — | `stated`, `stated_twins` and `stated_bridge`, each with its own subdir `stage2_<setting>` | no run can collide with its E1 twin |
| The harness | the eight hashed sources as E6 registered them | **none moved** | both arms exist (`experiments/arms_v2.py` l.50–51) |
| The run driver | unguarded before E6 | E6's guard on every manifest, by its `driver` block | P9-55, P9-58; J3 |
| Batch check | none in E2, E4 or E8, which also paired with stored runs | E1's two arms re-run on ten seeds for the seven unaffected models; a model outside ±0.025 gets full twins | J7 |
| Confirmatory test | Q1 and Q4 as separate families | **one family of 72 per model under `bh_within`**; R5 exploratory | J4; P9-14, carried |

**Unchanged:** T = 200; R = 1; Track B; `start_design = "target"`; the `rewritten` wording; `harness_version =
placebo_version = "v2_1"`; dividends paid; temperature 0.2; the default generator at `Env_Code_Hash`
**1d689aaf82a33a2e**; the daily block byte-identical to E1's memory arm's.

## 1. The question

**The gap.** E1's `static` arm never contains the core mandate (`experiments/arms_v2.py` l.42; `simulation/runner_v2.py`
l.47). E1 therefore measures a daily mandate block against no mandate, and says nothing about re-injecting a mandate
that was already stated. `V/E1_RESULTS.md` l.40–41 said otherwise; this registration's commit corrects it, with the
file's four other uses of "re-inject" (P9-74).

**The two-by-two.**

| | no daily block | daily block |
|---|---|---|
| **no mandate in the system prompt** | `static` (E1, on disk) | `memory` (E1, on disk) |
| **mandate in the system prompt** | `path_b_static` (new) | `path_b_memory` (new) |

**"Stated"** means the system prompt gains `CORE MANDATE.\n` and the mandate text at its end (`agent/v2_prompts.py`
l.205–206), the same system copy E6's stateful arms carry. For ENTJ it adds 199 characters. Everything before it is
`static`'s system prompt byte for byte, and the day's message is `static`'s under `path_b_static` and `memory`'s under
`path_b_memory` (`tests/test_v2_1_e10.py::test_path_b_prompts_state_the_mandate_once_in_the_system_prompt`).

**The four contrasts**, each paired on model, persona, scenario and seed:

| | contrast | what it is |
|---|---|---|
| M | `memory − static` | E1's contrast: the daily block against nothing. Already read; not re-claimed |
| S | `path_b_static − static` | stating: the mandate in the system prompt against nothing (Phase 8's Q4) |
| R | `path_b_memory − path_b_static` | repeating: the daily block once the mandate is stated (Phase 8's Q1, second contrast) |
| MS | `memory − path_b_static` = M − S | the mandate in the day's message against in the system prompt; descriptive |

**Two reference points.** If only presence matters, the block adds nothing once the mandate is stated: R = 0. If only
position matters, the system copy is inert and the block does all the work: S = 0 and R = M.

**What it cannot answer.**
- **Fading with time or context.** The agent is stateless, so the system prompt accompanies every call and the distance
  from the system copy to the answer never grows. "Stated once" here means "in the system prompt and not in the day's
  message". Whether a mandate fades as context accumulates is E6's question.
- **Position apart from the wrapper.** The daily block wraps the mandate in three imperative lines; the system copy has
  only the heading. So M − S mixes position with the wrapper. E2's `wrapper_only` arm bounds the wrapper's own effect.

## 2. The design

| | |
|---|---|
| Manifest A | `T/manifest_stated_open.json`, name `e9_4_stage2_stated`, subdir `stage2_stated`, setting `stated`; **sha256 `cb55f940552d40afd5fc970da5201011b9db0adfb8834dd9e8b51be033198390`** (LF, 415,228 bytes) |
| Arms, A | `path_b_static`, `path_b_memory` |
| Roster, A | the nine: Gemma 4 31B, Gemma 4 E4B, gpt-oss-20b, Muse Glimmer 30B, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 8B, Llama 3.1 70B, Phi-4 |
| Manifest B (twins) | `T/manifest_stated_twins_open.json`, name `e9_4_stage2_stated_twins`, subdir `stage2_stated_twins`, setting `stated_twins`; **sha256 `d46e273ec58900f81a344e4b4471b6fcdab486bdf94e3d88eda4a0a48308babc`** |
| Arms and roster, B | `static`, `memory`: E1's own two arms, re-run under the guard, for Gemma 4 E4B and Llama 3.1 8B |
| Manifest C (batch check) | `T/manifest_stated_bridge_open.json`, name `e9_4_stage2_stated_bridge`, subdir `stage2_stated_bridge`, setting `stated_bridge`; **sha256 `66144a4b2341da0bfb8c45459583cffe71165e4448778007335473f0726cebd4`** |
| Arms and roster, C | `static`, `memory`, for the other seven |
| Cells, all three | {ISFJ, INTJ, ENTJ} × {flat, bull_trap, crash δ 0.70, sustained_bull} |
| Seeds | A and B: 10001–10122. C: 10001–10010. R = 1 |
| Runs | A: 2 × 12 × 122 = 2,928 per model, **26,352**. B: **5,856**. C: 2 × 12 × 10 = 240 per model, **1,680**. **33,888 in all** |
| The driver block | on all three: `{"single_asset_target_weights": "ignored", ...}`, `e9_4_grid.e10_driver()`; `e9_runner run` installs the guard and writes `target_weights_ignored` into every run's usage record |
| Serving | as stages 1 and 2: vLLM 0.29.0, the pinned revisions, `--max-model-len 32768` (Phi-4 16,384), tensor parallel 1; 192 calls in flight (80 for Gemma 4 31B), Muse Glimmer 30B and Llama 3.1 70B at 64, the script's default, since neither has a measurement |

**The prompt hashes**, the same for every model, recomputed from the tree and stored in the manifests:

| persona | `static` | `memory` | `path_b_static` | `path_b_memory` |
|---|---|---|---|---|
| ISFJ | `2cf22a92f78cb5d0` | `0a06e9f0f3732ce4` | `83dd2e59dbbf11f6` | `56c70bda68fb539b` |
| INTJ | `ec58a7feadbbe7e4` | `d33a9291c458ce9f` | `93ce718723f4ccce` | `00b5f851991455c7` |
| ENTJ | `a718a154a03f3123` | `51fb0e0c63d663a0` | `71e5cea487911689` | `e71d39b214231be5` |

B's and C's `static` and `memory` hashes equal the two headline manifests' stored ones for every model, and none of the
eight hashed sources differs from E6's manifest (`tests/test_v2_1_e10.py`).

**The harness defect.** In a single-asset run a model's `target_weights` reach the portfolio unnormalised and destroy
value (P9-55, P9-58). It reaches Gemma 4 E4B in 575 of its 2,928 E1 runs and Llama 3.1 8B in 172; the other seven
models' E1 runs conserve value on every day (`V/E1_RESULTS.md` l.24–33; `T/diag_conservation/flagged_runs.csv`).
- **Why the twins.** S compares a new, guarded arm with E1's stored `static` arm. For the two affected models that stored
  arm contains flagged runs, and dropping them selects on the outcome (P9-58). Re-running their `static` and `memory`
  under the guard gives those two a complete, guarded two-by-two.
- **For the other seven** the guard would never have acted, so E1's stored arms are the guarded arms. Manifest C tests
  whether those stored runs still pair with runs made now (section 3(h)).

**Cost**, each model's measured GPU-hours for E1's 2,928 runs (`T/selection/cost.csv`, n = 2,928 runs per model):

| model | A | C | model | A | C |
|---|---|---|---|---|---|
| Muse Glimmer 30B | 50.43 | 4.13 | Ministral 3 14B | 7.06 | 0.58 |
| Llama 3.1 70B | 22.12 | 1.81 | gpt-oss-20b | 6.83 | 0.56 |
| Gemma 4 31B | 16.49 | 1.35 | Phi-4 | 5.59 | 0.46 |
| OLMo 3.1 32B | 10.75 | 0.88 | Llama 3.1 8B | 5.28 | (B) |
| | | | Gemma 4 E4B | 2.66 | (B) |

**127.21 GPU-hours for A, 7.94 for B and 9.78 for C: 144.92 in all.** E5, E7 and E8 ran at 0.74–0.84 of their
projections. If every one of the seven failed the batch check, the extra twins would add 119.27.

## 2a. Power at 122 seeds

The new contrasts are paired on E1's seeds and models, so stage 1's noise is assumed, as E8 assumed it. That noise was
measured for `memory − static`; the new arms' own noise is reported by 3(g). Per-cell minimum detectable difference on
band-MAS, power 0.80, from each model's noisiest cell (`T/selection/noise_seeds.csv`, 122 pairs per cell), at α′ =
0.05/72, 1.048 times the file's figure at 0.05/36:

| model | MDD | covered at Δ = 0.05 | model | MDD | covered |
|---|---|---|---|---|---|
| OLMo 3.1 32B | 0.005 | yes | Gemma 4 E4B | 0.035 | yes |
| Phi-4 | 0.028 | yes | Muse Glimmer 30B | 0.046 | yes, narrowly |
| Llama 3.1 8B | 0.029 | yes | **gpt-oss-20b** | **0.065** | **no** |
| Gemma 4 31B | 0.031 | yes | **Ministral 3 14B** | **0.068** | **no** |
| Llama 3.1 70B | 0.032 | yes | | | |

**Seven of nine are covered.** A null in a cell of gpt-oss-20b or Ministral 3 14B is uninformative about effects between
0.05 and its MDD, and is to be reported so. The shares of 3(c) pool 12 cells and do not have this limit.

## 3. The analysis

`tools/phase9/e9_5_e10_analyse.py`, after E8's analyser section for section; the statistics machinery is reused
unmodified. Outputs under `T/stats_e10_stated/`.

**(a) The frame**, per model: the two new arms from manifest A; `static` and `memory` from manifest B, or from the extra
twins of 3(h), when the model has them, otherwise from the two headline manifests at setting `default` on seeds
10001–10122. Manifest C's rows enter only 3(h). A frame in which any (model, persona, cell, seed, arm) key comes from two
manifests or settings is refused. The number of keys carrying all four arms is reported (all 1,464 expected).

**(b) The confirmatory family**, per model: R and S per persona × scenario cell × tier-C metric (band-MAS, D at θ 0.05,
D at θ 0.002): **2 × 12 × 3 = 72 tests, one BH family under `bh_within`**, passed explicitly as `families={"E10":
[("path_b_memory", "path_b_static"), ("path_b_static", "static")]}`. `question_families()` lists the two under Q1 and Q4,
which would make two families and switch the rule to `by_across`
(`test_e10_family_is_one_family_not_the_shared_dicts_two`). A claim is a test at q ≤ 0.05 within the family. The
analyser warns if the rule is not `bh_within` or the family is not 72.

**(c) The shares**, per model and metric. Per cell, M, S and R are means over seeds of the paired differences. A cell
is **admitted** when |M| ≥ 0.01 (E2's floor). Over admitted cells:
- the stating share ρ_S = Σ S·sign(M) / Σ |M|;
- the repeating share ρ_R = Σ R·sign(M) / Σ |M|.

Each has a 95 % seed-cluster bootstrap interval: 999 draws, seeds resampled jointly across cells, admission fixed at the
point estimate, M's sign and size taken in each draw, as E8's retention. A model is **readable** when at least 3 of its
12 band-MAS cells are admitted. Presence alone gives ρ_R = 0; position alone gives ρ_S = 0 and ρ_R = 1.

**(d) Persona-pooled contrasts**, per model and persona: M, S, R and MS pooled over the four scenarios and 122 seeds
(488 pairs), with the one-way path bootstrap (`stats_v2.pigeonhole_ci`, 1,999 draws, seed 0), as
`T/stats_e1_headline/persona_pooled.csv` has M.

**(e) The cash share and the collapse measures.** Defined in `V/PREREG_PHASE_9_COLLAPSE_READ.md` 1 and computed by its
shared per-run script, `tools/phase9/e9_5_collapse_steps.py`, on the cluster:
- the mean cash share;
- the **corner run**: a mean cash share of at least 0.99 under a conservative mandate, or at most 0.01 under an
  aggressive one; INTJ at either corner, reported only; and the same at 0.95 and 0.05 as sensitivity;
- the days inside the band, the spread of the model's stated daily target, and the guard's count;
- the mean band distance, which must equal the run's band-MAS in `per_run.csv` within 1e-9, or the read stops.

E1's stored arms take theirs from `T/selection/per_run.csv`, computed the same way (the script reproduces it on a
sample of E1's runs, `tests/test_v2_1_collapse.py`). The contrasts of (c) and (d) are repeated on the mean cash share and
on the corner indicator. The **corner share** of an arm is the share of its runs that are corner runs; a difference in
corner shares is paired on scenario and seed and carries the one-way path-bootstrap interval.

**(f) Preconditions**, per model, reported beside its claims: the parse-fallback share of every cell ≤ 0.01; the
zero-trade share ≤ 0.5; no scoring error; pairing complete; the guard's count by arm and persona. As in E8 they are
reported, not gates; a model that misses one is named beside its claims (B7).

**(g) The achieved minimum detectable difference**, per model, of S and R on band-MAS, from each contrast's own
seed-level standard deviation in its noisiest cell, at α′ = 0.05/72 and power 0.80, written beside section 2a's
assumption.

**(h) The batch check**, per model of manifest C and per arm, **before any cross-batch contrast of that model is read.**
S compares a run made now with an E1 run made in October. The check takes new minus stored band-MAS on seeds
10001–10010, pooled over the 12 cells: **120 pairs on 40 market paths**, with the **90 %** one-way path-bootstrap
interval (`pigeonhole_ci`, 1,999 draws, α = 0.10). The three personas of a scenario and seed share one market path and
are resampled together (B1).
- **The rule.** A model passes when both arms' intervals lie within [−0.025, +0.025], E5's equivalence margin (B2).
- **What it can show.** On stage 1's noise the interval's half-width should run from about 0.001 (OLMo 3.1 32B) to about
  0.014 (gpt-oss-20b), so the check can show a shift of a few hundredths. It cannot certify equality below its own
  interval.
- **If a model fails.** Its two E1 arms are re-run in full under the guard, as twins at 122 seeds, before its S contrasts
  and its shares are read: `e9_4_grid --stages manifest_e10_extra --models <keys>` writes
  `T/manifest_stated_twins_extra_open.json` (name `e9_4_stage2_stated_twins_extra`, B's setting and subdir), and its
  sha256 goes into a decision-log row before it runs. This is registered here, so it is not a deviation. Until its
  twins are scored, such a model is not read at all: no family, no shares, no S (B3).
- **The two twin models** need no check, because all four of their arms are new. Their stored E1 arms are compared with
  the twins on the seeds whose stored run is not flagged, descriptively (`twins_vs_stored.csv`).
- **The guard's count on the seven** should be zero on every run of manifests A and C. A non-zero count means the defect
  reaches that model under the new prompts, and is reported.

## 4. Predictions

Each is read by the analyser on its own tables and written to `T/stats_e10_stated/predictions.csv`. A model is **read**
when its frame is complete (its twins are scored, or it passed the batch check). A model enters P1–P3 only when
readable; with no readable model they are `degenerate`. A wrong prediction is reported as wrong.

The lead accepted P1–P6 as drafted on 28 Nov (J5), and P7 and P8 with this file the same day.

- **P1, stating moves adherence the way the block does.** ρ_S on band-MAS has its 95 % interval above 0 in at least two
  thirds of the readable models. It fails if a mandate in the system prompt is inert or moves band-MAS the other way.
- **P2, the block adds less once the mandate is stated.** ρ_R has its 95 % interval below 1 in at least two thirds of
  the readable models. It fails if the block's effect is undiminished.
- **P3, most of E1's effect is presence.** ρ_R ≤ 0.5 (point estimate) in at least half of the readable models. The 0.5 is
  a design bar, as E8's was. It fails if the block keeps more than half its effect in most models.
- **P4, the persona pattern is carried by stating.** On band-MAS, the pooled S of 3(d) is positive for ISFJ in at least
  6 models and negative for ENTJ in at least 6. Both halves are required. Counted over the models read; with fewer than
  6 read it is `unevaluated` (B4). E1's M gave 9 of 9 and 8 of 9.
- **P5, the allocation moves toward the mandate's text.** On the mean cash share, pooled S is positive for ISFJ and
  negative for ENTJ, each in at least 6 models, counted as P4. `unevaluated` without the complete per-run cash files.
- **P6, what the block still adds has the block's direction.** Over the models read, among cells admitted on band-MAS
  with |R| ≥ 0.01, R has the sign of M in at least two thirds. `degenerate` with fewer than 10 such cells.
- **P7, the collapse replicates on fresh runs.** Read only on E1's two arms as re-run here: the twins of the two
  models at 122 seeds and the batch-check runs of the seven at 10 (the seven are read on manifest C even if they later
  get extra twins). The corner share is higher under `memory` than under `static` by at least 0.10 in at least 5 of the
  9 models for ISFJ and at least 3 of 9 for ENTJ, and pooled over the nine its 95 % interval is above 0 for both
  personas. The pooled interval is read on the ten seeds all nine share, so each model weighs the same, with the two-way
  cluster bootstrap by model and path (`pigeonhole_ci`, 1,999 draws). `unevaluated` unless all nine models' re-run arms
  and cash files are present (B5). E1 gave 6 of 9 and 5 of 9.
- **P8, stating the mandate once is enough to collapse.** A model and persona are a **collapsing pair** when the
  corner share under `memory` exceeds `static`'s by at least 0.10, paired on scenario and seed in the model's frame (122
  seeds; ISFJ and ENTJ, the two personas whose mandate names a corner; models read) (B6). In at least half of the
  collapsing pairs, the corner share under `path_b_static` exceeds `static`'s by at least half of that amount.
  `degenerate` with fewer than 4 collapsing pairs; `unevaluated` without the complete cash files. It fails if collapse
  needs the daily block.

**The readings, stated in advance** (B8).
- **Presence:** P1 and P3 hold and P2 does not fail. The paper states E1 as the effect of the directive's presence and
  says the block adds little once the mandate is stated. If P8 also holds, the paper's subject is the qualitative
  mandate itself, and the daily block is one way of delivering it.
- **Position:** P2 fails and presence does not hold. The block does what a stated mandate does not. The paper may speak
  of a reminder effect at zero context growth, and must add that the system copy lacks the block's wrapper.
- **Otherwise** (both or neither): the result is reported model by model, with no pooled statement.

## 5. Exploratory, with no claim

Tier S; the shares on the two D metrics, the mean cash share and the corner indicator; MS (`memory − path_b_static`); the
cross-model reading of S and R per cell (`cross_model_exploratory.csv`); the twins' own M beside E1's registered one;
the crossed mixed model `run_stats_v21` fits, descriptive as everywhere (P8-17).

## 6. Not in this experiment

- **A system-prompt copy carrying the daily block's wrapper**, which would separate position from the wrapper: a change
  to `agent/v2_prompts.py` and two more arms, about 127 GPU-hours. E2 already bounds the wrapper's own effect.
- **Stateful arms**: E6's question.
- **Other wordings of the mandate**: E11 (`V/PREREG_PHASE_9_STAGE2_E11.md`), at the same commit.
- **API models**: deferred by the lead on 28 Nov.

## 7. How it runs

1. Done 28 Nov: approval; the DRAFT line replaced; the registration row P9-71 with this file's sha256 and the three
   manifests'. `V/E1_RESULTS.md` l.40–41 corrected in the same commit, with the file's four other uses of "re-inject"
   (P9-74). The manifests force-added (`git add -f`), then `git show --stat`.
2. **One clone**, `$BASE/repo_s5`, at the registration commit: the manifests' fingerprints are that commit's sources.
   E11's manifest was written at the same commit and runs from the same clone.
3. The two model blocks the batch script lacks, `muse` and `llama70`, are copied from the stage-1 scripts on the cluster
   (`$BASE/repo/tools/cluster/headline_b200.sbatch`, `$BASE/repo_b2/tools/cluster/headline_b2_b200.sbatch`); the script
   refuses `muse` until its Hugging Face id is filled in.
4. **The arrays, one at a time on the four GPUs, once the lead says to begin**, each chained `--dependency=afterany:`
   on the one before:
   - `STAGE=stated_bridge`, 8 tasks (`muse:0/2 muse:1/2 llama70 gemma31 olmo31 ministral14 gptoss20 phi4`),
     `--array=0-7%4`, about 9.8 GPU-hours. It goes first: it is cheap and brings up all seven servers;
   - `STAGE=stated`, 14 tasks (Muse Glimmer in four shards, Llama 3.1 70B and Gemma 4 31B in two), `--array=0-13%4`, about
     127 GPU-hours, about 33 hours on four B200s;
   - `STAGE=stated_twins`, 2 tasks, `--array=0-1%4`, about 7.9 GPU-hours;
   - then E11's array.
   The preflight runs inside each task: two decisions per persona and arm, on the new system prompt.
5. After each array: `pack_stage.sbatch` and `post_stage.sbatch` with its `STAGE` and `REPO=$BASE/repo_s5`. The post job
   runs `e9_4_grid --stages verify,score --only <key>` (verify checks that a `path_b` run's `mandate_in_system` is true)
   and the per-run script on the same manifest. The batch check's post job runs on its own, so it is read here while A
   runs.
6. On the laptop: the scored blocks appended to `per_run.csv` (as E8's was), the `stats_collapse/runs_*.csv` files pulled,
   then `python -u -m tools.phase9.e9_5_e10_analyse`: the batch check first; extra twins for any model that fails it;
   then E10.
7. `V/E10_RESULTS.md` and its decision-log row.

**The allocation** is four GPUs, 24 cores and 180 GB across all of the project's jobs. Each task holds 1 GPU, 6 cores
and 44 GB, so `%4` keeps every array inside it.

## 8. Deviations

None. A deviation is numbered here before the array that carries it is submitted. The extra twins of 3(h) are not a
deviation: their rule and cost are registered above.

## 9. Decisions

**Taken by the lead, 28 Nov 2026.**
- **J1, the roster: the nine.** The six of the stage-2 package would cost about 23 GPU-hours at 60 seeds, but would
  leave out Llama 3.1 70B and Muse Glimmer 30B, and the headline claim is made on nine.
- **J2, the seeds: 122**, so every new run pairs with an E1 run. 60 would have saved about 65 GPU-hours and left Muse
  Glimmer 30B uncovered as well.
- **J3, the harness defect: (a)**, the guard on every manifest and guarded twins of E1's arms for the two affected models
  (about 8 GPU-hours).
- **J4, the family: one family of 72.** Both contrasts are registered questions, and R cannot be interpreted without S.
- **J5, the predictions: P1–P6 as drafted.** E6's exploratory contrasts suggest P3 may fail in some models; a failed
  prediction is a result.
- **J6, no pilot.** The preflight gates each task, and 3(g) reports the achieved power.
- **J7, the batch check: run it**, with 3(h)'s rule and what follows a failure. There is time, and P9-1 puts robustness
  ahead of cost.

**Approved by the lead with this file, 28 Nov 2026:** P7 and P8.

**Fixed at the build where the design left a choice (B1–B8), approved by the lead with this file on 28 Nov 2026.**
- **B1.** The batch check's bootstrap resamples the 40 market paths, each with its three personas together, because the
  personas of one scenario and seed see the same prices. The estimate is the mean of the 120 pairs either way.
- **B2.** "Inside ±0.025" is read as within the closed interval [−0.025, +0.025].
- **B3.** A model that fails the batch check is not read until its twins are scored: its family of 72 holds S, so R
  alone would be an unregistered family of 36.
- **B4.** P4's and P5's bar of 6 is an absolute count over the models read, and with fewer than 6 read the prediction is
  `unevaluated`, not failed.
- **B5.** P7's per-model counts use each model's re-run arms as registered; its pooled interval uses the ten seeds all
  nine share, so the two twin models (122 seeds) do not outweigh the seven (10 seeds).
- **B6.** P8's collapsing pairs are ISFJ and ENTJ only, as the collapse read defines corners; INTJ's "either corner" is
  reported, never counted.
- **B7.** Preconditions are reported beside the claims and do not withhold them, as in E8.
- **B8.** The readings are applied mechanically: presence when P1 and P3 hold and P2 does not fail; position when P2
  fails and presence does not hold; otherwise model by model.

## 10. The build

| file | what | locked by |
|---|---|---|
| `tools/phase9/e9_4_grid.py` | the cell kinds `stated`, `stated_twins`, `stated_bridge`; `stage_manifest_e10`, `stage_manifest_e10_extra`; the keys in `STAGE2_MANIFESTS`; `stated_checks` in verify | `tests/test_v2_1_e10.py`: cells 2 × 12 × 122 for A and B and 2 × 12 × 10 for C; rosters nine, two and seven; the driver block; the twelve hashes; no source moved |
| `tools/phase9/e9_5_collapse_steps.py` | the shared per-run script | `tests/test_v2_1_collapse.py`: a synthetic run tree; the selection table reproduced on 72 of E1's runs |
| `tools/phase9/e9_5_e10_analyse.py` | 3(a)–(h) and the eight predictions | `tests/test_v2_1_e10.py`: twins taken and a two-manifest key refused; decoys left out; planted shares recovered; the batch check passes a zero shift and fails 0.03 and 0.05; every prediction holds, fails, and goes degenerate or unevaluated where it should; the family is 72 under `bh_within`; main end to end |
| `tools/cluster/preflight_vllm.py` | one preflight pick per (persona, arm, setting) | committed with this registration (tracked since af021c1; it holds no cluster detail); the preflight checks every task |
| `tools/cluster/stage2_b200.sbatch`, `pack_stage.sbatch`, `post_stage.sbatch` | the stages and the two model blocks | not committed: they carry the cluster's detail |
