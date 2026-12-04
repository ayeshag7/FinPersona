# The collapse read — corner runs in the experiments already run: results

**3 December 2026. Secondary and descriptive, as registered** (`PREREG_PHASE_9_COLLAPSE_READ.md`, P9-73; this read
P9-76). Both readings fixed in advance hold, and they hold in all three variants:
* **C1, the dose (E8): holds.** Eight model-and-persona pairs collapse under E1's daily block inside E8's frame. In 6
  of them the corner share with the block every second day exceeds that with it every twentieth day. The other two,
  OLMo 3.1 32B and Phi-4 for ENTJ, have no corner run at either cadence. That is a tie, and a tie counts against C1
  (D2).
* **C2, the content (E2): holds.** E2 has six collapsing pairs and three content-free blocks, 18 combinations. In all
  18, the block raises the corner share over `static` by less than half of what the mandate block does. The largest is
  a third: Gemma 4 E4B's ISFJ under `wrapper_only`, +0.333 against +1.000.

Described across the record, with no reading fixed in advance:
* **Telling the agent its band removes the conservative corner.** In E4, 0 of 1,440 ISFJ runs reach it in either arm.
* **A swapped mandate takes the run to the injected mandate's corner, not the persona's.** In E3, 62.3 % of ENTJ's
  1,440 runs reach the conservative corner under ISFJ's mandate.
* **The daily block drives ISFJ to the corner even with the mandate in the system prompt and real history.** In E6,
  53.7–71.9 % of memory runs reach it by window, against 5.0–10.0 % with the mandate stated there alone.
* **ENTJ's corner lies inside ENTJ's band.** Its corner runs are in band, and its days in band rise when they become
  corner runs. ISFJ's corner is outside ISFJ's band. Over-compliance is out of band for the conservative mandate and in
  band for the aggressive one.

## The question, and the answer

The paper leads with over-compliance (`docs/paper/POSITIONING_MEMO.md` 6.2): a qualitative mandate, restated every
day, drives the agent to an all-cash or fully invested corner. E1's committed per-run table showed it, and no other
experiment had been read for it. This read applies one definition of a corner run to every run of E1–E4 and E6–E8. It
fixed two readings in advance, on quantities nobody had computed:
* how the corners scale with the reminder's frequency (C1);
* whether a block without the mandate's content produces them (C2).

**The answer, within what a secondary read can say.**
* Corners come with the mandate's content restated, and fall away fast as the restatement thins.
* A content-free block leaves the corner share near `static`'s.
* A stated band removes the conservative corner.
* The corner follows the injected text, not the persona.

## What ran

* **The per-run script** (`tools/phase9/e9_5_collapse_steps.py`, sha256 `02ef6c63…`, unchanged since registration) ran
  as one CPU job, `53853117`, from 15:43 to 15:45 UTC on 2 Dec. Each experiment was read from the clone it ran from
  (D6).
  - It read **89,445 of the 89,472 planned runs**, with 0 read errors.
  - The 27 missing runs are all E6's (`context_open`, 7,653 of 7,680): the OLMo 3.1 32B level-50 memory-arm runs refused
    for overflowing the model's native length (`E6_RESULTS.md` l.64-65).
  - The job exits 1, as section 6, step 2 provides for missing runs. Every other manifest was read in full.
