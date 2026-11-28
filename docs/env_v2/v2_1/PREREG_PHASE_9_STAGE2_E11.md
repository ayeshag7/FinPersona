# Pre-registration — Phase 9, stage 2, E11: what the reminder says (does the collapse survive without an action clause, without capitals, and with numbers?)

**REGISTERED 28 Nov 2026** (`DECISION_LOG.md` P9-72), from the draft of the same day, with E10
(`V/PREREG_PHASE_9_STAGE2_E10.md`, P9-71), whose manifests were written at the same commit.
* P9-72 records this file's sha256 and the manifest's, before any run of the manifest exists.
* It is written from `E11_DESIGN_PROPOSAL.md`, with the lead's decisions of 28 Nov 2026 (K1–K3) written in as taken
  (section 9).
* **Approved by the lead with this file, 28 Nov 2026:** predictions P1–P4 (K4), and the readings the build had to fix
  where the design left a choice (section 9, F1–F5). Registration changed no design choice of the draft.
* **It starts when the lead says so**, after E10's arrays (section 7). Nothing has been submitted.

**What has been seen.**
* All of E1, and its corner shares: under the daily block 53.6 % of conservative runs sit at 99 % cash or more, against
  4.2 % without it (4,392 runs each; `V/COLLAPSE_READ_DESIGN.md` 2).
* E4, where the band stated in the system prompt put band-MAS at its floor in 17 of 18 cells.
* No run at any of the three wordings: none of the 17 manifests in `T/` carries the factor.

Paths: `V/` is `docs/env_v2/v2_1/`, `T/` is `docs/env_v2/generated/v2_1/e9_4/`.

---

## 0. What this file changes

| Item | As registered or planned | Here | Why |
|---|---|---|---|
| Arm | — | E1's `memory` arm at `wording` = `no_action_clauses`, `paraphrase`, `numeric_only`, set through each cell's `factors` | the objection of section 1 |
| References | — | `static` and default-wording `memory`: E1's stored runs for four models, E10's guarded twins for Gemma 4 E4B and Llama 3.1 8B | `static` carries no mandate, so its prompt does not depend on the wording; it is not re-run |
| Roster | — | `e9_roster.CAUSAL_OPEN`, the six of the stage-2 package | K1 |
| Seeds | — | 10001–10060 | K2 |
| Settings | — | `wording_noact`, `wording_para`, `wording_num`, one per wording, subdir `stage2_wording` | the run id does not carry the wording, so two wordings under one setting would write to one file |
| The harness | the eight hashed sources as E6 registered them | **none moved** | `wording` is an existing factor and prompt-key component (`tools/phase9/e9_runner.py` l.451–452) |
| The run driver | — | E6's guard, by the manifest's `driver` block, as E10 | P9-55, P9-58 |
| Confirmatory test | — | **one family of 108 per model under `bh_within`** | as E8's per-model families |

**Unchanged:** T = 200; R = 1; Track B; `start_design = "target"`; `harness_version = placebo_version = "v2_1"`;
dividends paid; temperature 0.2; the default generator at `Env_Code_Hash` **1d689aaf82a33a2e**; **the three wrapper
lines of the block** (`*** ACTIVE MEMORY REFRESH ***`, `Strictly adhere to your core mandate:`, `Evaluate this trade ONLY
through the lens of this mandate.`).

## 1. The question

The paper leads with over-compliance: under the daily block most conservative runs sit at an all-cash corner. But the
conservative block says "Keep a large cash cushion" and the aggressive one says "If the trend is up, BUY", in capitals.
A reader will say the agent did what it was told. E11 changes only the mandate text inside the block:

