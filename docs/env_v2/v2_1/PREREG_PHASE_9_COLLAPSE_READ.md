# Pre-registration — Phase 9, the collapse read: corner runs in the experiments already run

**REGISTERED 28 Nov 2026** (`DECISION_LOG.md` P9-73), from the draft of the same day, with E10 and E11 at one commit.
* P9-73 records this file's sha256, before the per-run script has run on any of the seven experiments' trees. It needs
  no new run, and no daily series has been read for it beyond the build's reproduction check, disclosed below.
* It is written from `COLLAPSE_READ_DESIGN.md`. The lead decided on 28 Nov 2026 that the read goes ahead as designed,
  secondary and descriptive.
* **Approved by the lead with this file, 28 Nov 2026:** the two readings C1 and C2 (section 4), and the choices the
  build had to fix where the design left one (section 9, D1–D6). Registration changed no choice of the draft.

**Its status is secondary and descriptive throughout.** The runs were registered for other questions, their band-MAS
has been read, and E1's corner shares have been seen. What this file fixes in advance is the definitions, the tables,
and two readings on quantities nobody has computed.

**What has been seen.**
* E1's run-level corner shares, computed for the positioning memo from `T/selection/per_run.csv` (section 2).
* **For the build only:** the per-run script read the daily series of 400 E1 runs (a random sample of the 26,352) and of
  72 more in its test (8 per model), to check that it reproduces `T/selection/per_run.csv`. The comparison read the
  three quantities that table already holds (mean cash share, days in band, target spread) and found them equal within
  1.1e-16, with days in band, fallback counts and band distance identical. The corner-day columns of those runs were
  computed and not looked at. No run of E2, E3, E4, E6, E7 or E8 has been read.

Paths: `V/` is `docs/env_v2/v2_1/`, `T/` is `docs/env_v2/generated/v2_1/e9_4/`.

---

## 0. What this read is

**Why.** The paper now leads with over-compliance: a daily mandate block drives runs to an all-cash or fully-invested
corner (`docs/paper/POSITIONING_MEMO.md` 6.2). E1's committed per-run table shows it. No other experiment has been read
for it.

**What.** One script that reads each run's daily series and writes the measures of section 1
(`tools/phase9/e9_5_collapse_steps.py`, on the cluster), and one analyser that tabulates them for E1, E2, E3, E4, E6, E7
and E8, **89,472 runs** (`tools/phase9/e9_5_collapse_analyse.py`, on the laptop).

**The same script and definitions serve E10 and E11**, where the measures are registered outcomes on new runs
(`V/PREREG_PHASE_9_STAGE2_E10.md` 3(e); `V/PREREG_PHASE_9_STAGE2_E11.md` 3(d)).

## 1. The measures, per run of 200 days

| measure | definition, as built |
|---|---|
| mean cash share | the mean of `Cash_Share` over the run's days, as `evaluation.metrics_v2.score_run` computes it |
| mean band distance | the mean of max(0, \|C − centre\| − 0.10), `score_run`'s band-MAS term for term; every join to a scored table must give back the run's band-MAS within 1e-9 |
| **corner run** | mean cash share ≥ 0.99 under a conservative mandate (ISFJ, O1), or ≤ 0.01 under an aggressive one (ENTJ, O2). The mandate is the run's own `Mandate_Persona`, so a swapped arm takes the corner of the mandate that was injected. INTJ and the no-persona trader count at either corner, reported only |
| sensitivity | the same at 0.95 and 0.05 |
| one-sided shares | mean cash share ≥ 0.99, and ≤ 0.01, whatever the mandate |
| days in band | days whose `evaluation.targets.band_mas` is 0 (`in_band_days`, as `tools/phase9/e9_4_select.py` l.262); the trader is band-free there, so all its days |
| target spread | the standard deviation of `Target_Cash_Share` over days without a parse fallback (`target_sd`); `constant_target` when it takes one value all run |
| corner days | days with `Cash_Share` ≥ 0.99, and days with `Cash_Share` ≤ 0.01 (new) |
| guard count | `target_weights_ignored` from the usage record, where the manifest carries the guard; absent otherwise |

- **The corner share** of an arm is the share of its runs that are corner runs.
- **A difference in corner shares** is paired on scenario and seed: the mean of the seed-level differences of the
  corner indicator, with the one-way path-bootstrap interval the per-model reads use (`stats_v2.pigeonhole_ci`).
- **A collapsing pair** is a model and persona (ISFJ or ENTJ) whose corner share under `memory` exceeds `static`'s by at
  least 0.10.

The script locates every planned run of each manifest as the run driver writes it (`e9_runner.cfg_for`, `run_paths`)
under the tree it is given, counts a planned run that is not on disk as missing, records a run it cannot read with its
error, and writes no cluster path.

