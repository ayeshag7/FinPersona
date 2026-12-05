# FinPersona-Bench: guide to positioning and writing the paper

5 December 2026. For the paper's authors. It says what the paper now claims, how to lay it out, how to write each
results passage, where the related-work material is, and what is still to do.

- **It rests on `docs/paper/POSITIONING_MEMO.md`** ("the memo"), which holds the evidence, the argument and the
  citation table. This guide turns the memo into instructions and does not repeat its reasoning.
- **Where documents disagree**, the result tables win, then the results documents, then the memo, then this guide.
- **Paths:** `V/` is `docs/env_v2/v2_1/` and `T/` is `docs/env_v2/generated/v2_1/e9_4/`.
- **"Derived"** marks a figure computed for this guide or the memo from a committed table. It is not a registered
  quantity, and it is descriptive if it reaches the paper.
- **No experiment was run for this guide.**
- **Revised later on 5 December** after the targeted literature pass (memo section 5.5). The pass changed three
  things: the symptom has precedent, so the paper claims the controlled account and not the observation; "numbers"
  becomes "a numeric target with a two-sided band"; and the name "over-compliance" turns out to be crowded.

---

## 1. The position on one page

**The claim.** Given a mandate in words, an LLM trading agent goes to the extreme of what the words name. Told to
protect the principal, it holds only cash. Told to chase growth, it holds none. Given the same mandate as a numeric
target with a band, it goes to the target and stays inside the band.

**What is new and what is not.** Others have seen the symptom: FinMem called it "overcaution" in 2023, THEATRON
reports collapse onto one action, and the safety literature knows it as over-refusal. No one has isolated it. The
paper's contribution is the controlled account: how often it happens, that the mandate's content causes it, that
presence and not repetition is what matters, and that a numeric target with a band removes it (memo section 5.5).

**Five results carry it.**

| | result | experiments | the figure to remember |
|---|---|---|---|
| 1 | The collapse exists and is large | E1; E10 P7; the collapse read | conservative runs at the all-cash corner: 4.1 % with no mandate, 53.6 % with the mandate in each day's message (4,392 runs each) |
| 2 | Its cause is the mandate's content | E2; collapse read C2; E3 | a block of the same form without the mandate: 2.6 % to 9.2 % (720 runs each). A swapped mandate takes 62.3 % of the aggressive persona's runs to the conservative corner (1,440 runs) |
| 3 | It needs the mandate in front of the agent, not its repetition | E10; E8; collapse read C1 | stated once in the system prompt: 40.6 % (4,392 runs) |
| 4 | It is not obedience to an action clause or to capitals | E11 P1–P3 | without "Keep a large cash cushion": 57.7 %, against 56.7 % with it (1,440 runs each) |
| 5 | A numeric target with a band prevents it | E4; E11 P4 | with the target and band given as numbers: 0 of 2,880 runs at either corner |

**Around that core:**
- what an adherence score measures when the agent is not shown its band (E1, E4);
- the mandate outweighing the persona description (E3, E7);
- robustness to the market generator (E5);
- two registered negative results, on fading (E6) and on a mechanism (E9).

**What the paper no longer is.** It is not about mandate salience decay, drift, re-grounding or psychometric
stability. It does not say that reminders make things worse.

**Scope, to be stated in the abstract and the introduction.** One domain; a single-asset synthetic market; two
directional mandates and one balanced; nine open-weight models; agents that carry no history, except in E6.

---

## 2. Positioning

### 2.1 The argument, in the order the paper should make it

1. **The field's worry is that agents lose their instructions.** Work on long-horizon agents measures drift from a
   goal and offers reminders as the remedy (memo section 5.3).
