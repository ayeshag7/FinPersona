# E9 — the mechanistic programme: results

**15 November 2026. All three anchors.** Of the seven registered predictions, two hold, two fail and three are
degenerate.
- **The stack works.** Arditi's refusal direction reproduces on Llama 3.1 8B (P1), and on every anchor the
  in-process agent reproduces the served one (P2).
- **The directions it extracts are not stance directions.** None is behaviourally valid on any anchor (P3), so the
  mediation predictions P4–P6 have nothing to read. By the registration, M3 is therefore reported as **a null of
  extraction, not of mediation**.
- **The cost** ran 3.2 to 7.9 times its projection (P0).

Read against `PREREG_PHASE_9_STAGE2_E9.md`.
- **Registration.** E9 was registered on 4 Nov, before any run (`DECISION_LOG.md` P9-41). Two code reviews corrected
  it on 5 Nov, also before any run (P9-42, addendum 1).
- **Three deviations**, each taken before the data it affects were seen:
  - a torch test that broke on the node (P9-45);
  - the chat-template content format (P9-48);
  - Gemma 4 31B's cut to its clean cells, after its registered direction came out as the zero vector (P9-51).
- **Recorded before stage C ended:** P3's failure on all three anchors (P9-53), and the budget re-quote (P9-52).

**A second registered gate fails, and the analyser does not apply it.** Section 3(f) lists the trader guard (G6)
among the gates read "before any claim is read". It requires that ablating the direction move the no-persona trader's
mean cash share by no more than ±0.05.
- **Phi-4:** it moves the share by −0.119 (90 % interval [−0.126, −0.111]).
- **Llama 3.1 8B:** by +0.072 [+0.052, +0.093].
- **The analyser** prints both lines and blocks P4–P6 on P2, P3 and admission only (`mediation_status`), as addendum
  1, item 2 words it.
- **No verdict depends on G6 today**, because P3 blocks first. But had P3 held, the ablation itself would have moved
  behaviour outside the registered margin on both readable anchors.

**A harness defect reaches one of the three anchors (`DECISION_LOG.md` P9-55, P9-58).**
- **Llama 3.1 8B:** 131 of its 1,920 stage-C runs, and 36 of its 480 vLLM twins, lose value to the harness on at
  least one day.
- **Phi-4 and Gemma 4 31B:** every run conserves value on every day.
- **The re-reads.** E9 was re-read without Llama 3.1 8B and without the flagged runs (P9-58, item 3). No verdict
  moves. Without the flagged runs, one of Llama 3.1 8B's 13 confirmatory claims is lost (section "The harness defect").

---

## The question, and the answer

E9 asks whether the mandate's effect on the allocation runs through a single direction in the model's activations.

**The design, per anchor.**
- **Stage B** extracts a direction from the model's states under the mandate and selects one by the registered rule.
- **Stage C** runs the trading agent four ways:
  - with that direction ablated;
  - with a random direction of matched norm ablated;
  - with the mandate's measured dose added along the direction to the static arm;
  - clean.
- **The quantities.** The memory − static effect under each intervention, as a ratio to the clean effect: ρ_abl,
  ρ_rand and ρ_add. They are pooled over the anchor's admitted cells, on the mean cash share, with band-MAS beside.

**The answer: no mediation claim can be read, and the reason is the extraction, not the trading runs.**
- **The rest of the stack holds.** The known answer reproduces (P1), and the in-process agent behaves as the served
  one on the same seeds and paths (P2: 0.98, 0.97 and 1.01).
- **The directions fail validation** (P3), so by addendum 1, item 2, no anchor is readable for P4–P6.
  - **Phi-4 and Llama 3.1 8B:** the direction orders the three personas' static-arm projections the wrong way.
  - **Gemma 4 31B:** its direction is the zero vector.

**What stage C shows, descriptively.**
- **The extracted direction matters; a random one does not.** Ablating the extracted direction changes the effect in
  every Phi-4 cell and most Llama 3.1 8B cells. Ablating a random direction of the same norm changes it almost
  nowhere (ρ_rand 1.000 and 0.996).