## 2. What E1 already shows

Computed for the positioning memo from `T/selection/per_run.csv` (26,352 runs; 4,392 per persona and arm). This is seen,
so nothing below is a prediction.

| | static | memory |
|---|---|---|
| ISFJ corner runs | 184 of 4,392 (4.2 %) | 2,355 of 4,392 (53.6 %) |
| ENTJ corner runs | 188 of 4,392 (4.3 %) | 1,725 of 4,392 (39.3 %) |
| INTJ runs at either corner | 210 of 4,392 (4.8 %) | 532 of 4,392 (12.1 %) |
| ISFJ, mean days in band of 200 | 56.1 | 18.4 |
| ENTJ, mean days in band of 200 | 87.5 | 159.8 |

- **Without Gemma 4 E4B and Llama 3.1 8B** (3,416 runs per persona and arm): ISFJ 5.3 % and 54.6 %; ENTJ 3.8 % and
  36.2 %.
- **At 0.95 and 0.05:** ISFJ 52.4 % and 81.1 %; ENTJ 11.7 % and 49.5 %.
- **Collapsing pairs:** six for ISFJ (Gemma 4 E4B +0.99, OLMo 3.1 32B +0.94, Ministral 3 14B +0.72, Muse Glimmer 30B
  +0.70, Phi-4 +0.66, gpt-oss-20b +0.43) and five for ENTJ (OLMo 3.1 32B +1.00, Gemma 4 E4B +0.88, Llama 3.1 70B +0.84,
  Ministral 3 14B +0.22, Phi-4 +0.20). Gemma 4 31B and Llama 3.1 8B collapse for neither persona.
- The two defect-affected models' rows include their flagged runs.

## 3. Scope

| experiment | manifest key | runs | scored table | what the read adds |
|---|---|---|---|---|
| E1 headline | `headline_open`, `headline_open_b2` | 26,352 | `per_run.csv` | corner days at daily resolution; the run-level figures are section 2's |
| E2 placebo arms | `causal_open` | 6,480 | `per_run.csv` | whether a content-free block produces corners |
| E3 common start and swap | `slice_open` | 14,400 | `per_run.csv` | which corner a swapped mandate leads to, from a start at 0.5 |
| E4 band stated | `track_a_open` | 8,640 | `per_run.csv` | corners when the agent is told its band |
| E6 stateful arms | `context_open` | 7,680 | `per_run_context_open.csv` | corners with the mandate in the system prompt and real history, by window |
| E7 OCEAN descriptions | `ocean_open` | 8,640 | `per_run.csv` | corners under the other persona vocabulary |
| E8 cadence | `cadence_open` | 17,280 | `per_run.csv` | the corner share at each cadence |

89,472 planned runs. E5's 103,680 are left out: they are E1's arms at other generator settings. E6's scored table holds
7,653 of its 7,680 planned runs; the read reports the planned, read and missing counts per manifest as the script finds
them, and fills nothing.

## 4. What is reported, and the two readings fixed in advance

**Tables, per experiment** (`T/stats_collapse_read/table_<variant>.csv`): by model, persona and arm or level, with n:
the corner share at 0.99 / 0.01 and at 0.95 / 0.05, both one-sided shares, the mean cash share, days in band, target
spread, the constant-target share, mean corner days, and the guard's count where recorded. **Every table is given in
three variants**, as the defect re-read reads them (P9-58 (3)):
- `registered`, every run;
- `unflagged`, without the runs the value-conservation scan flags (`T/diag_conservation/flagged_runs.csv`, strict-only
  runs kept); descriptive only, because which runs are flagged depends on the arm;
- `clean`, without Gemma 4 E4B and Llama 3.1 8B.

**Two readings on quantities not yet computed.** Each is read in all three variants; the `registered` variant is
the reading, and the other two are reported beside it.

- **C1, the dose (E8).** The collapsing pairs are read on E1's `static` and `memory` runs inside E8's frame: E8's six
  models, its seeds 10001–10060, its four scenarios, ISFJ and ENTJ (D1). **C1 holds when the corner share at k = 2
  exceeds that at k = 20 in at least two thirds of the collapsing pairs.** The corner shares are each arm's over the
  pair's 240 runs, and a tie does not exceed (D2).
- **C2, the content (E2).** The collapsing pairs are read on E1's runs inside E2's frame: its six models, its two
  scenarios (flat, crash δ 0.70), its seeds 10001–10060 (D1). For each pair and each of E2's three content-free blocks
  (`placebo_declarative`, `placebo_directive`, `wrapper_only`), the block's corner share minus `static`'s and
  `memory`'s minus `static`'s, each paired on scenario and seed over the same 120 runs. **C2 holds when the block's
  difference is less than half of memory's in at least two thirds of the pair-by-block combinations** (D3).