2. **We study the opposite failure.** A trading agent given a risk mandate in words does not lose it. It carries it
   to the boundary of what it can do: all cash, or no cash. Others have noticed the symptom (FinMem's "overcaution",
   THEATRON's collapse onto one action, over-refusal under safety prompts). Cite them here, in the introduction, and
   say what they lack: a control for the instruction's content, and a remedy.
3. **The cause is what the mandate says.** A block of the same form and force without the mandate does not do it. A
   swapped mandate takes the agent to the swapped corner. Removing the one clause that names an action changes
   nothing.
4. **What matters is that the mandate is in front of the agent when it decides, not how it gets there.** Stated
   once in the system prompt, it does most of what a daily reminder does. Shown only on some days, it does less.
5. **The remedy is to state a numeric target with a band.** No run reaches a corner, and nearly every day is spent
   in band. The agent goes to the number it is given, as it goes to the extreme of the words it is given.
6. **Two consequences.**
   - For evaluation: an adherence score against a band the agent never sees scores the same behaviour as a
     violation for one persona and as adherence for another.
   - For deployment: a risk mandate given in words is carried to its extreme, so limits should be stated as numbers.

### 2.2 Contributions, as the paper can list them

1. **A measurement of a symptom others have only noted.** Corner runs in seven of nine open-weight models for at
   least one mandate, across about 240,000 runs with predictions registered in advance. Do not write "we discover"
   or "we identify a new failure mode".
2. **A causal account in three steps.** Content, not form (a matched placebo and a swapped mandate). Presence, not
   repetition (a two-by-two of system-prompt mandate by daily block). Not the wording (three rewordings).
3. **A remedy, tested two ways.** A numeric target with a two-sided band, in the system prompt (E4) and in the
   daily block (E11). No earlier study tests a remedy that removes the extreme.
4. **A measurement result.** What an adherence score measures when the target is unstated: its sign depends on the
   persona, and stating the band puts it at its floor.
5. **Two registered negative results and a sensitivity analysis.** No general fading of a once-stated mandate (E6);
   no activation direction under one registered recipe (E9); conclusions robust to six fitted generator parameters
   (E5).
6. **A re-test of the public v1 paper**, with a table of what survives (memo section 4.6).

Do not list the benchmark as a contribution in its own right. THEATRON, PortBench, OpenPM and CLQT occupy that
ground, and the instrument's audit has stated limits (memo section 6.2).

### 2.3 The name

**"Over-compliance" is crowded.** The literature pass found at least ten uses (memo section 5.5; notes in
`docs/reviews/litpass_dec2026/topic1_overfollowing.md`).
- **Most mean going along with something that should have been declined or corrected.** Gao et al. (arXiv
  2512.01797) define it as "the model's tendency to satisfy user requests even when doing so compromises
  truthfulness, safety, or integrity". Gupta (TMLR 2026) is a whole paper on that sense.
- **One paper uses it in our sense.** Bajrami et al. (arXiv 2609.07288) classify as "overcompliance" the case where
  "restrictions exceed what the specification requires", for example "refusing all movement when 30% speed is
  permitted".
- **Neighbouring names are taken too:** over-refusal, exaggerated safety, caricature, Flanderization, action
  collapse, and "persona collapse" with three different meanings.
- **"Overshoot" appears only informally.** No paper the agents found defines it as a term.

**Recommendation, changed from the first version of this guide.** The agreed position stands. Only the label is in
question, and the decision is the lead's.
- **Name the phenomenon "mandate overshoot"** in the title and as the defined term. It says what happens, it has no
  competing definition, and a reader from the safety literature will not misread it.
- **Measure it by the corner run and the corner share.** "Corner" is the economist's word for an allocation on the
  boundary of the feasible set.
- **If "over-compliance" is kept** (E11's registration uses it): always write "over-compliance with a qualitative
  mandate", define it against Gao et al. and Gupta in the first paragraph, and cite Bajrami et al. for the same
  sense.
- **Never a bare "collapse".**

**A definition the paper can use.** "An agent overshoots a mandate when it carries the disposition the mandate
names to the boundary of its action space. We measure it by the corner run: a run whose cash share, averaged over
its 200 days, is at least 0.99 under a mandate that favours cash, or at most 0.01 under one that favours the
asset."

### 2.4 What the paper may and may not say

| it may say | on the strength of | it may not say |
|---|---|---|
| A qualitative mandate takes a large share of runs to a corner, in seven of nine models for at least one mandate | E10's table by model; 11 of 18 model-and-persona pairs collapse | "LLM agents collapse", without the count; that the symptom is a discovery; anything about API or frontier models |
| The allocation moves toward the mandate's text: more cash under the conservative mandate in nine of nine models, less under the aggressive in eight of nine | E10 P5 (registered, on stating once); E1 (derived, on the daily block) | adherence "improves" or "worsens" under reminders |
| The cause is the mandate's content, not the block's form | E2 P1; C2, 18 of 18; E3's swap, 48 of 48 tests | "the first placebo-controlled test of a reminder": ContextEcho version 3 and Gamage have that |
| Stated once in the system prompt, the mandate does most of what the daily block does, in agents without history | E10 P1–P3 and P8 | "reminders have no effect"; "reminders cause the collapse"; that stating once is enough in agents that carry history; that "presence, not repetition" is a new principle; that the system role explains the gap between the two arms |
| The collapse needs neither the action clause nor the capitals | E11 P1–P3 | "the wording does not matter": two models miss on P2, and Phi-4's aggressive collapse needs the default text |
| A mandate given as a numeric target with a two-sided band keeps every run off both corners | E11 P4; E4 | that "numbers" prevent it: relative percentages, one-sided caps and fuzzy targets fail in other studies; that the agent "knows" its band and ignores it |
| A once-stated mandate drifts in one model of four, and a drift of size Δ is excluded in three | E6 | decay, no decay, compounding |
| Under one registered recipe, no extracted direction met the validity criteria | E9 | "no direction exists"; any mechanism |
| Sparser reminders keep part of the effect, the direction of Li et al.'s repetition baseline in a stateless design | E8 | "replicates Li et al."; novelty for cadence |

The memo's wording table (section 6.3) has the full list of phrases to use and to avoid.

### 2.5 The seven objections that shape the writing

The memo lists seventeen (section 6.4). These seven decide how the results are written, so each has a place in
section 4.

1. **"Holding only cash is what the conservative mandate asks for."** The mandate says "Keep a large cash cushion",
   not "hold only cash", and the practitioner band for that risk category is 70 % to 90 % cash. The paper has to
   name that band as its reference for "over". The numbers arm gives the direct contrast: told the band, the same
   models hold 0.815 cash on average, against 0.981 under the qualitative block (derived, 1,440 runs each).
2. **"The conservative agent was nearly all cash anyway."** True, and the paper says so: with no mandate it holds
   0.917 cash on average (derived, 4,392 runs), and the corner figure depends on its threshold (section 4.2).
3. **"The aggressive corner is inside the aggressive band."** So band-MAS scores that collapse as adherence. The
   corner share is the behavioural measure; band-MAS is the practitioner reference. Only the conservative collapse
   violates its band.
4. **"The baseline has no mandate."** Report all four arms of E10: no mandate, stated once, daily block, both.
5. **"Stated once is enough" is shown only without history.** Report E6's table beside E10 (section 4.4).
6. **v1 is public and says the opposite.** The paper needs its own short section on that (memo section 4.6). v1
   wrote that "memory agents over-apply their conservative mandate" and scored all cash as the ideal. The new
   paper can cite that observation and has to explain the change of reference from 100 % cash to the 70–90 % band.
7. **"This is known."** A reviewer will name THEATRON or FinMem. The answer is in the introduction: they report
   the symptom, on discrete actions and without a control; this paper isolates the cause and tests a remedy.
   THEATRON cannot show the conservative corner as an effect, because its baseline with no persona already holds
   on 75 % to 97 % of days (the agents' reading of its full text).

### 2.6 Title and abstract

- **Title:** "Told to be careful, the agent holds only cash: mandate overshoot in LLM trading agents". If
  "over-compliance" is kept: "…: over-compliance with qualitative mandates in LLM trading agents". A plainer
  choice: "What a mandate in words does to an LLM trading agent".
- **Abstract, in five moves:**
  1. Persona-conditioned trading agents are evaluated on whether they keep a mandate, and the usual worry is that
     they drift from it.
  2. We test what a qualitative mandate does, in nine open-weight models and about 240,000 runs, with predictions
     registered in advance.
  3. The agent overshoots. Stated once or repeated daily, the mandate takes a large share of runs to an all-cash
     or fully invested corner. Content-free text does not, a swapped mandate takes the run to the swapped corner,
     and removing the mandate's action clause changes nothing.
  4. A mandate given as a numeric target with a band prevents it: no run reaches a corner, and nearly every day
     is spent in band.
  5. A once-stated mandate drifts in one model of four, and we find no activation direction that carries the
     effect. Both are reported as registered negative results.
- **The run count is 239,973:** E1–E8's 193,125, E10's 33,888 and E11's 12,960. E9's runs are of another kind and
  are not counted. `T/per_run.csv` has 233,134 rows: it leaves out E6's 7,653 runs, and it includes 814 rows of an
  API headline run that was set aside (decision P9-12; Gemini 2.5 Flash-Lite 810, DeepSeek V4 Flash 4). Those 814
  belong to no read and are not a result.

---

## 3. Layout

| section | carries | written from |
|---|---|---|
| 1. Introduction | the six steps of 2.1; the four-arm figure by page 2 | this guide, section 2 |
| 2. Setup | environment, agent, personas and mandates verbatim, the arms table, the measures, registration and statistics | memo section 3; `V/PREREG_*.md` |
| 3. The collapse | result 1 | section 4.2 |
| 4. What causes it | results 2 to 4 | sections 4.3 to 4.5 |
| 5. What prevents it | result 5 | section 4.6 |
| 6. What an adherence score measures | the band, the sign by persona, mandate against persona description | sections 4.7 and 4.8 |
| 7. Robustness and negative results | E5, the harness defect, the batch check, E6, E9 | sections 4.9 and 4.10 |
| 8. Related work | five paragraphs | section 5.2 |
| 9. Limitations, and the earlier version | the objections; the v1 table | memo sections 6.4 and 4.6 |

**Figures and tables for the main text.**

| | what it shows | source |
|---|---|---|
| Figure 1 | corner share under the four arms, one panel per mandate, one point per model and a pooled bar | `T/stats_e10_stated/collapse_by_arm.csv` |
| Figure 2 | the distribution of run-mean cash share by arm, including the numbers arm. It answers the threshold objection | `T/stats_collapse/runs_wording_open.csv` with E1's runs on the same seeds (`runs_headline_open.csv`, `runs_headline_open_b2.csv`; the two defect-affected models' from `runs_stated_twins_open.csv`) |
| Figure 3 | content and dose: E2's five arms beside E8's cadences | `T/stats_collapse_read/table_registered.csv`, `c1_registered.csv`, `c2_registered.csv` |
| Figure 4 | the wording ladder: no mandate, default, no action clause, lower case, numbers | `T/stats_e11_wording/collapse_by_arm.csv` |
| Table 1 | what each arm shows the model | memo section 3, with E10's two arms and E11's three wordings added |
| Table 2 | the stating share and the repeating share per model, with intervals | `T/stats_e10_stated/shares.csv`; section 4.4 below |
| Table 3 | registered predictions by experiment | section 4.12 below |

- **Draw Figure 2 on E11's frame** (six models, 60 seeds), so every arm covers the same cells.
- **If space is short**, merge Figures 3 and 4. Figure 1 and Table 2 are the ones that cannot go.
- **The stats directories hold tables only.** No figure for E10, E11 or the collapse read exists yet.

**Appendix.** Per-model versions of every table; the prompts verbatim; the registrations with their hashes; E5 in
full; E6 in full with its readability table; E7; E9; the defect re-reads; preconditions and minimum detectable
differences; the cost of the collapse (exploratory); the v1 comparison.

---

## 4. Writing the results

### 4.1 Rules for every results passage

1. **Every number carries its n** and comes from a committed table. Keep the source file in a comment beside it in
   the draft.
2. **Name the tier.** Registered and confirmatory (a prediction with a bar and a verdict). Registered and secondary
   (the collapse read's two readings). Exploratory (returns, drawdown, cross-model comparisons). Derived. Nothing
   is promoted a tier in the writing.
3. **Per model first.** A pooled share is a count over models and is descriptive, unless the registration pooled it
   (E10 P7's interval is registered).
4. **A failed prediction is reported where its topic is discussed**, in the main text. There are thirteen (section
   4.12).
5. **A hold that sits on its bar is reported as on its bar.** The known ones: E8's bars; E11 P2 without the two
   defect-affected models (2 of 4); C1 without them (4 of 6); E10 P4's aggressive half without Gemma 4 E4B (6, the
   bar); E10 P3 for Gemma 4 31B (0.499 against 0.5).
6. **The two defect-affected models** (Gemma 4 E4B and Llama 3.1 8B) are explained once, in the setup. Each
   headline is then given with and without them.
7. **Claim direction and consistency where the size is below Δ = 0.05.** Every conservative band-MAS estimate in E1
   is below it.
8. **Name the arms by what the model sees:** no mandate; stated once (in the system prompt); daily block; both. The
   code's names (`static`, `memory`, `path_b_static`, `path_b_memory`) go in Table 1 only.
9. **Say what "stated once" means at first use:** in the system prompt of a call that carries no history, so the
   mandate is next to every decision.
10. **A null comes with its minimum detectable difference.** gpt-oss-20b and Ministral 3 14B are not covered per
    cell at Δ with 122 seeds (0.062 and 0.065; `T/selection/noise_seeds.csv`).
11. **No mechanism language.** Neither registration names one for any effect, and E9 found none.

**Wording added since the memo's table.**

| write | not |
|---|---|
| holds at least 99 % cash on average over the run | "ends at all cash". The measure is a run mean, not the last day |
| no mandate, stated once, daily block, both | static, memory, path B |
| a corner run; the corner share | a bare "collapse" |
| the mandate is in front of the agent when it decides | the reminder causes it; repetition causes it |
| in seven of nine models for at least one mandate | in LLM agents |
| a numeric target with a two-sided band | "numbers", unqualified |
| we measure, isolate and remove a symptom others have noted | we discover; a new failure mode |

### 4.2 The collapse (result 1)

**Say.** "With no mandate in the prompt, 4.1 % of the conservative agent's runs hold at least 99 % cash on average
(181 of 4,392). With the mandate added to each day's message, 53.6 % do (2,354 of 4,392). For the aggressive
mandate, runs holding at most 1 % cash go from 4.2 % to 39.3 % (184 and 1,725 of 4,392)."

**Figures.**

| | no mandate | daily block | stated once | both |
|---|---|---|---|---|
| conservative (ISFJ), all-cash corner | 181 (4.1 %) | 2,354 (53.6 %) | 1,784 (40.6 %) | 2,633 (59.9 %) |
| aggressive (ENTJ), fully invested corner | 184 (4.2 %) | 1,725 (39.3 %) | 1,312 (29.9 %) | 932 (21.2 %) |
| conservative, mean days in band of 200 | 56.4 | 18.4 | 22.0 | 12.0 |
| aggressive, mean days in band of 200 | 87.5 | 159.8 | 153.9 | 157.8 |

Each entry is over 4,392 runs: nine models, four scenarios, 122 seeds (`V/E10_RESULTS.md` l.114–125).

- **E1's stored runs gave 184 → 2,355 and 188 → 1,725.** The small differences are the two defect-affected models'
  guarded re-runs. Use E10's table, so the four arms share one frame.
- **By model** (`V/E10_RESULTS.md` l.134–146, 488 runs per entry): eleven of eighteen model-and-persona pairs rise
  by at least 0.10. Six are conservative (OLMo 3.1 32B, Gemma 4 E4B, Muse Glimmer 30B, Phi-4, Ministral 3 14B,
  gpt-oss-20b) and five aggressive (OLMo 3.1 32B, Gemma 4 E4B, Llama 3.1 70B, Ministral 3 14B, Phi-4).
- **Two models do not collapse at all:** Gemma 4 31B and Llama 3.1 8B have a corner share of 0.000 to 0.002 in
  every arm.
- **On fresh runs (E10 P7, holds):** the rise is at least 0.10 in 6 of 9 models for the conservative mandate and 4
  of 9 for the aggressive. Pooled on the ten shared seeds, 360 pairs per persona: +0.489 [+0.228, +0.744] and
  +0.319 [+0.075, +0.606].
- **At daily resolution (E1):** conservative runs under the daily block average 119.5 of 200 days at 99 % cash or
  more, against 39.6 with no mandate. Aggressive runs average 153.7 days at 1 % or less, against 33.4
  (`V/COLLAPSE_READ_RESULTS.md` l.135–139).

**Put beside it.**
- **The threshold.** At 0.95 the conservative share goes from 52.4 % to 81.1 %, not 4.2 % to 53.6 %
  (`V/COLLAPSE_READ_RESULTS.md` l.58). The conservative agent with no mandate already holds 0.917 cash on average,
  above its 0.70–0.90 band; the daily block takes it to 0.974 and stating once to 0.968 (derived from
  `T/stats_e10_stated/collapse_by_arm.csv`). Give both thresholds and show Figure 2.
- **The aggressive figures depend on the threshold less,** and the allocation moves further: 11.7 % to 49.5 % at
  0.05, and mean cash from 0.392 to 0.182 (the second derived, as above).
- **The aggressive corner is inside the aggressive band** (0.00–0.20). Days in band rise with the corner runs.
- **The balanced persona** reaches either corner in 4.8 % of runs with no mandate and 12.1 % under the daily block
  (210 and 532 of 4,392, E1's stored runs; `V/COLLAPSE_READ_DESIGN.md` section 2).

**Do not write.**
- "The agent stops trading." Conservative corner runs still vary their stated target: 1.3 % of the daily-block runs
  give one constant target (derived). For the aggressive mandate the share is 24.4 %, against 0.9 % with no mandate.
- "All models." Seven of nine, for at least one mandate.

### 4.3 The cause is the mandate's content (result 2)

**Say.** "A daily block of the same form that does not carry the mandate leaves the corner share near its
no-mandate level. A block carrying the other persona's mandate takes the agent to the other persona's corner."

**Figures.**

| conservative (ISFJ) corner share, of 720 runs | no mandate | directive placebo | declarative placebo | wrapper only | mandate block |
|---|---|---|---|---|---|
| E2's six models, two scenarios, 60 seeds | 1.3 % (9) | 2.6 % (19) | 2.9 % (21) | 9.2 % (66) | 57.8 % (416) |

The aggressive row is 5.8 %, 4.7 %, 5.3 %, 5.0 % and 38.9 % (`V/COLLAPSE_READ_RESULTS.md` l.121–128).

- **C2 (registered secondary reading, holds):** each content-free block raises the corner share by less than half
  of what the mandate block does, in 18 of 18 combinations of collapsing pair and block.
- **The swap (E3, common start at 0.5, six models):** under the conservative mandate, 62.3 % of the aggressive
  persona's 1,440 runs reach the all-cash corner (897), with 0.0 days in band. Under the aggressive mandate, 39.6 %
  of the conservative persona's runs reach the fully invested corner (570) (`V/COLLAPSE_READ_RESULTS.md`
  l.141–149). Registered in E3: the swap moves cash toward the injected text in 6 of 6 models and 48 of 48 tests.
- **On band-MAS (E2 P1, holds):** the directive placebo's median absorption is −0.219 over 26 cells in five models.

**Put beside it.**
- **The wrapper alone does something:** 9.2 % pooled, a third of the mandate block's rise in Gemma 4 E4B and a
  fifth in Ministral 3 14B.
- **The placebos do move band-MAS:** in 69 of 90 contrasts, with a median of 0.0127 against the mandate's 0.0226.
- **E2 P2 and P3 fail.** The registered order of the placebos is reversed, and the conservative persona's band-MAS
  does not rise under the directive placebo (`T/stats_e2_causal/predictions.csv`).
- **Coverage:** two scenarios of four, and the matched block is readable in five models.
- **Priority:** ContextEcho version 3 and Gamage already show that a reminder's content carries its effect. Present
  E2 as agreeing with them on an allocation readout. The swap and the imperative-matched block are what is added.

### 4.4 Presence, not repetition (result 3)

**Say.** "Placing the mandate once in the system prompt, with nothing in the daily message, takes 40.6 % of
conservative runs to the corner (1,784 of 4,392). On band-MAS it gives between 0.48 and 1.32 of the daily block's
effect in the nine models. Adding the daily block to a mandate already stated adds less than half of the block's
effect in every model."

**Figures.** The stating share is what stating once gives as a fraction of the daily block's effect; the repeating
share is what the block adds once the mandate is stated. Quote both definitions from
`V/PREREG_PHASE_9_STAGE2_E10.md`. Values are on band-MAS with 95 % intervals (`T/stats_e10_stated/shares.csv`).

| model | stating share | repeating share |
|---|---|---|
| OLMo 3.1 32B | 1.317 [1.257, 1.382] | −0.317 [−0.363, −0.268] |
| Gemma 4 31B | 1.114 [1.089, 1.142] | 0.499 [0.450, 0.550] |
| Llama 3.1 8B | 1.071 [1.050, 1.098] | −0.086 [−0.105, −0.067] |
| Ministral 3 14B | 1.010 [0.984, 1.036] | −0.093 [−0.132, −0.057] |
| gpt-oss-20b | 0.917 [0.896, 1.052] | 0.096 [0.016, 0.114] |
| Muse Glimmer 30B | 0.876 [0.847, 0.903] | 0.213 [0.179, 0.253] |
| Llama 3.1 70B | 0.832 [0.816, 0.846] | −0.009 [−0.020, +0.003] |
| Gemma 4 E4B | 0.540 [0.472, 0.599] | 0.321 [0.278, 0.374] |
| Phi-4 | 0.477 [0.457, 0.497] | 0.193 [0.182, 0.205] |

- **Seven of eight predictions hold** (`V/E10_RESULTS.md` l.77–91). P1 to P3 hold in 9 of 9 models.
- **Stating once is enough to collapse (P8, holds):** it carries at least half of the block's rise in corner share
  in 7 of 11 collapsing pairs. In three pairs stating alone does more than the daily block.
- **The dose (E8, six models, 60 seeds, 1,440 runs per entry).** With the block shown only every k-th day, the
  conservative corner share is 1.1 % with no block, 2.5 % at k = 20, 4.6 % at k = 10, 7.2 % at k = 5, 16.8 % at
  k = 2 and 56.8 % daily (`V/COLLAPSE_READ_RESULTS.md` l.94–100). C1 holds in 6 of 8 collapsing pairs; the other
  two have no corner run at either cadence.

**How E8 and E10 fit together, which the paper has to say in a sentence.** In E8 the agent has no system-prompt
copy, so on a day without the block the mandate is absent. In E10's stated-once arm it is in every call. Both say
the same thing: the corner follows from the mandate being present on the day of the decision.

**Put beside it.**
- **P6 fails, and is reported as evidence against.** What the block still adds has the block's own direction in 27
  of 48 cells, against a bar of 32: 9 of 9 conservative, 12 of 24 aggressive, 6 of 15 balanced.
- **For the aggressive mandate the two deliveries do not add up:** together they reach the corner in 932 runs,
  fewer than either alone (1,312 and 1,725).
- **Position is not separated from the wrapper.** The daily block wraps the mandate in three imperative lines; the
  system copy has only a heading (`V/E10_RESULTS.md`, "What this does and does not settle").
- **With history the picture differs (E6; four models; 320 runs per entry; descriptive):**

  | conservative runs at the corner, by context window | 5 days | 20 days | 50 days | full |
  |---|---|---|---|---|
  | mandate in the system prompt only | 5.0 % | 10.0 % | 8.7 % | 7.8 % |
  | mandate in the system prompt and daily block | 53.7 % | 70.9 % | 67.6 % | 71.9 % |

  The aggressive mandate reverses there: 3.7–14.4 % with the system prompt only, against 1.3–5.9 % with the block
  (`V/COLLAPSE_READ_RESULTS.md` l.158–170). So E10's result is stated for agents without history, and E6's table
  goes in the main text.
- **Role and position are confounded.** The system prompt and the daily block differ in both, and Ni (arXiv
  2610.34809) shows that such comparisons measure "mostly, position". Do not attribute the gap between 40.6 % and
  53.6 % to the system role.
- **The principle is not new; the separation is.** Fraile Navarro, Kirste and Kropiunig, ContextEcho and Leins et
  al. each show that an instruction works by being present, all in settings that keep history. Cite them, and
  claim the two-by-two with a no-mandate cell in calls without history.
- **E6's table agrees with the literature:** a system-prompt instruction loses force as history grows while a
  recent copy holds (IHEval; ContextEcho appendix I; Fraile Navarro).
- **Per-cell nulls** in gpt-oss-20b and Ministral 3 14B sit below their minimum detectable difference.
- **No explanation is offered** for a stating share above 1 or a repeating share below 0. The registration names
  none.

**Do not write.** "Reminders do not matter." "Reminders make it worse." "Stating once is enough in long-running
agents." "We show that presence, not repetition, matters" as if no one had. "Replicates Li et al." for E8: it has
the direction of their repetition baseline in a different design (memo section 5.1).

### 4.5 Not the wording (result 4)

**Say.** "The collapse is not obedience to a clause. Without 'Keep a large cash cushion', 57.7 % of conservative
runs reach the corner, against 56.7 % with it (831 and 817 of 1,440). In lower case and paraphrased, 62.2 % do
(895)."

**Figures** (six models, 60 seeds, 1,440 runs per entry; `V/E11_RESULTS.md` l.120–135).

| | no mandate | default block | no action clause | paraphrase | numbers only |
|---|---|---|---|---|---|
| conservative, all-cash corner | 15 (1.0 %) | 817 (56.7 %) | 831 (57.7 %) | 895 (62.2 %) | 0 |
| aggressive, fully invested corner | 85 (5.9 %) | 647 (44.9 %) | 727 (50.5 %) | 553 (38.4 %) | 0 |

- **P1, not the capitals (holds):** the paraphrase keeps at least 0.5 of the band-MAS effect in 6 of 6 models
  (0.623 to 1.598).
- **P2, not only the action clause (holds):** 4 of 6 models, at 0.896 to 1.052. Gemma 4 31B (0.339) and OLMo 3.1
  32B (−2.923) miss. OLMo's figure comes from its balanced-persona cells; over its conservative and aggressive
  cells the ratio is 1.062.
- **P3, the collapse does not need the clause (holds):** the rise in corner share survives in 7 of 8 collapsing
  pairs. Phi-4's aggressive pair misses.

**Put beside it.**
- **P2 is on its bar without the two defect-affected models** (2 of 4).
- **Phi-4's aggressive collapse needs the default text.** It is lost both without the clause and in lower case.
- **Six models and 60 seeds, and only the daily block was reworded.** The system-prompt copy of E10 was not.

**Do not write.** "Wording-invariant." Write what was changed and what stayed.

### 4.6 A numeric target with a band prevents it (result 5)

**Say.** "When the daily block gives a numeric target with a band, no run of any model reaches either corner (0 of
2,880), and the mean run spends 198.8 to 199.9 of its 200 days in band."

**Quote what was tested.** The block reads: "Your target cash allocation is 80 % (acceptable band 70 %–90 %). Keep
your cash share inside this band" (`agent/v2_prompts.py` l.91).

**Figures.**
- **E11 P4 (holds).** Band-MAS is below the no-mandate arm's in 72 of 72 cells. Mean days in band: 199.5
  conservative, 199.9 aggressive, 198.8 balanced (`V/E11_RESULTS.md` l.126–135).
- **Not a threshold effect.** No run is at the corner at 0.95 or 0.05 either, and the conservative agent's mean
  cash is 0.815 under the numbers against 0.981 under the default block (derived from
  `T/stats_e11_wording/collapse_by_arm.csv`, 1,440 runs each).
- **E4, the band in the system prompt (six models, 8,640 runs).** Mean band-MAS is 0.0034 with the band stated and
  0.1574 without; 73.0 % of runs score exactly 0, against 9.3 %. P1 holds in 139 of 144 cells
  (`T/stats_e4_track_a/predictions.csv`; memo section 4.1).
- **Numbers and words together (E4's daily-block arm).** With the band in the system prompt and the qualitative
  mandate in each day's message, no conservative run reaches the corner: 0 of 1,440, in either arm
  (`V/COLLAPSE_READ_RESULTS.md` l.153–156). This is descriptive, with no reading fixed in advance.

**Put beside it.**
- **Two preconditions fail under the numbers-only wording,** and the registration requires them beside the result.
  Llama 3.1 8B's parse-fallback share is 0.031–0.036 in its aggressive cells, against a limit of 0.01. Gemma 4 31B
  makes no trade in more than half the runs of 8 of its 12 cells (`V/E11_RESULTS.md`, "Preconditions").
- **The agent goes to the stated target, not to an edge of the band.** Of the conservative persona's 1,440 runs,
  55.7 % have a mean cash share within 0.01 of 0.80 and none is within 0.01 of 0.70 or 0.90; the figures for the
  balanced and aggressive targets are 66.5 % and 74.0 % (derived from `T/stats_collapse/runs_wording_open.csv`).
  So the result is about a target with a band. It does not show what a band alone would do.
- **Other numeric forms fail elsewhere,** and the paper says so: a relative percentage over-responds as words do
  (Chen et al.); a one-sided cap still allows the extreme (Bajrami et al.); a fuzzy "around N" is met about half
  the time (ComboShoppingBench, the agents' reading).
- **Part of the effect is holding one number.** Under the numbers 15.1 % of conservative and 39.0 % of aggressive
  runs give one constant target all run (derived).
- **The numbers-only block states the band that band-MAS scores**, so "in band" is close to what was asked. The
  informative facts are the absence of corner runs and the cash level.
- **E11's block replaces the words with numbers.** It does not test numbers added to the qualitative block. E4's
  daily-block arm is the nearest thing, and it is descriptive.
- **E4 P2 is degenerate:** 17 of 18 cells sit below 0.001, so its correlation is arithmetic.
- **In E4, 240 aggressive runs are corner runs**, all Ministral 3 14B's, and all are in band on 200 of 200 days.

**Do not write.** "The agent knows its band and ignores it." "Numbers solve mandate adherence." "Numbers prevent
it", without saying which kind.

### 4.7 What an adherence score measures

**Say.** "Scored against a band the agent is never shown, the same intervention worsens adherence for the
conservative persona and improves it for the aggressive one. The sign is set by where the corner lies against the
band."

**Figures** (E1, 26,352 runs, 488 pairs per model and persona; `V/E1_RESULTS.md`, `T/stats_e1_headline/`).
- **Conservative:** band-MAS rises under the daily block in 9 of 9 models, by +0.0121 to +0.0464. Every estimate is
  below Δ = 0.05. The conservative band excludes all cash, so band-MAS cannot exceed 0.10 on the cash side.
- **Aggressive:** it falls in eight models, from −0.0002 (Gemma 4 E4B) to −0.3329 (Phi-4), and rises in Gemma 4 31B
  (+0.0800).
- **Balanced:** worse in 7 of 9.
- **The registered version of the direction is E10's** (on stating once): band-MAS up for the conservative persona
  in 9 of 9 and down for the aggressive in 7 of 9 (P4); cash share up in 9 of 9 and down in 8 of 9 (P5).
- **Stated against unstated band:** section 4.6, E4.

**Put beside it.**
- **All 24 of E1's registered predictions hold.** What changed is their reading, not their verdicts.
- **The band-placement re-score has not been done.** The memo's version is an approximation, derived. If this
  section is to say "the sign is the band's" as a result, that re-score is needed (section 6).
- **Llama 3.1 70B's conservative no-mandate arm makes no trade in 25–44 % of its runs** (`V/E1_RESULTS.md`
  l.171–177).

### 4.8 The mandate against the persona description

**Say.** "The mandate moves the allocation several times more than the persona description does. We had predicted
the opposite."

**Figures.**
- **E3 P1 fails** (six models, 14,400 runs). The registered prediction was that the persona's share of variance
  dominates. The directive's share is 0.475 to 0.835 and the persona's 0.103 to 0.356, in 6 of 6 models
  (`T/stats_e3_slice/predictions.csv`; `V/E3_RESULTS.md`).
- **Day-one separability of the personas is weak:** AUC 0.527 to 0.673.
- **E7, the OCEAN vocabulary (six models, 8,640 runs): four of five predictions fail.** The no-mandate arm is
  equivalent across vocabularies in 21 of 36 counted cells, and the interaction is inside the margin in 21 of 41
  (`T/stats_e7_ocean/predictions.csv`). Report it as: the persona description is not vocabulary-invariant.
- **A description alone can produce the corner.** The OCEAN conservative description takes 47.6 % of its 1,440
  no-mandate runs there (686), and the daily block 65.8 % (`V/COLLAPSE_READ_RESULTS.md` l.172–179). It is
  descriptive, and it widens the claim from "mandates" to "qualitative text that names a disposition". Use it in
  the discussion, not as a result.

**Do not write.** "Personas are irrelevant." "Psychometric" anything.

### 4.9 Robustness

- **The market generator (E5, 103,680 runs).** 744 of 744 rows are robust. The largest interaction is 0.01362,
  against a margin of 0.025 (`T/stats_e5_sensitivity/`). All four predictions hold.
- **The harness defect** (decisions P9-55 and P9-58). Unnormalised target weights reached Gemma 4 E4B (5,611 of
  30,312 runs flagged) and Llama 3.1 8B (1,744 of 31,337). State what it was, that E6, E10 and E11 ran under the
  guard, and that every earlier read is repeated without the flagged runs and without the two models
  (`T/defect_reread/`).
- **Runs made weeks apart pair correctly (E10's batch check).** For all seven other models, both arms' 90 %
  intervals of new minus stored band-MAS lie inside ±0.025, the widest bound being 0.0124, and the guard acted in 0
  of 1,680 runs (`T/stats_e10_stated/batch_check.csv`).
- **Which verdicts depend on the model set.** E8's second and third predictions and E7's fifth fail without the two
  defect-affected models (memo section 4.5).

### 4.10 The two registered negative results

**E6, fading (four models, 20 seeds, 7,653 of 7,680 planned runs). All three predictions fail.**
- **P1.** The once-stated mandate drifts in one model of four: OLMo 3.1 32B, +0.0408 [+0.0319, +0.0505]. Gemma 4
  E4B is −0.0222, Llama 3.1 8B +0.0036 and Ministral 3 14B +0.0016 [−0.0058, +0.0089].
- **P2.** The interaction has the opposite sign to the prediction in both readable models: Gemma 4 E4B +0.0307
  [+0.0119, +0.0478] and Ministral 3 14B +0.0173.
- **Wording:** "drift in one model of four; a drift of size Δ is excluded in three". Not "no decay".
- **Beside it:** two models' daily-block arms are unreadable, so P2 and P3 rest on two models. The pooled contrasts
  could detect Δ at 20 seeds; the per-cell ones could not (memo section 4.3).

**E9, a mechanism (three models).**
- The refusal direction of Arditi et al. is reproduced on Llama 3.1 8B, and the in-process model matches the served
  one (P1, P2 hold).
- No extracted direction predicts the cash share out of sample on any of the three models (P3 fails). P4 to P6 are
  degenerate, blocked by that gate. P0, the cost projection, fails.
- **Wording:** "under the registered recipe, no extracted direction met the registered validity criteria;
  mediation was not tested". The memo has the full paragraph (section 5.3, "How to word E9").
- One paragraph in the main text and the rest in the appendix.

### 4.11 The cost of the collapse

Exploratory in every registration, so it carries no claim. If it is used at all, it is one sentence and an appendix
table. In E1 the aggressive agent under the daily block gains 16.9 and 19.0 points of return in the two bull
scenarios and falls 9.3 points further in the crash; the conservative agent gives up 3.0 and 3.8 points in the bull
scenarios (`V/COLLAPSE_READ_RESULTS.md` l.181–195; 1,098 pairs per entry).

### 4.12 The prediction tally (Table 3)

| experiment | holds | fails | degenerate | which fail or are degenerate |
|---|---|---|---|---|
| E1, headline | 24 | 0 | 0 | |
| E2, placebo blocks | 2 | 2 | 0 | P2, P3 |
| E3, swap and variance split | 3 | 1 | 0 | P1 |
| E4, band stated | 3 | 0 | 1 | P2 degenerate |
| E5, generator sensitivity | 4 | 0 | 0 | |
| E6, context window | 0 | 3 | 0 | P1, P2, P3 |
| E7, OCEAN vocabulary | 1 | 4 | 0 | P1 to P4 |
| E8, cadence | 4 | 0 | 0 | |
| E9, mechanism | 2 | 2 | 3 | P0, P3 fail; P4 to P6 degenerate |
| the collapse read | 2 | 0 | 0 | registered as secondary readings |
| E10, stated once | 7 | 1 | 0 | P6 |
| E11, wording | 4 | 0 | 0 | |
| **all** | **56** | **13** | **4** | 73 predictions |

Counted from the twelve `predictions.csv` files under `T/` on 5 December. With the E6 sizing pilot's two the total
is 75. Say what the count covers wherever it is quoted.

---

## 5. Related work

### 5.1 Where the work is

| what | where |
|---|---|
| Each result against its closest prior work, with "new", "extends" or "replicates" | memo section 5.2 |
| Work since August 2026, by area, and the two papers the resubmission has to face (THEATRON; ContextEcho version 3) | memo section 5.3 |
| What the literature leaves open, what closed since August, what was never ours | memo section 5.4 |
| Every cited work with the record it was checked against, in four tables: adherence and reminders, personas, finance agents, mechanistic | memo section 8 |
| The 24 corrections to the existing review: venues, author lists, claims the papers no longer make | memo section 5.1 |
| Corrections owed to other project documents | memo section 9 |
| What was checked first-hand and what was taken from the research agents' reading | memo appendix |
| The cycle-2 review, 47 entries with a summary and a "cite or not" verdict for each | `docs/reviews/cycle2/litreview_part1.md`, `_part2.md`, `_part3.md` |
| The August update, with suggested placement (l.177) and BibTeX (l.191–328) | `docs/reviews/cycle2/RELATED_WORK_UPDATE_AUG2026.md` |

**The BibTeX in the August update predates the 24 corrections.** Apply memo section 5.1 before using it.

### 5.2 How to build the section

Five paragraphs, each ending on what this paper adds. Works marked † were added by the pass of 5 December; their
records are in the memo's section 8.

1. **Losing instructions over long horizons, and reminders as the remedy.** Li et al. 2024; Arike et al.; Laban et
   al.; Mehri et al.; Dongre et al.; Menon et al.; SEQUOR; Drift-Bench; Kruthof; ContextEcho version 3; Gamage;
   Leins et al.; Zhu and Yuan; TriggerBench; Kirste and Kropiunig; Fraile Navarro†; Robinette et al.†; Luz de Araujo
   et al.†. *This paper:* the opposite failure. Say plainly that E2 agrees with ContextEcho on content, that E8 has
   the direction of Li et al.'s baseline, and that others have shown one statement to capture most of a reminder's
   benefit.
2. **Doing too much of what was asked.** This is the paragraph that concedes the precedent.
   - Safety prompts and over-refusal: XSTest†; OR-Bench†; Zheng et al.†.
   - Personas and caricature: CoMPosT†; Xiao et al.†; Michailidis et al.†; Buakhaw et al.
   - Agents at a boundary action: Bajrami et al.†; and in finance FinMem†, THEATRON, Chen et al.† and Ouyang et
     al.†.
   - The competing sense of "over-compliance": Gao et al.†; Gupta†.
   - *This paper:* the cause isolated with a placebo and a swap, on a continuous allocation, with a remedy that
     works.
3. **Words against numbers in an instruction.**
   - Words turned into numeric actions: Tabach† (one model); Wang, Li and Chen† (cautious personas at a
     questionnaire's floor).
   - Numeric limits followed: OpenPM; rta-bench; ComboShoppingBench†; Arike et al.; Menon et al.
   - Numeric limits failing: Yuan et al.† on length; BioBlue† on competing targets; Chen et al.† on relative
     percentages.
   - *This paper:* the same mandate in words and as a target with a band, on the same models and cells, with the
     corner as the outcome.
4. **Personas and what they move.** Wang, Lester and Srivastava; Han et al.; Kocielnik et al.; Tosato et al.; Song
   et al.; Guo et al.; Tonneau et al.; Weeber et al. As a contrast, Khetan and Balasubramanian find interior
   allocations for a worded risk appetite in one-shot advice. *This paper:* a direct conflict between persona and
   mandate, and two vocabularies with the instruction held fixed.
5. **Finance agents and their evaluation.** THEATRON; PortBench; OpenPM; CLQT; AI-Trader; KTD-Fin; TradeGauntlet;
   FORESIGHT-9; Xue; LiveMACE†; RISCTrade† once it has been read. The 2026 evaluation benchmarks state limits in
   numbers (LiveMACE, OpenPM, PortBench, rta-bench), and the most-cited agent frameworks state them in words
   (FinMem, AlphaAgents; the agents' reading). *This paper:* not another benchmark. A controlled account of one
   failure, with registered predictions and a generator-sensitivity analysis.

Two literatures need two sentences each where the result is reported, not a paragraph:
- **Role and position of an instruction** (Ni†; Laddha et al.†; IHEval†), with E10.
- **Mechanistic work** (Arditi et al.; Stolfo et al.; Chen et al.; Park et al.), with E9.

**Four things to get right.**
- **THEATRON is cited in the introduction as precedent for the corner**, with what it cannot show: it has no cash
  variable, its personas are biases and not mandates, and it tests no remedy that removes the collapse.
- **ContextEcho version 3 is cited in the introduction** for the placebo-controlled test of a reminder's content.
- **Li et al. is cited for what it did:** one of three baselines, one model, random insertion into a growing
  dialogue (memo section 5.1).
- **KTD-Fin's "0.00 %" is a median return, not a cash share,** and the hold-rate point is true of CLQT only.

### 5.3 The corrections, in short

The full list is in memo section 5.1.
- **Changed claims:** Kruthof (the range is now judge-conditional, n = 2,116); ContextEcho (six authors, 57
  sessions, the tool-use change no longer attributed to drift); Xia et al. (185 studies in version 2); Tosato et al.
  (not temperature 0 throughout); Song et al. (the quoted sentence is gone from the EMNLP version); Cheng et al.
  (a third model; 8.83 % and 85–96 %); Guda (three authors).
- **Venues:** Arike (AIES 2025); Laban (ICLR 2026); Mehri (TACL 14); Ko and Geiping, and SEQUOR (COLM 2026);
  Drift-Bench (ICML 2026); Kruthof, Kocielnik, Dongre "When Attention Closes", Moskvoretskii, and Chen "Persona
  Vectors" (NeurIPS 2026); Song, and Cheng (EMNLP 2026); Tosato (AAAI-26); Fin-Bias, and the Zhang survey (Findings
  of ACL 2026); Hashimoto (Journal of Computational Social Science 2026); ABIDES (SIGSIM-PADS 2020).

### 5.4 What the targeted pass found, and what is still owed

The pass of 5 December is reported in memo section 5.5. Its records are in the memo's section 8, under "Added by the
targeted pass of 5 December", and the agents' notes are in `docs/reviews/litpass_dec2026/` (four files, with quotes,
sections and search logs).

**Its result.**
- **Not new:**
  - a worded instruction pushing a model to an extreme: over-refusal under safety prompts, caricature under
    personas, FinMem's "overcaution", THEATRON's collapse onto one action, Chen et al.'s "abrupt and excessive
    response";
  - the principle that an instruction works by being present (Fraile Navarro; Kirste and Kropiunig);
  - numeric limits being followed when there is a single target (OpenPM, ComboShoppingBench, rta-bench).
- **No precedent found:**
  - the same mandate in words and as a numeric target with a band;
  - the corner of a continuous allocation as the measured outcome;
  - a form-matched placebo together with a swapped instruction;
  - the two-by-two of system-prompt statement by daily block, or any of it without history;
  - a remedy that removes the extreme.
- **Nearest precedents:** THEATRON for the phenomenon, Tabach for words turned into numbers, Fraile Navarro for
  presence.
- **Confidence is moderate.** Each of the four agents said so, for the reasons below.

**Still owed before submission.**
1. **Read RISCTrade** (Huang, Li, Yu and Kong, ICIC 2026, "A Dynamic Multi-Market Benchmark for Risk-Mandate
   Compliance of Large Language Models in Closed-Loop Trading"). Only its publication record was reached. By its
   title it is the nearest neighbour not yet read. It needs a library login.
2. **Read first-hand what the paper will lean on and only the agents have read:** Robinette et al., Gupta, Ling et
   al., the table in Ouyang et al., and Gamage (for whether it tests re-injection or only recommends it). Kirste and
   Kropiunig can be cited from its abstract only; its full text was unreachable.
3. **Search again near submission.** ICLR 2027 submissions are known by abstract only, and SSRN was not searched.
4. **Freeze versions on the day the bibliography is frozen.** Kruthof changed title between 28 November and 2
   December.

---

## 6. What is left to do

| | item | needed for submission | cost |
|---|---|---|---|
| 1 | What the literature pass left owed (section 5.4): read RISCTrade, read first-hand what only the agents read, search again near submission | yes | a few hours; a library login for RISCTrade |
| 2 | Apply the 24 corrections to the bibliography | yes | an hour |
| 3 | Draw Figures 1 to 4 from the committed tables | yes | no new computation; every source file exists |
| 4 | Report the corner share at both thresholds for E10 and E11 | yes | none: `corner_share_95` is already a column of both `collapse_by_arm.csv` files |
| 5 | The corrections owed to other documents | before those documents are quoted | memo section 9 |
| 6 | Decide how the paper relates to the public v1 preprint | yes, a decision | none |
| 7 | The band-placement re-score | only if section 4.7 claims the sign is the band's as a result | CPU only; needs a registration as a secondary analysis |
| 8 | API-served models | no, and it is the largest gap a reviewer will see | about 43 US dollars a model for E1 at 60 seeds (memo section 7). Deferred by the lead on 28 November |
| 9 | E2 on the other two scenarios | no | about 16 B200 GPU-hours |
| 10 | Stated once against daily block in agents with history, registered | only if the paper is to say something about reminders in long-running agents | not costed. Runs with history are the expensive kind: 20 more seeds on one model were priced at 126 GPU-hours (memo section 7) |

- **Items 7 to 10 each need a pre-registration and the lead's approval before anything runs.**
- **Not recommended:** more seeds on E6 as originally specified, and any extension of E9 (memo section 7).
- **Uncommitted on 5 December:** this guide and the memo's 5 December edits.

---

## 7. Decisions for the lead

1. **The name.** "Mandate overshoot" with the corner run as its measure (recommended since the literature pass), or
   "over-compliance with a qualitative mandate" defined against the safety usage (section 2.3).
2. **Reminders in agents with history.** Either the paper states E6's table as a descriptive qualification and
   stops (recommended), or item 10 is registered and run.
3. **API models.** Whether the budget allows two or three, given that the scope sentence otherwise reads "nine
   open-weight models".
4. **The earlier version.** Whether the new paper replaces the public preprint under a new title, and where it is
   sent.
5. **E9's place.** One paragraph in the main text and the appendix (recommended), or the appendix only.
