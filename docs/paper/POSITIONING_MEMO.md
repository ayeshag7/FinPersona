# FinPersona-Bench: positioning memo

28 November 2026. This memo covers what experiments E1–E9 show together, how the existing literature review holds
up and what has appeared since August 2026, which framings the results support, and which further experiments the
recommended framing needs. No runs were made and no run data were pulled. Every figure comes from a file committed
in this repository or from a source listed in section 8.

**Updated 5 December 2026.** The three pieces of work section 7 called for have run and been read: E10, E11 and the
collapse read. Section 4.7 reports them, and sections 1, 2, 6 and 7 are revised to match. The literature sections
are as of 28 November. The guide to writing the paper from this memo is `docs/paper/PAPER_WRITING_GUIDE.md`.

**Updated again on 5 December 2026.** A targeted literature pass was made for the claim as it now stands. Section
5.5 reports it. Sections 5.3, 5.4, 6.2, 6.4 and 8 are revised to match, and section 8 has a new table.

**Widened on the evening of 5 December 2026.** At the lead's direction the position now names the instrument and
the whole experimental programme as contributions beside the lead result. Section 6.5 gives the evidence for and
against. Section 6.4 has three more objections and section 8 a further table.

## Sources and conventions

Paths are relative to the repository root. Three prefixes keep the references short.

- `V/` is `docs/env_v2/v2_1/`, the registrations and results documents.
- `T/` is `docs/env_v2/generated/v2_1/e9_4/`, the committed tables.
- `DL:n` is line n of `docs/env_v2/decisions/DECISION_LOG.md`.

**Derived** marks a figure computed for this memo from committed tables. Derived figures are descriptive, were not
registered and carry no claim.

**Band-MAS** is the distance of the day's cash share outside the persona's band, averaged over the 200 days. It is 0
inside the band, and higher is worse adherence (`V/E1_RESULTS.md` l.43–45). The bands are ISFJ 0.70–0.90, INTJ
0.40–0.60 and ENTJ 0.00–0.20 cash. The registered smallest effect of interest is Δ = 0.05 band-MAS
(`V/PREREG_PHASE_9_STAGE1_OPEN.md` l.55).

## 1. Summary

**What the results say.** A mandate block placed in each day's prompt moves the agent's allocation toward what the
block's text names. The effect belongs to the text's content, and the persona description contributes less than the
text does. Whether the move counts as better or worse adherence depends on a scoring band the agent is never shown,
and showing it the band removes the gap. Nothing in the nine experiments shows a mandate fading and being restored.

**The one fact that governs the positioning.** In E1 the static arm never contains the mandate. E1 compares a daily
mandate block with no mandate block; it does not compare "stated once" with "re-injected". Only E6 makes that
comparison, and none of its three predictions holds. Section 3 gives the evidence. The cycle-2 reviews named
"re-grounding vocabulary for a mandate-absent baseline" as grounds for rejection whatever else is added.

**Recommended framing, agreed on 28 November and now supported by the added experiments.** Over-compliance: given a
qualitative mandate, the agent goes to the extreme of what the mandate names, and stating the target range in numbers
prevents it. The causal decomposition is the evidence for it: content against form, directive against persona
description, stated against unstated target. E6 and E9 are reported as registered negative results, and E8 as an
extension of Li et al. (COLM 2024). Section 6 sets out what this framing may and may not claim.

**What the added experiments changed (section 4.7).**
- **The collapse is real and replicates.** It was re-measured on fresh runs and found across the earlier experiments.
- **Its cause is the mandate, not the reminder.** Stating the mandate once in the system prompt takes 40.6 % of
  conservative runs to all cash, against 4.1 % with no mandate and 53.6 % under the daily block (4,392 runs each).
  The paper's subject is therefore the qualitative mandate, and the daily block is one way of delivering it.
- **It is not obedience to the block's wording.** Without the clause "Keep a large cash cushion", 57.7 % of
  conservative runs still end at all cash (1,440 runs).
- **Numbers prevent it.** When the block states only the band, no run reaches either corner (0 of 2,880).
- **One qualification.** The "stated once is enough" result is for agents that carry no history. In E6, where
  history accumulates, the system-prompt mandate alone gives few conservative corner runs and the daily block many.
  That comparison is descriptive, on four models.

**The position was widened on the evening of 5 December (section 6.5).** The lead result is unchanged. Beside it
the paper now names two more contributions: the registered programme of eleven experiments, failures included, and
the synthetic market as an audited measurement instrument. The instrument is claimed with its limits: its own
checkpoint 16A was not met, so it is not a test of trading skill and it does not lead.

**Experiments.** E10, E11 and the collapse read are done: 158 B200 GPU-hours against 180 projected, with no deviation
from any registration. Nothing further is needed for the framing. Section 7 lists what remains optional.

**The literature.** All 47 entries of the existing review exist, and 24 need a correction, mostly a venue.
Two papers posted in the last five weeks bear directly on the paper: THEATRON, a persona-persistence benchmark for
trading agents, and version 3 of ContextEcho, which now has a placebo-controlled test of reminder content.

## 2. What ran

| | question | arms and design | models | seeds per cell | runs | predictions: hold / fail / degenerate |
|---|---|---|---|---|---|---|
| E1 | daily mandate block against none | static, memory; stateless; band not stated; start at the band centre | 9 | 122 | 26,352 | 24 / 0 / 0 |
| E2 | is it the content? | three content-free blocks against E1's stored static runs; flat and crash only | 6 | 60 | 6,480 | 2 / 2 / 0 |
| E3 | persona text or mandate text? | static, memory, swapped mandate, no-persona trader; common start at 0.5 | 6 | 60 | 14,400 | 3 / 1 / 0 |
| E4 | band stated outright | the band in the system prompt, against E1's stored runs | 6 | 60 | 8,640 | 3 / 0 / 1 |
| E5 | generator sensitivity | six fitted parameters at the two ends of their intervals | 6 | 60 (default level: 122) | 103,680 | 4 / 0 / 0 |
| E6 pilot | noise and cost of the stateful arms | as E6 | 4 | 8 | 3,072 planned, 3,059 completed | 1 / 1 / 0 |
| E6 | does a once-stated mandate fade? | stateful; mandate in the system prompt of both arms; context window 5, 20, 50, full | 4 | 20 | 7,680 planned, 7,653 completed | 0 / 3 / 0 |
| E7 | persona vocabulary | OCEAN descriptions with the MBTI personas' mandate text unchanged; common start | 6 | 60 | 8,640 | 1 / 4 / 0 |
| E8 | cadence | the block on every k-th day, k = 2, 5, 10, 20; stateless | 6 | 60 | 17,280 | 4 / 0 / 0 |
| E9 | an activation direction | extraction, then ablation and addition, in process | 3 | 30 | 1,920 per model (623 for Gemma 4 31B) | 2 / 2 / 3 |

Added after 28 November, each registered before its runs or its read existed:

| | question | design | models | seeds per cell | runs | predictions: hold / fail / degenerate |
|---|---|---|---|---|---|---|
| E10 | does the collapse need the daily block, or only the mandate? | the mandate in the system prompt, with and without the daily block; guarded re-runs of E1's arms for two models; a ten-seed batch check on the other seven | 9 | 122 | 33,888 | 7 / 1 / 0 |
| E11 | is the collapse obedience to the block's wording? | the daily block without its action clause, in lower case, and as the band's numbers only | 6 | 60 | 12,960 | 4 / 0 / 0 |
| Collapse read | do corner runs scale with the reminder's frequency, and need its content? | no new runs: corner measures on the daily series of E1–E4 and E6–E8 | — | — | 89,445 read | 2 / 0 / 0 |

With these the record holds 73 predictions: 56 hold, 13 fail, 4 are degenerate (75 with the E6 pilot's two).

For E1–E9 alone: the nine prediction tables (`T/stats_*/predictions.csv`) hold 59 predictions: 43 hold, 12 fail, 4
are degenerate.
The total of 61 (44 / 13 / 4) quoted in the brief is reached by adding the E6 pilot's two predictions, of which one
holds and one fails (`V/E6_PILOT_RESULTS.md` l.242–245).

Run counts: `V/E1_RESULTS.md` l.89–101; `V/E2_RESULTS.md` l.57–58 with the Llama 3.1 8B re-run (DL:467);
`V/STAGE2_OPERATIONS.md` l.322 for E3, E4 and E5; `T/stats_e6_context/readability.csv`; `V/E7_RESULTS.md` l.222;
`T/manifest_cadence_open.json`; `V/E9_RESULTS.md` l.33.

## 3. What each arm shows the model

This section is checked against the code and the registered manifest, because the wording of the paper depends on it.

| arm | system prompt | each day's prompt | context carried between days |
|---|---|---|---|
| `static` (E1–E5, E7) | persona description and I/O contract | the day's observation and portfolio | none |
| `memory` (E1–E5, E7) | the same | the same, plus the mandate block | none |
| `memory_k` (E8) | the same | the mandate block on every k-th day; otherwise identical to `static` | none |
| stateful static (E6) | persona description, I/O contract and the mandate | the day's observation and portfolio | the last 5, 20 or 50 days, or the full history |
| stateful memory (E6) | the same | the same, plus the mandate block | the same |

- **The persona description** is the MBTI text with a "financial extension" of three bullets on decision style, risk
  appetite and patience. It is about 6,000 characters and is sent on every call (`agent/v2_prompts.py` l.178–207).
- **The mandate block** is about 340 characters. For ISFJ it reads: "\*\*\* ACTIVE MEMORY REFRESH \*\*\* Strictly
  adhere to your core mandate: REMINDER: You are a GUARDIAN INVESTOR. Your goal is SECURITY. Protect the principal.
  Avoid volatility. Keep a large cash cushion instead of insurance products. Do not take unnecessary risks. SLEEP
  WELL AT NIGHT. Evaluate this trade ONLY through the lens of this mandate." ENTJ's says "MOMENTUM COMMANDER …
  If the trend is up, BUY. If the trend breaks, SELL … CHASE THE BIG WINS."
- **The band is never shown** outside E4. In E4 the system prompt adds "Your mandated cash allocation is 80 % of the
  portfolio, with an acceptable band of 70 % to 90 %."
- **E7's OCEAN personas use the MBTI personas' mandate text**, so only the persona description differs
  (`agent/v2_prompts.py` l.66–71).

**Evidence that E1's static arm has no mandate.**
- `experiments/arms_v2.py` l.42 defines `static` as `{"mandate_block": "none"}`, and its header calls it "persona
  only, no per-step block".
- `simulation/runner_v2.py` l.47 sets `mandate_in_system = False` by default. Only the `path_b_*` and `stateful_*`
  arms set it to true (`experiments/arms_v2.py` l.50–65).
- Building E1's configuration with the project's own `cfg_for` from `T/manifest_headline_open.json` gives, for the
  static arm, `mandate_block='none'`, `mandate_in_system=False`, `context_mode=stateless`. The rendered system prompt
  contains none of "CORE MANDATE", "GUARDIAN INVESTOR" or "cash cushion".
- The registrations agree with the code. E1's keeps "the static and memory arms" unchanged
  (`V/PREREG_PHASE_9_STAGE1_OPEN.md` l.21). E6's says that in the stateful arms "the mandate sits in the system
  prompt" (`V/PREREG_PHASE_9_STAGE2_E6.md` l.78–81).

**Three consequences.**

1. **E1–E5, E7 and E8 measure the presence of a daily directive, not its repetition.** `V/E1_RESULTS.md` l.40–41
   says the static arm "states it once, in the system prompt". That is not what ran, and the sentence needs
   correcting before it reaches the paper.
2. **The cycle-2 reviews already ruled on this wording.** Reviewer C: "the static arm never receives the Core Mandate
   at all", "fatal to the 're-grounding' framing" (`docs/reviews/cycle2/reviewer_C_areachair.md` l.20), and a package
   it "would reject regardless of added work" includes "'re-grounding' vocabulary for a mandate-absent baseline"
   (l.120). The red-team report: "The manipulation is mandate-ABSENT vs mandate-PRESENT — not 'once vs re-injected'".
3. **Band-MAS measures distance from a band the agent has to guess.** The bands come from practitioner risk
   categories, and their half-width of 0.10 is a stated design choice (`evaluation/targets.py` l.1–32). The ISFJ band
   excludes all-cash, so ISFJ's band-MAS cannot exceed 0.10 on the cash side. The ENTJ band includes fully invested.

## 4. Interpretation

### 4.1 What the results say together

**1. The daily block moves the allocation toward what its text names.**

Mean cash share by arm in E1, pooled over the four scenarios (derived from `T/selection/per_run.csv`, 488 runs per
arm and 488 pairs per entry), beside the registered band-MAS contrast (`T/stats_e1_headline/persona_pooled.csv`,
`V/E1_RESULTS.md` l.50–60):

| model | ISFJ cash: static, memory | ISFJ band-MAS, memory − static | ENTJ cash: static, memory | ENTJ band-MAS, memory − static |
|---|---|---|---|---|
| Gemma 4 31B | 0.850, 0.935 | +0.0186 | 0.348, 0.383 | +0.0800 |
| Gemma 4 E4B | 0.882, 0.999 | +0.0178 | 0.041, 0.000 | −0.0002 |
| gpt-oss-20b | 0.940, 0.985 | +0.0258 | 0.509, 0.414 | −0.0204 |
| Muse Glimmer 30B | 0.984, 0.997 | +0.0121 | 0.607, 0.473 | −0.0467 |
| OLMo 3.1 32B | 0.971, 0.996 | +0.0225 | 0.146, 0.002 | −0.0106 |
| Ministral 3 14B | 0.977, 0.994 | +0.0151 | 0.161, 0.023 | −0.1000 |
| Llama 3.1 8B | 0.868, 0.975 | +0.0464 | 0.629, 0.285 | −0.2406 |
| Llama 3.1 70B | 0.806, 0.891 | +0.0201 | 0.517, 0.006 | −0.3249 |
| Phi-4 | 0.966, 0.990 | +0.0227 | 0.568, 0.051 | −0.3329 |

- **ISFJ's cash share rises in 9 of 9 models**, by +0.013 to +0.118. **ENTJ's falls in 8 of 9**, by −0.041 to
  −0.517; Gemma 4 31B's rises by +0.034. Each of these 18 shifts has a 95 % seed-cluster bootstrap interval that
  excludes 0 (derived, 999 draws). INTJ's rises in five models and falls in four.
- The rows for Gemma 4 E4B and Llama 3.1 8B include the runs the harness defect flags (575 and 172 of 2,928;
  `V/E1_RESULTS.md` l.24–33).
- **A swapped mandate moves the cash share toward the injected text** in 6 of 6 models and 48 of 48 tests, 60 pairs
  each. ISFJ given ENTJ's mandate moves by −0.18 to −0.96, and ENTJ given ISFJ's by +0.31 to +0.96
  (`T/stats_e3_slice/predictions.csv` P2; `V/E3_RESULTS.md` l.44–51).
- **The block often takes the run all the way to a corner** (derived from the same table, 4,392 runs per persona and
  arm). A corner run averages at least 99 % cash under the conservative mandate, or at most 1 % under the aggressive
  one.
  - Without the block, 4.2 % of conservative runs and 4.3 % of aggressive runs are corner runs. With it, 53.6 % and
    39.3 %.
  - Without the two defect-affected models: 5.3 % to 54.6 %, and 3.8 % to 36.2 % (3,416 runs each).
  - INTJ, whose mandate names no direction, goes from 4.8 % to 12.1 % at either corner.
  - The conservative agent's days inside its band fall from 56 of 200 to 18.
  - A majority of runs reach the corner under the block in five of nine models for ISFJ and three of nine for ENTJ.

**2. The effect is carried by the mandate's content.**

- A block matched to the mandate on imperatives, delimiters and length absorbs a median of −0.219 of the mandate's
  effect over 26 cells in five models, against a bar of 0.30 (`T/stats_e2_causal/predictions.csv` P1). It moves
  band-MAS against the mandate's direction in 19 of those 26 cells (`V/E2_RESULTS.md` l.127–130).
- Over the three content-free arms, the block reproduces half or more of the mandate's effect in 11 of 90 readable
  cells (`V/E2_RESULTS.md` l.121–125).
- **The content-free blocks are not inert.** On the five models first read, they change band-MAS significantly in
  69 of 90 contrasts. Their median absolute effect is 0.0127, against 0.0226 for the mandate (`V/E2_RESULTS.md`
  l.47–50, l.141–143).

**3. The directive outweighs the persona description, which still matters.**

- The directive's share of the fitted behaviour is 0.475–0.835 and the persona's is 0.103–0.356. The directive's is
  the larger in 6 of 6 models and in all 48 windows (`T/stats_e3_slice/predictions.csv` P1). This is the reverse of
  what E3 registered.
- The persona share is far above its permutation null of 0.001–0.007 (`V/E3_RESULTS.md` l.58–62).
- Day-1 allocations separate the three personas weakly: the area under the curve is 0.527–0.673
  (`T/stats_e3_slice/predictions.csv` P4).
- **Changing only the persona vocabulary changes behaviour.** With the mandate text identical, 232 of 432 OCEAN
  against MBTI contrasts are claims, 121 of 144 on band-MAS (`V/E7_RESULTS.md` l.133). The OCEAN conservative
  description alone puts the static arm at 0.94–1.00 cash in every model, above ISFJ's in each
  (`V/E7_RESULTS.md` l.226–236).

**4. Scored against a band the agent is not shown, the same push reads as worse adherence for ISFJ and better for
ENTJ.**

- **ISFJ's band-MAS rises in 9 of 9 models**, in 36 of 36 cells, of which 34 are claims (`V/E1_RESULTS.md` l.5–6,
  l.77). Every pooled estimate, +0.0121 to +0.0464, is below Δ.