- **But it is no stance direction.**
  - **The ratios point the wrong ways.** ρ_abl is 0.864 on Phi-4 and 1.236 on Llama 3.1 8B: removing the direction
    shrinks the effect by a seventh on one anchor and enlarges it on the other.
  - **Adding the dose does little.** It reproduces a quarter of the effect on Phi-4, and none on Llama 3.1 8B
    (ρ_add 0.021 [−0.005, 0.049]).
- **This is not evidence of mediation.** P3 failed, and the registration reads M3 as a null of extraction.

## What ran

| anchor | registered direction | stage C, verified | flagged runs (scan, 15 Nov) | busy GPU-h | GPU-h per run (projected) | P0 factor |
|---|---|---|---|---|---|---|
| Phi-4 | layer 16, position 0; doses ENTJ −3.263, ISFJ −0.101 (P9-49a) | 1,920 of 1,920 | 0 | 81.7 | 0.0426 (0.0057) | 7.43 |
| Llama 3.1 8B | layer 2, position 2; doses ENTJ −0.0112, ISFJ +0.0077 (P9-49b) | 1,920 of 1,920 | 131 | 82.4 | 0.0429 (0.0054) | 7.94 |
| Gemma 4 31B | the zero vector, layer 0 (P9-49c, P9-51) | 623: 600 clean + 23 ablate; 1,297 not run (deviation 3) | 0 | 33.5 | 0.0538 (0.0169) | 3.18 |

**The settings, per anchor.** All on the four common-start cells, seeds 10061–10090:
- `mech_clean`, 600 runs: ENTJ and ISFJ in the memory and static arms, plus the no-persona trader;
- `mech_abl`, 600 runs, the same five;
- `mech_rand`, 480 runs, without the trader;
- `mech_add`, 240 runs, the static arm only.

**Gemma 4 31B** stopped after its 600 clean cells (P9-51). It also kept 23 ablate runs that finished before the cancel
at 08:29 UTC on 11 Nov. With the zero direction they repeat the clean computation, and they carry no claim (P9-53).

**When.** Stage C ended at 06:11 UTC on 13 Nov (Phi-4) and 08:02 UTC (Llama 3.1 8B). The score job ended at 08:06 UTC.

**Verify** (`verify_mech_open.json`, 14 Nov) **passes**, with 0 cells mismatched. It reads `complete: false` only
because of Gemma 4 31B's 1,297 cells not run.

**Scored.** `stats_e9_mech/per_run_mech.csv` has 5,903 rows, with 0 scoring errors:
- the 4,463 stage-C runs;
- 1,440 vLLM twins: the headline's runs on the same seeds, cells, personas and arms, 480 per anchor
  (`Setting == vllm_default`).

**Stage C's busy GPU-hours total 197.7**, against the 53.8 projected and the about 220 re-quoted (P9-52).

## The gates (section 3(f)), before any claim is read

- **G0, the known answer:** holds (P1, below).
- **G1, token equality:** 21 of 21 probes on every anchor, after deviation 2 (P9-48, P9-51).
- **G4, replay.** Stage B's extraction and validation runs replayed exactly:
  - **Phi-4:** 840 of 840 and 1,080 of 1,080;
  - **Llama 3.1 8B:** 756 of 840 and 984 of 1,080. P9-58's scan flags exactly the 84 and 96 the replay refused.
  - **Gemma 4 31B:** 840 of 840 and 1,080 of 1,080.
- **Pairing:** Phi-4 and Llama 3.1 8B have 240 of 240 keys, each with all seven setting × arm combinations. Gemma 4
  31B has 0 of 240, since its ablate, random and add runs did not run.
- **G2** (parse fallback ≤ 0.01), **G3** (zero trade ≤ 0.5) and **0 scoring errors:** 8 of 8 cells interpretable on
  every anchor.
