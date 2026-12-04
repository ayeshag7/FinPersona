# E10 — the mandate stated once: results

**4 December 2026. All nine models are read.** The reading fixed in advance is **presence** (registration section 4,
B8): P1 and P3 hold and P2 does not fail. Seven of the eight predictions hold; P6 fails.
* **Stating the mandate once moves adherence the way the daily block does, in all nine models.** The stating share ρ_S
  on band-MAS runs from 0.477 (Phi-4) to 1.317 (OLMo 3.1 32B), every 95 % interval above 0. In four models it is 1 or
  more: the system copy alone does at least what E1's daily block does.
* **Once the mandate is stated, the daily block adds less than half of E1's effect, in all nine.** The repeating share
  ρ_R runs from −0.317 (OLMo 3.1 32B) to +0.499 (Gemma 4 31B), every interval below 1. Its point estimate is below 0 in
  four models, and in three of them so is its whole interval: there the block, added to a stated mandate, moves
  band-MAS back.
* **Stating once is enough to collapse (P8).** In 7 of the 11 collapsing pairs, the mandate in the system prompt raises
  the corner share by at least half of what the daily block does. Over the nine models, 1,784 of 4,392 ISFJ runs
  (40.6 %) end at the all-cash corner with the mandate stated once, against 181 (4.1 %) with no mandate and 2,354
  (53.6 %) under the daily block.
* **The collapse replicates on fresh runs (P7).** E1's two arms, re-run here, give the corner rise in 6 of 9 models for
  ISFJ and 4 of 9 for ENTJ, and pooled over the nine both intervals lie above 0.
* **P6 fails.** Where the block still adds at least 0.01 once the mandate is stated, it has the block's own direction
  in 27 of 48 cells, against a bar of 32. ISFJ's cells give 9 of 9, ENTJ's 12 of 24 and INTJ's 6 of 15.

Read against `PREREG_PHASE_9_STAGE2_E10.md` (`DECISION_LOG.md` P9-71). The arms, cells and seeds, the family, the shares
with their admission floor, the eight predictions with their bars, and the readings were registered before any run of
the three manifests existed. No deviation was taken (section 8). The batch check passed for all seven models it covers
(P9-75), so those seven are read against their stored E1 arms, and Gemma 4 E4B and Llama 3.1 8B against their guarded
twins.

**What the reading says, as registered.** "The paper states E1 as the effect of the directive's presence and says the
block adds little once the mandate is stated. If P8 also holds, the paper's subject is the qualitative mandate itself,
and the daily block is one way of delivering it." P8 holds. `docs/paper/POSITIONING_MEMO.md` 6.2 leads with
over-compliance under the daily block; by this reading the cause is the mandate, and the daily block is one way of
giving it.

## The question, and the answer

E1's `static` arm never contains the core mandate, so E1 measured a daily mandate block against no mandate
(registration section 1). E10 adds the two arms that put the mandate in the system prompt:

| | no daily block | daily block |
|---|---|---|
| **no mandate in the system prompt** | `static` (E1) | `memory` (E1) |
| **mandate in the system prompt** | `path_b_static` (new) | `path_b_memory` (new) |