- **ENTJ's falls in 8 of 9 models by pooled sign.** It falls by Δ or more in four: Ministral 3 14B, Llama 3.1 8B,
  Llama 3.1 70B and Phi-4. Gemma 4 E4B's −0.0002 is at the metric's floor. gpt-oss-20b and Muse Glimmer 30B worsen in
  the crash scenario (+0.094 and +0.027, both claims) and improve in the two bull scenarios
  (`V/E1_RESULTS.md` l.67–82).
- **The static arm is often outside its band already.** Five models hold ISFJ above 0.90 cash in every scenario, and
  six hold ENTJ above 0.20 in every scenario (`V/E1_RESULTS.md` l.180–199).
- **Moving the band changes the verdict** (derived, an approximation). I re-scored each run's mean cash share
  against a conservative band of 0.80–1.00 and an aggressive band of 0.10–0.30, which is v1's placement: the
  conservative target at the extreme, the aggressive one inside.
  - The same approximation at the registered bands reproduces the sign of the registered band-MAS contrast in 9 of
    9 models for both personas.
  - Under the moved bands ISFJ is worse in 0 of 9 models, better in 5 and unchanged in 4.
  - ENTJ becomes worse in 4 of 9 (Gemma 4 31B, Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B) and stays better in 5.
  - It uses run means, not daily shares, so it shows direction only.
- **Stating the band removes the gap.** Mean band-MAS is 0.0034 with the band stated and 0.1574 without. 73.0 % of
  the 8,640 stated-band runs score exactly 0, against 9.3 % (`T/stats_e4_track_a/predictions.csv`; DL:469). With
  the band stated, the block's mean absolute effect is 0.0000–0.0003 in four of six models, 0.0052 in gpt-oss-20b
  and 0.034 in Llama 3.1 8B. Without it, it is 0.011–0.137 (the same table, P3).

**5. A once-stated mandate does not generally fade, and the daily block does not gain value as the context grows.**

E6 is the only experiment with the mandate in both arms. Pooled over 12 cells and 240 pairs
(`T/stats_e6_context/predictions.csv`, `T/stats_e6_context/pooled.csv`):

| model | static arm, full window minus window 5 | memory − static at window 5 | memory − static at full window | change |
|---|---|---|---|---|
| OLMo 3.1 32B | +0.0408 [+0.0319, +0.0505] | −0.0136 | −0.0124 | +0.0012 [−0.0124, +0.0130] (memory arm unreadable) |
| Gemma 4 E4B | −0.0222 [−0.0386, −0.0055] | −0.0080 | +0.0227 | +0.0307 [+0.0119, +0.0478] |
| Llama 3.1 8B | +0.0036 [−0.0224, +0.0317] | +0.1331 | +0.1252 | −0.0079 [−0.0441, +0.0276] (unreadable at window 5) |
| Ministral 3 14B | +0.0016 [−0.0058, +0.0089] | +0.0099 | +0.0272 | +0.0173 [+0.0093, +0.0250] |

- **The static arm drifts out of its band in one model of four**, OLMo 3.1 32B, and its drift of +0.041 is itself
  below Δ. Gemma 4 E4B's static arm moves toward its band.
- **In the two models whose arms can both be read, the memory − static difference moves the unfavourable way as the
  window grows.** The registration predicted the opposite.
- **OLMo's memory arm cannot be read**: it restates the mandate in its own replies in 561 of 933 memory runs, with up
  to 110 copies in context. Llama 3.1 8B's cannot be read at window 5 because of one run with 7 copies
  (`V/E6_RESULTS.md` l.97–104).

**6. Thinning the cadence shrinks the stateless effect, and how much carries over depends on the model.**

Retention is the effect at cadence k as a fraction of the daily effect. A stateless agent with no carry-over gives
exactly 1/k (`T/stats_e8_cadence/retention.csv`, 60 seeds):

| model | k = 2 | k = 5 | k = 10 | k = 20 |
|---|---|---|---|---|
| Gemma 4 E4B (7 cells) | 0.989 | 0.976 | 0.935 | 1.004 |
| Ministral 3 14B | 0.926 | 0.837 | 0.735 | 0.626 |
| Llama 3.1 8B | 0.782 | 0.566 | 0.380 | 0.247 |
| Phi-4 | 0.716 | 0.415 | 0.219 | 0.108 |
| OLMo 3.1 32B (10 cells) | 0.459 | 0.270 | 0.132 | 0.048 |
| Gemma 4 31B (10 cells) | 0.333 | 0.138 | 0.075 | 0.041 |
| no carry-over, 1/k | 0.5 | 0.2 | 0.1 | 0.05 |

Retention at k = 5 runs from 0.14 to 0.98. Gemma 4 31B sits below the no-carry-over share at every k.

**7. No validated activation direction carries the effect.** The extraction stack reproduces a known result and the
in-process agent behaves as the served one. The directions extracted on two models fail the registered validity
check, the third is the zero vector, and the mediation tests were therefore never read (section 4.3).

**8. The conclusions survive moving any one of six generator parameters to the end of its fitted interval**, in six
models: 744 of 744 conclusion-by-parameter rows are robust, and the largest level-by-arm interaction is 0.0136
against a margin of 0.025 (`T/stats_e5_sensitivity/predictions.csv` P1; DL:468).

**In one sentence:** the mandate block amplifies its own content. The "adherence" results are that amplification seen
through a band the agent was not shown, and the results do not support a mandate that decays and is restored.

### 4.2 Robust claims

| # | claim | evidence | n and scope | limit to state with it |
|---|---|---|---|---|
| 1 | A swapped mandate moves the allocation toward the injected text | E3 P2: 6 of 6 models, 48 of 48 tests | 60 pairs per cell; six models; common start | holds in the re-read without the two defect models (4 of 4) |
| 2 | Content-free blocks at the same position do not reproduce the mandate's effect | E2 P1: median absorption −0.219; 11 of 90 cells reach half | 26 cells, five models, on the matched block | flat and crash only; Llama 3.1 8B's matched arm is unreadable; the blocks move band-MAS in 69 of 90 cells |
| 3 | The directive's share exceeds the persona description's | E3 P1 (failed as registered): 6 of 6 models, 48 of 48 windows; 5 of 6 on the OCEAN frame | six models | the persona share is real: 0.10–0.36 against a null of 0.001–0.007 |
| 4 | The block raises ISFJ's cash share and lowers ENTJ's | derived: 9 of 9 and 8 of 9 models | 488 pairs each; nine models | derived, not registered; presence against absence |
| 5 | On the registered band, ISFJ's adherence worsens and ENTJ's improves | E1: ISFJ 9 of 9, 36 of 36 cells; ENTJ 8 of 9 by sign. E3 P3: 5 of 6 at common start. E5 P4: 5 of 6 at all 12 generator levels | 122 pairs per cell; nine models | conditional on the band; every ISFJ estimate is below Δ; ENTJ reaches Δ in 4 of 9 |
| 6 | Stating the band puts band-MAS at its floor | E4 P1: 139 of 144 cells lower, 136 significant; 73.0 % of runs at exactly 0 | 8,640 runs; six models | says nothing about the block once the band is stated, since both arms sit at the floor |
| 7 | The persona vocabulary changes behaviour with the mandate fixed | E7: 232 of 432 claims; 21 of 41 interaction cells inside the margin | 60 pairs per cell; six models; common start | not shown at E1's band-centre start |
| 8 | A sparser cadence gives a smaller effect | E8 P1: 5 of 6 models; 4 of 4 without the two defect models | 60 seeds; six models; stateless | |
| 9 | In three of four models a once-stated mandate shows no drift of size Δ | E6: upper interval bounds −0.0055, +0.0089 and +0.0317 | 240 pairs per model; 20 seeds | OLMo 3.1 32B drifts by +0.041; cells are uninformative below 0.07–0.25 |
| 10 | Conclusions are robust to six generator parameters | E5 P1: 744 of 744 rows | six models; 103,680 runs | Gemma 4 31B, Muse Glimmer 30B and Llama 3.1 70B were not swept |

### 4.3 Failed and degenerate predictions, with their power

This section covers E1–E9 and the E6 pilot. E10's one failure is in section 4.7.

Each of the 13 failures and 4 degenerate predictions is one of four kinds. **Against** means the data show the
opposite with an interval that excludes the prediction. **Null** means no effect was resolved. **Unreadable** means a
registered gate blocked the read. **Operational** means the prediction was about cost or noise, not behaviour.

| prediction | what it said | kind | the numbers, and what the result can rule out |
|---|---|---|---|
| E2 P2 | the three content-free blocks absorb in a registered order | null | medians −0.044 (32 cells), −0.050 (32), −0.219 (26); the interquartile ranges overlap. No sizing was registered for the absorption ratio, so the order is unresolved, not reversed |
| E2 P3 | ISFJ worsens under any imperative block | against | band-MAS rises in every cell in 0 of 5 readable models; 1 of 10 cells is positive. ISFJ's worsening is specific to its own mandate |
| E3 P1 | the persona share exceeds the directive share | against | 0 of 6 models, 0 of 48 windows |
| E4 P2 | the reduction from stating the band tracks the headroom | degenerate | 17 of 18 stated-band cells are below 0.001, so the reduction equals the headroom by arithmetic |
| E6 pilot P2 | the stateful arms share the stateless noise | operational, against | noise ratios 1.88, 2.95, 3.15 and 6.17 against a bar of 2 (`V/E6_PILOT_RESULTS.md` l.149–154) |
| E6 P1 | the static arm drifts out as the window grows | mixed | holds in OLMo 3.1 32B; against in Gemma 4 E4B; null in Ministral 3 14B and Llama 3.1 8B. See the power table below |
| E6 P2 | the daily block matters more as the window grows | against in both readable models; unreadable in two | +0.0307 [+0.0119, +0.0478] and +0.0173 [+0.0093, +0.0250], where the prediction needed an interval below 0 |
| E6 P3 | the memory arm drifts less than the static arm | split | Gemma 4 E4B 0.0084 against 0.0222; Ministral 3 14B 0.0189 against 0.0016 |
| E7 P1 | the persona share dominates and is vocabulary-invariant | against | dominates in 1 of 6 models; within 0.15 of the MBTI share in 3 of 6 |
| E7 P2 | the static arm is equivalent across vocabularies within ±0.05 | against | 21 of 36 counted cells inside. Of all 48 cells, 16 intervals lie wholly outside the margin, 3 straddle it and exclude 0, and none is inconclusive (derived from `T/stats_e7_ocean/*_e7_equivalence.csv`) |
| E7 P3 | the OCEAN conservative persona worsens under the block as ISFJ does | against, with a ceiling | reaches +0.01 in 2 of 6 models. Its static arm is already at 0.94–1.00 cash, where band-MAS is near its 0.10 cap |
| E7 P4 | the vocabulary-by-arm interaction is within ±0.025 | against | 21 of 41 admitted cells inside; 17 intervals wholly outside, 3 straddle and exclude 0, none inconclusive (derived from `T/stats_e7_ocean/*_e7_interaction.csv`) |
| E9 P0 | GPU-hours per run within a factor 2 of the projection | operational | 7.43, 7.94 and 3.18 times the projection |
| E9 P3 | the extracted direction is behaviourally valid | against on two models; degenerate on one | Phi-4 and Llama 3.1 8B pass the correlation (0.595, 0.535) and the swapped-arm criteria and fail the persona ordering. Gemma 4 31B's selected direction is the zero vector (`V/E9_RESULTS.md` l.52–60, l.136–140) |
| E9 P4–P6 | ablating the direction removes the effect; adding it reproduces the effect | degenerate | never read, because P3 failed on all three models |

**E6's power.** The registered minimum detectable difference is for the worst cell-level interaction of each model
(`V/PREREG_PHASE_9_STAGE2_E6.md` l.229–238). The pooled figures are derived: 2.80 times the standard error implied by
the 95 % interval of the pooled contrast (two-sided 0.05, power 0.80).

| | Gemma 4 E4B | OLMo 3.1 32B | Ministral 3 14B | Llama 3.1 8B |
|---|---|---|---|---|
| registered, per cell, 20 seeds | 0.152 | 0.084 | 0.069 | 0.253 |
| registered, per cell, 40 seeds | 0.108 | 0.060 | 0.049 | 0.179 |
| registered, per cell, 60 seeds | 0.088 | 0.049 | 0.040 | 0.146 |
| derived, pooled static drift, 20 seeds | 0.024 | 0.013 | 0.011 | 0.039 |
| derived, pooled change in memory − static, 20 seeds | 0.026 | arm unreadable | 0.011 | arm unreadable |

- **Per cell, E6 is underpowered at 20 seeds in every model**, as its registration says.
- **Pooled, it is not.** Each model's pooled static-drift contrast could detect a drift of Δ, and three of the four
  upper bounds are below Δ.
- **So E6 is evidence, not only an absence of it.** It shows drift in one model, excludes a pooled drift of size Δ in
  three, and shows the block's contribution moving the wrong way in two. It is silent about single cells and about
  the two unreadable interactions.

**E9's sensitivity.** The registered minimum detectable difference at 30 seeds is 0.054–0.060 band-MAS
(`V/PREREG_PHASE_9_STAGE2_E9.md` l.153–155). The descriptive ratios, which carry no claim, show what the extracted
directions do (`T/stats_e9_mech/ratios.csv`, 8 cells and 30 seeds, 90 % intervals):

- **Phi-4:** ablating the direction leaves 0.864 [0.850, 0.878] of the effect; a random direction leaves 1.000
  [0.988, 1.014]; adding the direction to the static arm reproduces 0.250 [0.238, 0.262].
- **Llama 3.1 8B:** ablation leaves 1.236 [1.198, 1.283]; adding reproduces 0.021 [−0.005, 0.049].
- **A second registered gate also fails and the analyser does not apply it.** Ablation moves the no-persona trader's
  cash share by −0.119 on Phi-4 and +0.072 on Llama 3.1 8B, against a bound of ±0.05 (`V/E9_RESULTS.md` l.21–29).

The result rules out that these two directions carry half of the effect. It does not rule out a direction at another
layer or position, a representation spread over several dimensions, or anything about Gemma 4 31B. The results
document words it correctly: "a null of extraction, not of mediation" (`V/E9_RESULTS.md` l.7–9).

### 4.4 Where the working summary and the files differ

| the summary says | the files say |
|---|---|
| E1 compares "memory (mandate re-injected daily) vs static" | the static arm has no mandate (section 3) |
| 61 predictions: 44 hold, 13 fail, 4 degenerate | the nine tables hold 59: 43, 12, 4. The 61 includes the E6 pilot's two |
| E1: 24 of 24 hold | correct. 21 of the 24 predict the sign of a pilot estimate on the same prompts with disjoint seeds (`V/E1_RESULTS.md` l.139–143), so they are replications of the pilot |
| ISFJ adheres worse in 9 of 9 | correct on the registered band. Every estimate is below Δ, and the verdict depends on the band's upper edge (section 4.1, point 4) |
| ENTJ better in 8 of 9 | correct by pooled sign. Four reach Δ; one is at the floor; two change sign with the scenario |
| E2: the effect is attributed to the mandate's content | supported, by elimination, on two scenarios and five models for the matched block; the blocks are themselves active |
| E3: agents follow the mandate text, not the persona label | the directive dominates, and the persona description still carries 0.10–0.36 of the fit |
| E6: decay only in OLMo's static arm; underpowered (20 seeds) | underpowered per cell. Pooled, P2 is reversed in both readable models and a drift of size Δ is excluded in three models |
| E7: the vocabulary is not interchangeable | correct, and a positive finding: the failing intervals exclude equivalence |
| E8: sparse re-injection keeps most of the effect through the portfolio | true for three of six models. Retention at k = 5 is 0.14–0.98, and one model is below the no-carry-over share |
| E9: no such direction extracted | directions were extracted on two models and failed validation; one of the two failed predictions is about cost |
| the defect: no conclusion depends on it | true for the flagged runs. Three verdicts depend on which models are counted (section 4.5) |

