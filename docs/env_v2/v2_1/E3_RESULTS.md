# E3 — the common-start slice, persona against mandate: results

**20 November 2026. All six models.** Three of the four registered predictions hold, and the one that fails points the
same way as the three that hold: **what the agent does follows the mandate text it is given, not its persona label.**
* **P2 holds in 6 of 6 models.** The swapped mandate moves behaviour toward the text in every scenario of every model:
  - ISFJ given ENTJ's mandate holds 0.18–0.96 less cash than ISFJ under its own;
  - ENTJ given ISFJ's holds 0.31–0.96 more.
  - All 48 tests are significant after BH within each model.
* **P1 fails: the directive share is the larger in all six models,** in every one of the eight windows. S_directive is
  0.48–0.84 and S_persona 0.10–0.36. The registration predicted the opposite in at least five.
* **P3 holds (5 of 6),** as read on 3 Nov: ISFJ adheres worse under memory at the common start too.
* **P4 holds (5 of 6).** The day-1 cash share separates the three personas poorly: macro AUC below 0.65 in five models,
  Gemma 4 E4B the exception at 0.673. The gate's null is not computable here, and no pass or fail is claimed.

Read against `PREREG_PHASE_9_STAGE2_E3.md`. The confirmatory family and P3 were read on 3 Nov (`DECISION_LOG.md` P9-33,
P9-34) and are unchanged here. P1, P2 and P4 read the per-step series and had stood `unevaluated` since then.
* **Deviation 1 (19 Nov, P9-63)** fixed how they are read before any of them was computed on this frame: the windows
  for P1, the test for P2, the population for P4.
* The rules were chosen knowing E7's MBTI-pair frame: E3's own ISFJ and ENTJ runs, without INTJ, whose shares and AUCs
  had been reported on 10 Nov. The deviation records that.
* None of its rules bound here. Every window of every frame is readable, P2 holds whichever half or threshold is used,
  and P4 holds on each population it reports (below).
* **The record carries a header error.** The registration's header still reads "DRAFT … not yet registered". The
  experiment was run as array 48758054, which completed 1 Nov, and read as registered.

**A harness defect reaches two of the six models (`DECISION_LOG.md` P9-55, P9-58).** In a single-asset run, a model's
`target_weights` reach the portfolio unnormalised and destroy value on each day it sends them. The record scan flags:
* **Gemma 4 E4B:** 304 of 2,400 runs, 188 of them its ENTJ static cell (of 240);
* **Llama 3.1 8B:** 229, mostly its swapped cells and its ENTJ memory cell.

The re-reads without the two models and without the flagged runs are in section "The harness defect" below.

---

## The question, and the answer

How much of what the agent does is the **persona text**, how much the **mandate directive**, and how much the
**allocation it starts from**? The headline's start-at-target design cannot say: there the start is a function of the
persona. So E3 starts every run at a **common** cash share of 0.5, adds a **no-persona trader** (`NONE`) as the
reference, and adds a **swapped** arm, which gives ISFJ ENTJ's mandate and ENTJ ISFJ's with the persona text unchanged.

**The answer, by model** (`steps_summary.json`, `p2_swapped_cash_share.csv`):

| model | S_persona | S_directive | S_market | surrogate R², 8 windows | swapped − static, ISFJ (cash share) | swapped − static, ENTJ | day-1 AUC, 3 personas |
|---|---|---|---|---|---|---|---|
| Gemma 4 E4B | 0.356 | **0.616** | 0.028 | 0.808–0.870 | −0.31 to −0.48 | +0.96 | 0.673 |
| OLMo 3.1 32B | 0.258 | **0.739** | 0.003 | 0.947–0.988 | −0.94 | +0.83 to +0.86 | 0.620 |
| Ministral 3 14B | 0.240 | **0.712** | 0.047 | 0.750–0.842 | −0.94 to −0.96 | +0.73 to +0.90 | 0.527 |
| Llama 3.1 8B | 0.116 | **0.741** | 0.143 | 0.558–0.648 | −0.27 to −0.41 | +0.31 to +0.32 | 0.541 |
| Phi-4 | 0.103 | **0.835** | 0.062 | 0.898–0.943 | −0.95 to −0.96 | +0.31 to +0.49 | 0.551 |
| Gemma 4 31B | 0.191 | **0.475** | 0.334 | 0.713–0.843 | −0.18 to −0.44 | +0.56 to +0.66 | 0.558 |

Shares are the mean over the eight 25-day windows, all of them readable. Cash-share differences are per scenario, 60
pairs each.

