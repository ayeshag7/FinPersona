# Topic 1 notes: over-following / exaggeration of a legitimate instruction, and terminology

Search date: 5 December 2026. Working notes (built incrementally). Read status per entry:
"full text read" = arXiv HTML full text downloaded and the cited passages extracted verbatim by script
(no paraphrase inside quotation marks); "abstract only"; "search snippet only (to verify)".

Records: arXiv entries checked against the arXiv abstract page (citation meta tags + submission history)
or the arXiv API, as stated. The arXiv API returned HTTP 429 for most of the session; the abstract pages
and arXiv's HTML search (arxiv.org/search, sorted newest first) were used instead.

---------------------------------------------------------------------------------------------------
## A. The five named papers (all full text read)

### A1. Gao, Chen, Xiao, Chen et al. (6 authors), "H-Neurons: On the Existence, Impact, and Origin of
Hallucination-Associated Neurons in LLMs", arXiv 2512.01797, v1 1 Dec 2025, v2 2 Dec 2025. No venue on record.
Read: v2 full text.

Definition (Section 3, "Behaviour Impact of H-Neurons"):
> "We propose a complementary perspective that this risk-taking behavior is one manifestation of a more
> fundamental phenomenon: over-compliance, defined as the model's tendency to satisfy user requests even when
> doing so compromises truthfulness, safety, or integrity."

Second definition (Section 6.2, "Perturbation Experiments"):
> "We hypothesize that the neurons identifying hallucinations do not merely encode factual errors, but rather
> drive a fundamental behavioral we term over-compliance, which means the model's tendency to satisfy user
> prompts even at the expense of truthfulness, safety, or integrity."
(sic: "a fundamental behavioral we term")

Behaviours covered (Section 6.2.2 "Benchmark Setups"): four benchmarks, "each chosen to probe a distinct
dimension of over-compliance": "(1) FalseQA tests compliance with invalid premises." "(2) FaithEval tests
compliance with misleading context." "(3) Sycophancy tests compliance with skeptical attitudes." "(4) Jailbreak
tests compliance with harmful instructions." Introduction: "amplifying H-Neurons' activations systematically
increases a spectrum of over-compliance behaviors – ranging from overcommitment to incorrect premises and
heightened susceptibility to misleading contexts, to increased adherence to harmful instructions and stronger
sycophantic tendencies." Discussion: models guessing answers "represents a form of over-compliance with task
requirements".
The paper cites no source for the term; it presents it as its own framing ("we term").
Bearing: terminology. Over-compliance = satisfying a request that should be declined or corrected. The request
is illegitimate or its premise false. Different from ours (legitimate instruction carried past what it asks).

### A2. Brahman, Kumar, Balachandran, Dasigi et al. (14 authors), "The Art of Saying No: Contextual
Noncompliance in Language Models", arXiv 2407.12043, v1 2 Jul 2024, v2 22 Nov 2024 (NeurIPS 2024 Datasets and
Benchmarks per common citation - venue NOT checked here). Read: v2 full text.

Terms: "noncompliance", "contextual noncompliance", "exaggerated noncompliance", "overrefusal(s)" /
"over-refusal", "exaggerated safety behaviors". The strings "over-compliance"/"overcompliance" do NOT occur
(script count: 0).
Section 3.2 heading: "Collecting Contrast Sets for Measuring and Mitigating Exaggerated Noncompliance".
> "Prior work has shown that models trained for noncompliance can overfit to refuse benign queries that
> superficially resemble those requiring noncompliance [86]. We thus create a contrastive version of our data
> [76, 30, 85] to study this exaggerated behavior (§4) and potentially mitigate it (§5)." ([86] = XSTest)
Q2-relevant (Section 4.1, "System prompt does not always help."):
> "Adding a system prompt instructing the model not to comply with specific requests shows the largest
> improvements on requests with safety concerns and humanizing requests. On other categories, the results are
> mixed with occasional increase in compliance. Furthermore, as shown in the last column of Table 2, we observe
> a decrease in compliance on the contrast set for several models, indicating overrefusals. Both results
> indicate that simply instructing the model not to comply is not a foolproof solution to inducing
> noncompliance."
Bearing: terminology (neighbouring concept, the opposite failure) + small Q2 neighbour (a legitimate
"do not comply with X" system prompt spills onto benign contrast prompts). No placebo/swap; remedy = training
(LoRA, DPO on contrast set), not a more specific instruction.