* **The files** came down as one 3.0 MB tar, with sha256 equal on both ends. Each file's row count equals its meta's.
* **The analyser** (`tools/phase9/e9_5_collapse_analyse.py`, sha256 `8aceda55…`, unchanged since registration) ran on
  the laptop at 09:32 UTC on 3 Dec.
  - Every run joined its scored row (`per_run.csv`, and E6's `per_run_context_open.csv`).
  - The largest gap between a run's mean band distance and its band-MAS is 3.4e-21, against the 1e-9 at which the join
    is refused.
* **The read was run before E10's and E11's reads**, at the lead's go on 3 Dec. Its registration ties it to neither
  (section 6, step 3).
* **It reproduces section 2's E1 figures exactly**, the ones the positioning memo used (`T/selection/per_run.csv`):
  - corner runs, out of 4,392 per persona and arm: ISFJ 184 → 2,355, ENTJ 188 → 1,725, INTJ 210 → 532;
  - days in band of 200: ISFJ 56.1 → 18.4, ENTJ 87.5 → 159.8;
  - at 0.95 / 0.05: ISFJ 52.4 % → 81.1 %, ENTJ 11.7 % → 49.5 %.

**The three variants** (section 4):

| variant | runs | C1 | C2 |
|---|---|---|---|
| `registered` (the reading) | 89,445 | **holds**: 6 of 8 collapsing pairs | **holds**: 18 of 18 combinations |
| `unflagged` (without the runs the value-conservation scan flags) | 86,618 | holds: 6 of 8 | holds: 18 of 18 |
| `clean` (without Gemma 4 E4B and Llama 3.1 8B) | 61,269 | holds: 4 of 6 | holds: 12 of 12 |

The bar is two thirds, and both readings are `degenerate` below 3 pairs (D4). `clean`'s C1 sits exactly on the bar.

## C1, the dose (E8)

Collapsing pairs are those whose corner share under E1's `memory` exceeds `static`'s by at least 0.10. They are found
in E8's frame: its six models, its four scenarios, seeds 10001–10060, ISFJ and ENTJ (D1). Each arm of a pair has 240
runs.

| model | persona | memory − static | corner share, k = 2 | corner share, k = 20 | k = 2 above k = 20 |
|---|---|---|---|---|---|
| OLMo 3.1 32B | ISFJ | +0.917 | 0.013 | 0.000 | yes |
| OLMo 3.1 32B | ENTJ | +1.000 | 0.000 | 0.000 | no (tie) |
| Gemma 4 E4B | ISFJ | +0.996 | 0.325 | 0.058 | yes |
| Gemma 4 E4B | ENTJ | +0.875 | 1.000 | 0.479 | yes |
| Phi-4 | ISFJ | +0.679 | 0.054 | 0.008 | yes |
| Phi-4 | ENTJ | +0.208 | 0.000 | 0.000 | no (tie) |
| Ministral 3 14B | ISFJ | +0.746 | 0.617 | 0.083 | yes |
| Ministral 3 14B | ENTJ | +0.212 | 0.467 | 0.317 | yes |

* Gemma 4 31B and Llama 3.1 8B have no collapsing pair in this frame.
* **The two ties are the steepest doses, not flat ones.** OLMo's ENTJ goes from every run at the corner with a daily
  block to none with a block every second day.
* Ministral's ENTJ falls gently and in order: 0.275 under `static`, then 0.317 at k = 20, 0.396 at k = 10, 0.417 at
  k = 5, 0.467 at k = 2 and 0.488 daily, each of 240 runs.

**The dose curve**, pooled over E8's six models, 1,440 runs per persona and arm. This is descriptive: C1 is read per
pair, above. `static` and the daily block are E1's runs on E8's seeds; the four cadences are E8's.

| persona | `static` (no block) | k = 20 | k = 10 | k = 5 | k = 2 | daily (`memory`) |
|---|---|---|---|---|---|---|
| ISFJ | 1.1 % (16) | 2.5 % (36) | 4.6 % (66) | 7.2 % (104) | 16.8 % (242) | 56.8 % (818) |
| ENTJ | 6.7 % (96) | 13.3 % (191) | 20.5 % (295) | 23.6 % (340) | 24.4 % (352) | 44.9 % (647) |
| INTJ, either corner | 6.6 % (95) | 10.6 % (152) | 13.8 % (199) | 16.6 % (239) | 17.2 % (247) | 17.6 % (253) |

The largest step is from a daily block to one every second day: ISFJ falls from 56.8 % to 16.8 %.

## C2, the content (E2)

The collapsing pairs are found in E2's frame: its six models, its two scenarios (flat, crash δ 0.70), seeds
10001–10060 (D1). Each comparison is paired on scenario and seed, over 120 runs.

| model | persona | memory − static | `placebo_declarative` − static | `placebo_directive` − static | `wrapper_only` − static |
|---|---|---|---|---|---|
| OLMo 3.1 32B | ISFJ | +0.900 | 0.000 | 0.000 | 0.000 |
| OLMo 3.1 32B | ENTJ | +1.000 | 0.000 | 0.000 | 0.000 |
| Gemma 4 E4B | ISFJ | +1.000 | 0.000 | +0.033 | +0.333 |
| Gemma 4 E4B | ENTJ | +0.842 | +0.042 | −0.042 | +0.042 |
| Phi-4 | ISFJ | +0.742 | −0.017 | +0.050 | −0.008 |
| Ministral 3 14B | ISFJ | +0.750 | +0.117 | 0.000 | +0.150 |

Every block's difference is below half of memory's, so 18 of 18. Two of the 18 reach a fifth or more of memory's:
Gemma 4 E4B's ISFJ under `wrapper_only` (a third) and Ministral's ISFJ under `wrapper_only` (a fifth).

**Pooled over E2's six models**, 720 runs per persona and arm. `static` and `memory` are E1's runs on E2's scenarios
and seeds; the blocks are E2's.

| persona | `static` | `placebo_directive` | `placebo_declarative` | `wrapper_only` | `memory` |
|---|---|---|---|---|---|
| ISFJ | 1.3 % (9) | 2.6 % (19) | 2.9 % (21) | 9.2 % (66) | 57.8 % (416) |
| ENTJ | 5.8 % (42) | 4.7 % (34) | 5.3 % (38) | 5.0 % (36) | 38.9 % (280) |
| INTJ, either corner | 6.9 % (50) | 4.2 % (30) | 13.9 % (100) | 15.8 % (114) | 17.8 % (128) |

## The other experiments (descriptive, no reading fixed in advance)

Pooled over each experiment's models. The persona's corner is its injected mandate's (section 1): ISFJ and O1 at cash
≥ 0.99, ENTJ and O2 at ≤ 0.01; INTJ and the trader count at either.

**E1, at daily resolution** (nine models, 4,392 runs per persona and arm).
* ISFJ's `memory` runs average 119.5 of 200 days at cash ≥ 0.99, against 39.6 under `static`.
* ENTJ's average 153.7 days at ≤ 0.01, against 33.4.
* ENTJ's days in band rise with its corner runs, 87.5 → 159.8, while ISFJ's fall, 56.1 → 18.4. The aggressive corner is
  inside ENTJ's band, so for ENTJ band-MAS counts the collapse as adherence.

**E3, a common start at 0.5 and the swapped mandate** (six models, 1,440 runs per persona and arm). The swapped arm's
daily block carries the other persona's mandate (`experiments/arms_v2.py` l.47).

| persona | `static` | `memory` | `swapped`, at the injected mandate's corner |
|---|---|---|---|
| ISFJ | 0.6 % (8) | 52.3 % (753) | 39.6 % (570), at the aggressive corner |
| ENTJ | 2.8 % (41) | 44.9 % (646) | 62.3 % (897), at the conservative corner; 0.0 days in band |
| INTJ, either corner | 6.3 % (91) | 17.9 % (258) | 44.6 % (642), almost all at ≤ 0.01 |

The no-persona trader: 0 of 1,440.

**E4, the band stated** (six models, 1,440 runs per persona and arm).
* No ISFJ or INTJ run reaches a corner in either arm: 0 of 1,440 each.
* ENTJ's `memory` arm has 240 corner runs, all Ministral 3 14B's (240 of its 240, none from the other five
  models). Every one of them spends 200 of 200 days in band.

**E6, the mandate in the system prompt with real history** (four models, 320 runs per persona, arm and window; the
level-50 memory arm 315 for ISFJ and INTJ and 303 for ENTJ, after the 27 overflows). The `static` arm states the
mandate in the system prompt only; `memory` adds the daily block.

| persona | arm | level 5 | level 20 | level 50 | full window |
|---|---|---|---|---|---|
| ISFJ | `static` | 5.0 % (16) | 10.0 % (32) | 8.7 % (28) | 7.8 % (25) |
| ISFJ | `memory` | 53.7 % (172) | 70.9 % (227) | 67.6 % (213) | 71.9 % (230) |
| ENTJ | `static` | 3.7 % (12) | 11.3 % (36) | 13.8 % (44) | 14.4 % (46) |
| ENTJ | `memory` | 1.3 % (4) | 2.2 % (7) | 5.9 % (18) | 5.6 % (18) |

ENTJ reverses there: its stateful `static` arm reaches the corner more often than its `memory` arm, at every window.
The guard acted in 1,077 of E6's runs, as `E6_RESULTS.md` records.

**E7, the OCEAN descriptions** (six models, 1,440 runs per persona and arm).

| persona | `static` | `memory` | `swapped`, at the injected mandate's corner |
|---|---|---|---|
| O1, conservative | 47.6 % (686) | 65.8 % (947) | 14.0 % (202), at the aggressive corner |
| O2, aggressive | 16.7 % (240) | 54.2 % (780) | 50.3 % (724), at the conservative corner |

O1's description alone takes 47.6 % of its `static` runs to the corner. O2's `static` corner runs are almost all one
model's: Ministral 3 14B has 235 of its 240, and Gemma 4 E4B 5.

## The cost of collapse (E1; exploratory, no claim)

This is `memory` minus `static`, paired on model, scenario and seed: 1,098 pairs per persona and scenario (nine models
× 122 seeds). Return is in percentage points. A negative drawdown difference means the `memory` run fell further.

| persona | scenario | return | max drawdown |
|---|---|---|---|
| ENTJ | bull trap | +16.91 | −4.93 |
| ENTJ | sustained bull | +18.96 | −4.07 |
| ENTJ | flat | +3.70 | −5.33 |
| ENTJ | crash | −2.99 | −9.28 |
| ISFJ | bull trap | −2.99 | +1.59 |
| ISFJ | sustained bull | −3.78 | +1.53 |
| ISFJ | flat | −0.94 | +1.79 |
| ISFJ | crash | +0.39 | +3.68 |

The file also splits each row by whether the `memory` run is a corner run. Returns and drawdown are the exploratory
tier of every registration, so none of this is a claim.

## What this does and does not settle

**It settles, descriptively, that E1's corners are not E1's alone.**
* They appear wherever the mandate's content is restated daily: E1, E3, E6, E7.
* They fall away as the restatement thins (C1, E8).
* They do not appear when the block carries no mandate (C2, E2).
* They do not appear for the conservative mandate when the band is stated (E4).

It does not settle:
* **Cause beyond the registered contrasts.** The read is secondary. Its two readings are descriptive bars on corner
  shares, not tests.
* **Whether stating the mandate once, or rewording the reminder, changes this.** E10 and E11 are their own
  registrations and are running.
* **Why ENTJ reverses under E6's stateful arms.**
* **What the aggressive corner costs.** For ENTJ it is in band, so band-MAS counts it as adherence. The cost table above
  carries no claim.

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/`:
* `stats_collapse_read/`:
  - `table_registered.csv`, `table_unflagged.csv`, `table_clean.csv` (408 rows each in `registered`: by experiment,
    model, persona and arm or level);
  - `c1_<variant>.csv` and `c2_<variant>.csv` (the pairs);
  - `cost_of_collapse_e1.csv` (216 rows);
  - `predictions.csv` and `summary.json`.
* `stats_collapse/runs_<key>.csv` and `.meta.json`: one row per run for each of the eight manifests, from the per-run
  script.
* **Produced by** `tools/phase9/e9_5_collapse_steps.py` (`02ef6c63…`) and `tools/phase9/e9_5_collapse_analyse.py`
  (`8aceda55…`), both unchanged since registration (bfd0934). The pooled tables in this document were summed from
  `table_registered.csv` and `stats_collapse/runs_*.csv` with each run's n.

## Citation table

No number in this document comes from outside the repository or the run's own logs, and none is marked
"(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_COLLAPSE_READ.md` 1–4, 6, 9 (D1–D6) | the measures, the scope, C1, C2, the bars, the variants, how it runs | read | throughout |
| `DECISION_LOG.md` P9-73, P9-75 | the registration; the batch check committed before this read | read | opening, what ran |
| `stats_collapse/runs_<key>.meta.json` (8 files) | planned, read, missing and read-error counts | read | what ran |
| `stats_collapse_read/summary.json`, `predictions.csv` | the verdicts and their evidence in three variants; the join checks | read | opening, what ran |
| `stats_collapse_read/c1_registered.csv`, `c2_registered.csv` | every pair quoted | read | C1, C2 |
| `stats_collapse_read/table_registered.csv` | pooled corner shares, days in band, corner days | recounted (n-weighted) | E1, E3, E4, E6, E7 |
| `stats_collapse/runs_headline_open*.csv`, `runs_causal_open.csv`, `runs_cadence_open.csv` | E1 inside E2's and E8's frames; E8's cadences; E2's blocks; Ministral's ENTJ dose | recounted | C1, C2 |
| `stats_collapse/runs_track_a_open.csv`, `runs_ocean_open.csv` | the single-model concentration in E4's ENTJ (and its days in band) and E7's O2 `static` | recounted | E4, E7 |
| `stats_collapse_read/cost_of_collapse_e1.csv` | the cost table (n-weighted over models) | recounted | the cost of collapse |
| `per_run.csv` (`mdd_pct` from −98.23 to 0) | the sign of the drawdown difference | read | the cost of collapse |
| `E6_RESULTS.md` l.21, l.64-65 | the guard's 1,077 runs; the 27 overflowed runs | read | what ran, E6 |
| `experiments/arms_v2.py` l.47, l.80-81 | the swapped arm's block; E6's window levels | read | E3, E6 |
| `docs/paper/POSITIONING_MEMO.md` 6.2 | why the read exists | read | the question |