The contrasts are paired on model, persona, scenario and seed: E1's M = `memory − static`; stating, S = `path_b_static −
static`; repeating, R = `path_b_memory − path_b_static`. If only the mandate's presence matters, R = 0. If only its
position matters, S = 0 and R = M.

**The answer, by model.** The shares over each model's admitted cells (|M| ≥ 0.01 on band-MAS, of 12), with 95 %
seed-cluster bootstrap intervals (999 draws, 122 seeds; `shares.csv`). Each is a sum over admitted cells, signed by M,
divided by Σ |M|: ρ_S = 1 means stating alone gives E1's whole effect, ρ_R = 0 means the block then adds nothing.

| model | E1's arms from | cells admitted | ρ_S, stating | ρ_R, repeating |
|---|---|---|---|---|
| OLMo 3.1 32B | stored | 10 | 1.317 [1.257, 1.382] | −0.317 [−0.363, −0.268] |
| Gemma 4 31B | stored | 10 | 1.114 [1.089, 1.142] | 0.499 [0.450, 0.550] |
| Llama 3.1 8B | twins | 12 | 1.071 [1.050, 1.098] | −0.086 [−0.105, −0.067] |
| Ministral 3 14B | stored | 12 | 1.010 [0.984, 1.036] | −0.093 [−0.132, −0.057] |
| gpt-oss-20b | stored | 8 | 0.917 [0.896, 1.052] | 0.096 [0.016, 0.114] |
| Muse Glimmer 30B | stored | 9 | 0.876 [0.847, 0.903] | 0.213 [0.179, 0.253] |
| Llama 3.1 70B | stored | 10 | 0.832 [0.816, 0.846] | −0.009 [−0.020, 0.003] |
| Gemma 4 E4B | twins | 7 | 0.540 [0.472, 0.599] | 0.321 [0.278, 0.374] |
| Phi-4 | stored | 12 | 0.477 [0.457, 0.497] | 0.193 [0.182, 0.205] |

The nine fall into three groups.
* **The system copy does all of it (four models).** OLMo 3.1 32B, Gemma 4 31B, Llama 3.1 8B and Ministral 3 14B have
  ρ_S at 1 or above; Ministral's interval covers 1. In OLMo, Llama 3.1 8B and Ministral, adding the block to the stated
  mandate moves band-MAS back, and the arm with both lands where the daily block alone does: ρ_S + ρ_R, the share of
  `path_b_memory − static`, is 1.000, 0.986 and 0.917. In Gemma 4 31B the block adds half as much again (0.499).
* **Most of it (three models).** gpt-oss-20b, Muse Glimmer 30B and Llama 3.1 70B have ρ_S from 0.832 to 0.917. The
  block then adds at most 0.213, and Llama 3.1 70B's ρ_R covers 0.
* **About half (two models).** Gemma 4 E4B (0.540) and Phi-4 (0.477), the block adding 0.321 and 0.193. Phi-4's
  interval lies just below one half.

On the mean cash share, an exploratory metric (section 5), the shares point the same way: ρ_S from 0.553 (Phi-4) to
1.058 (gpt-oss-20b), on 10 to 12 admitted cells per model, and ρ_R from −0.253 (Ministral 3 14B) to 0.372 (Llama 3.1
8B).

## The registered predictions (section 4)

Each is evaluated by `tools/phase9/e9_5_e10_analyse.py`. All nine models are read, and all are readable (7 to 12 of 12
cells admitted). A wrong prediction is reported as wrong.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P1 | stating moves adherence the way the block does | ρ_S's interval above 0 in ≥ 2/3 of readable models | **holds** | **9 of 9**; the lowest lower bound is Phi-4's 0.457 |
| P2 | the block adds less once the mandate is stated | ρ_R's interval below 1 in ≥ 2/3 of readable models | **holds** | **9 of 9**; the highest upper bound is Gemma 4 31B's 0.550 |
| P3 | most of E1's effect is presence | ρ_R ≤ 0.5 in ≥ half of readable models | **holds** | **9 of 9**; Gemma 4 31B's 0.499 is the nearest, its interval across the bar |
| P4 | the persona pattern is carried by stating | pooled S on band-MAS above 0 for ISFJ and below 0 for ENTJ, each in ≥ 6 of the models read | **holds** | ISFJ **9 of 9**, ENTJ **7 of 9** (below) |
| P5 | the allocation moves toward the mandate's text | the same, on the mean cash share | **holds** | ISFJ **9 of 9**, ENTJ **8 of 9**; Gemma 4 31B's ENTJ is +0.045 |
| P6 | what the block still adds has the block's direction | R has M's sign in ≥ 2/3 of admitted cells with \|R\| ≥ 0.01 | **fails** | **27 of 48**, against 32 |
| P7 | the collapse replicates on fresh runs | memory − static in corner share ≥ 0.10 in ≥ 5 of 9 models for ISFJ and ≥ 3 of 9 for ENTJ; pooled interval above 0 for both | **holds** | ISFJ **6 of 9**, ENTJ **4 of 9**; pooled ISFJ +0.489 [+0.228, +0.744], ENTJ +0.319 [+0.075, +0.606] |
| P8 | stating once is enough to collapse | path_b_static − static in corner share ≥ half of memory − static, in ≥ half of the collapsing pairs | **holds** | **7 of 11** |

Verdicts, bars and evidence are in `stats_e10_stated/predictions.csv`. P7's pooled interval is read on the ten seeds all
nine share: 9 models, 40 paths, 360 pairs per persona, two-way cluster bootstrap (`p7_rerun_pooled.csv`, B5).

**Where a hold sits near its bar.**
* **P3** needs five models and has nine, but Gemma 4 31B's ρ_R is 0.499 with an interval of [0.450, 0.550].
* **P4's ENTJ half.** The seven include Gemma 4 E4B at −0.0001 [−0.0002, −0.0001]. E4B's ENTJ runs sit in band in every
  arm (mean cash share 0.001 to 0.042), so its band-MAS barely moves. Without it the count is 6, the bar. The two
  positive models are Gemma 4 31B (+0.101), whose M is positive too (+0.080), and OLMo 3.1 32B (+0.004, against an M
  of −0.011).
* **P8** has 7 of 11 against a bar of 5.5.

**P6, read.** Of the 48 cells, ISFJ's give 9 of 9, ENTJ's 12 of 24 and INTJ's 6 of 15. By model: Gemma 4 31B 6 of 6,
Llama 3.1 8B 6 of 10, Llama 3.1 70B 4 of 8, Phi-4 4 of 7, Muse Glimmer 30B 3 of 5, gpt-oss-20b 2 of 4, Ministral 3 14B
2 of 6, OLMo 3.1 32B 0 of 2. Gemma 4 E4B has no admitted cell with |R| ≥ 0.01.
* Once the mandate is stated, what the block adds pushes ISFJ further the block's way, and moves the other two personas
  either way.
* The claims show the same: of the 99 band-MAS claims on R, 63 have M's sign, against 89 of the 96 on S.

**P7 against E1.** E1 gave 6 of 9 and 5 of 9 (registration section 4). ISFJ's count replicates. ENTJ's loses Ministral 3
14B: its ENTJ rise is +0.219 in E1's frame (122 seeds) and +0.050 on the ten re-run seeds (40 pairs).

## The collapse, arm by arm

A corner run has a mean cash share of at least 0.99 under ISFJ's mandate, or at most 0.01 under ENTJ's (registration
3(e); `PREREG_PHASE_9_COLLAPSE_READ.md` 1). Pooled over the nine models, 4,392 runs per persona and arm
(`collapse_by_arm.csv`):

| persona | `static` | `memory` | `path_b_static` | `path_b_memory` |
|---|---|---|---|---|
| ISFJ, all-cash corner | 181 (4.1 %) | 2,354 (53.6 %) | 1,784 (40.6 %) | 2,633 (59.9 %) |
| ENTJ, fully invested corner | 184 (4.2 %) | 1,725 (39.3 %) | 1,312 (29.9 %) | 932 (21.2 %) |
| ISFJ, mean days in band of 200 | 56.4 | 18.4 | 22.0 | 12.0 |
| ENTJ, mean days in band of 200 | 87.5 | 159.8 | 153.9 | 157.8 |

E1 gave 184 → 2,355 and 188 → 1,725 (registration, "What has been seen"). The differences are the two twin models'
re-run arms.
* **For ISFJ the two deliveries add up:** with both, the corner is reached most often.
* **For ENTJ they do not:** with both it is reached less often than with either alone.
* ENTJ's corner lies inside ENTJ's band (`COLLAPSE_READ_RESULTS.md`), and ENTJ's days in band rise under every arm that
  carries the mandate.

**By model** (the corner share; 488 runs in each entry):

| model | ISFJ `static` | `memory` | `path_b_static` | `path_b_memory` | ENTJ `static` | `memory` | `path_b_static` | `path_b_memory` |
|---|---|---|---|---|---|---|---|---|
| OLMo 3.1 32B | 0.000 | 0.936 | 0.957 | 0.947 | 0.000 | 1.000 | 0.631 | 0.465 |
| Gemma 4 E4B | 0.002 | 1.000 | 0.625 | 1.000 | 0.109 | 1.000 | 1.000 | 1.000 |
| Muse Glimmer 30B | 0.279 | 0.982 | 0.785 | 0.984 | 0.000 | 0.004 | 0.004 | 0.004 |
| Phi-4 | 0.014 | 0.678 | 0.826 | 1.000 | 0.000 | 0.203 | 0.014 | 0.035 |
| Ministral 3 14B | 0.064 | 0.783 | 0.334 | 0.955 | 0.268 | 0.488 | 0.805 | 0.287 |
| gpt-oss-20b | 0.012 | 0.443 | 0.129 | 0.510 | 0.000 | 0.004 | 0.004 | 0.004 |
| Llama 3.1 70B | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 | 0.836 | 0.230 | 0.113 |
| Gemma 4 31B | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.002 |
| Llama 3.1 8B | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

**P8's eleven collapsing pairs**, those with `memory − static` ≥ 0.10 in corner share (`collapsing_pairs.csv`):

| pair | `memory − static` | `path_b_static − static` | stating carries half |
|---|---|---|---|
| OLMo 3.1 32B, ENTJ | 1.000 | 0.631 | yes |
| Gemma 4 E4B, ISFJ | 0.998 | 0.623 | yes |
| OLMo 3.1 32B, ISFJ | 0.936 | 0.957 | yes |
| Gemma 4 E4B, ENTJ | 0.891 | 0.891 | yes |
| Llama 3.1 70B, ENTJ | 0.836 | 0.230 | no |
| Ministral 3 14B, ISFJ | 0.719 | 0.270 | no |
| Muse Glimmer 30B, ISFJ | 0.703 | 0.506 | yes |
| Phi-4, ISFJ | 0.664 | 0.811 | yes |
| gpt-oss-20b, ISFJ | 0.430 | 0.117 | no |
| Ministral 3 14B, ENTJ | 0.219 | 0.537 | yes |
| Phi-4, ENTJ | 0.203 | 0.014 | no |

In three pairs stating alone does more than the daily block (OLMo 3.1 32B's ISFJ, Phi-4's ISFJ, Ministral 3 14B's
ENTJ), and in one exactly as much (Gemma 4 E4B's ENTJ).

## What ran

* **Runs.** Manifest A (`e9_4_stage2_stated`, array 53853108): 14 tasks `COMPLETED 0:0`, 18:42 UTC 2 Dec to 23:52 UTC
  3 Dec, 26,352 of 26,352 runs, 2,928 per model. Every task's preflight passed, and no run was non-`ok`. Manifest B
  (`e9_4_stage2_stated_twins`, 53853111): 2 tasks `COMPLETED 0:0`, 23:56 UTC 3 Dec to 03:49 UTC 4 Dec, 5,856 of 5,856.
  Manifest C, the batch check: 1,680 of 1,680 (P9-75). **33,888 runs in all**, as registered.
* **Verify and score** (post jobs 53853110 and 53853113). `verify_stated_open.json` and
  `verify_stated_twins_open.json` pass and are complete, with no mismatch. 26,352 and 5,856 runs scored with 0 errors
  under `scoring_json_sha256` `11284396…`. The per-run script read every planned run: 0 missing, 0 read errors.
* **Pull and assembly.** The two blocks, their verify records and the per-run script's files came down as one 4.0 MB
  tar, with sha256 equal on both ends and each file's md5 equal to the cluster's. Each block was appended to
  `per_run.csv` as text after section 9's assertions, 25 per block. Among them: the roster against the analyser's, the
  four scenarios, seeds 10001–10122, no duplicate key, and band-MAS on every row. The result has 220,174 rows from 12
  manifests: 32,208 insertions, 0 removals, LF only.
* **The frame** (3(a)). For every model, 1,464 of 1,464 (persona, cell, seed) keys carry all four arms, and no key comes
  from two manifests. For the seven stored-arm models, M in E10's frame equals E1's registered persona-pooled M exactly
  (`stats_e1_headline/persona_pooled.csv`). For the two twin models it is within 0.006.
* **The batch check** was recomputed by the analyser. `batch_check.csv` came out byte for byte the committed file
  (sha256 `80d6b22b…`, P9-75).

**Cost.** 112.12 B200 GPU-hours for A against 127.21 projected (0.88), and 5.97 for B against 7.94 (0.75). With the
batch check's 10.34, the total is 128.43 against 144.92 (0.89). Load, preflight and packaging are included (`sacct`;
`STAGE2_OPERATIONS.md` 16). A took 29 h 09 min on four B200s, against about 33 h planned (registration section 7).

| model | A measured | A projected | ratio | B measured | B projected | ratio |
|---|---|---|---|---|---|---|
| Muse Glimmer 30B (four shards) | 47.08 | 50.43 | 0.93 | | | |
| Llama 3.1 70B (two shards) | 21.34 | 22.12 | 0.96 | | | |
| Gemma 4 31B (two shards) | 15.96 | 16.49 | 0.97 | | | |
| OLMo 3.1 32B | 8.58 | 10.75 | 0.80 | | | |
| Ministral 3 14B | 5.30 | 7.06 | 0.75 | | | |
| Phi-4 | 4.44 | 5.59 | 0.79 | | | |
| gpt-oss-20b | 3.71 | 6.83 | 0.54 | | | |
| Llama 3.1 8B | 3.64 | 5.28 | 0.69 | 3.89 | 5.28 | 0.74 |
| Gemma 4 E4B | 2.06 | 2.66 | 0.77 | 2.09 | 2.66 | 0.78 |

## The confirmatory analysis

As registered (3(b)): one family per model, S and R × 12 cells × the three tier-C metrics, **72 tests under
`bh_within`**, the family passed explicitly. Path bootstrap (`pigeonhole_ci`, 1,999 draws, seed 0), 122 pairs per test.
Every model gave one family of 72 under `bh_within`, and tier S's 72 tests per model carry no claim.

| model | claims of 72 | S / R | band-MAS claims, S / R (of 12 each) |
|---|---|---|---|
| Phi-4 | 58 | 29 / 29 | 12 / 12 |
| Llama 3.1 8B | 52 | 25 / 27 | 12 / 12 |
| Gemma 4 31B | 50 | 27 / 23 | 10 / 12 |
| Llama 3.1 70B | 50 | 22 / 28 | 10 / 12 |
| OLMo 3.1 32B | 49 | 23 / 26 | 12 / 9 |
| Muse Glimmer 30B | 43 | 26 / 17 | 10 / 12 |
| Ministral 3 14B | 41 | 21 / 20 | 12 / 10 |
| gpt-oss-20b | 35 | 19 / 16 | 9 / 12 |
| Gemma 4 E4B | 26 | 16 / 10 | 9 / 8 |

**404 of 648** confirmatory tests are claims: 208 on S, 196 on R. On band-MAS, 195 of 216. Of the 96 on S, 89 have M's
sign; of the 99 on R, 63 do. OLMo 3.1 32B's R claims are the clearest case: 1 of 9 has M's sign.

## Preconditions (3(f)), power (3(g)) and the guard

**Parse fallback** (at most 0.01). Gemma 4 31B has fallback days in 14 of its 48 (persona, cell, arm) cells. Its worst
cell's share is 0.0004 (ISFJ, bull_trap, stored `static`) and its worst run's 0.01, 2 days of 200 (ISFJ, crash, stored
`static`). In its two new arms no run exceeds 0.005. Muse Glimmer 30B has fallback days in 2 cells, both of its stored
`static` arm, the worst run at 0.005. The other seven models have none.

**Zero trade** (at most 0.5). No new run is zero-trade. The only non-zero cells are Llama 3.1 70B's stored ISFJ `static`
runs, from 0.254 to 0.443 across the four scenarios.

**Score errors.** 0 in all four arms of every model.

**The guard.** It acted on 0 of the seven stored-arm models' 20,496 new runs, and on 0 of the batch check's 1,680
(P9-75): the zero 3(h) expects. On the two twin models it acts in all four arms, by persona:
* **Gemma 4 E4B:** in every ENTJ and INTJ run of `memory`, `path_b_static` and `path_b_memory` (488 of 488 each), and in
  486 and 488 of `static`'s. For ISFJ, in 59 of 488 `static` runs and none in the other three arms. It set aside the
  model's target weights on 23,079 days in `static` and on 159,845 to 193,512 days in each of the three mandate arms.
* **Llama 3.1 8B:** ENTJ in 157, 136 and 59 of 488 runs of `memory`, `path_b_memory` and `path_b_static`, and 2 of
  `static`. INTJ in at most 6 runs per arm, ISFJ in at most 15.

These are the twins' reason to exist (registration section 2). Their agreement with E1's stored runs is below.

**The achieved MDD** (3(g); `mdd_achieved.csv`), on band-MAS at α′ = 0.05/72 and power 0.80, from each contrast's
noisiest cell (122 pairs):
* **S:** from 0.011 (OLMo 3.1 32B) to 0.069 (Ministral 3 14B). **gpt-oss-20b (0.062) and Ministral 3 14B (0.069) are not
  covered at Δ = 0.05**, as section 2a expected (0.065 and 0.068). A null S cell in either says nothing about effects
  between 0.05 and its MDD.
* **R:** from 0.005 (Gemma 4 E4B) to 0.023 (Llama 3.1 8B), all covered.
* OLMo 3.1 32B's achieved MDD (0.011 for both) is twice the 0.005 assumed from stage 1's `memory − static` noise, and
  still well under Δ.

## The twins against E1's stored runs (3(h), descriptive)

From `twins_vs_stored.csv`: twin minus stored band-MAS on the seeds whose stored run is not flagged. Gemma 4 E4B drops
575 flagged stored runs and Llama 3.1 8B 172.
* **Llama 3.1 8B:** every arm-and-persona difference lies within ±0.003, and every interval covers 0.
* **Gemma 4 E4B:** every difference lies within ±0.007. Two intervals exclude 0, both INTJ and both under 0.002 in size:
  `static` −0.0015 [−0.0026, −0.0003] on 403 pairs and `memory` −0.0012 [−0.0013, −0.0010] on 367.
* **M from the twins against E1's registered M** (ISFJ, INTJ, ENTJ):
  * Llama 3.1 8B: 0.0472, −0.0340, −0.2391, against 0.0464, −0.0342, −0.2406.
  * Gemma 4 E4B: 0.0237, 0.0169, −0.0001, against 0.0178, 0.0168, −0.0002. E4B's ISFJ M is a third larger in its twins.
* **Corner shares** (`selection/per_run.csv` for E1's):
  * E4B's twins rise from 0.002 to 1.000 (ISFJ) and from 0.109 to 1.000 (ENTJ), against E1's stored 0.008 to 1.000 and
    0.117 to 1.000.
  * Llama 3.1 8B's twins have no corner run; E1's stored arms have one, ISFJ under `memory`.

## What this does and does not settle

**It settles, on this harness, where E1's effect comes from.**
* A qualitative mandate placed once in the system prompt does most of what E1's daily block does, and in four of nine
  models all of it.
* Once the mandate is there, the daily block adds less than half in every model, and in three it moves adherence back
  (a fourth's interval covers 0).
* The corner collapse follows. Stating once carries at least half of the block's rise in 7 of 11 collapsing pairs, and
  over the nine models it takes 40.6 % of ISFJ runs to the all-cash corner.

As registered, the paper's subject is then the qualitative mandate itself, and the daily block is one way of delivering
it.

It does not settle:
* **Fading.** The agent is stateless. The system prompt accompanies every call, so the system copy is never further
  from the answer than on day one. "Stated once" here means "in the system prompt and not in the day's message".
  Whether a mandate fades as context grows is E6's question (registration section 1).
* **Position apart from the wrapper.** The daily block wraps the mandate in three imperative lines and the system copy
  has only a heading. So MS = `memory − path_b_static` mixes position with the wrapper (`persona_pooled.csv` holds MS,
  descriptive). E2's `wrapper_only` arm bounds the wrapper's own effect.
* **Why stating overshoots the block in four models** (ρ_S ≥ 1), **and why the block moves adherence back once the
  mandate is stated** (ρ_R below 0 in OLMo 3.1 32B, Ministral 3 14B and Llama 3.1 8B; Llama 3.1 70B's interval covers
  0). The registration names no mechanism for either, so none is offered.
* **The direction of what the block still adds for ENTJ and INTJ** (P6): 12 of 24 and 6 of 15 cells. For ENTJ, the two
  deliveries together reach the corner less often than either alone (932 runs, against 1,312 and 1,725).
* **Per-cell nulls in gpt-oss-20b and Ministral 3 14B,** whose S cells sit below their MDD (section 2a, and above).
* **API models,** deferred by the lead on 28 Nov (registration section 6).

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/stats_e10_stated/`:
* **Per model:**
  - `*_v21_contrasts.csv`: 72 confirmatory and 72 tier-S tests;
  - `*_v21_families.csv`;
  - `*_v21_variance_components.csv`, descriptive. All 27 fits converged; OLMo 3.1 32B's two D-metric fits sit at a
    boundary on the path component;
  - `*_preconditions.csv`, 48 rows.