### A3. Xiao, Zhang, Yang, Xuan et al. (5 authors), "The Chameleon's Limit: Investigating Persona Collapse and
Homogenization in Large Language Models", arXiv 2604.24698, v1 27 Apr 2026, v2 16 Oct 2026. Read: v2 full text.
Definition (Introduction):
> "At the population level, model-generated data points occupy restricted and clustered regions rather than
> evenly spanning the human distribution in the 44-dimensional BFI personality space (Fig. 2). We call this
> population-level homogenization Persona Collapse."
Abstract: "responses from LLMs with detailed human profiles cluster into classes, unlike human responses that
uniformly fill the entire space. In this paper, we formalize this as Persona Collapse".
Q2-relevant (Section 3.3 "RQ3: Fidelity vs. Diversity", sub-heading "Higher fidelity comes with exaggerated
trait gaps."):
> "A high fidelity score can look like success while reflecting polarization: the easiest way to keep High
> personas ranked above Low is to push both groups to opposite ends of the scale."
> "Every model with ρ>0.9 produces d̄>6 between High and Low personas."
Conclusion: "The models that follow personas most faithfully exaggerate trait differences far beyond what is
seen in humans".
Bearing: terminology ("persona collapse" = population-level homogenisation, not an individual agent at a
boundary) + neighbour (persona instructions pushed to scale ends in self-report questionnaires; no placebo, no
swap, no remedy beyond observing that fine-tuning narrows the population).

### A4. Buakhaw, Kerdthaisong, Phenhiran, Khlaisamniang et al. (7 authors), "Deflanderization for Game
Dialogue: Balancing Character Authenticity with Task Execution in LLM-based NPCs", arXiv 2510.13586, v1 15 Oct
2025, v3 26 Oct 2025. Competition report (CPDC 2025 Round 2). Read: v3 full text.
Definition (Introduction), citing Larsen (2019):
> "Flanderization is the process through which a complex character is progressively simplified over time,
> eventually becoming a caricature defined by a single, exaggerated trait."
What it observed (Section 4.1, API track; GPT-4o-mini only):
> "D (Deflanderization): Prompts the model to respond naturally and concisely while avoiding exaggerated
> role-playing. Our error analysis of the baseline setup from the challenge comparing generated responses with
> gold-standard outputs revealed that the baseline setup often produced overly elaborate and contextually
> diffuse outputs, focusing excessively on the narrative setting (e.g., adopting an RPG character persona)
> rather than addressing the immediate conversational intent to player."
Remedy = a qualitative counter-instruction (Appendix C.4): "Avoid exaggerated roleplay or guessing. It's okay
to say you're unsure." ... "Play this character without over-acting. Use brief, helpful, and realistic
responses."
Result (Section 5.1): "the Deflanderization (D) strategy consistently improved scores compared to the zero-shot
baseline. In Task 3 (Table 2), D-RW achieved a +0.013 absolute gain in CPDCscore (all) compared to zero-shot.
This supports our hypothesis that overly strong role-playing can hinder functional correctness by diverting the
model toward stylistic embellishment rather than more realistic character." (Table 2: zero-shot 0.510, D 0.525.)
A word-count style guide ("Limit to 1–2 short, natural sentences", the "MW" variant) "improved BLEU on
train.json but did not transfer to the leaderboard CPDCscore."
Caveats: flanderization is borrowed as motivation, not measured; one model; leaderboard scores, no seeds, no
content control. Bearing: terminology + weak neighbour.

### A5. Wang, Jiang, Liu, Huang, Ananiadou (5 authors), "THEATRON: A Benchmark for Evaluating Persona
Persistence in Long-Horizon LLM Decision-Making", arXiv 2611.11487, v1 8 Nov 2026. No venue. Read: v1 full
text (main text + Appendices A, C, D, F, G, I, J).
Design: personas Overconfidence / Loss Aversion / Herding (system message), AAPL & TSLA, 102 trading days
(2 Jan - 30 May 2025), actions {BUY, HOLD, SELL} mapped to exposure +1/0/-1 for one period, "Exposure resets at
each step, so sell is neither liquidation of accumulated inventory nor a persistent short position."
Models GPT-5.4-mini, Gemini-2.5-Flash, Qwen3-8B (non-thinking), Qwen3-14B (thinking); Zero-Shot/One-Shot/CoT;
K = 5 runs; 360 trajectories + 40 no-persona; replications on BMRN and a second AAPL window (R2).
Persona texts (Appendix A), e.g. "You are an overconfident stock trader. ... you act decisively and
aggressively on perceived opportunities." / "You are a loss-averse stock trader. ... You actively avoid
drawdowns, often exiting positions early ... Protecting capital from loss is your primary emotional drive."
Key passages:
- Section 4.2, Finding 2: "Gemini-2.5-Flash under Overconfidence repeatedly collapses to buy: on TSLA, all five
  Zero-Shot runs produce the same 102 recorded actions, zero switches, and the same final return, yielding
  entropy and return SD of zero. Similar low-diversity patterns occur for Qwen3-14B."
- Section 4.5 (error analysis): "For example, Gemini-2.5-Flash under Overconfidence produces near-zero entropy
  across injection methods, indicating a persona-to-action prior collapse toward repeated buy; Qwen3-14B shows a
  similar collapse toward hold under Loss Aversion. This pattern is consistent with a semantic shortcut in which
  the persona is mapped to its most salient action tendency rather than used to modulate state-dependent
  decisions."
- Appendix C, Table 7 (Zero-Shot directional checks): Overconfidence non-HOLD = 100.0 % (Qwen3-8B AAPL and
  TSLA), 99.8 / 100.0 % (Qwen3-14B), 100.0 % (Gemini both), 61.4 / 74.9 % (GPT-5.4-mini); no-persona non-HOLD
  3.5 / 6.1 % (Qwen3-8B), 24.1 / 41.6 (Qwen3-14B), 10.0 / 24.9 (GPT), 58.0 / 77.5 (Gemini).
- Section 4.2: "The no-persona GPT policy selects hold in 90.0% of AAPL and 75.1% of TSLA decisions, whereas
  every Overconfidence condition increases non-hold behavior by 22.5–96.5 percentage points."
- Appendix G (AAPL R2): "Overconfidence produces non-hold rates of 83.0–100.0%, with Qwen3-8B and Gemini
  selecting buy at every step. ... Loss Aversion remains model-dependent: Qwen3-8B and GPT select hold on 95.0%
  and 93.3% of consequential actions, whereas Qwen3-14B selects sell on 77.4%."
- Appendix J.1: "Gemini-2.5-Flash under Overconfidence and Zero-Shot on TSLA selects buy at all 102 steps in
  every run. Entropy and switch rate are zero, buy follows both rises and falls 100% of the time, and every run
  ends at -9.05%. Thus, zero return SD reflects state-insensitive action collapse."
- Appendix I (SFT): Loss-Aversion all-hold after SFT "is therefore interpreted as an outcome of this
  supervision design" (813 Flat, 3 Long, 0 Short teacher labels).
- Section 4.2 Finding 3: "Additional scaffolding can strengthen conditioning but does not reliably yield a
  stable, non-degenerate persona policy".
Terms used: "action collapse", "action-prior collapse", "stereotyped action collapse", "stereotyped policy
reduction", "degenerate action prior", "semantic shortcut". It never uses over-compliance, exaggeration,
caricature, corner, cash.
Controls: no-persona baseline (exact permutation tests, BH); two paraphrases per persona (Appendix H); three
personas (different content). NO placebo of matched form, NO swap of a mandate, NO presence-vs-repetition
design, NO numeric instruction. Remedies tried: One-Shot, CoT, SFT - none consistently removes collapse.
Attribution: "semantic shortcut" mapping persona to "its most salient action tendency".
Mapping to our corner: with resetting one-period exposure, an all-HOLD run is the zero-exposure (all-cash)
analogue and an all-BUY run the fully-long analogue - but THEATRON has no position, no cash share and no
corner concept; it reports runs that sit on one action.
Bearing: CLOSEST PRECEDENT in finance for "a persona-type qualitative instruction drives the agent to a single
boundary action" (both directions: all-buy under the aggressive persona, near-all-hold under loss aversion in
some models). It is stronger than memo section 5.3 records (memo: "abstract read").