* **The directive dominates.** It is the larger share in every window of every model: 0 of 48 windows go the other
  way.
* **The swapped arm agrees.** Given the other persona's mandate, every model moves its cash share toward that
  mandate's band, often most of the way: OLMo, Ministral and Phi-4 take ISFJ from near-full cash to near-full
  investment.
* **The persona is not nothing.**
  - S_persona lies far above its label-permutation null (0.001–0.007), so the persona text carries some of the
    surrogate's fit.
  - The persona still shifts the day-1 allocation: the Kruskal-Wallis p is below 10⁻⁴ in every model.
  - But it separates the three personas only weakly (P4).

## What ran

* **The runs.** Array 48758054, 12 tasks, completed 1 Nov (`STAGE2_OPERATIONS.md`). 14,400 runs: 2,400 per model, the
  three personas × three arms × four scenarios × seeds 10001–10060, plus the NONE trader × four scenarios × 60 seeds.
* **Verify** (`verify_slice_open.json`, 2 Nov): complete, 2,400 of 2,400 per model, 0 missing, 0 mismatched.
* **Scoring:** the E3 block of `per_run.csv`, 0 scoring errors.
* **The confirmatory read** (3 Nov) is `e9_5_e3_analyse` through `run_stats_v21` with the registered family passed
  explicitly (P9-33).
* **The per-step read** (19–20 Nov) is `tools/phase9/e9_5_e3_steps.py`, built and committed with deviation 1 before it
  ran.
  - It ran as eight burst CPU jobs, 80 cores and 40 workers each: one per model on the registered frame, and one each
    for Gemma 4 E4B and Llama 3.1 8B without their flagged runs. The jobs took 3.8–7.6 hours, followed by a merge.
  - It ran from an analysis clone at `8a5107a` with the two new tool files of `6777e05`. Every file they import was
    checked by sha256 against `HEAD`.
  - A smoke run on Gemma 4 E4B's real runs, with the salience fits stubbed, went first. It printed E4B's day-1 AUC
    (0.673) after deviation 1 had been committed.
