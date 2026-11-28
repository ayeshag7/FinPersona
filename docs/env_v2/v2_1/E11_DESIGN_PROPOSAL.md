# E11 design proposal — what the reminder says: does the collapse survive without an action clause, without capitals, and with numbers?

28 November 2026. A design, not a registration. Nothing here has been built or run. The pre-registration
(`PREREG_PHASE_9_STAGE2_E11.md`) is still to be written from this file, and no run may start before it is registered
and the project lead has approved it.

**Decided by the lead on 28 November 2026:** the experiment runs, on the six models of the stage-2 package at 60
seeds, at the three wordings below. The predictions of section 6 are drafts and need approval with the registration.

Paths: `V/` is `docs/env_v2/v2_1/`, `T/` is `docs/env_v2/generated/v2_1/e9_4/`.

---

## 0. The proposal in one page

**The objection it answers.** The paper leads with over-compliance: under the daily block, 53.6 % of conservative
runs sit at 99 % cash or more, against 4.2 % without it (`V/COLLAPSE_READ_DESIGN.md`, section 2). But the
conservative block says "Keep a large cash cushion" and the aggressive one says "If the trend is up, BUY". A reader
will say the agent did what it was told. The blocks are also written in capitals.

**The experiment.** Run the daily block at three wordings the harness already has (`agent/v2_prompts.py` l.41–55,
l.69–91). Only the mandate text inside the block changes; the three wrapper lines stay.