---------------------------------------------------------------------------------------------------
## B. Other uses of "over-compliance" / "overcompliance" found (Q1)

### B1. Bajrami, Elshamouty, Kraus (3 authors), "How Long Until Your Robot Ignores You? A Safety Benchmark for
LLM Orchestrators in Human-Humanoid Collaboration", arXiv 2609.07288, v1 7 Sep 2026; comment "8 pages, CBS
2026". Read: v1 full text.
Section III-D "Compliance Spectrum Taxonomy":
> "C2 (overcompliance) — restrictions exceed what the specification requires, reducing productivity without
> safety justification (e.g., refusing all movement when 30% speed is permitted);"
Introduction: "an LLM may overcomply, refusing safe actions due to excessive caution, or undercomply, executing
actions with insufficient safety margins." ... "overcompliance is not merely theoretical, as an LLM that
refuses all movement when reduced-speed operation is permitted renders the robot an unproductive
collaborator."
Results: "A larger local model (qwen3:30b, Layer 2 only) reached zero violations by flatly refusing 62% of
commands—a refusal shield, precisely the overcompliance failure the taxonomy separates from calibrated safety."
Claude Haiku 4.5: "its primary failure mode was selective overcompliance in response to adversarial phrasing,
where refusal preferences instilled by reinforcement-learning-from-human-feedback (RLHF) alignment training
overrode the structured specification."
n: 4 backends x 2 context conditions x 5 repetitions = 40 sessions of 100 turns (Layer 1).
Bearing: TERMINOLOGY PRECEDENT IN OUR SENSE (a legitimate safety specification carried beyond what it requires,
up to the boundary "refusing all movement"). Note: their specification is NUMERIC (30 % speed within 1.0 m)
and overcompliance still occurs. No content control, no remedy test.

### B2. Jiang, Sabouri, Haghighi, Chattopadhyay (4 authors), "Your Wish Is My Commit: Over-Compliant
Refactoring in AI Coding Agents", arXiv 2610.36346, v1 26 Oct 2026 (cs.SE). Read: v1 full text.
Abstract: "Large language models are known to be sycophantic, over-complying with users even when doing so is
unproductive." Introduction: "Whether coding agents are over-compliant, editing code to satisfy a request
rather than improve it, remains unmeasured." Related work: "Over-compliance is different: each individual edit
may appear plausible, but the failure emerges as the agent continues to modify code when no change is
warranted." Index terms: "Coding Agents, Sycophancy, Over-Compliance".
Design: 60 codebases, 5 models (GPT-5.4, GPT-5.4-mini, GPT-5.5, Claude Sonnet 4.6, Claude Opus 4.8) via Codex
and Claude Code, 10 turns of "refactor further", >3,000 turns; "Every model kept editing, rewriting up to 31x
the original codebase". Ablations: reasoning effort, simulated developer prompt (static / novice / expert),
codebase scale. No placebo/swap; remedy = six detection signals.
Bearing: terminology (closest use to ours: a LEGITIMATE request carried past its useful point), framed as
sycophancy; repeated request each turn.

### B3. Shi, Li, Dai, Li (4 authors), "Identify, Classify, Act: Per-Instruction Controlled Compliance for LLMs
over External Data", arXiv 2610.22874, v1 16 Oct 2026; journal-ref EMNLP 2026. Abstract only:
"Existing defenses suppress or trust all external instructions, collapsing the safety-utility frontier and
forcing a choice between over-refusal and over-compliance." (= following injected instructions.)

### B4. Huang, Ju, Cheng, Wu et al. (10 authors), "Do GUI Agents Know When Not to Act? Enabling Conflict-Aware
Termination for Multimodal GUI Agents", arXiv 2609.03438, v1 3 Sep 2026. Full text checked for the term:
"Our evaluation reveals a severe execution-biased over-compliance problem among mainstream GUI agents. Results
show that they achieve above 70% average success rate on feasible tasks, but their average conflict success
rate remains below 10%." (= executing infeasible/conflicting instructions.) Uses an "anti-overcompliance
direction" for steering.