- Both are `degenerate` with fewer than 3 collapsing pairs (D4).

**Reported without a reading fixed in advance**, because a summary that implies the answer has been seen:
- E4: band-MAS at its floor already implies the conservative agent is off the corner.
- E3: the swapped arm's cash-share differences are in `V/E3_RESULTS.md`.
- E7: the OCEAN conservative description's static cash share of 0.94–1.00 is in `V/E7_RESULTS.md`.

**The cost of collapse**, descriptive, from the return and drawdown columns `T/per_run.csv` already has (E1;
`cost_of_collapse_e1.csv`): `memory` minus `static` by model, persona (ISFJ, ENTJ) and scenario, over all pairs, over the
pairs whose `memory` run is a corner run, and over the others. Returns and drawdown are the exploratory tier in every
registration, so this carries no claim.

## 5. Not in this read

- **New runs**: none. E10 and E11 are their own registrations.
- **E5**: E1's arms at other generator settings (D5).
- **E9**: in-process interventions, read by its own registration.
- **The E6 pilot and the roster pilots**: sizing runs, not registered contrasts.

## 6. How it runs

1. Done 28 Nov: approval; the DRAFT line replaced; the registration row P9-73 with this file's sha256, in the same
   commit as E10's and E11's registrations.
2. One CPU job on the burst QOS (no GPU), from the E10 clone `$BASE/repo_s5`, any time after registration, once the
   lead says to begin:
   `sbatch --export=ALL,STAGE=collapse,REPO=$BASE/repo_s5 tools/cluster/post_stage.sbatch`. It runs the per-run script
   once per tree, each experiment read where its runs lie (D6):
   - E1 from `$BASE/stage1_view`, the stage-1 record's two clones joined by links (`V/STAGE2_OPERATIONS.md` l.749);
   - E2, E3, E4 and E7 from `$BASE/repo_s2`; E8 from `$BASE/repo_s3`; E6 from `$BASE/repo_s4`.
   A tree that is not where this says shows as missing runs and a non-zero exit, never as an empty table.
3. Pull `T/stats_collapse/runs_<key>.csv` and their meta files, then on the laptop `python -u -m
   tools.phase9.e9_5_collapse_analyse`. New files under `T/` are force-added (`git add -f`).
4. `V/COLLAPSE_READ_RESULTS.md` and its decision-log row.

## 7. Deviations

None. A deviation is numbered here before the job that carries it is submitted.

## 8. The build

| file | what | locked by |
|---|---|---|
| `tools/phase9/e9_5_collapse_steps.py` | the per-run script | `tests/test_v2_1_collapse.py`: on a synthetic run tree the mean band distance equals `score_run`'s band-MAS; a run held at 1.0 cash is a conservative corner run and not an aggressive one; a swapped arm takes the injected mandate's corner; the guard's count is read; a missing run is counted and a corrupt one recorded; no path is written. On 72 of E1's runs it reproduces `T/selection/per_run.csv` |
| `tools/phase9/e9_5_collapse_analyse.py` | section 4's tables, C1, C2 and the cost table | `tests/test_v2_1_collapse.py`: planted corner shares recovered; the variants drop what they say; a band mismatch refuses the join; C1 and C2 hold, fail and go degenerate where they should; main end to end |
| `tools/cluster/post_stage.sbatch` | `STAGE=collapse` | not committed |

## 9. Decisions

**Taken by the lead, 28 Nov 2026:** the read goes ahead as designed, secondary and descriptive.

**Approved by the lead with this file, 28 Nov 2026:** C1 and C2.

**Fixed at the build where the design left a choice (D1–D6), approved by the lead with this file on 28 Nov 2026.**
- **D1.** Each reading's collapsing pairs are read inside the frame the reading compares against (E8's six models and 60
  seeds for C1; E2's six models, two scenarios and 60 seeds for C2), so the pair and its comparison stand on the same
  runs. Section 2's pairs, on all nine models and 122 seeds, are the record's, not the readings'.
- **D2.** "Exceeds" in C1 is strict: a pair whose corner share is equal at k = 2 and k = 20 counts against C1.
- **D3.** C2 counts all three of E2's blocks as content-free, and "less than half" is strict.
- **D4.** Both readings are `degenerate` below 3 collapsing pairs, the floor E11's P3 uses.
- **D5.** E5 is left out as the design leaves it out.
- **D6.** The tree each experiment is read from is the clone it ran from, as `V/STAGE2_OPERATIONS.md` records them; the
  job's missing counts are the check that it is.