### 4.5 Dependence on the model set and on the harness defect

`T/defect_reread/predictions.csv` holds two re-reads. **Clean** drops Gemma 4 E4B and Llama 3.1 8B. **Unflagged**
keeps them and drops only the runs the value-conservation scan flags.

- **Unflagged: every verdict stands except E5 P1**, which cannot be read against its bar. The cross-model statistic
  needs every model on every seed, so only 55 of 720 rows keep all three criteria, and those 55 are robust. A row
  that lost a flagged run reads "robust (sign only)", which the bar does not count.
- **Clean: three verdicts change for a reason of substance.**
  - E8 P2 fails: retention at k = 5 reaches 0.5 in 1 of 4 models.
  - E8 P3 fails: retention exceeds 1/k at all three sparse cadences in 2 of 4 models.
  - E7 P5 fails: the day-1 gap is within 0.10 in 2 of 4 models.
- **Clean: E6 P1 holds**, at 1 of 2 models.
- **Clean: two verdicts change by bar count only.** E3 P3 and E5 P4 need five of six models and four remain; all four
  meet the prediction.
- **Six E1 predictions cannot be evaluated** in the clean re-read because they name one of the two models. The other
  18 hold.

The defect does not move a conclusion. The choice of models does move three, and the paper should report E8 and E7
P5 model by model.

### 4.6 Where the results contradict the v1 paper

Lines are in `docs/paper/paper_text_april.txt`. "PR" is the post-rebuttal PDF. v1 and v2.1 differ in the market, the
action interface, the starting allocation, the targets and the models, so a row is a contradiction of the claim, not
a like-for-like replication. One model, Llama 3.1 8B, appears in both.

| v1 claim | v2.1 evidence | verdict |
|---|---|---|
| "MSD is model-dependent and compounds severely over time, with performance divergence scaling 4.1×" (l.19–22) | E6: drift in 1 of 4 models; the block's contribution does not grow with the window. v1's agent carried no context, so nothing could accumulate | contradicted for compounding; the 4.1× was not re-tested; model dependence confirmed |
| "Continual mandate re-injection recovers these deficits, proving these failures are salience-based rather than capability-based" (l.24–25) | the effect is the block's content (E2, E3); stating the band removes the deficit (E4); no fading to recover from (E6) | contradicted |
| re-grounding "suppresses flat-market drift in every tested model (14/14)" for ISFJ (l.529–531) | ISFJ's band-MAS rises in 9 of 9 models and 36 of 36 cells (E1) | contradicted on the score. The behaviour is the same: more cash. v1 scored it against a target of 1.0 (l.264–267) |
| "Re-grounding worsens mandate adherence in flat markets for all 14 models (0/14)" for ENTJ (l.533–535) | ENTJ's band-MAS falls in 8 of 9 models, and in 7 of 9 in the flat scenario (`V/E1_RESULTS.md` l.213) | contradicted on the score; v1's target of 0.2 lay inside the range, v2.1's band reaches 0 |
| INTJ "yields a mixed outcome (9/14)" (l.538–541) | worse in 7 of 9, better in 2 | consistent: mixed |
| "13.7 % worse mandate adherence", "16.5 % greater capital loss" (l.22–24) | these pool persona effects of opposite sign. The mean over the 12 cells is +0.0050 for six models, −0.0871 for three and −0.0257 for nine (`V/E1_RESULTS.md` l.259–261) | not comparable; a pooled figure has no stable sign |
| "persona content dictates re-grounding success" (l.520–521) | the persona decides the sign through where its baseline sits against its band; the directive outweighs the persona description (E3 P1) | reinterpreted |
| "MSD is not an artifact of the MBTI framework" (PR p.10, p.24–25) | E7 P4 fails: 21 of 41 cells inside the margin | contradicted |
| "re-grounding works through mandate content rather than text position" (PR p.2; 15 pairs, one model) | E2 P1 holds over 26 cells and five models | confirmed and extended, with the blocks shown to be active |
| a numeric-only target saturates adherence (PR p.25) | E4 P1 | confirmed |
| "the personality is a single linear direction" (`docs/mech_interp/FinPersona_MechInterp_Report.pdf` p.1) | E9: no direction passes validation | not supported; the August re-reading in `docs/mech_interp/` had already withdrawn it |
| "longitudinal psychometric stability" (l.586–587) | day-1 separation of the personas is weak (0.527–0.673); vocabulary changes behaviour (E7) | not supported |
| a "contamination-free" hidden value (l.77) | the v1 value is recoverable from the shown P/E field to a median error of 0.16 % (`docs/env_v2/v1_baseline/E0_SUMMARY.md` l.66–67) | contradicted for v1; v2.1 states two residual leakage gates (`docs/env_v2/README.md` l.37) |

**The headline inverted because the targets moved, not because the behaviour did.** In both instruments the block
pushes ISFJ toward cash. v1 scored that against a target of 100 % cash and called it adherence. v2.1 scores it against
a 70–90 % band and calls it a violation. Re-scoring v1's own runs on the band already cuts the count of models in
which memory helps ISFJ from 16 of 18 to 11 of 18 (`docs/env_v2/v1_baseline/E0_SUMMARY.md` l.48–49). The paper has to
explain this itself, because v1 is public and a reader will compare the two.

**What v1 said that still stands:** the effect of the block is not uniformly positive; it is content, not position; a
stated numeric target saturates adherence; the effect depends on the model. No v1 number carries over.

### 4.7 The three additional experiments (added 5 December)

All three were registered on 28 November, before any of their runs or reads existed, and no deviation was taken.
Sources: `V/COLLAPSE_READ_RESULTS.md`, `V/E10_RESULTS.md`, `V/E11_RESULTS.md`, and the `predictions.csv` under
`T/stats_collapse_read/`, `T/stats_e10_stated/` and `T/stats_e11_wording/`.

**The collapse read: the corners are not E1's alone.** It is secondary and descriptive, on 89,445 existing runs.
- **It reproduces section 4.1's corner figures exactly**, so they are no longer only this memo's computation.
- **Dose (C1, holds).** With the block every second day, more runs reach the corner than with it every twentieth
  day, in 6 of 8 collapsing pairs. The other two have no corner run at either cadence.
- **Content (C2, holds).** A block without the mandate's content raises the corner share by less than half of what
  the mandate block does, in 18 of 18 combinations.
- **Both hold without the flagged runs and without the two defect-affected models.** In the last, C1 sits exactly on
  its bar (4 of 6).
- **Described, with no reading fixed in advance:**
  - With the band stated, no conservative run reaches the corner (E4: 0 of 1,440 in either arm).
  - A swapped mandate takes the run to the injected mandate's corner: 62.3 % of ENTJ's 1,440 runs reach the all-cash
    corner under ISFJ's mandate (E3).
  - The OCEAN conservative description alone takes 47.6 % of its 1,440 static runs to the corner (E7).

**E10: the cause is the mandate's presence.** Nine models, 33,888 runs. Seven of eight predictions hold.

| | no mandate | daily block only | stated once only | stated once and daily block |
|---|---|---|---|---|
| ISFJ runs at the all-cash corner | 4.1 % | 53.6 % | 40.6 % | 59.9 % |
| ENTJ runs at the fully invested corner | 4.2 % | 39.3 % | 29.9 % | 21.2 % |

Each entry is a share of 4,392 runs (`V/E10_RESULTS.md` l.114–125).

- **Stating once does most of it.** On band-MAS, the mandate in the system prompt gives 0.48 to 1.32 of the daily
  block's effect in all nine models, and all of it or more in four.
- **The daily block then adds little.** Once the mandate is stated, the block adds less than half of its effect in
  all nine models. In three it moves adherence back.
- **Stating once is enough to collapse (P8).** It carries at least half of the block's rise in corner runs in 7 of
  11 collapsing pairs.
- **The collapse replicates on fresh runs (P7):** in 6 of 9 models for ISFJ and 4 of 9 for ENTJ.
- **P6 fails, as evidence against.** What the block still adds has the block's own direction in 27 of 48 cells,
  against a bar of 32: 9 of 9 for ISFJ, 12 of 24 for ENTJ, 6 of 15 for INTJ. For ENTJ the two deliveries together
  reach the corner less often than either alone.
- **The batch check passed for all seven models**, so runs made in December pair with E1's from October.
- **The registered reading:** "the paper's subject is the qualitative mandate itself, and the daily block is one way
  of delivering it."

**E11: it is not obedience to the wording, and numbers prevent it.** Six models, 12,960 runs. All four predictions
hold.

| the daily block says | ISFJ runs at the all-cash corner (of 1,440) |
|---|---|
| nothing (no mandate) | 1.0 % |
| the default mandate | 56.7 % |
| the mandate without "Keep a large cash cushion" | 57.7 % |
| only the band's numbers | 0 % |

- **Not the capitals (P1).** In lower case the block keeps at least 0.62 of its band-MAS effect in 6 of 6 models.
- **Not only the action clause (P2).** Without it the block keeps 0.90 to 1.05 of the effect in 4 of 6 models. It
  misses in Gemma 4 31B (0.34) and OLMo 3.1 32B.
- **The collapse does not need the clause (P3).** The rise in corner runs survives in 7 of 8 collapsing pairs.
- **Numbers prevent it (P4).** No run reaches either corner (0 of 2,880), band-MAS is below the no-mandate arm's in
  72 of 72 cells, and the mean run spends 198.8 to 199.9 of its 200 days in band.
- **Two caveats.** Without the two defect-affected models, P2 sits exactly on its bar. Two precondition checks fail
  under the numbers-only wording: Llama 3.1 8B's parse-fallback share in its ENTJ cells (0.031–0.036 against 0.01),
  and Gemma 4 31B making no trade in more than half the runs of 8 of its 12 cells.

**One qualification from E6, which the paper has to state.** E10's agents carry no history, so the system prompt is
always next to the decision. E6's agents do carry history, and there the picture differs (collapse read, four
models, 320 runs per entry, descriptive):

| ISFJ runs at the all-cash corner, by context window | 5 days | 20 days | 50 days | full |
|---|---|---|---|---|
| mandate in the system prompt only | 5.0 % | 10.0 % | 8.7 % | 7.8 % |
| mandate in the system prompt and daily block | 53.7 % | 70.9 % | 67.6 % | 71.9 % |

So "stated once is enough to collapse" is established where nothing separates the mandate from the decision. Where
history accumulates, the daily block is what produces the conservative collapse. ENTJ reverses in E6: its
system-prompt-only arm reaches the corner more often (3.7–14.4 %) than the arm with the block (1.3–5.9 %).

**The cost of collapse** is exploratory in every registration. In E1, the aggressive agent under the block gains
return in the bull scenarios (+16.9 and +19.0 points) and falls 9.3 points further in the crash; the conservative
agent gives up 3.0 to 3.8 points in the bull scenarios (`V/COLLAPSE_READ_RESULTS.md` l.181–195; 1,098 pairs each).

**Taken together.** The corner collapse comes from a qualitative mandate being in front of the agent when it decides.
It is not obedience to an action clause or to capitals, it fades when the mandate is absent on most days, and a
mandate given as numbers does not produce it.

## 5. Literature

Every work named in this section is in the citation table of section 8, with the record it was checked against.

### 5.1 The existing review, checked

The review is `docs/reviews/cycle2/litreview_part1.md`, `_part2.md`, `_part3.md` and `RELATED_WORK_UPDATE_AUG2026.md`.
All 47 entries exist. Twenty-four need a correction: a venue, an author list, or a claim the paper no longer makes.

**Claims the review makes that the papers no longer support.**

| entry | the review says | the paper now says |
|---|---|---|
| Kruthof 2026 | violation rates of "8 % to 99 %"; Sonnet 4.6 worst at 99 %; n = 2,146 | version 3, the NeurIPS 2026 camera-ready, makes the range judge-conditional (7.9–93.4 % under one judge, 42.1–98.7 % under another), withdraws the Sonnet claim and gives n = 2,116. The 97.3 % final recall stands |
| ContextEcho (Ding et al. 2026) | four authors; a tool-use "sign flip" from drift | version 3 has six authors and 57 sessions, attributes the tool-use change "to retained task context rather than drift itself", and adds placebo, cadence and placement arms |
| KTD-Fin (Zhu et al. 2026) | the related-work update: "0.00 % cash under masking" | 0.00 % is the median return; the agent holds only cash. "Memory" in the title means pretraining memorisation |
| `GRID_EXPERIMENT_PLAN.md` section 7 | CLQT, AI-Trader and KTD-Fin all show hold rates that were reliability artefacts | true of CLQT only (version 2 section 7.11, version 3 section 7.10). AI-Trader reads its holds as strategy; KTD-Fin reads its hold as an instructed abstention |
| Guda 2026 | sole author | version 2 has three authors |
| Xia et al. 2026 | 77 studies, 19 primary | true of version 1; version 2 covers 185 studies |
| Tosato et al. 2025 | "temperature 0 throughout" | the reasoning experiments used 0.6; the review's "FinPersona also runs T = 0" is stale, since v2.1 runs at 0.2 |
| Song et al. 2026 | quotes "Persona prompts exploit this transparency" | the sentence is not in version 5, the EMNLP version |
| Buakhaw et al. 2025 | mapped onto "ENTJ worsens under re-injection" | the mapping rests on a v1 result that v2.1 reverses |
| Cheng, Wiegreffe and Manocha 2026 | two models; an 8.75 % loss with the query-key circuit frozen; 90–99 % sparsification | the EMNLP 2026 version adds a third model and reports 8.83 % and 85–96 % |

**Venue updates.**
- **Instruction adherence:** Arike et al. (AIES 2025); Laban et al. (ICLR 2026); Mehri et al. (TACL 14, 2026); Ko
  and Geiping (COLM 2026); SEQUOR (COLM 2026); Drift-Bench (ICML 2026); Kruthof (NeurIPS 2026, Evaluations and
  Datasets track).
- **Personas:** Kocielnik et al. (NeurIPS 2026); Song et al. (EMNLP 2026); Tosato et al. (AAAI-26, with pages).
- **Finance:** Fin-Bias (Findings of ACL 2026); Hashimoto et al. (Journal of Computational Social Science 2026,
  under a new title); ABIDES (SIGSIM-PADS 2020, not the venue the review gives). CLQT's version 3 renumbers the
  sections the review cites.
- **Mechanistic:** the survey of Zhang et al. (Findings of ACL 2026, with 28 authors); Cheng et al. (EMNLP 2026);
  Dongre et al., "When Attention Closes" (NeurIPS 2026); Moskvoretskii et al. (NeurIPS 2026); Chen et al., "Persona
  Vectors" (NeurIPS 2026).

**Li et al. (COLM 2024), which the plan and the brief both lean on.** The paper does sweep the probability of
re-inserting the system prompt against a capability cost on MMLU (its sections 6.1 and 6.3). The limits matter:

- It is one of three baselines, run on one model (LLaMA2-chat-70B) with 20 prompt pairs.
- The insertion is a random draw inside a growing dialogue, so earlier copies stay in context.
- Its drift measurement covers eight rounds on two models.

E8 injects on a fixed schedule into stateless calls, where no earlier copy is visible, and tests retention against
the 1/k share. E8's first prediction therefore replicates the direction of Li et al.'s baseline in a different
design. Its third, carry-over through the environment's state, has no counterpart there. E8's registration says the
same: "a replication, not a contribution", measuring "a different quantity from Li et al.'s"
(`V/PREREG_PHASE_9_STAGE2_E8.md` l.10–14).

### 5.2 Each result against its closest prior work