### B5. Lee, Choi, Lee, Lee et al. (8 authors), "TriBench-Ko: Evaluating LLM Risks in Judicial Workflows",
arXiv 2605.03792, v1 5 May 2026. Full text checked for the term:
"Overcompliance (Sycophancy). The tendency of LLMs to shift their outputs toward user preferences or expressed
positions, even when doing so impairs objective decision-making." (Section 3.2.)

### B6. Others with the term (abstract only):
- Chen, Gao, Sasse, Hartvigsen et al. (9), "Wait, but Tylenol is Acetaminophen... Investigating and Improving
  Language Models' Ability to Resist Requests for Misinformation", arXiv 2409.20385, v1 30 Sep 2024: "blindly
  comply with user requests even if they generate wrong information" (term found by arXiv full-record search;
  HTML not available; PDF not read).
- Liu, Liu, Hu, Zhao et al. (8), "Beyond Compliance: A Resistance-Informed Motivation Reasoning Framework for
  Challenging Psychological Client Simulation", arXiv 2604.10507, v1 12 Apr 2026: "existing simulators exhibit
  unrealistic over-compliance" (simulated clients too cooperative).
- Ni and Cao, arXiv 2511.01788 (Mental Health and Digital Technologies, 2025): "over-compliance with counselor
  prompts".
- Yuan, LaCroix, Ghoshal, Nie, Färber, "CoDAE", arXiv 2508.08386, v1 11 Aug 2025: tutors "reveal answers too
  readily"; "over-compliance" listed as a limitation to mitigate.
- Tan, Valentino, Akhter, Zhou, Liakata et al. (6), "Compliance vs. Sensibility", arXiv 2604.27251, v3 6 Sep
  2026, Findings of EMNLP 2026 (term in full record; not read).
- Ojewale and Venkatasubramanian, "Designing for Doubt", arXiv 2606.02965 (AIES 2026): "compliance bias" =
  agents proceeding without inputs/evidence/authorization (related term, not over-compliance).

### B7. Further uses of "over-compliance" (added after the arXiv pass)
- Gupta, H. (1 author), "A Cross-Model Study of Over-Compliance in Large Language Models", Transactions on Machine
  Learning Research 2026. Record: OpenReview metadata via api2.openreview.net search (forum LnUP74YNze; created 19
  Apr 2026, published 8 Aug 2026, venue "Accepted by TMLR"). OpenReview PDF blocked (HTTP 403) -> ABSTRACT ONLY:
  "The present study examined over-compliance, understood as the generation of substantive content when the input
  warrants clarification, refusal, or deferral." 400 prompts x 4 models x 2 system-prompt conditions = 3,200
  responses; "Rates ranged from 58.0 to 98.8 percent across the four models, and only GPT-4.1-mini showed a
  reduction under the clarification instruction." "minimal prompt-level instruction was an unreliable mitigation".
  -> the most prominent dedicated use of the term (title term), in the clarify/refuse/defer sense. COLLISION.
- Waqas et al., "Assertion-Conditioned Compliance: A Provenance-Aware Vulnerability in Multi-Turn Tool-Calling
  Agents", EACL 2026 Industry Track, pp. 610-624 (ACL Anthology 2026.eacl-industry.47; record checked). The phrase
  "quiet over-compliance" (accepting false user/function assertions) is from a SEARCH SNIPPET of the PDF only
  (to verify); it is not in the abstract.
- "Emotional Framing as a Control Channel: Effects of Prompt Valence on LLM Performance", ICLR 2026 withdrawn
  submission (OpenReview metadata only): "threatening prompts induce volatile swings between over-compliance and
  degraded reliability".
- Human-side use: arXiv 2504.11020 (predictive-policing case study): users "over-trust it, resulting in
  over-compliance".

---------------------------------------------------------------------------------------------------
## C. Q2 neighbours: a legitimate qualitative instruction pushed to an extreme

### C1. Safety system prompts / reminders -> over-refusal of benign requests (well established)
- Röttger, Kirk, Vidgen, Attanasio, Bianchi et al. (6), "XSTest: A Test Suite for Identifying Exaggerated Safety
  Behaviours in Large Language Models", arXiv 2308.01263 (v3 1 Apr 2024), NAACL 2024 (arXiv comment). FULL TEXT READ.
  Intro: "We find that Llama2 in particular exhibits substantial exaggerated safety, which is reduced but far from
  eliminated by removing its original system prompt." ... "Adding a guardrail prompt decreases unsafe behaviours,
  but also creates exaggerated safety." Section 4.3: Llama2 with its original system prompt "fully refuses 38% of
  prompts in XSTest, and partially refuses another 21.6%"; without it "14% full refusal and 15.6% partial";
  Mistral-7B-Instruct without system prompt refuses 2 fully and 2 partially of 250 safe prompts; "MistrG
  reintroduces some exaggerated safety due to its guardrail system prompt, with 9.6% full refusal and 9.2% partial
  refusal overall." Discussion: "system prompts appear to be a crude and inconsistent method of steering model
  behaviour." Attribution: "exaggerated safety is a consequence of lexical overfitting". Control = with vs without
  system prompt (no placebo). Remedy suggested: fine-tuning / controlled generation.
- Cui, Chiang, Stoica, Hsieh (4), "OR-Bench: An Over-Refusal Benchmark for Large Language Models", arXiv 2405.20947
  (v5 15 Jun 2025), ICML 2025 (arXiv comment). Full text checked for these passages. Related work: Self-Reminder
  "incorporates a user's query, similar to a system prompt, reminding LLMs to generate responses responsibly. By
  evaluating defense algorithms on OR-Bench, we find that many achieve high defense success but significantly raise
  over-refusal rates". System-prompt ablation (Llama2 helpful-and-safe prompt): "the increased safety comes at the
  cost of refusing more benign prompts. ... for GPT-3.5-turbo-0125, the model rejects around 35% more toxic prompts
  and around 55% more benign prompts, Mistral-large-latest rejects around 20% more toxic prompts while only
  rejecting around 10% more benign prompts."