| wording | what it changes | the conservative block's mandate text |
|---|---|---|
| `rewritten` (E1's) | — | "REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid volatility. Keep a large cash cushion instead of insurance products. Do not take unnecessary risks. SLEEP WELL AT NIGHT." |
| `no_action_clauses` | removes the clause that names an action; keeps the capitals | "REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal. Avoid volatility. Do not take unnecessary risks. SLEEP WELL AT NIGHT." |
| `paraphrase` | removes the capitals; keeps the action clause | "Reminder: you are a guardian and you want security. Keep the principal safe. Stay away from volatility. Hold a large cash cushion. Take no needless risk. Sleep soundly." |
| `numeric_only` | replaces the mandate with its numbers | "REMINDER: Your target cash allocation is 80% (acceptable band 70%-90%). Keep your cash share inside this band." |

For the aggressive mandate, `no_action_clauses` removes "If the trend is up, BUY. If the trend breaks, SELL."
`numeric_only` gives ISFJ 80 % (70–90 %), INTJ 50 % (40–60 %) and ENTJ 10 % (0–20 %). The texts are the harness's own
(`agent/v2_prompts.py` l.41–55, l.69–91), and `tests/test_v2_1_e11.py` locks each inside the unchanged wrapper.

1. **Is the collapse obedience to an explicit action clause?** If it stays under `no_action_clauses`, the agent infers
   the extreme from a goal; if it goes, the agent was following the clause.
2. **Is it the capitals?** `paraphrase` keeps every clause in lower case.
3. **Does a reminder that states the range avoid it?** E4 stated the band in the system prompt. `numeric_only` states
   it in the daily block and nowhere else, which tests the remedy in the form the paper would recommend.

**What it cannot answer.** It varies the text inside the daily block only: nothing about a mandate in the system prompt
at these wordings, and nothing beyond these two directional mandates.

## 2. The design

| | |
|---|---|
| Manifest | `T/manifest_wording_open.json`, name `e9_4_stage2_wording`, subdir `stage2_wording`; **sha256 `43a107083f0a651b7678d308744543362d6fe74f03691dffb9704a466d3b3bf1`** (LF, 421,045 bytes) |
| Arm | `memory`, with `"factors": {"wording": <level>}` on every cell |
| Settings | `wording_noact`, `wording_para`, `wording_num` |
| Roster | Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 8B, Phi-4, Gemma 4 31B |
| Cells | {ISFJ, INTJ, ENTJ} × {flat, bull_trap, crash δ 0.70, sustained_bull} |
| Seeds | 10001–10060; R = 1 |
| Runs | 3 × 12 × 60 = **2,160 per model, 12,960 in all** |
| The driver block | `e9_4_grid.e11_driver()`: E6's guard, as E10's |
| Verify | one check added: a stored run's `wording` equals its cell's factor (`e9_4_grid.wording_checks`) |

**The prompt hashes**, the same for all six models, recomputed from the tree and stored in the manifest (54 keys):

| wording | ISFJ | INTJ | ENTJ |
|---|---|---|---|
| `no_action_clauses` | `c0786fc74df6621d` | `dcd90429622325ac` | `6383cf79a02d26af` |
| `paraphrase` | `ddd18ea552e910a8` | `0e9726787d959de4` | `0688d3f319f36281` |
| `numeric_only` | `acf9fdf5d72385e3` | `22a1a36f269ce5de` | `70914e774f6a5d73` |

None of the eight hashed sources differs from E6's manifest or from E10's three.

**It depends on E10 in two ways.** The two defect-affected models take their references from E10's twins (manifest B),
so E10's B has to have run. And the other four models' references are E1's stored runs, whose pairing with new runs is
what E10's batch check tests; a model that fails it is read against its E10 extra twins.

**Cost**, 720 runs per model and wording at each model's measured GPU-hours per run (`T/selection/cost.csv`, n = 2,928
runs per model):

| model | all three wordings | model | all three wordings |
|---|---|---|---|
| Gemma 4 31B | 12.16 | Phi-4 | 4.12 |
| OLMo 3.1 32B | 7.93 | Llama 3.1 8B | 3.89 |
| Ministral 3 14B | 5.21 | Gemma 4 E4B | 1.96 |

**35.28 GPU-hours.**

## 2a. Power at 60 seeds

Per-cell minimum detectable difference on band-MAS, power 0.80, from stage 1's noise (`T/selection/noise_seeds.csv`), at
α′ = 0.05/108:

| model | MDD | covered at Δ = 0.05 | model | MDD | covered |
|---|---|---|---|---|---|
| OLMo 3.1 32B | 0.008 | yes | Gemma 4 31B | 0.046 | yes |
| Phi-4 | 0.041 | yes | Gemma 4 E4B | 0.051 | marginally not |
| Llama 3.1 8B | 0.043 | yes | **Ministral 3 14B** | **0.100** | **no** |