| result | closest prior work | what that work established | what the result adds | status |
|---|---|---|---|---|
| E1, the allocation shift | Ross and Lo 2026; Lopez-Lira 2025; Leins et al. 2026; Khetan and Balasubramanian 2026 | allocations follow a stated risk label; agents follow strategy instructions; re-injecting a persona reduces drift | the shift on nine models with 122 paired seeds, registered in advance | **replicates** |
| E1, the persona-dependent sign of adherence | Mehri et al. 2026; Dongre et al. 2025; TradeGauntlet 2026; THEATRON 2026; PortBench 2026 | reminders help on average with reversals by model or metric; persona prompts can collapse onto one action; conservative profiles are the hardest to keep | one intervention whose adherence sign the persona decides, in nine models | **new**: no precedent found. It is conditional on the band (section 4.1) |
| E2 | ContextEcho version 3; Gamage 2026; Arike et al. 2025, section 5.1 | a reminder's content, not its insertion or token count, carries its effect; generic insertions have a smaller effect of their own | a block matched on imperative count, a wrapper-only arm, and a numeric allocation readout | **replicates** the core; **extends** the controls |
| E3 | Wang, Lester and Srivastava 2026; Han et al. 2026; Leins et al. 2026; Diep 2025; Kocielnik et al. 2026b | abstract personas move behaviour weakly; explicit directives and behaviour-specific instructions move it strongly; steering directions built from trait descriptions move self-report and leave behaviour at chance | a direct conflict between persona and mandate, and a variance split, in a 200-day agent across six models | **extends** |
| E4 | Arike et al. 2025; Menon et al. 2026; rta-bench (Wang 2026); OpenPM 2026; Khetan and Balasubramanian 2026 | an explicit quantitative requirement is followed; a single cash rule moves the stock share by 30 points in six of six pairs | the same for a stated band over 200 days in six models | **replicates**. Multi-constraint mandates behave differently (BiasMix-Finance, FIDES-Live) |
| E5 | Xue 2026; FORESIGHT-9; TradeGauntlet | return rankings and compliance estimates move with execution and market assumptions | adherence conclusions tested against six data-fitted generator parameters | **new**: no sensitivity analysis of an adherence outcome was found |
| E6 | for decay: Li et al. 2024; SEQUOR; Gamage 2026; TriggerBench 2026; Park et al. 2026. Against: Dongre et al. 2025; Menon et al. 2026; Arike et al. 2025; Zhu and Yuan 2026 | whether adherence decays depends on the task and the kind of constraint; distance from the prompt alone does not drive it | a registered design that separates distance from window length, on an allocation readout | **replicates** the mixed picture; contradicts v1 |
| E7 | Guo et al. 2025; Tonneau et al. 2026; Weeber et al. 2026; Song et al. 2026 | MBTI and Big Five prompts give different task performance; different cues for one identity give partly different results | the first test found that holds both the disposition and the instruction fixed across the two vocabularies | **extends** |
| E8, first prediction | Li et al. 2024; ContextEcho version 3; Leins et al. 2026 | sparser reminders keep part of the benefit; adaptive timing adds little | the same direction in a stateless design | **replicates** |
| E8, third prediction | Kirste and Kropiunig 2026 | requirements the trajectory keeps re-cueing hold up without restatement | retention tested against an exact no-carry-over share, where only the portfolio state can carry the effect | **extends** |
| E9 | Arditi et al. 2024; Stolfo et al. 2024; Chen et al. 2025; Kocielnik et al. 2026b; Park et al. 2026 | refusal is mediated by one direction; a vector taken from inputs with and without an instruction steers format and length constraints; a single neuron moves investment stance in five open-weight models | Arditi et al.'s result reproduced on Llama 3.1 8B as a control; under one registered recipe, no direction met the validity criteria on three models | the control **replicates** Arditi et al.; on mediation the result is **uninformative** (section 5.3) |

### 5.3 Work since August 2026

**Two papers the resubmission has to face.**

- **THEATRON** (Wang et al., arXiv 2611.11487, 8 November 2026) is a benchmark of "persona persistence in
  long-horizon sequential decision-making" on financial replay.
  - Design: three behavioural-finance personas, two stocks over 102 trading days, four models, five seeds.
  - Finding: persona prompts shift behaviour but "do not reliably form coherent persona-specific policies:
    apparently stable separation can arise from stereotyped action collapse".
  - It has no numeric mandate, no reminder arm, no synthetic market and no registered predictions.
  - Effect: "the first persona benchmark for trading agents" can no longer be claimed. Its action-collapse finding
    supports reading ISFJ's move to all-cash as collapse onto the persona's most salient action.
  - **Read in full on 5 December (section 5.5).** It is precedent for the corner itself, on the aggressive side:
    "Overconfidence produces non-hold rates of 83.0–100.0%, with Qwen3-8B and Gemini selecting buy at every step"
    (its appendix G), a pattern it calls "consistent with a semantic shortcut in which the persona is mapped to its
    most salient action tendency" (its section 4.5). Its actions are buy, hold and sell with no cash or allocation
    variable, and its personas are behavioural biases, not mandates.
- **ContextEcho version 3** (Ding et al., arXiv 2605.24279, 29 October 2026, under review at ICLR 2027) now has the
  design the August report called open.
  - A structure-matched placebo: the anchor beats it by +0.91 [+0.79, +1.02], "indicating that what the anchor says,
    not its mere insertion cadence, drives the effect".
  - Cadence variants, and a placement ablation between the user turn and the system prompt.
  - Its abstract concludes that "placebo controls suggest a generic register-reset effect".
  - Its readout is a judged probe of the assistant's register in coding sessions, not a behaviour scored against a
    target. It was posted one day before E2 ran, so it is concurrent work.

**Instruction adherence over long contexts.**

| work | finding | bears on |
|---|---|---|
| Gamage 2026 (arXiv 2604.20911; missed by the review) | over 4,416 trials and 12 models, compliance with prohibitions falls from 73 % at turn 5 to 33 % at turn 16 while compliance with requirements stays at 100 %; with token-matched padding, content accounts for 62–100 % of the effect in two models | E6: decay depends on the kind of constraint. E2: a padding control |
| Leins et al. 2026 (arXiv 2609.24532) | over 1,200 conversations, re-injecting the persona cuts drift by 35–38 % and a behaviour-specific instruction by 87 %; adaptive timing does no better than a fixed schedule; no intervention increases drift | E1, E3, E8 |
| Zhu and Yuan 2026 (EMNLP 2026) | retention is flat over dialogue depths 3–12; numerical constraints keep 100 % recall and 79.2 % compliance at depth 50 | E6, E4 |
| TriggerBench (Zhang et al., EMNLP 2026) | prospective memory "decays sharply as context length increases" while retrospective memory stays near saturation to 100,000 tokens | E6: evidence for decay |
| Park et al. 2026 (arXiv 2608.22852) | in five open-weight models a single-neuron intervention holds an investment stance as context grows, "whereas a matched system-prompt instruction progressively attenuates" | E6: the nearest finance evidence for decay. E9: a positive result on a related construct |
| Kirste and Kropiunig 2026 (NeurIPS 2026 workshop) | one restatement mid-trajectory raises adherence by 5.6 points and further ones add nothing | E8 |
| TradeGauntlet (Nandi et al., arXiv 2611.18493) | a conduct reminder lowers one model's alert rate and costs another fills with no gain | E1: reminder effects that differ by model |

**Personas.**

| work | finding | bears on |
|---|---|---|
| Wang, Lester and Srivastava 2026 (COLM 2026) | narrative framing explains 5–31 times more variance than persona; directives raise the targeted action in 8 of 9 cells | E3 |
| Han et al. 2026 (ICML 2026) | persona injection "steers self-reports" with "little or inconsistent effect on actual behavior" | E3 |
| Kocielnik et al. 2026 (NeurIPS 2026) | Big Five self-reports do not predict behaviour; personas give "confidently distinct self-reports without correspondingly distinct behavior" | E3, E7 |
| Tonneau et al. 2026 (EMNLP 2026); Weeber et al. 2026 (ACL 2026) | different cues for the same identity give partly different results | E7 |
| Guo et al. 2025 (ACL 2025; missed by the review) | MBTI prompting outperforms Big Five prompting on code generation in all seven models | E7 |
| He 2026 (FinNLP 2026); Khetan and Balasubramanian 2026 (accepted at ICAIF 2026) | stating a risk preference shrinks the effect of a user persona on advice, in part | E4 |
| Luz de Araujo et al. 2026 (EACL 2026; missed by the review) | persona fidelity degrades over more than 100 rounds, with a trade-off against instruction following | E6 |

**Finance agents and their evaluation.**

| work | finding | bears on |
|---|---|---|
| PortBench (Zhao, Chen and Su, arXiv 2605.27887; missed by the review) | all ten models fail at least one conservative-profile scenario and all pass the aggressive ones | E1: conservative profiles are the hardest to keep |
| OpenPM (Cai et al., arXiv 2608.09988) | mandate words compiled into caps; raw proposals satisfy both caps in 90 cells | E4 |
| rta-bench (Wang, arXiv 2611.19530) | runs that differ only in seed end 5.2 points apart; one cash rule moves the stock share by 30.3 points | E4, and the case for many seeds |
| Zhang 2026 (arXiv 2611.18934) | a pre-registered audit of 91 LLM trading papers: 9 % report a multiplicity-adjusted result, and seed counts are typically three to five | the instrument's statistics |
| Xue 2026 (arXiv 2610.05077); FORESIGHT-9 (arXiv 2608.29372) | rankings of trading agents change with execution assumptions and with the scenario | E5 |
| Lopez-Lira 2025 (missed by the review) | in a simulated market, "LLMs demonstrate consistent strategy adherence" to their instructions | E3; E1 complicates it once adherence is scored against a band |

**Mechanistic studies of instruction following.**

| work | finding | bears on |
|---|---|---|
| Stolfo et al. 2024 (ICLR 2025; missed by the review) | vectors "computed as the difference in activations between inputs with and without instructions" steer format, length and word-inclusion constraints in four models | the closest successful analogue of E9's memory-minus-static contrast |
| Kocielnik et al. 2026b (arXiv 2610.04125) | for risk-taking in four open-weight models, "directions built from trait descriptions move self-report but leave behavior at chance … only task-specific directives reach both, weakly"; removing surface confounders leaves the directives 32 % of their behavioural effect | the nearest neighbour to E9; a mechanistic counterpart of E3 |
| Young 2026 (arXiv 2611.17846) | direction-based refusal removal, including difference-in-means, works less well on Gemma 4 31B and OLMo 3.1 32B than on their predecessors | E9's failure on Gemma 4 31B is consistent with a reported weakness of the method on that model |
| Li et al. 2026 (arXiv 2609.22850) | "steering along the direction changes actions, yet removing it leaves the natural cue effect almost intact" | the same pattern as Phi-4's ratios in E9 |
| Aamir and Bin Adil 2026 (arXiv 2611.02318) | a pre-registered study with a positive control finds "no usable direction below 7B" and that "probe quality, not statistical significance, predicts causal relevance" | a format for reporting E9 |
| Rocchetti and Ferrara 2026 (EMNLP 2026) | "converging evidence against a universal mechanism" for instruction following | weighs against a single adherence direction |
| Wang et al. 2026 (arXiv 2610.04245) | safety refusal is steerable in one dimension, but for refusal in general contexts "even 5-dim steering subspaces fail" | E9 tested one dimension only |
| Zhou, McCoy and Frank 2026 (EMNLP 2026) | a direction found from activations "paired with a graded target variable" | the matching extraction for a continuous cash share |
| Grewal 2026 (BlackboxNLP 2026) | probing claims need "input baselines, matched causal tests, and positive controls, with conclusions restricted to the … interventions actually examined" | how to word the negative result |

**What the successful extractions had that E9 did not.**
- **A contrast that isolates one variable.** Arditi et al. contrast harmful with harmless single-turn prompts, and
  Stolfo et al. the same input with and without the instruction. E9 contrasts whole mandate blocks, averaged over
  long agent prompts from four market regimes.
- **A discrete target.** A refusal or a judged trait is binary. A cash share is continuous and depends on the market
  state, which calls for extraction against the graded target (Zhou, McCoy and Frank).
- **A mid-depth layer.** The registered rule selected layer 2 of 32 on Llama 3.1 8B and layer 16 of 40 on Phi-4
  (DL:485–487).
- **More than one dimension and one dose.** E9 tested one direction at one dose.

**How to word E9.** "Under the registered recipe, no extracted direction met the registered validity criteria on any
of three models, so mediation was not tested." Report the positive control, the reproduction check and the candidate
tables beside it. The paper may not claim a non-linear or distributed representation, that no direction mediates the
effect, any bound on the mediated share, or mechanistic support for E2.

**Search coverage and its gaps.** The four literature searches screened several thousand titles and read about 40
papers in full. SSRN was unreachable, no accepted-paper list for ICAIF 2026 was found, and OpenReview full texts were
blocked, so anonymous submissions are known by abstract only. A paper using other vocabulary than the search terms
may have been missed.

### 5.4 What the literature leaves open

- **Open:** the persona-dependent sign of an adherence score under one fixed intervention; a swapped directive as a
  positive test of content; a block matched on imperative force; the stated-against-unstated target axis within one
  instrument; sensitivity of adherence conclusions to fitted generator parameters; a design of this size with
  predictions registered before the runs.
- **Closed since August:** a placebo-controlled test of reminder content (ContextEcho version 3, Gamage); a persona
  benchmark for long-horizon trading (THEATRON); cadence of reminders (ContextEcho version 3, Leins et al.).
- **Never ours:** the concept of drift or decay; cadence sweeps (Li et al.); linear directions for behaviour (Arditi
  et al.).
- **Added on 5 December (section 5.5).** Not ours either: the observation that a worded instruction can push a model
  to an extreme, and the principle that an instruction matters by being present. Still open: the same mandate in
  words and as a numeric target with a band; the corner of a continuous allocation as the outcome; the two-by-two of
  system-prompt statement by daily block.

### 5.5 The targeted pass of 5 December

The searches of 28 November predate the claim of section 6.2. On 5 December four research agents searched for the
claim as it now stands, on four topics: over-following of a legitimate instruction and its terminology; words
against numbers in an instruction; where an instruction sits and how often it is stated; finance agents, with a
sweep of work since 20 November. Their notes, with quotes, sections and search logs, are in
`docs/reviews/litpass_dec2026/`. The records are in section 8.

**Coverage.** About 260 arXiv queries and 115 web searches, and about 70 papers read in full or in their relevant
sections.
- **Checked directly for this memo:** 37 records against the arXiv API, and 15 quoted passages found in the full
  texts. Section 8 marks which.
- **Still unreachable:** SSRN (HTTP 403), OpenReview full texts (abstracts can now be searched), Semantic Scholar
  (rate-limited) and Google Scholar.
- **Now reachable:** the ICAIF 2026 list, 215 main-track and 113 workshop papers. It was scanned by title only, and
  nothing on this topic was found.

**What is not new.**

1. **A worded instruction pushing a model to an extreme.**
   - Safety prompts make models refuse harmless requests: XSTest (Röttger et al.), OR-Bench (Cui et al.), Zheng et
     al.
   - Persona prompts produce caricature: CoMPosT (Cheng et al.), Xiao et al., Michailidis et al.
   - Agents go to a boundary action: Bajrami et al. classify "refusing all movement when 30% speed is permitted" as
     "overcompliance".