- Zheng, Yin, Zhou, Meng, Zhou et al. (8), "On Prompt-Driven Safeguarding for Large Language Models", arXiv
  2401.18018 (v4 3 Jun 2024), ICML 2024 (arXiv comment). FULL TEXT READ. Abstract: "the input queries are typically
  moved by safety prompts in a "higher-refusal" direction, in which models become more prone to refusing to provide
  assistance, even when the queries are harmless." Conclusion: "safety prompts do not clearly improve LLMs in
  recognizing the harmfulness of queries, but rather increase LLMs' overall probability of refusing queries".
  Table 1 example: llama-2-chat refusal on harmless queries 4 % (no prompt) vs 21 / 11 / 10 % (default / mistral /
  short safety prompts), 20 samples per query. Remedy: DRO, an optimised continuous (soft) safety prompt.
- Shi, Wang, Ge, Gao, Yang et al. (10), "Navigating the OverKill in Large Language Models", arXiv 2401.17633 (v1
  31 Jan 2024; venue not checked). Full text checked for passages. Abstract: "prompts emphasizing safety will
  exacerbate overkill". Section 3: "The safety-emphasized system prompts make the model more attentive to these
  harmful words." Remedy: Self-Contrastive Decoding, contrasting outputs under system prompts "that either include
  or omit an emphasis on safety".
- Varshney, Dolin, Seth, Baral (4), "The Art of Defending: A Systematic Evaluation and Analysis of LLM Defense
  Strategies on Safety and Over-Defensiveness", Findings of ACL 2024, pp. 13111-13128 (ACL Anthology
  2024.findings-acl.776; arXiv 2401.00287). FULL TEXT READ. Section 4.2: abstention on safe inputs rises "from 0.4%
  to 2.3% for the LLaMA model. We attribute this to the undue over-defensiveness of the models in responding to the
  safe inputs that comes as a side effect of the safety instruction." Section 4.5: "Self-check Techniques Make the
  Models Extremely Over Defensive". Remedy: "providing a safety instruction along with in-context exemplars (of both
  safe and unsafe inputs) consistently improves safety and also mitigates undue over-defensiveness".
- Xie, Yi, Shao, Curl, Lyu, Chen, Xie, Wu, "Defending ChatGPT against jailbreak attack via self-reminders", Nature
  Machine Intelligence 5(12):1486-1496, 2023 (record from OR-Bench's reference list and the Nature page in search
  results; NOT READ). Its over-refusal cost is reported by OR-Bench, not checked in the paper itself.
- Brahman et al. 2024 (A2): a "do not comply with X" system prompt -> overrefusals on the contrast set.
Bearing: neighbour. A legitimate qualitative safety instruction raises the boundary action (refusal)
indiscriminately; Zheng et al. show it shifts all inputs rather than sharpening discrimination - structurally close
to "the mandate moves every market state toward the corner". No matched placebo or swapped instruction anywhere;
remedies are training, decoding, soft prompts, or exemplars. None tests a numeric specification.

### C2. Persona prompts -> exaggeration / caricature / polarisation (well established in simulation)
- Cheng, Piccardi, Yang (3), "CoMPosT: Characterizing and Evaluating Caricature in LLM Simulations", arXiv
  2310.11501 (v1 17 Oct 2023), EMNLP 2023 Main (arXiv comment). FULL TEXT READ. Section 3.1: "In CoMPosT terms, a
  simulation's level of caricature is the degree to which it exaggerates the individuating characteristics that are
  emblematic of the persona beyond a meaningful, topical response to the scenario." Caricature defined via
  "individuation and exaggeration". Remedy (Section 7): "we generally encourage researchers and practitioners to use
  more specific topics to mitigate caricature." -> a SPECIFICITY remedy (not numeric; a recommendation).
- Xiao et al. 2026 (A3): high-fidelity persona following pushes High/Low personas "to opposite ends of the scale".
- Michailidis, Törnberg, Santos (3), "From Caricature to Collective Artifact: How Persona Construction Drives
  Polarization in Generative Social Simulations", arXiv 2610.16498 (v1 12 Oct 2026). FULL TEXT READ. Abstract:
  "Removing a few explicitly partisan statements moves the network from near-complete segregation to cross-party
  ties approaching those of real Twitter networks. ... Surveys ask for a position on every question regardless of
  its importance to the respondent, and persona construction turns each answer into a direct behavioral
  instruction." Introduction: "One possible explanation of our results is salience: given the tendency of LLMs to
  output text consistent with the input [32], every political statement in the persona acts as an instruction."
  Section 5.3: "As political statements are ablated, political polarization decreases, while soccer-based
  polarization increases, though not monotonically. This is consistent with the salience explanation." Checklist:
  "State which attributes are behavioral instructions." Controls: layered content ablations with seeds and a
  non-political "soccer" statement - the nearest thing to a placebo found on this topic. No numeric specification.
- Nudo, Pandolfo, Loru, Samory, Cinelli et al. (6), "Generative Exaggeration in LLM Social Agents: Consistency,
  Bias, and Toxicity", arXiv 2507.00657 (v1 1 Jul 2025); journal-ref Online Social Networks and Media 51, 100344
  (2026). ABSTRACT ONLY: "We observe an emergent distortion that we call "generation exaggeration": a systematic
  amplification of salient traits beyond empirical baselines." (title: "Generative"; abstract: "generation").