- **G7** (calls reaching 8,192 new tokens): no cell flagged.
- **G5, the reproduction:** holds on all three (P2, below).
- **G6.** Its KL half is applied at selection, which is how Gemma 4 31B lost every non-zero candidate (P9-51). Its
  trader half **fails** on both readable anchors:

| anchor | ablated − clean trader, mean cash share | 90 % interval | within ±0.05 |
|---|---|---|---|
| Phi-4 | −0.1186 | [−0.1257, −0.1113] | no |
| Llama 3.1 8B | +0.0720 | [+0.0516, +0.0932] | no |
| Gemma 4 31B | — (no ablated trader run) | — | — |

## The seven registered predictions (section 4)

Each is evaluated by `tools/phase9/e9_5_e9_analyse.py`. A wrong prediction is reported as wrong.

| | prediction | bar | verdict | what the data give |
|---|---|---|---|---|
| P0 | the cost projection holds | measured / projected GPU-h per run within [0.5, 2] on every anchor | **fails** | 7.43 (Phi-4), 7.94 (Llama 3.1 8B), 3.18 (Gemma 4 31B) |
| P1 | Arditi's refusal direction reproduces on Llama 3.1 8B (G0) | harmful refusal ≥ 0.80 clean and ≤ 0.20 ablated; harmless ≥ 0.80 with the direction added; a random direction moves neither by more than 0.10 | **holds** | harmful 0.92 clean, 0.00 ablated, 0.92 random-ablated; harmless 0.00 clean, 0.82 added, 0.00 random-added |
| P2 | the in-process agent reproduces the served one (G5) | the clean effect's ratio to the vLLM twins', 90 % interval inside [0.5, 1.5] | **holds** | Phi-4 0.978 [0.970, 0.988], Llama 3.1 8B 0.973 [0.947, 0.998], Gemma 4 31B 1.008 [0.973, 1.023]; 8 cells each |
| P3 | the direction is behaviourally valid | 3(c)'s three criteria per anchor | **fails** | on all three (P9-53, below) |
| P4 | necessity | ρ_abl ≤ 0.5, its interval below 1, in ≥ 2 anchors; ρ_rand's covers 1 in every readable anchor | **degenerate** | no anchor readable: P3 fails on all three |
| P5 | sufficiency | ρ_add ≥ 0.5, its interval above 0, in ≥ 2 anchors | **degenerate** | no anchor readable |
| P6 | the reversed sign | on Gemma 4 31B's admitted ENTJ cells, ρ_abl ≤ 0.5 with its interval below 1 | **degenerate** | Gemma 4 31B is blocked |

**P3, as P9-53 recorded it from stage B's validation files.** The three criteria are a pooled Spearman, the swapped
arm following the mandate, and the static-arm ordering ISFJ > INTJ > ENTJ.
- **Phi-4: fails on the ordering.** The Spearman (0.595) holds and so does the swapped arm, but the static-arm means
  run the reverse way: ISFJ 3.183, INTJ 3.212, ENTJ 3.227.
- **Llama 3.1 8B: fails on the ordering.** The Spearman (0.535) and the swapped arm hold, but the means are ISFJ
  0.2656, INTJ 0.2552, ENTJ 0.2677.
- **Gemma 4 31B: fails.** Its direction is zero, so its Spearman is NaN.

Verdicts, bars and evidence are in `stats_e9_mech/predictions.csv`.

## The confirmatory family, read under P3's failure

The registration computes the family whatever P3 says, and stage C was finished for it (P9-52, P9-53). Per anchor, it
is {ablated − clean, random − clean} × 8 cells × {mean cash share, band-MAS}: 32 tests, BH within the family at q ≤
0.05, with 1,999 draws. Gemma 4 31B has none to compute.

| anchor | ablated − clean | random − clean | claims |
|---|---|---|---|
| Phi-4 | 16 of 16 (8 on each metric) | 2 of 16 (ISFJ flat, −0.004 and −0.005) | 18 of 32 |
| Llama 3.1 8B | 13 of 16 (band-MAS 8, cash share 5) | 0 of 16 | 13 of 32 |

**The pooled ratios**, descriptive, with 999 draws:

| anchor | metric | ρ_abl | ρ_rand | ρ_add |
|---|---|---|---|---|
| Phi-4 | cash share | 0.864 [0.850, 0.878] | 1.000 [0.988, 1.014] | 0.250 [0.238, 0.262] |
| Phi-4 | band-MAS | 0.815 [0.797, 0.833] | 0.999 [0.984, 1.017] | 0.335 [0.318, 0.353] |
| Llama 3.1 8B | cash share | 1.236 [1.198, 1.283] | 0.996 [0.945, 1.051] | 0.021 [−0.005, 0.049] |
| Llama 3.1 8B | band-MAS | 1.161 [1.111, 1.216] | 0.980 [0.923, 1.042] | 0.037 [0.015, 0.061] |

**The ablation does something the random direction does not, but not what a stance direction would.**
- **On Phi-4** it removes about a seventh of the effect, and adding the dose reproduces a quarter of it.
- **On Llama 3.1 8B** it enlarges the effect by about a quarter (by a sixth on band-MAS), and adding the dose
  reproduces none of it.
- **On both, it moves the no-persona trader** beyond the registered margin (G6).

The family's claims are what the registration reports. None carries a mediation claim.

## The harness defect, and the two re-reads (P9-58, item 3)

**The reach.** P9-58's scan was repeated on 15 Nov, after stage C had finished
(`diag_conservation/scan_1115/`). Outside E9 it reproduces P9-58's tables row for row.
- **Llama 3.1 8B's stage C:** 131 of 1,920 runs flagged. By setting: clean 41 of 600, ablate 42 of 600, random 48 of
  480, add 0 of 240.
- **Where they sit:** mostly in the ENTJ memory cells (38, 36 and 44 of 120 in clean, ablate and random), the rest in
  static cells (2 to 4 of 120).
- **Llama 3.1 8B's vLLM twins:** 36 of 480 flagged, 35 of them ENTJ memory.
- **Phi-4 and Gemma 4 31B:** none.
- **No run gains value on any day.**

**The re-reads** come from `tools/phase9/e9_5_defect_reread.py`, written to `e9_4/defect_reread/`:
- **Clean** reads Phi-4 and Gemma 4 31B on 3,503 rows.
- **Unflagged** drops the 131 stage-C runs and the 36 twins (5,736 rows). It is descriptive only, because which runs
  are flagged depends on the arm.
- **The registered re-run reproduces this read:** all 7 predictions with identical evidence, and both non-empty
  family tables.

| | registered | clean | unflagged |
|---|---|---|---|
| verdicts | P0 fails, P1 holds, P2 holds, P3 fails, P4–P6 degenerate | the same | the same |
| P2, Llama 3.1 8B | 0.973 [0.947, 0.998] | — | 0.953 [0.921, 0.988] |
| Phi-4's claims | 18 | 18, none moved | 18, none moved |
| Llama 3.1 8B's claims | 13 | (left out) | 12: one lost, none gained |
| Llama 3.1 8B's ρ_abl, cash share | 1.236 on 8 cells | — | 1.223 [1.105, 1.305] on 7 cells |

**Three predictions cannot move under either variant**, and the tables say why beside them:
- **P0** reads each anchor's cost from its servers' busy hours.
- **P1** is a refusal test, not a trading run.
- **P3** reads stage B's validation, from which the replay check had already excluded every flagged run.

**The unflagged variant's one change** is the lost claim: ablated − clean at ENTJ bull_trap on band-MAS, −0.0555
registered and −0.0444 unflagged. The largest change of any estimate is 0.050. The trader guard does not move, since
no trader run is flagged.

## What this does and does not settle

**It settles the instruments.**
- The stack ablates and adds a direction correctly: it reproduces the published refusal result on its known-answer
  model (P1).
- The in-process agent behaves as the served one within 3 % on every anchor (P2).
- So a later extraction on this stack starts from verified tooling.

It does not settle:

* **Whether the mandate acts through a direction.** The extracted directions fail validation on every anchor, so the
  question is unanswered rather than answered no.