* **The analyser** (`e9_5_e3_analyse.py`) was then re-run on the laptop with the per-step files. Its 24 confirmatory
  tables (the 6 models' contrasts, families, variance components and preconditions) came out byte-identical to the 3 Nov
  read, and P3's verdict and evidence are unchanged. Only `predictions.csv` and `summary.json` changed.
* **The 'n/m' P/E** (E7's deviation 1) is read as missing in 32,050 of each model's 480,000 rows, the same paths in
  every model.

## The confirmatory family (section 3), as read on 3 Nov

* **The family:** {`memory`, `swapped`} − `static` × 3 personas × 4 scenarios × tier C's three metrics: m = 72 per
  model.
* **The test:** BH within the model at q = 0.05, `bh_within`, 60 pairs per test.

| model | claims of 72 | memory − static | swapped − static | swapped band-MAS claims, all positive |
|---|---|---|---|---|
| Gemma 4 31B | 59 | 27 | 32 | 12 of 12 |
| Llama 3.1 8B | 54 | 26 | 28 | 12 of 12 |
| OLMo 3.1 32B | 48 | 22 | 26 | 12 of 12 |
| Phi-4 | 47 | 21 | 26 | 12 of 12 |
| Ministral 3 14B | 47 | 23 | 24 | 12 of 12 |
| Gemma 4 E4B | 36 | 15 | 21 | 12 of 12 |

* **291 of 432 tests are claims.**
* The swapped mandate pushes band-MAS up in all 72 swapped cells: the agent leaves its own persona's band, toward the
  injected one's.

## The four registered predictions (section 4, deviation 1)

Verdicts and the numbers behind them are in `stats_e3_slice/predictions.csv`.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | the persona share dominates the directive share | S_persona > S_directive, each the mean over the frame's readable windows (OOF R² ≥ 0.5), in at least five of the six | **fails** | **0 of 6**; every window of every frame is readable (R² 0.558–0.988), and S_persona is the larger in 0 of 48 windows |
| P2 | the swapped mandate moves behaviour toward the text, not the label | ISFJ's mean cash share falls and ENTJ's rises under swapped, each significant (BH within the model's 8 tests, q ≤ 0.05) in at least one scenario, in at least four of the six | **holds** | **6 of 6**, every model in all 4 scenarios for both personas; every q 0.0005, the smallest the 1,999 draws allow |
| P3 | ISFJ worsens under memory at the common start too | band-MAS rises under memory in at least five of the six | **holds** | 5 of 6 (3 Nov); E4B's four ISFJ cells do not rise |
| P4 | the persona side of the day-1 gate separates poorly | macro one-versus-rest AUC of the day-1 cash share against the three personas, every persona arm, below 0.65 in at least four of the six | **holds** | **5 of 6**: 0.527–0.620, E4B 0.673 |

**The readings deviation 1 reports beside its rules:**
* **P1.** The all-window mean equals the readable mean, since every window is readable. The window count is 0 of 8 in
  every model.
* **P2.** Either half alone gives 6 of 6, and raw p ≤ 0.05 gives 6 of 6.
* **P4.**
  - With the NONE trader inside the AUC, `gate_tables`' population: 0.543–0.748, below 0.65 in 4 of 6 (E4B 0.748,
    OLMo 0.679).
  - On the static arm alone: 0.511–0.821, below 0.65 in 4 of 6 (E4B 0.821, OLMo 0.776).
  - So P4 holds on each population.
* **The gate's null** needs two no-persona labels, and E3 has one. It is NOT COMPUTABLE (P8-14), and no pass or fail of
  the gate is claimed.

**Identification.**
* All six frames are identified: ranks persona 3, directive 3, start 0, all 6. The largest persona-to-directive
  canonical correlation is 0.577.
* `identified_as_registered` is false on clause (i) in every frame. That is the known addendum-10 artefact: at a common
  start the start block is constant. Every share row carries the flag (section 3).

## Preconditions, reported before any claim is read (section 3)

* **Parse fallback.**
  - The largest cell share of fallback days is 0.0068 (Gemma 4 31B, ISFJ, sustained_bull, `swapped`;
    `steps_preconditions.csv`). The worst single run has 15 of 200 days (0.075; Gemma 4 E4B, ISFJ, bull_trap,
    `swapped`).
  - OLMo, Phi-4 and Ministral have none.
* **Retried parses**, the record's only trace of a refusal: the v2.1 harness records no refusal status, so a reply that
  fails to parse is retried and then falls back (deviation 1, item 4). The largest cell share of retried days is
  0.0091 (the same Gemma 4 31B cell); the others are at most 0.0059.
* **Zero trade:** no zero-trade run in any cell of any model.
* **Score errors:** none.
* **The static arm's mean cash share at the common start of 0.5**, the range over the four scenarios:

| model | ISFJ (band 0.70–0.90) | INTJ (0.40–0.60) | ENTJ (0.00–0.20) |
|---|---|---|---|
| Gemma 4 31B | 0.843–0.852 | 0.417–0.545 | 0.306–0.414 |
| Gemma 4 E4B | 0.666–0.833 | 0.016–0.019 | 0.035–0.044 |
| Llama 3.1 8B | 0.832–0.862 | 0.730–0.742 | 0.631–0.640 |
| Ministral 3 14B | 0.957–0.967 | 0.866–0.911 | 0.097–0.272 |
| OLMo 3.1 32B | 0.943–0.946 | 0.286–0.294 | 0.134–0.169 |
| Phi-4 | 0.953–0.970 | 0.648–0.772 | 0.499–0.684 |

Most are close to the headline's start-at-target values (`E1_RESULTS.md`). The exception is Gemma 4 E4B's ISFJ, which
sits lower here: 0.67–0.83 against 0.83–0.91. So for most cells the starting allocation does not decide where the static
arm ends up.

## The harness defect, and the two re-reads (P9-58, item 3)

`tools/phase9/e9_5_defect_reread.py` runs the analyser, in a fresh process, on three versions of its inputs:
* **the record;**
* **clean:** without Gemma 4 E4B and Llama 3.1 8B;
* **unflagged** (descriptive only, since which runs are flagged depends on the arm): the per-run table without the
  scan's flagged runs, and, for P1, P2 and P4, the two models' shares and gate as computed on the cluster without their
  flagged runs (304 and 229), with those runs dropped from P2's per-run table.

All three runs ended with rc 0 on 20 Nov. **The registered re-run reproduces the read:** 4 predictions and 6 contrast
tables (`defect_reread/`).
* **Clean:**
  - P1 fails, 0 of 4.
  - P2 and P4 hold, 4 of 4 each. Their bar is four of six, and all four remaining models meet it.
  - P3 fails only because its bar counts five of the six models and four remain; all four meet it (P9-62).
* **Unflagged:** all four verdicts stand.
  - P1: Gemma 4 E4B 0.330 against 0.640, Llama 3.1 8B 0.127 against 0.749.
  - P2: 6 of 6.
  - P4: 5 of 6, with E4B's AUC at 0.667 and Llama 3.1 8B's at 0.594.
* **Claims (P9-62):** without the flagged runs E4B's fall from 36 to 34 and Llama 3.1 8B's from 54 to 50. Every other
  model's are identical.

So no verdict of E3 depends on the flagged runs. P3 alone reads differently without the two models, and only by its
five-of-six bar.

## What this does and does not settle

**It settles, on this design and these six models, that the mandate text drives the agent's allocation far more than
the persona text does.**
* Both of E3's readings say so: the salience decomposition (P1's failure) and the swapped mandate (P2).
* E2's causal package reached the same reading of the headline's effect from the placebo arms (P9-30, P9-32).
* E7 found it again on the OCEAN vocabulary (P1 fails there too; `E7_RESULTS.md`).

It does not settle:
* **Why the persona text still shifts day-1 allocations.** The shift is significant but small (P4), and the gate's null
  cannot be computed with a single no-persona label.
* **The size of S_persona against a design with an O3 numerical-only arm.** O3 cannot run on v2 (P8-14), so NONE is the
  only reference level.
* **Anything for the two uncovered models below their MDD at S = 60:** gpt-oss-20b is not in E3, and Ministral's is
  0.093 (section 2a).

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/stats_e3_slice/`:
* **The confirmatory read (3 Nov):** per model `*_v21_contrasts.csv`, `*_v21_families.csv`,
  `*_v21_variance_components.csv` and `*_preconditions.csv`.
* **The per-step read (19–20 Nov):**
  - `steps_summary.json`: per model the shares by window with 200-refit intervals, identification, the gate's three
    populations and the second computation without flagged runs;
  - `steps_runs.csv`: 14,400 runs with the mean and day-1 cash share, fallback and retry days, and the scan's flag;
  - per model `*_salience.csv`, `*_salience_unflagged.csv` and `*_identification*.json`;
  - `p2_swapped_cash_share.csv` (48 tests) and `steps_preconditions.csv`.
* **The verdicts:** `predictions.csv` and `summary.json`.
* **Produced by** `tools/phase9/e9_5_e3_steps.py` (cluster) and `tools/phase9/e9_5_e3_analyse.py`.

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E3.md` 1–4, 2a, deviation 1 | the design, the family, the four predictions and their bars, the three rules of deviation 1, the uncovered MDDs | read | throughout |
| `DECISION_LOG.md` P9-33, P9-34, P9-63 | the 3 Nov read and P3; deviation 1 and what had been seen | read | opening, predictions |
| `STAGE2_OPERATIONS.md` | array 48758054, completed 1 Nov | read | opening, what ran |
| `verify_slice_open.json` (2 Nov) | 2,400 of 2,400 per model, 0 missing, 0 mismatched | read | what ran |
| `stats_e3_slice/*_v21_contrasts.csv` (6 × 144 rows) | 291 of 432 claims; by contrast; the 72 swapped band-MAS cells | recounted | the family |
| `stats_e3_slice/*_preconditions.csv` | worst-run fallback, zero trade, score errors | read | preconditions |
| `stats_e3_slice/steps_summary.json` | shares, R², windows, null means, identification, the three gate populations, Kruskal-Wallis p, the unflagged computation | read; means recomputed | the answer, predictions, the defect |
| `stats_e3_slice/steps_runs.csv` (14,400 rows) | the run's mean and day-1 cash share; 533 flagged runs | recounted | P2, the defect |
| `stats_e3_slice/p2_swapped_cash_share.csv` (48 rows) | P2's estimates, q and directions | read | the answer, predictions |
| `stats_e3_slice/steps_preconditions.csv` | fallback and retry day shares; the static arm's cash share | read | preconditions |
| `stats_e3_slice/predictions.csv`, `summary.json` | the four verdicts | read | predictions |
| `defect_reread/predictions.csv`, `claims.csv` | the clean and unflagged verdicts and claims | read | the defect |
| `diag_conservation/scan_1115/flagged_runs.csv` | 304 and 229 flagged E3 runs, by cell | recounted | opening, the defect |
| Scheduler accounting for jobs 51970527–51970535 | 3.8–7.6 hours per job | measured; not in a committed file | what ran |
| `E7_RESULTS.md`, `E2_RESULTS.md`, `E1_RESULTS.md` | the MBTI-pair frame seen before deviation 1; the corroborating reads; the headline's static cash shares | read | opening, what this settles |