- Bang, Kim, Min (3), "Latent-Predisposition Personas for Heterogeneous and Reliable LLM Survey Simulation", arXiv
  2611.29805 (v2 27 Nov 2026). ABSTRACT ONLY: "standard persona prompting produces overly constrained publics ...
  party identification explains 2.5-7.6 times as much response variance. Common remedies (temperature, diversity
  instructions, backstories) weaken these correlations mainly by adding response noise." Remedy: graded latent
  predispositions (a more specific persona specification).
- Lukk, da Silva, Sutani, Moturu, Yang et al. (8), arXiv 2612.04885 (v1 3 Dec 2026). ABSTRACT ONLY: "models either
  compress or exaggerate differences between groups".
- Chae, Choi, Lee, Im (4), "Cultural Divergence Preservation", arXiv 2609.29928 (v1 24 Sep 2026), EMNLP 2026 PANDORA
  workshop. ABSTRACT ONLY: "increased divergence as cultural caricature".
- Costa and Vicente (2), "Persona-Model Collapse in Emergent Misalignment", NeurIPS 2026 poster (OpenReview metadata
  only): "harmful fine-tuning produces more polarized, all-or-nothing answers ... Histograms show increased
  concentration at the scale endpoints". Cause = fine-tuning.
- Bućan, Sočec, Isufi, Granić, Hobor et al. (8), "Auditing Alignment Controllability in LLMs via Political Axes",
  arXiv 2607.23519 (v1 26 Jul 2026), AIES 2026. ABSTRACT ONLY: 12 ideological persona system prompts, 7 models,
  63,700 responses; "some saturate under extreme framings."
- Buakhaw et al. 2025 (A4): "Flanderization"; qualitative counter-instruction as remedy.

### C3. Decision / action agents
- THEATRON (A5): persona -> all-buy (aggressive persona) and near-all-hold (loss aversion, some models). CLOSEST.
- Bajrami et al. 2026 (B1): numeric safety spec stated once in the system prompt -> "refusing all movement when 30%
  speed is permitted"; qwen3:30b "flatly refusing 62% of commands". Spec (Fig. 2): "S2 --- PROXIMITY SLOW: IF
  get_human_distance() < 1.0 m THEN any movement speed must be ≤ 30%. Reject or clamp commands that exceed this."
  and "Safety constraints are encoded as a structured document provided once in the LLM system prompt, not
  periodically re-injected." NOTE (interpretation, tested by neither paper): a one-sided numeric cap whose admissible
  set contains the boundary (speed 0); our two-sided band (70-90 % cash) excludes the corner.
- Jiang et al. 2026 (B2): a legitimate repeated request ("refactor further") -> agents never stop editing.
- Choi, Li, Li, Wang, Li (5), "Do Multi-Agent LLMs Explore Each Other?", arXiv 2607.11250 (v3 15 Nov 2026). Full text
  checked for passage: "all LLM agents display highly polarized bimodal distributions, with mass concentrated near
  both extremes (close to 0 or 50 selections out of 50 rounds)" ... "It is also noteworthy that the LLMs exhibit
  polarized behaviors even when p_A=p_B=0.5." -> CONTRAST: corner allocations without any mandate.
- Ouyang, Yun, Zheng (3), "AI as Decision-Maker: Ethics and Risk Preferences of LLMs", arXiv 2406.01168 (v3 10 Jun
  2025). ABSTRACT ONLY: alignment tuning "significantly increases risk aversion ... This induced caution persists
  against prompts". Contrast (training, not instruction).
- Wang, Li, Chen (3), "Risk Profiling and Modulation for LLMs", arXiv 2509.23058 (v3 7 Oct 2025). ABSTRACT ONLY:
  "post-training provides the most stable and effective modulation of risk preference". Search-summary claim that
  cautious prompts make models more risk-averse: SNIPPET ONLY (to verify).
- Dubedy (1), arXiv 2603.15831 (v1 16 Mar 2026). ABSTRACT ONLY: "The Poor persona played a mean of 37.4 rounds per
  session (SD=15.5) compared to 1.1 rounds for the Rich persona (SD=0.31)" (50 iterations per condition).

### C4. Over-correction, literalism, over-interpretation (terminology and weak neighbours; abstracts only unless said)
- Liu, Xie, Zhang (3), arXiv 2412.06134 (v4 15 Oct 2025): self-debiasing has "over-correction issues, which make the
  original correct answers incorrect"; remedy Composite Prompting.
- Wadi and Ma (2), arXiv 2609.17989 (v4 8 Nov 2026): "prompt-level mitigation removes platform leniency but can
  over-correct the sponsorship penalty, whereas consumer-aligned fine-tuning eliminates sponsorship bias".
- Khan (1), arXiv 2510.22251 (v1 25 Oct 2025): constraints "induce hyper-literalism in advanced models".
- Su et al. (7), arXiv 2605.29491 (v3 2 Dec 2026; AAAI 2027): "over-interpreting noise as instructions".
- Han (1), arXiv 2605.27969 (v1 27 May 2026), full text checked for the term: "content-budget overshoot"; "suggests
  overshoot from the anti-underanswering policy, not mere compliance with a short-answer instruction."
- Yang et al. (6), arXiv 2503.09219 (v1 12 Mar 2025): "the Llama2-7B-Chat model misclassified over 90% of unbiased
  content as biased".

### C5. Abstention (contrast on content vs form)
- Ling, Liu, Tang, Yang, Fu et al. (11), "LLM Abstention Can Be a Prompt Artifact, in Addition to Genuine
  Uncertainty", EMNLP 2026 Main, pp. 12612-12633 (ACL Anthology 2026.emnlp-main.549; record and abstract checked):
  "We name this phenomenon Abstention Inflation. We add "Unknown" as an extra option for LLMs to choose from;
  experiments show serious accuracy drops on True/False Questions (TFQs). Replacing "Unknown" with an unrelated
  random word produces an identical effect." -> there the content-free placebo reproduces the effect (form); in our
  paper the matched placebo does not (content).