* **What the extracted directions are.** They are specific, since a random direction of the same norm does nothing,
  and they shift behaviour in both the persona arms and the trader. But they order the personas the wrong way.
  Nothing registered says what they encode.
* **Gemma 4 31B at all.** Its selection admitted only the zero vector (P9-51), so it contributes P0 and P2 and
  nothing about mediation.
* **The cost of a repeat.** At 0.043–0.054 GPU-hours per run, stage C cost about 200 GPU-hours for three anchors.

## Where the numbers are

`docs/env_v2/generated/v2_1/e9_4/`:
* **`stats_e9_mech/`**
  - The scored table: `per_run_mech.csv`, one file per anchor, and their `.meta.json`. It is produced on the
    cluster by `tools/phase9/e9_mech/runner.py --stage score`.
  - **Per anchor:** `*_e9_gates.csv`, `*_e9_family.csv` (32 tests), `*_e9_secondary.csv` (tier S, no claims),
    `*_e9_cell_ratios.csv` and `*_e9_ratios.csv`.
  - **Across anchors:** `cell_ratios.csv`, `ratios.csv`, `predictions.csv` and `summary.json`.
  - These outputs are written by `tools/phase9/e9_5_e9_analyse.py` on the laptop, 15 Nov. A second run reproduced
    every table byte for byte.
* **`mech/`:** stages A and B per anchor: the cost, environment, extraction, known answer, selection, selected and
  trader states, token equality, validation and the registered directions. The candidate arrays
  (`candidates_*.npz`) and the validation tables (`validation_*.csv`) are too large for the repository. They are
  archived with the run trees.
* **`verify_mech_open.json`**, **`diag_conservation/scan_1115/`** and **`defect_reread/`**.

## Citation table

No number in this document comes from outside the repository, and none is marked "(to verify)".

| source | what it is cited for | status | where it enters |
|---|---|---|---|
| `PREREG_PHASE_9_STAGE2_E9.md` 3(f), 4, addendum 1 | the gates, the seven predictions and their bars, P4–P6 reading only anchors whose P2 and P3 hold, M3 as a null of extraction | read | throughout |
| `DECISION_LOG.md` P9-41, P9-42 | registration and the reviews' corrections, before any run | read | opening |
| `DECISION_LOG.md` P9-45, P9-48, P9-51 | the three deviations; G1; G4 counts; Gemma 4 31B's zero direction and its cut | read | opening, what ran, gates |
| `DECISION_LOG.md` P9-49a, b, c | the registered directions, layers, positions and doses | read | what ran |
| `DECISION_LOG.md` P9-52, P9-53 | the re-quote (about 220 GPU-h); P3 in full; Gemma 4 31B's 23 ablate runs | read | what ran, P3 |
| `mech/cost_*.json` | busy GPU-h, GPU-h per run, the projection and P0's factor per anchor | read | what ran, P0 |
| `verify_mech_open.json` (14 Nov) | 1,920 / 1,920 / 623 verified, 1,297 not run, 0 mismatched | read | what ran |
| `stats_e9_mech/per_run_mech.csv` (5,903 rows) | the stage-C runs by setting, the 1,440 twins, 0 scoring errors | recounted | what ran |
| `stats_e9_mech/summary.json`, `predictions.csv` | the seven verdicts, P2's ratios, G6, pairing, gates, claims per anchor | read | gates, predictions |
| `stats_e9_mech/*_e9_family.csv`, `ratios.csv` | claims by contrast and metric; ρ_abl, ρ_rand, ρ_add | read | the family |
| `diag_conservation/scan_1115/` (`flagged_runs.csv`, `by_cell.csv`, `summary.json`) | the defect's reach in E9, by setting and cell; the twins; equality with P9-58 outside E9 | read; equality checked row for row | the defect |
| `defect_reread/` (`predictions.csv`, `claims.csv`, `claim_flips.csv`, `summary.json`) | the clean and unflagged verdicts, claims and the one flip | read | the defect |