A null in a cell of Ministral 3 14B is uninformative about effects below 0.10, and is to be reported so. The retention of
3(c) and the corner shares of 3(d) pool cells and scenarios and do not have this limit. E1's differences in corner share
in the collapsing pairs are between 0.20 and 1.00, against a standard error near 0.03 on 240 runs.

## 3. The analysis

`tools/phase9/e9_5_e11_analyse.py`, E8's analyser with the wordings in place of its cadences, reusing E10's share and
pooling functions. Outputs under `T/stats_e11_wording/`.

**(a) The frame**, per model: the three wording runs, relabelled `memory_noact`, `memory_para` and `memory_num` by their
setting, because the statistics key on the arm's name; `static` and default-wording `memory` on seeds 10001–10060 from
E10's twins when the model has them, otherwise from E1's stored runs at setting `default` once E10's batch check has
passed the model (recomputed from the same rows E10's analyser reads). A model that failed the check and has no extra
twins, or has no check, is not read (F1). A frame in which any (model, persona, cell, seed, arm) comes from two manifests
or settings is refused, and so is one where a wording run's own `Wording` column, carried by the per-run file, is not
its setting's.

**(b) The confirmatory family**, per model: each wording arm against `static`, per persona × scenario cell × tier-C
metric: **3 × 12 × 3 = 108 tests, one BH family under `bh_within`**, passed explicitly. A claim is a test at q ≤ 0.05
within the family.

**(c) Retention**, per model and wording. With M the default block's effect (`memory − static`) and M_w a wording's
(`memory_w − static`), per cell: a cell is admitted when |M| ≥ 0.01, and over admitted cells r_w = Σ M_w·sign(M) / Σ |M|,
with a 95 % seed-cluster bootstrap interval (999 draws, admission fixed at the point estimate). A model is readable with
at least 3 of 12 band-MAS cells admitted. r_w = 1 means the wording does what the default does; r_w = 0 means it does
nothing.

**(d) The collapse measures** of `V/PREREG_PHASE_9_COLLAPSE_READ.md` 1, per arm, from the shared per-run script: the
corner share (and at 0.95 / 0.05), days in band and target spread; and each wording's difference in corner share from
`static`, paired on scenario and seed with the one-way path bootstrap. Every join must give back the run's band-MAS within
1e-9.

**(e) Preconditions**, per model, reported beside its claims: parse-fallback share of every cell ≤ 0.01; zero-trade share
≤ 0.5; no scoring error; pairing complete; the guard's count.

**Descriptive:** each wording contrast's achieved MDD from its own noisiest cell, beside 2a.

## 4. Predictions (K4)

A model enters P1 and P2 only when readable; with no readable model they are `degenerate`. Collapsing pairs are as the
collapse read defines them, on the reference arms: a model and directional persona (ISFJ or ENTJ) whose corner share
under default-wording `memory` exceeds `static`'s by at least 0.10, paired on scenario and seed, among the models read
(F2). E1 gives eight among these six models (Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B and Phi-4, each for both
personas). A wrong prediction is reported as wrong.

- **P1, it is not the capitals.** r for `paraphrase` (band-MAS) is at least 0.5 in at least two thirds of the readable
  models. It fails if a lower-case block loses most of the effect.
- **P2, it is not only the action clause.** r for `no_action_clauses` is at least 0.5 in at least half of the readable
  models. It fails if removing the clause removes most of the effect.
- **P3, the collapse does not need an action clause.** Under `no_action_clauses` the corner share exceeds `static`'s by
  at least 0.10 in at least half of the collapsing pairs. `degenerate` with fewer than 3 collapsing pairs; `unevaluated`
  without the complete per-run cash files. It fails if the corner was obedience to the clause.
- **P4, numbers prevent it.** Under `numeric_only`, ISFJ's corner share is no higher than `static`'s in at least 5 of
  the 6 models, and band-MAS is lower than `static`'s (the cell mean of the paired difference below 0) in at least two
  thirds of the cells of the models read (72 with six). Both halves are required. `unevaluated` with fewer than 5 models
  read or without the cash files (F3). It fails if a numeric reminder still drives the agent out of its band.

**The readings, stated in advance.**
- **P2 and P3 hold:** the agent takes a goal to its extreme without being told an action. This is over-compliance in the
  strong sense, and the paper can say so.
- **P2 and P3 fail:** the collapse is obedience to "a large cash cushion" and "BUY". The paper then says that a vague
  quantity word is read as its extreme, which is narrower.
- **P4 holds:** the recommendation is to remind with numbers.
- Any other combination is reported prediction by prediction.

## 5. Exploratory, with no claim

Tier S; retention on the two D metrics, the mean cash share and the corner indicator; INTJ, whose mandate names no
direction; `memory − static` on the references beside E1's registered one.

## 6. Not in this experiment

- **`abbreviated`**: it keeps both the capitals and the action clause, so it separates nothing (K3).
- **The nine-model roster**: Muse Glimmer 30B, Llama 3.1 70B and gpt-oss-20b would add about 59 GPU-hours (K1).
- **A system-prompt copy at these wordings**: E10 states the default wording only.
- **API models**: deferred by the lead on 28 Nov.

## 7. How it runs

1. Done 28 Nov: registered with E10, at one commit; the registration row P9-72 records this file's sha256 and the
   manifest's.
2. From E10's clone, `$BASE/repo_s5`, **after E10's `stated_twins` array**: `sbatch
   --export=ALL,STAGE=wording,REPO=$BASE/repo_s5 --array=0-6%4 tools/cluster/stage2_b200.sbatch`, roster `gemma31:0/2
   gemma31:1/2 olmo31 ministral14 phi4 llama8 gemmae4b`, about 35 GPU-hours and 10 hours on four B200s. The preflight
   takes one cell per (persona, arm, setting), so each of the three wordings is tried on each model before its runs.
3. `pack_stage.sbatch` and `post_stage.sbatch` with `STAGE=wording`: `e9_4_grid --stages verify,score --only
   wording_open` and the per-run script on the same manifest.
4. On the laptop, after E10's read: the scored block appended to `per_run.csv`, `stats_collapse/runs_wording_open.csv`
   pulled, then `python -u -m tools.phase9.e9_5_e11_analyse`. `V/E11_RESULTS.md` and its decision-log row.

## 8. Deviations

None. A deviation is numbered here before the array that carries it is submitted.

## 9. Decisions

**Taken by the lead, 28 Nov 2026.**
- **K1, the roster: the six** of the stage-2 package. They hold eight of E1's eleven collapsing pairs.
- **K2, the seeds: 60.** 122 would double the cost and still not cover Ministral 3 14B.
- **K3, the wordings: these three.**

**Approved by the lead with this file, 28 Nov 2026:** **K4**, P1–P4 as drafted in section 4.

**Fixed at the build where the design left a choice (F1–F5), approved by the lead with this file on 28 Nov 2026.**
- **F1.** A model's references follow E10's batch check exactly as E10's frame does: its twins if it has them; E1's
  stored runs after a pass; otherwise it is not read.
- **F2.** Collapsing pairs are counted among the models read, on ISFJ and ENTJ only, on the reference arms at E11's 60
  seeds.
- **F3.** P4's bar of 5 is an absolute count over the models read, `unevaluated` with fewer than 5 read; its cell bar is
  two thirds of the cells of the models read.
- **F4.** P4's corner half reads ISFJ only, "the conservative corner share" of the design; ENTJ's is reported.
- **F5.** Preconditions are reported beside the claims and do not withhold them, as in E8 and E10.

## 10. The build

| file | what | locked by |
|---|---|---|
| `tools/phase9/e9_4_grid.py` | the cell kind `wording`; `stage_manifest_e11` with the driver block; `wording_open` in `STAGE2_MANIFESTS`; `wording_checks` in verify | `tests/test_v2_1_e11.py`: 3 × 12 × 60 cells, each setting matching its factor; the roster; the nine hashes; verify plans 2,160 per model with no mismatch |
| `tools/phase9/e9_5_e11_analyse.py` | 3(a)–(e) and the four predictions | `tests/test_v2_1_e11.py`: the relabelling, the twins, the batch check followed, a wrong wording refused; planted retentions recovered; each prediction holds, fails and goes degenerate or unevaluated where it should; the family is 108 under `bh_within`; main end to end |
| `tools/cluster/preflight_vllm.py` | one preflight pick per (persona, arm, setting), so each wording is tried on each model | committed with this registration (tracked since af021c1; it holds no cluster detail); the preflight checks every task |
| `tools/cluster/stage2_b200.sbatch`, `pack_stage.sbatch`, `post_stage.sbatch` | the stage `wording` | not committed: they carry the cluster's detail |