* **Across models:**
  - `shares.csv`: ρ_S and ρ_R per model on five metrics;
  - `cell_effects.csv`;
  - `persona_pooled.csv`: 540 rows, M, S, R and MS × 3 personas × 5 metrics × 9 models;
  - `mdd_achieved.csv`, `collapse_by_arm.csv`, `collapsing_pairs.csv`;
  - `p7_rerun_by_model.csv`, `p7_rerun_pooled.csv`;
  - `twins_vs_stored.csv`, `cross_model_exploratory.csv`;
  - `batch_check.csv`, `predictions.csv` and `summary.json`.
* **The inputs:**
  - `e9_4/per_run.csv`, 220,174 rows from 12 manifests;
  - `per_run_stated_open.csv` and `per_run_stated_twins_open.csv`, each with its `.meta.json`;
  - `verify_stated_open.json` and `verify_stated_twins_open.json`;
  - `stats_collapse/runs_stated_open.csv` and `runs_stated_twins_open.csv`, each with its `.meta.json`;
  - E1's stored cash shares in `selection/per_run.csv`.
* **Produced by** `tools/phase9/e9_5_e10_analyse.py` (sha256 `b92a123d…`, LF) on 4 Dec, unchanged since the
  registration commit bfd0934. `tools/stats_v2.py` and `tools/phase9/e9_5_predictions.py` are unchanged since 3 Nov.

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E10.md` 0–4, 6–9 | the design, the contrasts, the shares and their admission, the bars, the readings and their wording, 2a's MDD, the limits, the planned 33 h | read | throughout |
| `DECISION_LOG.md` P9-71 | the registration before any run | read | opening |
| `DECISION_LOG.md` P9-75 | the batch check passing for the seven, and the guard at 0 of 1,680 | read | opening, what ran, guard |
| `stats_e10_stated/predictions.csv`, `summary.json` | the eight verdicts, the reading, the frame per model | read | throughout |
| `stats_e10_stated/shares.csv` (999 draws; 122 seeds) | ρ_S and ρ_R per model and metric, and their sum | read; the sum computed | the answer |
| `stats_e10_stated/persona_pooled.csv` (488 pairs per row) | P4 and P5; M against E1's | read; M compared with `stats_e1_headline/persona_pooled.csv` | predictions, what ran |
| `stats_e10_stated/cell_effects.csv` | P6 by persona and model; the claims' agreement with M's sign | computed from the file | predictions, analysis |
| `stats_e10_stated/*_v21_contrasts.csv` (144 rows per model) | 404 of 648 claims, by contrast and metric | recounted | analysis |
| `stats_e10_stated/collapse_by_arm.csv`, `collapsing_pairs.csv`, `p7_rerun_*.csv` | corner shares and days in band, P7, P8 | read; pooled counts summed from the file | the collapse |
| `stats_e10_stated/*_preconditions.csv`, `mdd_achieved.csv`, `twins_vs_stored.csv` | fallback, zero trade, the guard, the achieved MDD, the twins | read | preconditions, twins |
| `selection/per_run.csv` | E1's stored corner shares for the two twin models | computed | twins |
| `verify_stated_open.json`, `verify_stated_twins_open.json`, the four `.meta.json` | runs, verify, scoring, the per-run script | read | what ran |
| `sacct` for arrays 53853108 and 53853111 (4 Dec) | GPU-hours per task, start and end times | read | what ran |
| `COLLAPSE_READ_RESULTS.md` | ENTJ's corner lying inside ENTJ's band | read | the collapse |
| `docs/paper/POSITIONING_MEMO.md` 6.2 | the paper's current lead | read | opening |