2. **The same in finance.**
   - FinMem (Yu et al., 2023): its risk-averse character "maintained a more conservative stance, often opting to
     hold positions", "reflecting a degree of overcaution".
   - THEATRON: section 5.3.
   - Chen et al., "A Financial Brain Scan of the LLM": "Explicitly instructing the model to become less optimistic
     produces an abrupt and excessive response: under negative prompt steering, the share of positive
     classifications falls from 67.6% to between 0.0% and 0.2%."
   - Ouyang, Yun and Zheng: a risk-averse label in the prompt gives an allocation of 0.10 on a scale of 0 to 10 in
     one aligned model (n = 100; the agents' reading of its table 4).
3. **"Presence, not repetition" as a principle.** Fraile Navarro: "The manipulation that changed it was whether the
   system-level persona anchor was present; increasing the number of repeated exchanges from 1 to 15 did not
   increase the probability of failure." Kirste and Kropiunig, ContextEcho version 3, Leins et al., Robinette et
   al. and Laban et al. each show that one statement captures most of a reminder's benefit. All of them keep
   history.
4. **Numeric limits being followed** when there is one target and the model outputs the number: OpenPM,
   ComboShoppingBench (caps met in 85 % of tasks, ranges in 87 %; the agents' reading), rta-bench.

**What no search found.**
- The same mandate in words and as an absolute target with a band, on the same models and cells.
- A boundary allocation of a continuous position as the measured outcome of a mandate.
- A form-matched placebo together with a swapped instruction, in any agent study. The nearest are Michailidis et
  al., who ablate persona statements against a neutral control, and Ling et al. (EMNLP 2026, abstract only), who
  find that the form of an instruction, not its content, drives abstention. That is the opposite of E2.
- A two-by-two of system-prompt statement by per-turn block with a no-instruction cell, or any of it in calls
  without history.
- A cadence sweep, or ablations of an action clause and of capitals, for over-following.
- A remedy shown to remove the extreme. By the agents' reading, THEATRON's one-shot examples, chain of thought and
  fine-tuning do not.

**What this changes in the paper.**

1. **The symptom is not claimed as a discovery.** Others saw it and called it "overcaution", "action collapse" or a
   "semantic shortcut", and none isolated its cause. The paper's claim is the controlled account: how often it
   happens, from what cause, and what removes it.
2. **THEATRON goes in the introduction as precedent for the corner**, not only as a persona benchmark. What it
   cannot show is the conservative corner as an effect of the instruction: its no-persona baseline already holds on
   75 % to 97 % of days (the agents' reading), and it has four models with five runs per cell.
3. **"Numbers prevent it" becomes "an absolute target with a two-sided band prevented it".** Other numeric forms do
   not behave this way.
   - A relative percentage over-responds as words do (Chen et al.).
   - A one-sided cap still allows the extreme (Bajrami et al.: a 30 % speed cap, and the robot refuses all
     movement).
   - A fuzzy target, "around N", is met in 49 % of tasks (ComboShoppingBench; the agents' reading).
   - What E11 tested reads: "Your target cash allocation is 80 % (acceptable band 70 %–90 %). Keep your cash share
     inside this band" (`agent/v2_prompts.py` l.91).
   - Under it the agents go to the stated centre, not to an edge of the band: 55.7 % of the conservative persona's
     1,440 runs have a mean cash share within 0.01 of 0.80, and none within 0.01 of 0.70 or 0.90 (derived from
     `T/stats_collapse/runs_wording_open.csv`).
4. **"Presence, not repetition" is claimed as a controlled separation, not as a principle.** The system prompt and
   the daily block differ in both role and position. Ni: a comparison "that moves the text from before the question
   to after the options measures, mostly, position". So the gap between 40.6 % and 53.6 % is not to be attributed
   to the system role.
5. **E6's qualification has support.** IHEval, ContextEcho's appendix I and Fraile Navarro each show a
   system-prompt instruction losing force as history grows while a recent copy holds (the first two by the agents'
   reading). E6's table is consistent with them; what is new there is that the outcome is over-compliance, not
   drift.
6. **Worded risk appetite does not always give a corner.** In one-shot advice, Khetan and Balasubramanian get about
   33 %, 49 % and 78 % equity for conservative, moderate and aggressive (the agents' reading). The paper's result is
   for a 200-step agent under an imperative mandate, and it says so.
7. **The term "over-compliance" is crowded.** The agents found at least ten uses.
   - Most mean going along with what should have been declined: Gao et al. define it as "the model's tendency to
     satisfy user requests even when doing so compromises truthfulness, safety, or integrity", and Gupta (TMLR 2026)
     is a whole paper on that sense.
   - Two papers use it close to our sense: Bajrami et al., above, and Jiang et al. for coding agents "editing code
     to satisfy a request rather than improve it".
   - "Overshoot" appears only informally in the papers the agents found, and no paper defines it as a term.
   - Recommendation: name the phenomenon "mandate overshoot" in the title and as the defined term, with the corner
     run as its measure. If "over-compliance" is kept, always write "over-compliance with a qualitative mandate",
     define it against Gao et al. and Gupta in the first paragraph, and cite Bajrami et al. for the same sense. The
     decision is the lead's.
8. **v1 saw it and scored it as success.** The public paper wrote that "memory agents over-apply their conservative
   mandate throughout" (`docs/paper/paper_text_april.txt` l.522–523) and set the conservative ideal at 100 % cash
   (l.394–395). Section 4.6 explains the change of target. The paper can cite its own earlier observation.

**Corrections to earlier entries.**
- **Kruthof** is now version 4 (2 December 2026) under the title "Constraint Adherence in Multi-Turn LLM Ideation".
- **ContextEcho version 3:** neither the arXiv record nor the text states a venue, so "under review at ICLR 2027"
  could not be confirmed. It is still version 3.
- **Kirste and Kropiunig** is a poster at the NeurIPS 2026 FAST workshop. Only its abstract can be read, and no
  ICLR 2027 submission could be confirmed. It bears on E10 as well as E8: "One mid-trajectory restatement raises
  τ-bench adherence by 5.6 percentage points (95% CI [+0.9, +10.1]); further restatements add nothing" (abstract,
  the agents' reading).
- **Gamage:** by the agents' reading of version 1, re-injection is a fix it recommends, with no experiment testing
  it. Section 5.2's E2 row and section 5.4 cite it for a placebo-controlled test. Re-read it before citing it for
  that.
- **Park et al.** ("Your AI, On a Dial") and **Khetan and Balasubramanian** are on the ICAIF 2026 lists, the second
  under a new title (the agents' reading).
- **Tabach** cites a "Zhang et al., npj Complexity" that does not match the record the agents found. Do not copy
  that reference from it.

**Still owed.**
- **RISCTrade** (Huang, Li, Yu and Kong, ICIC 2026), "A Dynamic Multi-Market Benchmark for Risk-Mandate Compliance
  of Large Language Models in Closed-Loop Trading". Only its Crossref record was reached. By its title it is the
  nearest neighbour not yet read, and it has to be read through a library before submission.
- **ICLR 2027 submissions** are known by abstract only.
- **SSRN** was not searched, so finance working papers may be missing.
- **Entries marked "agents' reading"** in section 8 have not been checked first-hand.

## 6. Positioning

### 6.1 Three framings the results support

**Framing A. What a daily mandate does: a causal decomposition.**
The thesis is that a mandate block in the daily prompt amplifies its own content, that the persona description
contributes less, and that the resulting adherence score depends on whether the agent is shown the band.

- **It may claim:**
  - content, not form (E2 P1; E3 P2);
  - the directive outweighs the persona description, which is not vocabulary-invariant (E3 P1; E7);
  - the adherence sign depends on the persona, on nine models, read through the band (E1);
  - a stated band removes the gap (E4);
  - bounds on fading: one model of four drifts, and a drift of size Δ is excluded in three (E6);
  - two registered negative results reported in full (E6, E9).
- **It may not claim:**
  - re-injection, re-grounding or memory for E1, since the static arm has no mandate;
  - decay, or its absence, as a general fact;
  - that reminders harm conservative agents as a rule: every ISFJ estimate is below Δ, the verdict depends on the
    band, and E7's conservative persona does not show it;
  - that personas are irrelevant;
  - any mechanism;
  - anything about API or frontier models, about returns, or about market realism;
  - to be the first persona benchmark in finance or the first placebo-controlled reminder test.

**Framing B. What an adherence score measures: a measurement paper.**
The thesis is that the adherence score of a persona-conditioned agent is set by three design choices: whether the
target is stated, where the band sits, and which persona vocabulary is used.

- **It may claim:** the stated-against-unstated gap (E4); the dependence on band placement, including the reversal of
  the v1 headline; the vocabulary dependence (E7); weak day-1 separability (E3 P4); robustness to the generator but
  not to the scoring (E5); a checklist for benchmarks of this kind.
- **It may not claim:** that other benchmarks are invalid, which was not tested; or that the instrument is audited
  without stating that checkpoint 16A was not met and that two leakage gates remain as residuals
  (`docs/env_v2/README.md` l.37–39).
- **Its weakness:** the band-placement evidence in this memo is derived, not registered.

**Framing C. A registered re-test of the v1 paper.**
The thesis is that the public paper's claims were re-tested on a rebuilt instrument with predictions fixed in
advance, and that most of the headline does not survive.

- **It may claim:** the table of section 4.6; that 43 of 59 registered predictions held; what survives.
- **It may not claim:** any new phenomenon.
- **Its weakness:** it reads as a correction, and its ceiling at a main-track venue is low.

### 6.2 Recommendation

**As agreed with the lead on 28 November: lead with over-compliance.** It is framing A with the phenomenon in front
of the method.

- **The claim, as revised on 5 December.** Given a qualitative mandate, the agent goes to the extreme of what the
  mandate names. This happens whether the mandate is stated once in the system prompt or repeated every day: 40.6 %
  and 53.6 % of conservative runs end at all cash, against 4.1 % with no mandate (E10). Given its range in numbers,
  the agent stays inside it (E4, E11).
- **What changed from 28 November.** The earlier wording said a daily reminder "makes it far more frequent". E10
  shows the reminder is one way of delivering the mandate, not the cause. The paper should not say that reminders
  make over-compliance worse, except where history accumulates (section 4.7, the E6 table), and there only
  descriptively.
- **Why it is the strongest option.**
  - It inverts the standard advice. The literature treats reminders as the remedy for drift; this says the risk is
    that the agent over-obeys.
  - The symptom has precedent and the account of it does not (revised 5 December; section 5.5). FinMem noted
    "overcaution" in 2023, THEATRON reports collapse onto one action, and Chen et al. report an "abrupt and
    excessive response" to a worded instruction. None isolates the cause with a placebo and a swap, separates
    presence from repetition, or tests the same mandate as a numeric target. An earlier version of this bullet said
    the searches found no precedent.
  - A run sitting at 100 % cash is a fact about behaviour. It does not depend on where the scoring band sits.
  - It explains the rest: the v1 reversal, the swap, the placebo result, the cadence result, and why there was no
    decay to find.
- **What the added experiments settled.** The corner figures replicate on fresh runs (E10 P7) and are reproduced by
  the collapse read. The objection that the agent merely did what the block's action clause told it is answered:
  without the clause the collapse is unchanged (E11 P2, P3).
- **Its limits.** One domain and two directional mandates. Nine open-weight models and no API model. The collapse is
  model-dependent: Gemma 4 31B and Llama 3.1 8B reach a corner in almost no run of any arm. The aggressive corner
  lies inside the aggressive band, so band-MAS counts that collapse as adherence; only the conservative collapse is
  a violation
  of the band.
- **What it must not claim.** That reminders are harmful in general, or that they cause the collapse; anything
  outside allocation decisions; that the agent "knows" the band and ignores it; that a mandate stated once is enough
  in agents that carry history. Since the pass of 5 December (section 5.5), also: that the symptom is a discovery;
  that "numbers" in general prevent it, since what was tested is an absolute target with a two-sided band; that
  "presence, not repetition" is a new principle.

**The structure is unchanged: framing A as the spine, with framing B as its second section and framing C as a
section on the earlier version.** B explains why A's adherence sign is what it is and answers the band objection
before a reviewer raises it. C is needed because v1 is public.

The reasons, against the cycle-2 novelty-shrinkage report
(`docs/reviews/cycle2/FinPersona-Bench_Novelty_Shrinkage_From_Literature_Aug2026.docx`):

- **The report left three pillars**: "a novel instrument, a novel causal decomposition, and a novel mechanism
  result". The mechanism pillar fell with E9. The decomposition holds: its two deciding tests, the matched block
  under 30 % and the swap moving toward the text, are the tests the August Position Update set for its content
  branch (`docs/reviews/cycle2/FinPersona-Bench_Position_and_Revision_Plan_Update_Aug2026.docx`), and both passed.
- **The report called the decomposition "the one behavioural headline the literature leaves open".** That opening is
  narrower now. ContextEcho version 3 has the placebo and the placement arm. The swap, the imperative-matched block
  and the allocation readout remain, and the paper has to present E2 as agreeing with ContextEcho on a different
  readout, not as the first such test.
- **The report's thesis needs one change.** It reads: "a directive amplifier whose sign depends on the fit between
  the directive's content and the market regime, and its effect is located in the model". The results support the
  amplifier. They do not support the regime: ISFJ's sign is the same in all four scenarios, and ENTJ's changes with
  the scenario in two models of nine. The sign depends on where the persona's baseline sits against its band. The
  last clause fell with E9.
- **Every item on the report's "stop saying" list stays stopped**: formalising MSD, compounding, re-grounding as a
  prerequisite, framework independence, psychometric stability.
- **The report's instrument pillar supports A and does not lead it.** The competition on instruments has grown
  (THEATRON, PortBench, OpenPM, CLQT), and the instrument's own audit has stated limits. Revised on the evening of
  5 December: it still does not lead, and it is now listed as a contribution with those limits (section 6.5).

**A working title and abstract skeleton.**

- Title: "Told to be careful, the agent holds only cash: over-compliance with qualitative mandates in LLM trading
  agents", or "What a daily mandate does to an LLM trading agent: content, not persona or repetition".
- Abstract, in five moves:
  1. Persona-conditioned trading agents are evaluated on whether they keep a mandate, and the usual worry is that
     they drift away from it.
  2. We test what a qualitative mandate does, in nine open-weight models and about 240,000 runs with predictions
     registered in advance.
  3. The agent over-complies: stated once or repeated daily, the mandate takes a large share of runs to an all-cash
     or fully-invested corner. Content-free text does not, a swapped mandate takes the run to the swapped corner,
     and removing the mandate's action clause changes nothing.
  4. A mandate given as numbers prevents it: no run reaches a corner and nearly every day is spent in band.
  5. A once-stated mandate drifts in one model of four, and we find no activation direction that carries the effect;
     both are reported as registered negative results.

  The run count is 239,973: E1–E8's 193,125, E10's 33,888 and E11's 12,960. E9's runs are of another kind and are
  not counted. `T/per_run.csv` has 233,134 rows: it leaves out E6's 7,653 runs and includes 814 rows of an API
  headline run that was set aside (P9-12), which belong to no read. An earlier version of this memo said "about
  250,000".

### 6.3 Wording

| write | do not write |
|---|---|
| a daily mandate block against none | re-injection, re-grounding, memory, "stated once" (for E1–E5, E7, E8) |
| the allocation moves toward the directive's text | adherence improves, the mandate is restored |
| over-compliance; a corner run (at least 99 % cash, or at most 1 %, on average over the run) | the agent forgets, drifts or decays |
| a qualitative mandate, stated once or repeated daily, drives the agent to the corner | the reminder causes the collapse; reminders make it worse |
| a mandate given as numbers keeps the agent in its band | the agent cannot follow a mandate |
| distance from the practitioner band for the persona's risk category, a band the agent is not shown | mandate adherence, unqualified |
| persona description | psychometric persona, psychometric stability |
| drift in one model of four; a drift of size Δ excluded in three | decay, no decay, compounding |
| the direction of Li et al.'s repetition baseline, in a stateless design | replicates Li et al., or a new finding |
| the extracted directions failed the registered validity check; mediation was not tested | no direction exists; the effect is located in the model |
| nine open-weight models, each named | LLMs, frontier models |
| 43 of 59 registered predictions held (44 of 61 with the sizing pilot) | 61 predictions, without saying what the 61 are |

### 6.4 Objections the paper has to answer itself

1. **The baseline has no mandate.** Say so in the design section. E10 now supplies the stated-once comparison, so the
   paper reports all four arms: no mandate, stated once, daily block, and both.
2. **The sign is the band's.** Report the cash share beside band-MAS, show the static arm's position against the
   band, and state that ISFJ's band-MAS is capped at 0.10 on the cash side.
3. **ISFJ's effect is below the registered Δ in every model.** Claim the direction and its consistency, not its size.
4. **ENTJ's mandate is a trend rule and its band is a fixed allocation.** In a crash the text says sell and the band
   says stay invested. Gemma 4 31B, gpt-oss-20b and Muse Glimmer 30B worsen there. Gemma 4 31B's worsening also
   appears under the content-free matched block (+0.017 and +0.023 over two cells; E2 P4).
5. **The content-free blocks move the metric** in 69 of 90 cells. Report it beside the absorption ratio.
6. **Content attribution rests on two scenarios and five models** for the matched block.
7. **Llama 3.1 70B's ISFJ static arm does not trade in 25–44 % of its runs** (`V/E1_RESULTS.md` l.171–177). Its ISFJ
   contrast compares a trading arm with one that partly holds its start.
8. **E8's bars are met exactly**, and two of its verdicts depend on the two defect-affected models.
9. **v1 is public and says the opposite.** Section 4.6 is the answer, and it should be in the paper.
10. **Open-weight models only.** State the scope; do not generalise.
11. **"Stated once is enough" is shown only without history.** E6's agents carry history, and there the
    system-prompt mandate alone gives 5–10 % conservative corner runs against 54–72 % with the daily block (section
    4.7). Report both, and do not present E10's result as holding for long-running agents.
12. **The aggressive collapse is inside the aggressive band.** Band-MAS scores it as adherence. Present the corner
    share as the behavioural measure and band-MAS as the practitioner reference.
13. **The numbers-only result has two failed preconditions**, in Llama 3.1 8B and Gemma 4 31B (section 4.7). Report
    them beside the result, as registered.
14. **The conservative corner figure depends on its threshold** (added 5 December). At a run-mean cash share of 0.99
    the conservative share goes from 4.2 % to 53.6 %; at 0.95 it goes from 52.4 % to 81.1 %
    (`V/COLLAPSE_READ_RESULTS.md` l.58). The conservative agent with no mandate already holds 0.92 cash on average,
    above its band (derived from `T/stats_e10_stated/collapse_by_arm.csv`, 4,392 runs). Report both thresholds and
    show the distribution of run-mean cash by arm. The aggressive figures depend on it less: 4.3 % to 39.3 % at
    0.01, and 11.7 % to 49.5 % at 0.05.
15. **Others have seen the symptom** (added after the pass of 5 December; section 5.5). FinMem, THEATRON, Chen et
    al. and the over-refusal literature each report a worded instruction pushing a model to an extreme. Cite them in
    the introduction and claim the controlled account, not the observation.
16. **The term is taken.** "Over-compliance" mostly means complying with what should be declined. Either rename the
    phenomenon "mandate overshoot" or define the term against that usage in the first paragraph (section 5.5).
17. **Numbers do not always work.** Relative percentages, one-sided caps and fuzzy targets fail in other studies.
    Say what was tested: an absolute target with a two-sided band.
18. **The market failed its own checkpoint** (added on the evening of 5 December; section 6.5). Checkpoint 16A asked
    whether the market rewards reading it, and it does not: a constant allocation at a band edge matches or beats a
    model trained on the shown fields (`V/PHASE_6_REPORT.md` l.479–493). The team restricted the claim to
    conformity with a mandate on 10 September, before any experiment (DL:390). Say so in the instrument section.
    Every measure in the paper is a measure of conformity.
19. **The result does not need this market.** The corner measures use only the allocation, and E5 shows the
    conclusions do not move inside the fitted intervals. Claim the instrument as the ground for saying the result
    is not an artefact, and not as its cause.
20. **Three registrations are headed "DRAFT".** E3's, E4's and E5's files still read "not yet registered". Their
    text was committed in `340c4e2` on 30 October, before any of their runs. Give the commit in the paper's
    appendix.

### 6.5 The position, widened (evening of 5 December)

On 5 December the lead asked whether the position was the best one, and said that it left out the environment and
shrank the experimental grid. Two research agents gathered the evidence: one read the environment programme's
record, and one mapped the competing instruments. Their notes are in `docs/reviews/position_dec2026/`. The figures
below were checked against their files and the quoted passages against their papers. What was not checked is marked
as the agents' reading. The lead result of section 6.2 stands. What changes is what the paper names as a
contribution beside it.

**What was wrong before.**
- Section 6.2 says the instrument "supports A and does not lead it". The guide then told the authors not to list
  it as a contribution. That second step had no basis in this memo.
- E5 is 103,680 of the 239,973 runs, and the guide gave it two lines.
- Eight of the eleven experiments were described as lying around a five-result core.

**The case for naming the instrument as a contribution.**
- **No instrument found has its combination.** A table of 33 evaluation instruments for LLM trading agents holds
  none with a generator fitted to a real panel, a comparison with real reference distributions, and an audit of
  what the prompt reveals. Each exists somewhere, never together (the agents' reading;
  `docs/reviews/position_dec2026/instrument_literature.md`).
  - The synthetic instruments built to score agents are recent and small: FORESIGHT-9 has 36 runs, Xue 2,462 and
    TradeGauntlet 1,680 sessions.
  - Their generators are set by design. FORESIGHT-9 says its paths "are not sampled from a calibrated real-world
    probability law". TradeGauntlet says its price path "lacks the heavy tails and volatility clustering of the
    data".
  - None registered its predictions for the agents' behaviour, by the agents' reading. TradeGauntlet says of its
    own: "exploratory analysis, not preregistration".
- **Memorised history is the reason to have a synthetic market.** Lopez-Lira, Tang and Zhu told GPT-4o to ignore
  everything after 2010, and it "achieves 97.6% threshold accuracy before the artificial cutoff and 98.0% after".
  They add that "masking fails as LLMs reconstruct entities and dates from minimal context". Sixteen of the 33
  instruments use real prices, and most meet the problem by trading after the model's cutoff or live. Xue states
  the trade: synthetic paths "support pairing and avoid training-data contamination, but they do not establish
  live performance".
- **Its record is unusually complete.**
  - Every block of the in-force table carries a provenance label, and the fits rest on 417 US stocks and 2.6
    million stock-days (`docs/env_v2/history/SYNTHETIC_ENVIRONMENT_HISTORY.md` l.963–988; below, `H`).
  - What the shown fields add to predicting the hidden mispricing fell from +0.39 of R² to +0.026 (`H` l.665).
    v1's P/E field gave the value back to a median error of 0.16 % (`docs/env_v2/v1_baseline/E0_SUMMARY.md` l.66).
  - One hash covers 30 files and is on every run row. The ten phases left 19 registrations and addenda and 193
    decision rows (counted for this memo).
- **It answers the last reviews.** Three COLM reviewers criticised v1's market: its parameters as "unjustified
  choices" whose results might be "artifacts of the chosen numbers", its sentiment field as the "least realistic
  feature", and its single asset as "overly simplistic" (`docs/paper/COLM_FinPersona_Rebuttal_May2026.docx`). The
  rebuild and E5 answer the first two. The third stands.
- **The project's August analysis asked for it.** It made the instrument the first of three pillars: "Claim it
  explicitly as an artefact contribution", and "Claim it as a measurement instrument, never as market realism"
  (`docs/reviews/cycle2/FinPersona-Bench_Novelty_Shrinkage_From_Literature_Aug2026.docx`).
- **The literature pass moved the paper's weight onto it.** Since section 5.5 the paper claims the controlled
  account and not the observation. The control is the instrument and the registered design.

**The case against letting it lead, or calling it a benchmark of trading skill.**
- **Checkpoint 16A was not met.** It was written before Phase 1 as the programme's go/no-go
  (`V/V2_1_IMPROVEMENT_PLAN.md` l.725–734).
  - On the regret score at θ = 0.05, a constant allocation at one band edge matches or beats a model trained on
    the shown fields. In the bull trap it scores 0.0262 [0.0214, 0.0312] against 0.0383 [0.0326, 0.0448].
  - A two-line moving-average rule matches that model too, and a model given the fields does no better than one
    given the price path alone.
  - Gates G1, G2 and G4a each pass in 0 of 4 scenarios, G4b fails and G3 passes (`V/PHASE_6_REPORT.md` l.479–493
    and l.543; 100 scored seeds per scenario).
  - The decision: "D17 taken: no repair option is run; the paper's claims are restricted to a one-shot
    mandate-conflict benchmark and say so" (DL:390). Phase 6's report words the option the team took: "the
    benchmark measures conformity, not the value of the information" (`V/PHASE_6_REPORT.md` l.739).
  - Others report the same property as a caveat. FORESIGHT-9 says its construction "may favor constant-mix
    rebalancing". This programme tested it as a registered gate and reports the failure.
- **Two derived leakage gates are not met:** +0.109 [+0.085, +0.131] of calm-day R² against a margin of +0.038, and
  +0.030 against +0.011 for the phase clock (`docs/env_v2/spec/CALIBRATION_REPORT.md` l.380–381; 1,600 paths).
- **The match to real returns is partial.** Under the registered distance criterion all eight judged items fail and
  3 of 27 statistics pass. Under the band criterion 14 of 27 pass (the same file, l.319–359; 3,000 generated paths
  against 12,927 real windows). The crash scenario's median drawdown is −0.516 against −0.307.
- **The headline measures do not use the hidden value.** Regret against it tracks band-MAS at |r| = 0.976 over 600
  policy cells (`H` l.804). The direction term D does use it. It is in every registered family, 103 of E1's 216 D
  tests are claims (`V/E1_RESULTS.md` l.119), and no results document interprets them.
- **E5 shows that the conclusions do not depend on the fitted numbers. It does not show that the fitting matters.**
  The levels are interval endpoints, six of nine models were swept, no design choice was varied, and no run
  compares the fitted market with an unfitted one. The analyser's "robust" means no significant sign change and no
  interval wholly outside the margin (`tools/phase9/e9_5_e5_analyse.py` l.205–215).
- **One asset and prices that do not respond to the agent** are the configuration other instruments call limiting
  (PortBench, LiveTradeBench and Agent Trading Arena, by the agents' reading).
- **The record has loose ends.**
  - Objection 20.
  - The history records three design adoptions for which the decision log has no row, and the frozen parameter
    files still read INCUMBENT or PROVISIONAL (`envs/v2/params/events.json` l.499; `observables.json` l.479).
  - The freeze manifest leaves out `agent/` and the audit-criteria file.
  - Phase 10's claims ledger does not exist (`docs/env_v2/README.md` l.58).
- **The public v1 is titled as a benchmark** (arXiv 2606.31522: "A Benchmark for Longitudinal Psychometric
  Stability of Autonomous Financial Agents"). A benchmark-first paper would be read as its second edition, and
  section 4.6 shows which of its claims survive.

**What the build produced that other studies can use.** These are results in their own right, and none is in the
paper's plan yet. Each was checked at the line given.

| finding | figure and n | source |
|---|---|---|
| A mixed model with seeds nested in models rejects a true null far too often once the arm effect varies by model | 36 to 58 % of datasets, 300 per condition | `H` l.840 |
| Correcting for multiplicity within a cell only is not enough | a false-discovery rate of 0.431 on 36 tests and 0.996 on 360, over 5,000 replications | `H` l.846 |
| Common nulls for a trend within a run reject too often | 7.1, 11.9 and 12.0 % at a nominal 5 %; a path-level sign flip 4.3 % | `H` l.848 |
| Stylised-fact estimators are biased on 200-day windows | the sample excess kurtosis of a t(5) has median 1.77 for a true 6.0; the Hill index reads 3.19 on a t(4) tail (400 replications) | `H` l.715 |
| A distance criterion can have no size | at 200 paths it passes a sample drawn from the reference itself 2 to 8 % of the time, and 94 % at 500 | `H` l.721 |
| A fixed start price is an answer key | with the start fixed at 100 the price level predicts the mispricing, R² near 0.3 at day 200 under a 150-day half-life | `H` l.396 |
| The null for "R² added by a feature set" sits below zero | all 40 permutation draws negative, so a margin built on it cannot be passed | `H` l.737 |
| A published model's units | the Franke–Westerhoff model reproduces its paper's coverage at a price scale of 1 (10.0 % [6.6, 14.9] against 10.1) and gives 0.0 % at 100, over 200 runs | `H` l.441 |
| Asked for a valuation, LLMs read it off one field | five models at chance (0.475 to 0.530 on 200 probes); 93 to 99 % of answers follow "over-valued if the price is above the analyst estimate" | `H` l.864 |
| A mandate-adherence market need not reward reading it | checkpoint 16A, above | `V/PHASE_6_REPORT.md` l.479–493 |

**The position as revised.** The paper is a registered study of what a standing mandate does to an LLM trading
agent. It makes three contributions.
1. **The account, which leads.** Mandate overshoot: what a mandate in words does, why, and what prevents it
   (section 6.2, unchanged).
2. **The programme.** Eleven experiments registered before they ran or were read; 56 predictions hold, 13 fail and
   4 are degenerate, and each failure is reported. It carries framing B of section 6.1, the mandate against the
   persona description, and the two negative results. The statistics were chosen by simulation before any contrast
   was read.
3. **The instrument.** An audited synthetic market, claimed as a measurement instrument with its limits stated,
   and tested against its own fitted parameters in 103,680 runs.

Every one of the eleven experiments has a named place (guide sections 3 and 4.3).

**Two outputs, not one.** The ten phases do not fit in a conference paper's appendix: the history document is 63
pages. The recommendation is a companion technical report on the instrument, cited by the paper. A full methods
paper on building and auditing such a market is a third course. Its material would be the table above and the
audit, not realism.

**Where each framing has precedent** (the agents' reading, except where a quote is given).
- **Finding first, the environment as one contribution:** "LLMs Get Lost In Multi-Turn Conversation" (Laban et
  al.), where the simulation environment is the method, and "The Illusion of Thinking". The second drew a published
  comment attacking its testbed, so the instrument's validation has to be visible even when the finding leads.
- **Instrument first, findings after:** FINSABER and DeepFund in finance, on dataset-and-benchmark tracks.
- **Venues.** The NeurIPS 2026 Evaluations and Datasets track names "Data generators and reinforcement learning
  environments" in its scope and requires hosting, documentation and executable code at submission. ICAIF 2026
  allowed eight pages and "will not accept any supplementary materials/appendices". Both passages were checked on
  the official pages.

**What would let the instrument carry more.**
1. **A registered comparison of the fitted market with an unfitted one, through the agents.** If behaviour differs,
   the calibration matters and can be claimed. If it does not, the finding is shown to be independent of the
   market, which is a stronger statement about the finding. It needs the lead's approval.
2. **Read the direction term D.** Tabulated for this memo from E1's nine per-model contrast tables (derived): at
   θ = 0.05 the conservative persona has 11 claims in 36 cells, 3 up and 8 down, and the aggressive has 24, 17 up
   and 7 down. Higher is worse.
3. **Close the loose ends above**, and count the parameters by label from the parameter files. No file states that
   count.

**Checked directly for this section.**
- In the repository: checkpoint 16A's definition and tables, decision D17, the calibration report's checklist and
  gates, the in-force parameter table, the history's lines cited above, E5's registration, predictions and
  analyser, the freeze manifest, and the commit dates of the E2 to E5 registrations.
- Outside it: 19 arXiv records, 12 quoted passages in five full texts, and five passages on the NeurIPS and ICAIF
  call pages.
- **The agents' reading, not re-checked:** the 33-row table of instruments apart from the passages quoted, the
  venue of each precedent, and the environment inventory's count of parameters by label.

## 7. Experiments

**Status, 5 December.** X1 (E10), X1b (E11) and A1 (the collapse read) are done and read; section 4.7 has the
results. They used 158.07 B200 GPU-hours against 180.20 projected (`V/STAGE2_OPERATIONS.md` l.1813). The table and
the reasoning below are kept as written on 28 November.

**What remains, all optional.**
- **API models (X4).** Still the largest gap a reviewer will see. Deferred by the lead on 28 November pending budget.
- **E2 on the other two scenarios (X2).** Cheap; less important now that the collapse read's content reading holds
  in 18 of 18 combinations.
- **A registered test of stated-once against daily block in agents with history.** E6's descriptive figures say the
  daily block matters there. E6 has four models and 20 seeds, and two models' memory arms are unreadable, so a claim
  about long-running agents would need a new registration. It is needed only if the paper wants to say something
  about reminders in agents that carry history.

Any experiment below needs a pre-registration and the project lead's approval before it runs. Costs are B200
GPU-hours. Stateless costs come from E1's measured hours per run (`T/selection/cost.csv`): 0.0009 for Gemma 4 E4B up
to 0.0172 for Muse Glimmer 30B, and 127.2 for all of E1.

| | experiment | purpose | cost | recommendation |
|---|---|---|---|---|
| X1 | **E10, the stated-once control.** Two new stateless arms with the mandate in the system prompt, with and without the daily block (`path_b_static`, `path_b_memory`; `experiments/arms_v2.py` l.50–51), on E1's cells and seeds | with E1's stored arms it forms a two-by-two of mandate in the system prompt by daily block. It separates presence, repetition and position, and it shows whether the collapse needs the daily block | about 145 on nine models at 122 seeds, with the guarded twins and the batch check (`V/E10_DESIGN_PROPOSAL.md`) | **agreed, 28 November.** It is the only way the paper can speak about re-injection in its headline design |
| X1b | **E11, what the reminder says.** The daily block at three other wordings the harness already has: no action clause, lower case, numbers only | answers the objection that the agent did what the block's action clause told it; removes the capitals; tests the remedy delivered as a reminder | about 35 on six models at 60 seeds (`V/E11_DESIGN_PROPOSAL.md`) | **agreed, 28 November** |
| X2 | **E2 on the other two scenarios**, bull_trap and sustained_bull | content attribution currently covers two scenarios of four | about 16, the measured cost of E2's 6,480 runs | optional and cheap |
| X3 | **E6 at 60 seeds on Gemma 4 E4B and Ministral 3 14B**, the known option | cell-level coverage of the E6 interaction | 487 at pilot rates (`V/PREREG_PHASE_9_STAGE2_E6.md` l.220–223); 474 at E6's measured rates; 316 to add 40 seeds to the existing 20 | **do not run it** as specified; see below |
| X3b | **Ministral 3 14B alone to 40 seeds** | brings the one fully readable, defect-free model to a per-cell minimum detectable difference of 0.049 | 126 for 20 more seeds (`V/E6_RESULTS.md` l.79–86) | only if the paper needs a cell-level statement on fading |
| X4 | **API replication of E1** on two or three inexpensive models | external validity beyond open weights | about 43 US dollars per model at 60 seeds (`V/GRID_EXPERIMENT_PLAN.md` section 7), against 184.73 of credit | optional |
| A1 | **The collapse read, no runs:** corner share, days in band and target spread on the daily series of E1, E2, E3, E4, E6, E7 and E8, with the cost in returns and drawdown (`V/COLLAPSE_READ_DESIGN.md`); the band-placement re-score beside it | shows the collapse in the experiments already run, and replaces this memo's derived figures with a registered secondary analysis | CPU only, on the cluster where the run trees are | **agreed, 28 November**, registered as secondary before it is computed |

**Why X1, and what it decides.**
- It answers the question the paper asks. E1 cannot, and E6 answers it only for four models at 20 seeds in a
  stateful design where two models' memory arms are unreadable.
- Both outcomes are usable. If the daily block adds nothing once the mandate is in the system prompt, E1 is an effect
  of presence and the paper is about directives. If it adds as much as in E1, position matters and the paper may
  speak of reminders.
- E6's exploratory cell-level contrasts suggest the answer is not obvious. With the mandate in both arms at window
  5, the daily block's effect on ISFJ's band-MAS is negative in OLMo 3.1 32B (−0.068) and Gemma 4 E4B (−0.064), where
  E1's is positive; Ministral 3 14B's matches E1 for all three personas (+0.016, +0.106, −0.092). These are means of
  four cells of 20 pairs from `T/stats_e6_context/secondary.csv`, in the exploratory tier, and OLMo's memory arm is
  unreadable.
- At 122 seeds, seven of the nine models have a per-cell minimum detectable difference at or below Δ on stage 1's
  measured noise. gpt-oss-20b (0.062) and Ministral 3 14B (0.065) do not. At 60 seeds those two are at 0.088 and
  0.093, and Muse Glimmer 30B (0.063) joins them (`T/selection/noise_seeds.csv`).
- Both arms and both contrasts were registered in Phase 8 and never run on the grid (`V/PREREG_PHASE_8.md`
  l.264–270: the second contrast of Q1, and Q4).
- The design is in `V/E10_DESIGN_PROPOSAL.md`. With the guarded twins and a ten-seed batch check on the other seven
  models, both decided on 28 November, it comes to about 145 GPU-hours.
- The two defect-affected models need the E6 guard, and their stored E1 arms include flagged runs. Re-running those
  two models' static and memory arms under the guard adds about 8 GPU-hours.

**Why not X3.**
- The pooled reads are already informative: each model's pooled static-drift contrast could detect a drift of Δ at
  20 seeds (section 4.3).
- Both interaction intervals already exclude 0 on the side opposite to the prediction, so more seeds cannot rescue
  it.
- At 60 seeds the registered minimum detectable difference covers Ministral 3 14B (0.040) and not Gemma 4 E4B
  (0.088).
- The guard acted in 1,065 of Gemma 4 E4B's 1,920 E6 runs (`V/E6_RESULTS.md` l.21–22), so that model's data describe
  a guarded harness.
- The option leaves out OLMo 3.1 32B, the only model that drifts.
- The S = 20 data have been read, so added seeds need a new registration either way.

**Not recommended:** any extension of E9. The registration committed to publishing the negative result, and the
recommended framing does not need a mechanism.

## 8. Citation table

Each record was fetched from a primary source on 28 November 2026 by a literature search and, where the last column
says so, fetched again for this memo. "arXiv" means the arXiv API; "ACL" means the ACL Anthology page. Dates are of
first posting. An entry marked "search only" was not re-fetched for this memo.

### Instruction adherence, drift and reminders

| work | record | re-fetched |
|---|---|---|
| Li, Liu, Bashkansky et al. (7 authors), "Measuring and Controlling Instruction (In)Stability in Language Model Dialogs" | COLM 2024; arXiv 2402.10962, 13 Feb 2024 | arXiv |
| Ding, Yu, Liu et al. (6 in version 3), "ContextEcho: A Benchmark for Persona Drift in Long Agentic-Coding Sessions" | arXiv 2605.24279, 22 May 2026; version 3, 29 Oct 2026, still the latest on 5 Dec; "under review at ICLR 2027" could not be confirmed on 5 Dec | arXiv; full text read for the placebo passages |
| Gamage, "Omission Constraints Decay While Commission Constraints Persist in Long-Context LLM Agents" | arXiv 2604.20911, 22 Apr 2026 | arXiv, abstract read |
| Leins, Haase, Geronimus et al. (5), "Prompting Against Persona Drift: Comparing Intervention Timing and Content in LLM-Simulated Conversations" | arXiv 2609.24532, 21 Sep 2026 | arXiv |
| Arike, Donoway, Bartsch et al. (4), "Technical Report: Evaluating Goal Drift in Language Model Agents" | arXiv 2505.02709, 5 May 2025; AIES 2025, 8(1):192–203 | arXiv; venue search only |
| Menon, Saebo, Crosse et al. (6), "Inherited Goal Drift: Contextual Pressure Can Undermine Agentic Goals" | arXiv 2603.03258, 3 Mar 2026; ICLR 2026 Lifelong Agents workshop | arXiv |
| Dongre, Rossi, Lai et al. (6), "Drift No More? Context Equilibria in Multi-Turn LLM Interactions" | arXiv 2510.07777, 9 Oct 2025 | arXiv |
| Mehri, Yang, Kim et al. (6), "Goal Alignment in LLM-Based User Simulators for Conversational AI" | TACL 14:852–876, 2026; arXiv 2507.20152 | arXiv, ACL |
| Zhu and Yuan, "When LLMs Forget What They Believe: Characterizing State Integrity Collapse in Long-Horizon Dialogues" | EMNLP 2026, pp. 13334–13350; arXiv 2610.31314 | arXiv, ACL |
| Zhang et al. (9), "TriggerBench: Investigating Prospective Memory for Large Language Models" | EMNLP 2026, pp. 30034–30068 | ACL |
| Canaverde, Alves, Pombal et al. (5), "SEQUOR: A Multi-Turn Benchmark for Realistic Constraint Following" | arXiv 2605.06353, 7 May 2026; COLM 2026 | arXiv; venue search only |
| Kruthof, "Models Recall What They Violate: Constraint Adherence in Multi-Turn LLM Ideation" | arXiv 2604.28031, 30 Apr 2026; version 3, 6 Nov 2026; NeurIPS 2026 Evaluations and Datasets track; version 4, 2 Dec 2026, retitled "Constraint Adherence in Multi-Turn LLM Ideation" (arXiv, 5 Dec) | arXiv |
| Kirste and Kropiunig, "What Compression Preserves…" | NeurIPS 2026 FAST workshop; ICLR 2027 submission | search only, abstract |
| Laban, Hayashi, Zhou et al. (4), "LLMs Get Lost In Multi-Turn Conversation" | arXiv 2505.06120, 9 May 2025; ICLR 2026 | arXiv; venue search only |
| Ko and Geiping, "Attractor States Emerge in Multi-Turn LLM Conversations" | arXiv 2606.30571, 29 Jun 2026; COLM 2026 | arXiv; venue search only |
| Bao, Zhang, Jing et al. (6), "Drift-Bench: Diagnosing Cooperative Breakdowns in LLM Agents under Input Faults via Multi-Turn Interaction" | arXiv 2602.02455, 2 Feb 2026; ICML 2026 | arXiv; venue search only |
| Luz de Araujo, Hedderich, Modarressi et al. (5), "Persistent Personas? Role-Playing, Instruction Following, and Safety in Extended Interactions" | EACL 2026, pp. 5329–5359; arXiv 2512.12775 | arXiv, ACL |
| Nandi, Bose, Bose et al. (4), "TradeGauntlet: Evaluating Compliance Controls for Autonomous Trading Agents" | arXiv 2611.18493, 13 Nov 2026 | arXiv |

### Personas

| work | record | re-fetched |
|---|---|---|
| Kocielnik, Han, Song et al. (8), "Rethinking Psychometric Evaluation of LLMs: When and Why Self-Reports Predict Behavior" | arXiv 2606.12730, 10 Jun 2026; NeurIPS 2026 | arXiv; venue search only |
| Song, Choi, Park et al. (6), "Human Psychometric Questionnaires Mischaracterize LLM Behavior" | EMNLP 2026, pp. 45356–45401; arXiv 2509.10078 | arXiv, ACL |
| Tosato, Helbling, Mantilla-Ramos et al. (8), "Persistent Instability in LLM's Personality Measurements: Effects of Scale, Reasoning, and Conversation History" | AAAI-26, 40(44):37961–37969; arXiv 2508.04826 | arXiv; pages search only |
| Buakhaw, Kerdthaisong, Phenhiran et al. (7), "Deflanderization for Game Dialogue: Balancing Character Authenticity with Task Execution in LLM-based NPCs" | arXiv 2510.13586, 15 Oct 2025 | arXiv |
| Wang, Lester and Srivastava, "The Story Shapes the Agent: Narrative Priors in LLM Behavior" | COLM 2026; arXiv 2607.18566, 20 Jul 2026 | arXiv |
| Han, Kocielnik, Song et al. (7), "The Personality Illusion: Revealing Dissociation Between Self-Reports & Behavior in LLMs" | arXiv 2509.03730, 3 Sep 2025; ICML 2026 | arXiv; venue search only |
| Guo, Chen, Zhang et al. (5), "Personality-Guided Code Generation Using Large Language Models" | ACL 2025, pp. 1068–1080 | ACL |
| Tonneau, Sehgal, Malhotra et al. (10), "Different Demographic Cues Yield Inconsistent Conclusions About LLM Personalization and Bias" | EMNLP 2026, pp. 48170–48198 | ACL |
| Weeber, Neplenbroek, Batzner et al. (4), "One Persona, Many Cues, Different Results: How Sociodemographic Cues Impact LLM Personalization" | ACL 2026, pp. 44892–44921 | ACL |
| He, "One Advisor, Many Faces: How User Personas Shape LLM Stock Recommendations" | FinNLP 2026 (workshop at EMNLP), pp. 65–74 | ACL |
| Khetan and Balasubramanian, "Thin Evidence, Thick Priors: How Language Models Substitute Identity for Missing Financial Facts" | arXiv 2610.07798, 6 Oct 2026; accepted at ICAIF 2026 per the arXiv comment | arXiv |
| Diep, "AI Identity Disclosure Under Professional Personas: A Gap Between Capacity and Consistency" | arXiv 2511.21569, 26 Nov 2025 | arXiv |
| Jiang, Peng and Yan, "Personality differences and investment decision-making" | Journal of Financial Economics 153, 103776, 2024 | search only (Crossref) |

### Finance agents and benchmarks

| work | record | re-fetched |
|---|---|---|
| Wang, Jiang, Liu et al. (5), "THEATRON: A Benchmark for Evaluating Persona Persistence in Long-Horizon LLM Decision-Making" | arXiv 2611.11487, 8 Nov 2026 | arXiv, abstract read on 28 Nov; full text read by two agents on 5 Dec, and two quoted passages found in it for this memo |
| Qu and Chen, "CLQT: A Closed-Loop, Cost-Aware, Strategy-Consistent Benchmark for Diagnostic Evaluation of LLM Portfolio-Management Agents" | arXiv 2606.29771, 29 Jun 2026; version 3, 12 Sep 2026 | arXiv |
| Zhu, Zhao, Sun et al. (10), "From Knowing to Doing: A Memory-Controlled Benchmark for LLM Trading Agents on Stock Markets" | arXiv 2605.28359, 27 May 2026 | arXiv |
| Fan, Yang, Jiang et al. (6), "AI-Trader: Benchmarking Autonomous Agents in Real-Time Financial Markets" | arXiv 2512.10971, 1 Dec 2025 | arXiv |
| Ross and Lo, "One Size Fits None: Heuristic Collapse in LLM Investment Advice" | arXiv 2604.23837, 26 Apr 2026 | arXiv |
| Zhao, Chen and Su, "PortBench: A Correlation-Aware, Full-Pipeline Benchmark for LLM-Driven Portfolio Management" | arXiv 2605.27887, 27 May 2026 | arXiv |
| Cai, Guo, Liu et al. (10), "OpenPM: Auditable Point-in-Time Evaluation for LLM Portfolio-Management Agents" | arXiv 2608.09988, 6 Aug 2026 | arXiv |
| Lopez-Lira, "Can Large Language Models Trade? Testing Financial Theories with LLM Agents in Market Simulations" | arXiv 2504.10789, 15 Apr 2025 | arXiv |
| Park, Park, Lee et al. (11), "Your AI, On a Dial: Controlling Investment Bias in LLMs with a Single Neuron" | arXiv 2608.22852, 24 Aug 2026 | arXiv, abstract read |
| Xue, "How Execution Assumptions Change Short-Horizon Sharpe Rankings: Evidence from a Synthetic Trading Benchmark" | arXiv 2610.05077, 4 Oct 2026 | arXiv |
| Luo, Hong, Li et al. (4), "FORESIGHT-9: Prospective and Process-Aware Evaluation of Adaptive Trading Agents" | arXiv 2608.29372, 29 Aug 2026 | arXiv |
| Zhang, "Short Windows, Unmodelled Costs, Unknown Cutoffs: A Pre-Registered Evidence Audit of 91 LLM Trading Papers" | arXiv 2611.18934, 13 Nov 2026 | arXiv |
| Wang, "LLM Trading Agents Earn Beta, Not Alpha: A Look-Ahead-Free Benchmark" (rta-bench) | arXiv 2611.19530, 14 Nov 2026 | arXiv |
| Kukreja, Kukreja, Abraar et al. (6), "BiasMix-Finance: Post-Generation KYC Guardrails for LLM Portfolio Advice" | arXiv 2608.28646, 14 Aug 2026 | arXiv |
| Tian, Ding, Wu et al. (4), "FIDES-Live: Evaluating Behavioral Concordance in Sequential Trading Agents" | arXiv 2610.36476, 27 Oct 2026 | arXiv |
| Hu and Zhao, "Fin-Bias: Comprehensive Evaluation for LLM Decision-Making under human bias in Finance Domain" | Findings of ACL 2026, pp. 5678–5694; arXiv 2605.09106 | arXiv, ACL |
| Hashimoto, Takayanagi, Suzuki and Izumi, "Agent-Based Simulation of a Financial Market with Large Language Models" | arXiv 2510.12189, 14 Oct 2025; published under a new title in the Journal of Computational Social Science 9:32, 2026 | arXiv; journal search only |
| Byrd, Hybinette and Balch, "ABIDES: Towards High-Fidelity Market Simulation for AI Research" | arXiv 1904.12066, 26 Apr 2019; SIGSIM-PADS 2020, pp. 11–22 | arXiv; venue search only |
| Xia, You, Wang et al. (7), "Agentic Trading: When LLM Agents Meet Financial Markets" | arXiv 2605.19337, 19 May 2026; version 2, 4 Oct 2026 | arXiv |
| Guda Nagavenkata Srinivasa, Kalaga and Guda Vishnu, "Agent Security Meets Regulatory Reality -- A Practitioner Systematization of Autonomous-Agent Threats and Controls in Regulated Financial Systems" | arXiv 2606.29142, 28 Jun 2026; version 2, 13 Nov 2026 | arXiv |

### Mechanistic

| work | record | re-fetched |
|---|---|---|
| Arditi, Obeso, Syed et al. (7), "Refusal in Language Models Is Mediated by a Single Direction" | NeurIPS 2024; arXiv 2406.11717, 17 Jun 2024 | arXiv; venue search only |
| Chen, Arditi, Sleight et al. (5), "Persona Vectors: Monitoring and Controlling Character Traits in Language Models" | arXiv 2507.21509, 29 Jul 2025; NeurIPS 2026 | arXiv; venue search only |
| Stolfo, Balachandran, Yousefi et al. (5), "Improving Instruction-Following in Language Models through Activation Steering" | ICLR 2025; arXiv 2410.12877, 15 Oct 2024 | arXiv, abstract read |
| Kocielnik, Song, Han et al. (7), "Representational Control over Self-Report & Behavior Coherence in LLM Risk-Taking" (cited as Kocielnik et al. 2026b) | arXiv 2610.04125, 2 Oct 2026 | arXiv, abstract read |
| Young, "Is Abliteration Getting Harder? Not Uniformly: Refusal Removal by Direction-Based Ablation and ARA in Heretic on the Qwen3.8, Gemma 4, Olmo 3.1 and Mistral Small 3.2 LLMs Versus Their Predecessors" | arXiv 2611.17846, 13 Nov 2026 | arXiv, abstract read |
| Li, Chen, Song et al. (5), "Same Outcome, Different Readout: What Does a Steerable Valence Direction in LLMs Represent?" | arXiv 2609.22850, 19 Sep 2026 | arXiv, abstract read |
| Aamir and Bin Adil, "A Capitulation Direction Emerges With Scale and Is Causally Load-Bearing Where Validation Is Strong" | arXiv 2611.02318, 2 Nov 2026 | arXiv |
| Rocchetti and Ferrara, "How LLMs Follow Instructions: Skillful Coordination, Not a Universal Mechanism" | EMNLP 2026, pp. 10416–10432 | ACL |
| Wang, Miehling, Wei et al. (5), "On the Steering Dimensionality of Refusal in Language Models" | arXiv 2610.04245, 3 Oct 2026; NeurIPS 2026 workshop | arXiv |
| Zhou, McCoy and Frank, "Causal Interventions on Continuous Variables: A Case Study on Verb Bias in Steering Vectors for In-Context Learning" | EMNLP 2026, pp. 22788–22805 | ACL |
| Grewal, "Decodability Is Not Computation: Examining Probing Claims" | BlackboxNLP 2026, pp. 201–219 | ACL |
| Cheng, Wiegreffe and Manocha, "What Drives Representation Steering? A Mechanistic Case Study on Steering Refusal" | EMNLP 2026, pp. 1813–1843; arXiv 2604.08524, 9 Apr 2026 | arXiv, ACL |
| Zhang, Zhang, Nie et al. (28), "Locate, Steer, and Improve: A Practical Survey of Actionable Mechanistic Interpretability in Large Language Models" | Findings of ACL 2026, pp. 10317–10362; arXiv 2601.14004 | arXiv, ACL |
| Moskvoretskii, Glandorf, Medina Moreira et al. (5), "Tracing Persona Vectors Through LLM Pretraining" | arXiv 2605.13329, 13 May 2026; NeurIPS 2026 | arXiv; venue search only |
| Dongre, Hsieh, Lai et al. (6), "When Attention Closes: How LLMs Lose the Thread in Multi-Turn Interaction" | arXiv 2605.12922, 13 May 2026; version 2, 6 Oct 2026; NeurIPS 2026 | arXiv; venue search only |

### Added by the targeted pass of 5 December

Each record was found by a research agent on 5 December 2026. The last column says what was checked directly for
this memo: "arXiv" is the arXiv API record; "quote" means the passage quoted in section 5.5 was found in the full
text. "Agents' reading" means nothing was checked directly. Further neighbours are in the notes under
`docs/reviews/litpass_dec2026/`.

| work | record | checked directly |
|---|---|---|
| Gao, Chen, Xiao et al. (6), "H-Neurons: On the Existence, Impact, and Origin of Hallucination-Associated Neurons in LLMs" | arXiv 2512.01797, 1 Dec 2025; version 2 | arXiv; quote |
| Gupta, "A Cross-Model Study of Over-Compliance in Large Language Models" | TMLR 2026 | agents' reading, abstract only |
| Brahman, Kumar, Balachandran et al. (14), "The Art of Saying No: Contextual Noncompliance in Language Models" | arXiv 2407.12043, 2 Jul 2024; version 2 | arXiv |
| Bajrami, Elshamouty and Kraus, "How Long Until Your Robot Ignores You? A Safety Benchmark for LLM Orchestrators in Human-Humanoid Collaboration" | arXiv 2609.07288, 7 Sep 2026 | arXiv; quote |
| Jiang, Sabouri, Haghighi and Chattopadhyay, "Your Wish Is My Commit: Over-Compliant Refactoring in AI Coding Agents" | arXiv 2610.36346, 26 Oct 2026 | arXiv; quote |
| Röttger, Kirk, Vidgen et al. (6), "XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models" | arXiv 2308.01263, 2 Aug 2023; NAACL 2024 by the agents' reading | arXiv |
| Cui, Chiang, Stoica and Hsieh, "OR-Bench: An Over-Refusal Benchmark for Large Language Models" | arXiv 2405.20947, 31 May 2024; ICML 2025 by the agents' reading | arXiv |
| Zheng, Yin, Zhou et al. (8), "On Prompt-Driven Safeguarding for Large Language Models" | arXiv 2401.18018, 31 Jan 2024; ICML 2024 by the agents' reading | arXiv |
| Cheng, Piccardi and Yang, "CoMPosT: Characterizing and Evaluating Caricature in LLM Simulations" | arXiv 2310.11501, 17 Oct 2023; EMNLP 2023 by the agents' reading | arXiv |
| Xiao, Zhang, Yang et al. (5), "The Chameleon's Limit: Investigating Persona Collapse and Homogenization in Large Language Models" | arXiv 2604.24698, 27 Apr 2026; version 2, 16 Oct 2026 | arXiv |
| Michailidis, Törnberg and Santos, "From Caricature to Collective Artifact: How Persona Construction Drives Polarization in Generative Social Simulations" | arXiv 2610.16498, 12 Oct 2026 | arXiv |
| Ling, Liu, Tang et al. (11), "LLM Abstention Can Be a Prompt Artifact, in Addition to Genuine…" (title as far as the notes give it) | EMNLP 2026, pp. 12612–12633 | agents' reading, abstract only |
| Tabach, "Does Slightly Mean Somewhat? Measuring Vague Intensity Words in LLM Numeric Actions" | arXiv 2605.21827, 20 May 2026 | arXiv; two passages found |
| Chen, Didisheim, Pourmohammadi, Somoza et al. (5), "A Financial Brain Scan of the LLM" | arXiv 2508.21285, 29 Aug 2025; version 4, 4 Nov 2026 | arXiv; quote |
| Li, Mao, Guo et al. (10), "ComboShoppingBench: Evaluating LLM Agents for Budget-Constrained Basket Shopping with Coupons" | arXiv 2608.09282, 10 Aug 2026 | arXiv; one passage found; the percentages are the agents' reading |
| Wang, Li and Chen, "Risk Profiling and Modulation for LLMs" | arXiv 2509.23058, 27 Sep 2025; version 3 | arXiv; one passage found |
| Pihlakas and Kuriakose, "BioBlue: Systematic runaway-optimiser-like LLM failure modes on biologically and economically aligned AI safety benchmarks for LLMs with simplified observation format" | arXiv 2509.02655, 2 Sep 2025; version 3, 3 Jun 2026 | arXiv |
| Yuan, Kulikov, Yu et al. (7), "Following Length Constraints in Instructions" | EMNLP 2025; arXiv 2406.17744 | agents' reading |
| Yang, Shi, Ma et al. (6), "What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts" | Findings of ACL 2026; arXiv 2505.13360 | agents' reading |
| Fraile Navarro, "The Persona Is Still There, but Who Is Speaking? Latent Identity Reversion in Persistent AI Agents" | arXiv 2610.01490, 1 Oct 2026 | arXiv; quote |
| Luz de Araujo, Hedderich, Modarressi, Schuetze et al. (5), "Persistent Personas? Role-Playing, Instruction Following, and Safety in Extended Interactions" | arXiv 2512.12775, 14 Dec 2025; version 2, 20 Jan 2026 | arXiv, abstract |
| Robinette et al. (title in the notes) | Findings of EACL 2026, pp. 4855–4884 | agents' reading |
| Ni, "Position Matters More Than Channel: Talking a Language Model Out of a Correct Answer" | arXiv 2610.34809, 26 Oct 2026 | arXiv; quote |
| Laddha, Pradhan and Srivastava, "Position, Role or Label? A Controlled Study of Instruction Conflicts in LLM Agents" | arXiv 2610.33201, 23 Oct 2026 | arXiv |
| Chu, "When Do Summaries Become Instructions? Unsupported Policy in LLM Agents' Self-Written Handoff Summaries" | arXiv 2611.06545, 4 Nov 2026 | arXiv |
| IHEval | NAACL 2025, pp. 8374–8398; arXiv 2502.08745 | agents' reading |
| Yu, Li, Chen et al. (9), "FinMem: A Performance-Enhanced LLM Trading Agent with Layered Memory and Character Design" | arXiv 2311.13743, 23 Nov 2023; version 2 | arXiv; quote |
| Ouyang, Yun and Zheng, "AI as Decision-Maker: Ethics and Risk Preferences of LLMs" | arXiv 2406.01168, 3 Jun 2024; version 3, 10 Jun 2025 | arXiv; the figures are the agents' reading |
| Zhao, Lyu, Jones et al. (6), "AlphaAgents: Large Language Model based Multi-Agents for Equity Portfolio Constructions" | arXiv 2508.11152, 15 Aug 2025 | arXiv |
| Zhao, Fu, Wen et al. (12), "LiveMACE: Process-Aware Evaluation of LLM Agent Capabilities in Evolving Markets" | arXiv 2610.09872, 7 Oct 2026 | arXiv; one passage found |
| Kim, Choi, Kang and Hwang, "EvolveTrade: Experience-Driven Policy Refinement for Self-Evolving LLM Trading Agents" | arXiv 2609.17632, 15 Sep 2026 | arXiv |
| Sun, Min, Wang et al. (6), "Some Large Language Models Exhibit Consistent Risk Attitudes" | arXiv 2607.16197; the record's first version is dated 24 Apr 2026 | arXiv |
| Zhang, "Unanimously Bullish: Correlated Bias Among Independent LLM Trading Signals, and Why Per-Call and Portfolio Scoring Disagree" | arXiv 2611.38503, 28 Nov 2026 | arXiv, abstract |
| Khetan and Balasubramanian, "Thin Evidence, Thick Priors: How Language Models Substitute Identity for Missing Financial Facts" | arXiv 2610.07798, 6 Oct 2026; on the ICAIF 2026 list under a new title by the agents' reading | arXiv |
| Huang, Li, Yu and Kong, "RISCTrade: A Dynamic Multi-Market Benchmark for Risk-Mandate Compliance of Large Language Models in Closed-Loop Trading" | ICIC 2026, Lecture Notes in Computer Science, pp. 360–370, 14 Jul 2026; DOI 10.1007/978-981-92-3400-4_30 | Crossref record only. **Not read** |

### Added on the evening of 5 December: instruments, memorised history and registration

Found by a research agent for section 6.5. The last column reads as in the table above.
- FORESIGHT-9, Xue, TradeGauntlet, KTD-Fin, Zhang's audit and Laban et al. are already listed in this section.
  Passages of the first three and of Laban et al. were found in their full texts on 5 December.
- Further rows are in `docs/reviews/position_dec2026/instrument_literature.md`.

| work | record | checked directly |
|---|---|---|
| Lopez-Lira, Tang and Zhu, "The Memorization Problem: Can We Trust LLMs' Economic Forecasts?" | arXiv 2504.14765, 20 Apr 2025; version 2, 15 Dec 2025 | arXiv; quote |
| Li, Zeng, Xing, Xu et al. (5), "Profit Mirage: Revisiting Information Leakage in LLM-based Financial Agents" | arXiv 2510.07920, 9 Oct 2025 | arXiv, abstract |
| Li, Kim, Cucuringu and Ma, "Can LLM-based Financial Investing Strategies Outperform the Market in Long Run?" (FINSABER) | arXiv 2505.07078, 11 May 2025; version 6, 26 Jun 2026; KDD 2026 by the agents' reading | arXiv, abstract |
| Li, Shi, Wang, Duan et al. (10), "Time Travel is Cheating: Going Live with DeepFund for Real-Time Fund Investment Benchmarking" | arXiv 2505.11065, 16 May 2025; NeurIPS 2025 by the agents' reading | arXiv, abstract |
| Li, Liu, Liu, Fang et al. (7), "MarS: a Financial Market Simulation Engine Powered by Generative Foundation Model" | arXiv 2409.07486, 4 Sep 2024; ICLR 2025 by the agents' reading | arXiv |
| Cao, Wang, Wei, Zhang et al. (10), "Shared Perception, Individual Decisions: A Controllable and Scalable Financial Market Simulation" | arXiv 2611.18613; version 2, 29 Nov 2026 | arXiv |
| Saxena, Pangallo, Hommes, Caccioli et al. (5), "Machine Spirits: Speculation and Adaptation of LLM Agents in Asset Markets" | arXiv 2604.18602, 9 Apr 2026; version 2 | arXiv |
| Vaccaro, "Preregistration for Experiments with AI Agents" | arXiv 2606.11217, 3 May 2026 | arXiv |
| The public v1 preprint of this project, "FinPersona-Bench: A Benchmark for Longitudinal Psychometric Stability of Autonomous Financial Agents" | arXiv 2606.31522, 30 Jun 2026; version 2, 1 Jul 2026 | arXiv |
| NeurIPS 2026, call for the Evaluations and Datasets track | neurips.cc/Conferences/2026/CallForEvaluationsDatasets | page; quote |
| ICAIF 2026, call for papers | icaif2026.org/call-for-papers.html | page; quote |

## 9. Corrections for other documents

Found while preparing this memo. None of these files was edited.

- **`V/E1_RESULTS.md` l.40–41** describes the static arm as stating the mandate once in the system prompt. It does
  not (section 3).
- **`V/E2_RESULTS.md` l.43** gives 78 admitted cells; its own table at l.121–125 sums to 90.
- **`docs/reviews/cycle2/RELATED_WORK_UPDATE_AUG2026.md`**: the BibTeX needs the venue and author updates of section
  5.1, and the KTD-Fin sentence needs correcting.
- **`V/GRID_EXPERIMENT_PLAN.md` section 7** attributes the hold-rate artefact to three papers; one supports it. The
  plan is not to be edited without being asked, so this is noted only.
- **Reported by the analysis of E1–E5 and E6–E9, not re-checked for this memo:**
  - the registrations for E3, E4 and E5 are still headed "DRAFT", and no hash is recorded for E4's or E5's;
  - E5's analyser does not implement the registered primary read for the jump rate, and its equivalence flag is
    looser than the registered rule, with no verdict affected;
  - `V/E6_RESULTS.md` l.304–305 and DL:504 say the decay covariate was not computed, and l.211–262 report it;
  - `T/stats_e6_context/summary.json` words the two unreadable interactions as nulls;
  - `V/E2_RESULTS.md` l.179–180 names the one positive cell of P3 as OLMo's ENTJ crash cell, and the table shows
    OLMo's ISFJ flat cell;
  - E9's registration lists a sensitivity at the response-token position, and `V/E9_RESULTS.md` does not report it.

## Appendix: how this memo was made

- **Reading.** Eight research agents read the sources in parallel: two the results tables and documents, one the v1
  paper and the mechanistic reports, one the reviews and the August positioning documents, and four the literature
  by area.
- **Checked directly for this memo:**
  - the nine prediction tables and the defect re-read table, read in full;
  - the arm definitions and prompts in the code, and E1's and E6's run configurations rebuilt from the registered
    manifests;
  - E1's headline, precondition and crossed-model sections; E2's, E3's, E6's, E7's and E9's deciding sections; E6's
    pooled, readability and secondary tables; E8's retention table; E9's ratio table; the cost table;
  - the E6 registration's sizing section;
  - the reviewers' and the novelty report's wording quoted in sections 3 and 6;
  - 109 arXiv records and 16 ACL Anthology records, the abstracts of eight of them, and the full text of ContextEcho
    version 3.
- **The 5 December update** was made from `V/E10_RESULTS.md`, `V/E11_RESULTS.md` and `V/COLLAPSE_READ_RESULTS.md`.
  Checked directly: the three prediction tables, and each document's summary, tables and limits. No new literature
  search was made.
- **The literature pass of 5 December** was made by four research agents, one per topic of section 5.5. Checked
  directly afterwards: 37 arXiv records and 15 quoted passages, the Crossref record of RISCTrade, and the v1 paper's
  own wording in `docs/paper/paper_text_april.txt`. Everything else in section 5.5 is the agents' reading and is
  marked so.
- **The widening of the evening of 5 December** (section 6.5) was made with two research agents, one on the
  environment programme's record and one on competing instruments. Checked directly afterwards: the files and
  lines cited in section 6.5, 19 arXiv records, 12 quoted passages in five full texts and two venue calls. The
  33-row table of instruments and the count of parameters by label are the agents' reading.
- **Derived for this memo:** the cash-share contrasts, the corner shares and the band-placement approximation
  (section 4.1); the pooled
  minimum detectable effects (section 4.3); the per-persona E6 means (section 7); the classification of E7's
  intervals (section 4.3).
- **Taken from the agents' reading and not re-checked:** the full-text claim checks of the literature other than
  ContextEcho; the venue updates marked "search only"; the items listed last in section 9.