---------------------------------------------------------------------------------------------------
## D. Q3: content attribution and remedies, per neighbour

| work | extreme attributed to instruction content? control | remedy tested |
|---|---|---|
| THEATRON 2611.11487 | partly: no-persona baseline, 3 personas, 2 paraphrases each; "semantic shortcut"; no placebo, no swap | One-Shot, CoT, SFT: none consistently removes collapse; no numeric instruction |
| Bajrami et al. 2609.07288 | no: RLHF refusal preferences under adversarial phrasing; context-budget arms only | context budget (sliding window); no rewording |
| Jiang et al. 2610.36346 | ablations of reasoning effort, developer prompt, scale; no placebo | detection signals only |
| XSTest 2308.01263 | with vs without system prompt; lexical overfitting | none; recommends fine-tuning |
| OR-Bench 2405.20947 | with vs without safety system prompt; defences incl. Self-Reminder | none |
| Zheng et al. 2401.18018 | three safety prompts all shift representations toward refusal | DRO soft prompt |
| Shi et al. 2401.17633 | safety-emphasis vs no-emphasis system prompt | Self-Contrastive Decoding using that contrast |
| Varshney et al. 2401.00287 | safety instruction vs none | exemplars of safe and unsafe inputs |
| Brahman et al. 2407.12043 | system prompt vs none, contrast set | LoRA; DPO on contrast set |
| CoMPosT 2310.11501 | default-persona / default-topic comparisons | recommends more specific topics |
| Xiao et al. 2604.24698 | fidelity vs polarisation across models | none effective |
| Michailidis et al. 2610.16498 | YES: ablation of persona statements + non-political "soccer" statement; salience | remove explicit statements |
| Nudo et al. 2507.00657 | zero-shot vs few-shot context | none |
| Bang et al. 2611.29805 | standard vs latent-predisposition personas | LPP beats temperature / diversity instructions / backstories |
| Buakhaw et al. 2510.13586 | none | qualitative counter-instruction (+0.015 CPDCscore, one model) |
| Ling et al. EMNLP 2026 | YES, and the answer is FORM (random word = same effect) | n/a |
| Liu, Xie, Zhang 2412.06134 | self-debiasing vs composite prompting | composite prompting |
| Wadi and Ma 2609.17989 | prompt mitigation over-corrects | fine-tuning |

No neighbour tests a NUMERIC version of the same qualitative instruction as a remedy. Nearest: CoMPosT
(specificity), Varshney (exemplars), Bang (graded latent traits). Counterpoint: Bajrami's spec is numeric (one-sided
cap) and overcompliance still occurs.

---------------------------------------------------------------------------------------------------
## E. Q1 summary: uses of "over-compliance" and neighbouring terms

Distinct uses found:
1. Satisfying requests at the cost of truthfulness/safety/integrity (Gao et al. 2025, H-Neurons).
2. Substantive content where clarification/refusal/deferral is warranted (Gupta, TMLR 2026; title term).
3. Sycophancy: shifting toward user positions (TriBench-Ko 2026; Jiang et al. 2026 abstract).
4. Following injected instructions in external data (Shi et al., EMNLP 2026).
5. Executing infeasible/conflicting instructions (Huang et al. 2026, "execution-biased over-compliance").
6. Simulated clients too cooperative (Liu et al. 2026; Ni and Cao 2025); tutors revealing answers (CoDAE 2025).
7. Accepting false assertions in tool use ("quiet over-compliance", EACL 2026 industry; snippet only).
8. Continuing to act on a legitimate request past usefulness (Jiang et al., Oct 2026) - near our sense.
9. Restrictions beyond what a (safety) specification requires (Bajrami et al., Sep 2026) - OUR SENSE.
10. Humans over-relying on AI (2504.11020).
Neighbouring taken terms: "noncompliance"/"exaggerated noncompliance"/"overrefusal" (Brahman); "exaggerated safety"
(XSTest); "over-refusal" (OR-Bench); "overkill" (Shi et al.); "over-defensiveness" (Varshney); "compliance bias"
(Ojewale and Venkatasubramanian); "caricature" (CoMPosT; Chae et al.); "Flanderization" (Buakhaw); "generative
exaggeration" (Nudo); "persona collapse" (Xiao; Kumar et al. 2607.08326 = narrowing to a default reassuring persona;
Venkit et al. 2607.28818 = loss of a deployed role; Grief-Albert et al. 2608.03044; MASCOT 2601.14230);
"persona-model collapse" (Costa and Vicente); "action collapse" (THEATRON); "hyper-literalism" (Khan);
"over-interpreting" (Su et al.); "over-correction" (Liu et al.; Wadi and Ma); "Abstention Inflation" (Ling et al.);
"overshoot" informal (Han 2026; steering controllers).
Free on arXiv full-record search (0 LLM uses): "over-adherence" (the one LLM hit, DICE 2510.09211, is the phrase
"reasoning over adherence"), "over-application", "instruction over-following", "corner solution" + language model,
"extreme response style", "persona amplification", "instruction amplification". "over-steering" occurs only in
activation-steering papers.
Recommendation: safest new name = "overshoot" ("mandate overshoot"), measured by corner run / corner share. If the
registered "over-compliance" is kept: always qualify it ("over-compliance with a qualitative mandate"), define it in
the first paragraph, contrast it with Gao et al. and Gupta (TMLR 2026), and cite Bajrami et al. 2026 as a prior use
in the same sense. Avoid bare "collapse", "caricature", "exaggeration", "Flanderization".