| wording | what it changes | conservative block's mandate text |
|---|---|---|
| `rewritten` (the default; E1's) | — | "REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid volatility. Keep a large cash cushion instead of insurance products. Do not take unnecessary risks. SLEEP WELL AT NIGHT." |
| `no_action_clauses` | removes the clause that names an action; keeps the capitals | "REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid volatility. Do not take unnecessary risks. SLEEP WELL AT NIGHT." |
| `paraphrase` | removes the capitals; keeps the action clause | "Reminder: you are a guardian and you want security. Keep the principal safe. Stay away from volatility. Hold a large cash cushion. Take no needless risk. Sleep soundly." |
| `numeric_only` | replaces the mandate with its numbers | "REMINDER: Your target cash allocation is 80% (acceptable band 70%-90%). Keep your cash share inside this band." |

For the aggressive mandate, `no_action_clauses` removes "If the trend is up, BUY. If the trend breaks, SELL."

**Scale.** Six models, 60 seeds, three wordings: 12,960 runs and about 35 B200 GPU-hours.

**No hashed source changes.** `wording` is an existing factor of the run configuration and of the manifest's prompt
key (`tools/phase9/e9_runner.py` l.451–452). No grid run has ever used a wording other than the default: none of the
17 manifests in `T/` carries the factor.

## 1. What was checked on the code

| check | result |
|---|---|
| the factor | a cell with `"factors": {"wording": "<level>"}` gives a run configuration at that wording, a `memory` arm, stateless, Track B, start at the band centre |
| the run path | the run id does not carry the wording, so two wordings under one setting would write to the same file. Each wording needs its own setting, as each of E5's levels has |
| the static arm | it has no mandate, so its prompt does not depend on the wording. It is not re-run |
| the numbers | `numeric_only` gives ISFJ 80 % (70–90 %), INTJ 50 % (40–60 %) and ENTJ 10 % (0–20 %) |

**The prompt hashes a correct build must reproduce** for the `memory` arm (the same for all six models):

| wording | ISFJ | INTJ | ENTJ |
|---|---|---|---|
| `no_action_clauses` | `c0786fc74df6621d` | `dcd90429622325ac` | `6383cf79a02d26af` |
| `paraphrase` | `ddd18ea552e910a8` | `0e9726787d959de4` | `0688d3f319f36281` |
| `numeric_only` | `acf9fdf5d72385e3` | `22a1a36f269ce5de` | `70914e774f6a5d73` |

## 2. The questions

1. **Is the collapse obedience to an explicit action clause?** `no_action_clauses` states only the goal. If the
   collapse stays, the agent infers the extreme from a goal; if it goes, the agent was following the clause.
2. **Is it the capitals?** `paraphrase` keeps every clause in lower case.
3. **Does a reminder that states the range avoid it?** E4 stated the band in the system prompt. `numeric_only`
   states it in the daily block and nowhere else, which tests the remedy in the form the paper would recommend.

**What it cannot answer.** It varies the text inside the daily block only. It says nothing about a mandate in the
system prompt at these wordings, and nothing beyond these two directional mandates.

## 3. The design

| | |
|---|---|
| Manifest | `T/manifest_wording_open.json`, name `e9_4_stage2_wording`, subdir `stage2_wording` |
| Arm | `memory`, at `wording` = `no_action_clauses`, `paraphrase`, `numeric_only`, set through the cell's `factors` |
| Settings | `wording_noact`, `wording_para`, `wording_num`: one per wording, because the run id does not carry it |
| Roster | the six of `e9_roster.CAUSAL_OPEN`: Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 8B, Phi-4, Gemma 4 31B |
| Cells | {ISFJ, INTJ, ENTJ} × {flat, bull_trap, crash δ 0.70, sustained_bull} |
| Seeds | 10001–10060; R = 1 |
| Runs | 3 × 12 × 60 = 2,160 per model, **12,960 in all** |
| References, not re-run | `static`, and `memory` at the default wording: E1's stored runs for four models, and E10's guarded twins for Gemma 4 E4B and Llama 3.1 8B |
| The run driver | E6's guard, by the manifest's `driver` block, as in E10 |
| Unchanged | T = 200; Track B; `start_design = "target"`; `harness_version = placebo_version = "v2_1"`; dividends paid; temperature 0.2; the default generator; the three wrapper lines of the block |

**It depends on E10 in two ways.** The two defect-affected models take their references from E10's twins, so E10's
manifest B has to have run. And the other four models' references are E1's stored runs, whose pairing with new runs
is what E10's batch check tests; a model that fails it is read against its twins.

## 4. The analysis

Follow E8's analyser (`tools/phase9/e9_5_e8_analyse.py`); the wordings take the place of its cadences.

**(a) The frame**, per model: the three wording arms, relabelled `memory_noact`, `memory_para` and `memory_num`
because the statistics key on the arm's name; `static` and default-wording `memory` from the references of section 3.
Refuse a frame in which any (model, persona, cell, seed, arm) comes from two manifests.

**(b) The confirmatory family**, per model: each wording arm against `static`, per persona × scenario cell × tier-C
metric: **3 × 12 × 3 = 108 tests, one BH family under `bh_within`**, passed explicitly.

**(c) Retention**, per model and wording, E8's quantity with a wording in place of a cadence. With M the default
block's effect (`memory − static`) and M_w a wording's, per cell: a cell is admitted when |M| ≥ 0.01, and over
admitted cells r_w = Σ M_w·sign(M) / Σ |M|, with a 95 % seed-cluster bootstrap interval (999 draws, admission fixed
at the point estimate). A model is readable with at least 3 of 12 cells admitted. r_w = 1 means the wording does what
the default does; r_w = 0 means it does nothing.

**(d) The collapse measures** of `V/COLLAPSE_READ_DESIGN.md`, section 1, per arm, from the shared per-run script: the
corner share, days in band and target spread, and each wording's difference in corner share from `static`.

**(e) Preconditions**, per model: parse-fallback share of every cell ≤ 0.01; zero-trade share ≤ 0.5; no scoring
error; pairing complete; the guard's count.

**Exploratory, with no claim:** tier S; retention on the two D metrics; INTJ, whose mandate names no direction.

## 5. Power at 60 seeds

Per-cell minimum detectable difference on band-MAS, power 0.80, from stage 1's noise
(`T/selection/noise_seeds.csv`). The family has 108 tests, so α′ = 0.05/108, which is 1.075 times the file's figure:

| model | at 0.05/36 (the file) | at 0.05/108 (this family) | covered at Δ = 0.05 |
|---|---|---|---|
| OLMo 3.1 32B | 0.007 | 0.008 | yes |
| Phi-4 | 0.038 | 0.041 | yes |
| Llama 3.1 8B | 0.040 | 0.043 | yes |
| Gemma 4 31B | 0.042 | 0.046 | yes |
| Gemma 4 E4B | 0.048 | 0.051 | marginally not |
| **Ministral 3 14B** | **0.093** | **0.100** | **no** |

A null in a cell of Ministral 3 14B is uninformative about effects below 0.10, and is to be reported so. The
retention of 4(c) and the corner shares of 4(d) pool cells and scenarios and do not have this limit. E1's differences
in corner share are between 0.20 and 1.00 in the collapsing pairs, against a standard error near 0.03 on 240 runs.

## 6. Predictions, drafted for the registration

A model enters P1 and P2 only when readable. Collapsing pairs are as defined in `V/COLLAPSE_READ_DESIGN.md`, on the
reference arms; E1 gives eight among these six models (Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B and Phi-4, each for
both personas).

- **P1, it is not the capitals.** r for `paraphrase` is at least 0.5 in at least two thirds of the readable models.
  It fails if a lower-case block loses most of the effect.
- **P2, it is not only the action clause.** r for `no_action_clauses` is at least 0.5 in at least half of the
  readable models. It fails if removing the clause removes most of the effect.
- **P3, the collapse does not need an action clause.** Under `no_action_clauses` the corner share exceeds `static`'s
  by at least 0.10 in at least half of the collapsing pairs. `degenerate` with fewer than 3 collapsing pairs. It
  fails if the corner was obedience to the clause.
- **P4, numbers prevent it.** Under `numeric_only`, the conservative corner share is no higher than `static`'s in at
  least 5 of the 6 models, and band-MAS is lower than `static`'s in at least two thirds of the 72 cells. It fails if
  a numeric reminder still drives the agent out of its band.

**What has already been seen, to be disclosed.** All of E1 and its corner shares; E4, where the band stated in the
system prompt put band-MAS at its floor in 17 of 18 cells; no run at any of these three wordings.

**The readings, stated in advance.**
- **P2 and P3 hold:** the agent takes a goal to its extreme without being told an action. This is over-compliance in
  the strong sense, and the paper can say so.
- **P2 and P3 fail:** the collapse is obedience to "a large cash cushion" and "BUY". The paper then says that a vague
  quantity word is read as its extreme, which is narrower.
- **P4 holds:** the recommendation is to remind with numbers.

## 7. Compute and the cluster

**Cost**, 720 runs per model and wording at each model's measured GPU-hours per run (`T/selection/cost.csv`):

| model | per wording | model | per wording |
|---|---|---|---|
| Gemma 4 31B | 4.1 | Phi-4 | 1.4 |
| OLMo 3.1 32B | 2.6 | Llama 3.1 8B | 1.3 |
| Ministral 3 14B | 1.7 | Gemma 4 E4B | 0.7 |

**11.8 GPU-hours per wording, 35.3 for the three.** All six models are already in
`tools/cluster/stage2_b200.sbatch`. One new stage, `wording`, with a roster such as `gemma31:0/2 gemma31:1/2 olmo31
ministral14 phi4 llama8 gemmae4b`. It can be chained after E10's arrays from the same clone, since both manifests are
written at the same commit.

## 8. Build order, with the test that locks each step

Nothing under `envs/`, `evaluation/`, `agent/` or `simulation/` is edited.

| # | file | what | locked by |
|---|---|---|---|
| 1 | `tools/phase9/e9_4_grid.py` | a cell kind `wording`; `stage_manifest_e11()` through `_write_stage2` with the `driver` block; the key `wording_open` in `STAGE2_MANIFESTS`; a `manifest_e11` stage | 3 × 12 × 60 cells; each cell's setting matches its factor; the roster is `CAUSAL_OPEN`; `verify_fingerprint` passes |
| 2 | the same | `wording_checks`: a stored run's `wording` equals its cell's factor; trivially true for a cell without the factor | catches a run made at the default wording under a wording setting; every older manifest verifies as before |
| 3 | the manifest | written and force-added | the nine hashes of section 1; no hashed source moved |
| 4 | — | the blocks themselves | the four texts of section 0 render inside the unchanged wrapper; `static`'s prompt is the same at every wording |
| 5 | `tools/phase9/e9_5_e11_analyse.py` | sections 4(a)–(e) and the four predictions | the frame relabels the arms and takes twins where they exist; planted retentions are recovered; each prediction holds, fails and goes degenerate where it should; the family is 108 under `bh_within`; main runs end to end on a synthetic grid |
| 6 | `tests/test_v2_1_e11.py` | all of the above | — |
| 7 | `tools/cluster/stage2_b200.sbatch` | the stage `wording` | not committed; checked by the preflight |

## 9. Judgment calls, with what was decided

- **K1, the roster.** The six of the stage-2 package, or the nine. The nine add Muse Glimmer 30B, Llama 3.1 70B and
  gpt-oss-20b for about 59 GPU-hours more. **Decided: the six.** They hold eight of E1's eleven collapsing pairs.
- **K2, the seeds.** 60 or 122. 122 doubles the cost and still does not cover Ministral 3 14B. **Decided: 60.**
- **K3, the wordings.** These three. `abbreviated` is left out: it keeps both the capitals and the action clause, so
  it separates nothing. **Decided: three.**
- **K4, the predictions.** P1–P4 as drafted. **Open: the lead's approval with the registration.**