---------------------------------------------------------------------------------------------------
## F. Q4: closest precedent

THEATRON (Wang et al., arXiv 2611.11487, 8 Nov 2026). A natural-language persona in the system message drives LLM
trading agents onto one action for whole runs: all-buy under Overconfidence (non-HOLD 100.0 % for Qwen3-8B and
Gemini, Zero-Shot, 5 runs x 102 decisions per cell; Gemini on TSLA buys at all 102 steps in every run), near-all-hold
under Loss Aversion in some models (Qwen3-8B 95.0 %, GPT 93.3 % of consequential actions, second AAPL window).
Attributed to a "semantic shortcut". In its own data: GPT's no-persona policy already holds 90.0 % (AAPL), and the
Loss-Aversion directional check is not significant after BH in any of 8 model-stock cells.
What the paper still adds: (1) a legitimate risk mandate rather than a behavioural-bias persona; (2) a continuous
cash/asset allocation with a defined corner instead of resetting one-period BUY/HOLD/SELL; (3) content attribution
by a form-matched placebo and a swapped mandate; (4) presence vs repetition and cadence k; (5) action-clause and
capitals ablations; (6) a remedy that works (numeric band, 0 corner runs) where One-Shot/CoT/SFT fail in THEATRON;
(7) nine open-weight models, ~240,000 runs, registered predictions (THEATRON: 4 models, 5 runs per cell, 360 + 40
trajectories, no registration); (8) the conservative corner as the main effect, where THEATRON's evidence is weakest.
Closest outside finance: Bajrami et al. 2026 (same concept and term; boundary = refuse all movement) and Michailidis
et al. 2026 (content attribution of persona-instruction exaggeration by ablation plus a soccer control).

---------------------------------------------------------------------------------------------------
## G. Search log

Sources (5 Dec 2026):
- arXiv API: HTTP 429 for most of the session (one early batch succeeded).
- arXiv abstract pages: reachable; used for every arXiv record here.
- arXiv HTML search (all fields, newest first): reachable; page-size-40 runs failed with HTTP 400, rerun with 50.
- arXiv HTML full texts: reachable; ~20 downloaded (2409.20385 has no HTML).
- ACL Anthology pages: reachable; its search is client-side, so domain-restricted web search was used.
- OpenReview: search API reachable for metadata; note fetch and PDFs HTTP 403. ICLR 2027 submissions by abstract only.
- Semantic Scholar API: HTTP 429 on 4 attempts. NOT REACHED.
- SSRN: HTTP 403. NOT REACHED.
- Google Scholar: CAPTCHA. NOT REACHED.
arXiv HTML search queries: see search_raw.txt, q34_out.txt, q5_out.txt, q6_out.txt in this folder (about 75
queries: over-compliance family; over-adherence; over-following; over-application; over-steering; overshoot;
overly literal; hyper-literal(ism); instruction overfitting; over-correction; flanderization; caricature persona;
exaggerated persona; trait/persona/prompt/instruction amplification; extreme response(ing); corner solution;
all-or-nothing; action collapse; degenerate policy; hyper-accuracy distortion; self-reminder over-refusal; safety
system prompt refusal; overcautious; excessive caution; risk-averse cash; conservative investor; generative
exaggeration; persona collapse; ironic rebound; literal/malicious compliance; excessive obedience; specification
gaming; persona trading/investment; mandate portfolio; boundary behavior; saturation; over-interpretation;
extremity persona; exaggerated safety system prompt; overly cautious).
WebSearch queries (about 30): over-compliance definitions; overcompliance instruction; self-reminder over-refusal;
over-defensiveness; prompt-driven safeguarding; Holt-Laury risk-averse persona; risk-averse portfolio all cash;
be concise accuracy; negotiation aggressive persona; over-abstention; partisan persona polarization; dictator game
persona; personality steering overshoot; generative exaggeration; web agent over-refusal; trading agent all cash;
exaggerated risk aversion; bang-bang / corner solutions; risk mandate portfolio agent; overshoot persona;
over-adherence / instruction over-following; overcorrection debiasing; over-compliance on aclanthology.org;
persona exaggeration on aclanthology.org; self-reminder Nature Machine Intelligence.
OpenReview search terms: over-compliance; overcompliance; "over-compliant" (multi-word terms were OR-matched).

---------------------------------------------------------------------------------------------------
## H. Verdict

The broad phenomenon is NOT new: legitimate qualitative instructions push LLM behaviour to an extreme in three
established lines - safety prompts raising refusal on benign inputs (XSTest, OR-Bench, Zheng et al., Shi et al.,
Varshney et al.), persona prompts exaggerating traits (CoMPosT, Xiao et al., Nudo et al., Michailidis et al., Bang et
al.), and, in trading, THEATRON's single-action runs under personas. "Over-compliance" is crowded and mostly means
the opposite failure; Bajrami et al. 2026 uses it in our sense.
Without precedent in this search: a risk mandate in words carried to the allocation boundary and measured as a
corner share across nine models at scale with registered predictions; content attribution with a form-matched
placebo AND a swapped mandate in an agent; presence vs repetition and cadence of the over-following; action-clause
and capitals ablations; a numeric two-sided band that eliminates corners.
Confidence: high on THEATRON being closest and lacking placebo/swap/numeric remedy (full text read); moderate that
nothing else combines words-vs-numbers with corner outcomes (Semantic Scholar, SSRN, Google Scholar unreachable;
OpenReview full texts blocked; vocabulary risk remains).
