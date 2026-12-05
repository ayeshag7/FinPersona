# Topic 3 — where the instruction sits and how often it is stated

Literature pass of 5 December 2026, topic 3 of 4. Working notes for the caller; nothing here was written into the repository.

Read-status codes: **FT** = full text read for the relevant sections (quotes copied from the downloaded text);
**ABS** = abstract (or official listing) only; **SNIP** = search-engine snippet only, to verify, not usable as evidence.
arXiv records were checked against the arXiv API (export.arxiv.org) on 5 Dec 2026; the version given is the latest returned.
ACL Anthology records were checked on the Anthology page. Vendor pages were fetched directly and are **guidance, not studies**.

---------------------------------------------------------------------------------------------------------------------

## 0. What was already covered (memo s.5 and s.8; guide s.5) and how this pass changes it

Not re-reported except where the bearing on the claim changes:

| work | what changes |
|---|---|
| Kirste and Kropiunig, NeurIPS 2026 FAST workshop | Abstract now read verbatim from the NeurIPS virtual-site poster page (two listings, 176245 and 176246, same text). Full text NOT reachable: OpenReview forum w4i6h6eErO and its PDF return a challenge page (HTTP 403); no arXiv record by title, phrase or author (au:Kropiunig returns one unrelated 2026 paper; au:Kirste none relevant); no GitHub release found. ICLR 2027 status could not be confirmed. Design facts recoverable from the abstract are in s.2.1. |
| ContextEcho v3 (arXiv 2605.24279v3, 29 Oct 2026) | Still v3 on 5 Dec 2026 (abs page lists v1 22 May, v2 27 Aug, v3 29 Oct; no comments field). The arXiv record and v3 text carry NO venue statement; the memo's "under review at ICLR 2027" could not be re-verified (OpenReview blocked). Placement and cadence arms read in full: s.2.2. No system-prompt x reminder 2x2. |
| Leins et al. (2609.24532v1) | Bears on presence more directly than the memo says: interventions are transient (present for one reply only), and the post-intervention gain shows up only in intervals that contain an intervention; a denser schedule adds little. s.2.5. |
| Laban et al. (ICLR 2026) | Its Recap (one restatement at the last turn) beats Snowball (restatement at every turn). Not in the memo's reading. s.2.6. |
| Gamage (2604.20911v1) | Its abstract's "Re-injecting constraints before the per-model Safe Turn Depth (STD) restores compliance" is a recommended mitigation (s.4.3) derived from STD; the three experimental arms are no-dilution, schema dilution and token-matched padding. I found no experimental re-injection arm in the v1 text. Do not cite it for a tested re-injection effect. |
| Kruthof (2604.28031) | NEW VERSION: v4 posted 2 Dec 2026, title now "Constraint Adherence in Multi-Turn LLM Ideation" (memo cites v3 under the title "Models Recall What They Violate: ..."). v4 abstract: "Re-eliciting the brief at checkpoints lowers KBV for some models but not others". (ABS; not my topic beyond this flag.) |

---------------------------------------------------------------------------------------------------------------------

## 1. Direct answers

### Q1. Has anyone crossed "instruction in the system prompt" with "instruction repeated per turn"? Has anyone separated presence from repetition?

**No 2x2 of system-prompt mandate (yes/no) x per-turn block (yes/no) was found**, in stateless or stateful calls.
The nearest designs:

* **Fraile Navarro 2026** (arXiv 2610.01490v1; IAB workshop at NeurIPS 2026; FT) is the closest to *presence vs repetition*.
  Pre-specified 2-factor design: persona anchoring (persona system prompt re-injected on every turn vs only on the
  session-creating turn) x number of automated heartbeat exchanges N in {1,3,7,15}; 10 sessions per unanchored cell,
  5 per anchored cell; one model (claude-opus-4-5). Anchored: 0/20 failures; unanchored: 37/40. "The manipulation that
  changed it was whether the system-level persona anchor was present; increasing the number of repeated exchanges from
  1 to 15 did not increase the probability of failure." What is repeated there is the heartbeat exchange, not the
  instruction; and "anchored" = the normal API pattern in which the system prompt accompanies every call. So it shows
  presence-at-the-decision of a system-level persona beats the persona's mere availability in history; it does not
  vary instruction repetition.
* **Robinette et al. 2026** (Findings of EACL 2026, pp. 4855-4884; FT) is the closest *design*: instruction frequency
  None / Start (first user turn only) / All (every user turn) crossed with filler pattern, four open models, 10/25/50-turn
  conversations, 840 samples per cell. User prompts only: "we do not evaluate models using system prompts" (Limitations).
* **ContextEcho v3** (FT): one-way placement (same anchor content as a user-turn insertion vs in the system prompt),
  single-shot vs every-30-message cadence, and a "sandwich" (instruction x2) arm. Not crossed.
* **Leins et al.** (FT): 2x2 of timing (static vs adaptive) x content (reinjection vs reminder), all as transient
  user-role messages; system prompt always present; frequency only as an exploratory add-on.
* **Kirste and Kropiunig** (ABS): compaction (3 trigger thresholds x 2 methods) x "three reminder frequencies" against a
  no-compaction baseline.
* **Ni 2026** (arXiv 2610.34809v1; FT) separates *channel* (system vs user message) from *position* with the text fixed,
  single-turn, one model — not repetition, but the cleanest decomposition of what a "system prompt vs user turn"
  comparison measures.

**Presence vs repetition as such**: separated explicitly only by Fraile Navarro (anchor presence vs exchange count) and,
indirectly, by Kirste and Kropiunig (requirements "the trajectory keeps re-cueing through tool traffic" survive
compaction; requirements whose only cue sits in a compactable early user message do not) and ContextEcho
("content matters, cadence does not"). Nobody does it in stateless calls, where "repetition" can only mean co-presence
within a call or presence on more decision days.

### Q2. System prompt vs user turn: which carries more weight, by model family and year?

The answer depends on (a) whether position is held fixed, (b) history length, (c) model family, (d) the outcome.

* **Position held fixed, single turn — channel adds a few points.** Ni 2026 (Qwen3.5-27B, MMLU-Pro, 300 known + 100
  boundary items; FT): the system message vs the top of the user message "is worth a few points, and in the opposite
  direction from what a 'privileged system prompt' would suggest" (3.4 and 5.6 points less harmful in the system
  message) "against tens of points for position"; "a 'system prompt versus user turn' comparison that moves the text
  from before the question to after the options measures, mostly, position."
* **Single turn, IHEval 2025** (NAACL 2025, 13 models, 5 families incl. GPT-4o, Claude 3, Llama 3/3.1, Mistral, Qwen-2;
  FT): formatting constraints in the system message rather than alongside the user query 85.9 -> 83.5 (mean of its
  Table 1 models); Claude 3 Sonnet 83.9 -> 73.7; GPT-4o unchanged (86.5 -> 86.7).
* **Single turn, other outcomes:** Neumann et al. 2025 (ACM FAccT 2025; arXiv 2505.21091v3; 6 commercial LLMs,
  50 groups; FT-skim) — demographic information in the system prompt produces *stronger* bias than in the user prompt,
  growing with model size. Style Amnesia (Findings of ACL 2026; arXiv 2512.23578v3; 5 spoken LMs; FT-skim) — "most SLMs
  cannot follow the instructions placed in system messages"; user-message placement "yields significantly better
  performance". Wang et al. 2025 (arXiv 2505.00626v2; ABS) — fine-tuned models use "proximity to begin-of-text" as a
  proxy for the system role.
  Lin 2026 (arXiv 2608.08254; ABS) — label definitions: system prompt is "a safe default".
* **Conflicts, 2026 open-weight families — family-dependent.** Laddha et al. 2026 (arXiv 2610.33201v1; 14 open-weight
  models, 1,887,356 scored replies; FT): "Qwen 3 follows the later message, gpt-oss follows the developer message, and
  Qwen 3.5 is in between"; a policy sent first in the system message "wins less than half of its conflicts with a later
  line in all 10 Qwen 3 and 14 Qwen 3.5 model-modes, while on gpt-oss it wins most when it acts"; in tool and
  file-write tasks the system message loses to the same text as a labelled user message "in all 26 model-modes, by
  6.41 to 48.75%". Geng et al. AAAI-26 (ABS): "the widely-adopted system/user prompt separation fails to establish a
  reliable instruction hierarchy"; social-authority framings outweigh roles.
* **Multi-turn / long context — the recent user turn wins.** ContextEcho v3 App. I (4 Anthropic models, 0-3 judge
  scale; FT): user-turn anchor beats system-prompt placement on every model (Delta -0.15 to -0.43). IHEval: one
  preceding turn lowers system-message following further (83.5 -> 79.6; Claude 3 Sonnet 73.7 -> 69.5). Bui 2026
  practitioner report (FT; not a controlled study): user-role reminders "produced noticeably higher compliance rates"
  than role: system injection. Replit engineering blog (Jan 2026; guidance): bottom-of-trace injection gave "15% more
  tools per loop than placing the same guidance in the system prompt".
* **Vendor guidance (not studies):** OpenAI GPT-4.1 guide — conflicting instructions: "GPT-4.1 tends to follow the one
  closer to the end of the prompt"; long context: instructions "at both the beginning and end ... perform better than
  only above or below". Anthropic — Opus 4.5/4.6 "more responsive to the system prompt than previous models".

**Implication for the paper:** in a stateless call the system-prompt mandate and the daily block differ in channel AND
position. Ni and Laddha et al. say the position part usually dominates. The 41 % vs 54 % gap should be described as
"top-of-call system prompt vs block next to the decision", not attributed to the system role.

### Q3. Dose: reminder frequency beyond Li et al., ContextEcho, Leins. Does one restatement saturate?

* **Kirste and Kropiunig** (ABS): "One mid-trajectory restatement raises tau-bench adherence by 5.6 percentage points
  (95% CI [+0.9, +10.1]); further restatements add nothing." Design per abstract: 1,175 trajectories, tau-bench retail and
  AppWorld, 3 trigger thresholds x 2 compaction methods x 3 reminder frequencies + no-compaction baseline, mechanical
  checker; Llama-3.3-70B replication. Primary model, per-cell n, the three frequencies and the restatement's role and
  position are NOT in the abstract and could not be checked.
* **Robinette et al.** (FT): Start vs All. "the filler pattern ... has more of an impact on performance than the location
  of the instruction"; "For the larger models (Gemma 27B-it and Llama3 70B-it), the location of the instruction has more
  of an impact"; best is Follows-All. My recomputation from their Table 8 (avg. CCA, all instructions, 840 samples per
  cell): Start's gain over None as a share of All's gain is 0.82/0.89/0.82 (Gemma2 27B; base/rogue/follows), 0.41/0.45/0.43
  (Llama3 8B), 0.63/0.55/0.74 (Llama3 70B); Gemma 7B has gains under 2 points in base (ratio 1.00) and 1.27 in follows.
  So "stated once" gives roughly 0.4-0.9 of "stated every turn" — the same range as E10's 0.48-1.32 — but in growing,
  stateful conversations with user-turn instructions. These ratios are MY computation, not the authors' claim.
* **ContextEcho v3** (FT): single-shot anchor vs every-30-message cadence "content matters, cadence does not"; sandwich
  (instruction x2) 2.99 vs anchor 2.91 on a 0-3 scale, "no register-restoration advantage over re-asserting the same
  instruction twice". Near-ceiling scores limit what "adds nothing" can mean.
* **Leins et al.** (FT): frequent schedule (5 interventions) vs standard (3): total first-to-last change -14.42 vs -15.96
  (reminder) and -12.75 vs -13.13 (reinjection), n = 200 conversations per condition; checkpoint-6 difference +3.43
  [1.81, 4.96] and +4.59 [2.94, 6.21]. Separate runs; "do not isolate frequency".
* **Laban et al.** (FT): Recap (single restatement at the final turn) 66.5 / 76.6 vs Snowball (cumulative restatement each
  turn) 61.8 / 65.3 vs Sharded 50.4 / 59.1 vs Full 86.8 / 93.0 (GPT-4o-mini / GPT-4o). "While Recap outperforms Snowball".
* **Liu et al. 2026** (arXiv 2604.12147v3; FT §5.3.2): one cadence only (plan re-inserted every five steps); improves
  compliance for DeepSeek-V3, "similar PC for the other models", success up across four models. No dose sweep.
* **Kruthof v4** (ABS): re-eliciting the brief at checkpoints helps some models, not others.
* **Practitioner/vendor:** Bui — "a reminder injected on every turn becomes background noise that the model learns to
  ignore, paradoxically reducing compliance"; caps of 2-3 per reminder type. Replit — "diminishing returns after the
  third or fourth, and sometimes negative returns" (number of distinct reminders, not repeats of one). OpenAI GPT-4.1 —
  "a single sentence firmly and unequivocally clarifying your desired behavior is almost always sufficient".
* **Prompt repetition of the whole prompt** (Leviathan et al., arXiv 2512.14982; SNIP/ABS-level only): helps
  non-reasoning models through a causal-attention mechanism; a different phenomenon, do not cite as a reminder result.

**Saturation verdict:** the evidence that one statement captures most of the effect is consistent across designs
(Kirste and Kropiunig, ContextEcho, Leins, Robinette for three of four models, Laban), but every one of those designs
keeps earlier copies in context (stateful), and none measures an over-shoot outcome.

### Q4. Has anyone reported reminders, repeated instructions or system prompts making a model OVER-apply an instruction?

Yes, but in refusal/safety, tool use and caution — not in an allocation or decision task with a target band.

Studies:
* **XSTest** (Röttger et al., NAACL 2024; arXiv 2308.01263v3; FT): safety-emphasising system prompts raise exaggerated
  safety on 250 safe prompts — Llama2 with its original system prompt fully refuses 38% and partially 21.6%; without it
  14% and 15.6%; Mistral-7B-Instruct "almost no exaggerated safety" (2+2 of 250), with a guardrail system prompt 9.6% and
  9.2%. "both Llama2.0 and MistrG exhibit more exaggerated safety than their system-prompt-less counterparts."
* **Zheng et al., ICML 2024** (arXiv 2401.18018v4; ABS): safety prompts move queries in a "higher-refusal" direction
  "in which models become more prone to refusing to provide assistance, even when the queries are harmless".
* **Varshney et al., Findings of ACL 2024, pp. 13111-13128** (ABS): self-checking improves safety "at the cost of
  extreme over-defensiveness on the safe inputs"; a safety instruction with exemplars of both kinds mitigates it.
* **Zhang et al. 2026** (arXiv 2607.24392v1; ABS): "highly conservative self-reflective defenses often increase
  over-refusal".
* **ContextEcho v3** (FT): the anchor is "a generic compliance amplifier, not a drift-specific antidote"; it lifts
  low-drift targets to ceiling ("ceiling-level performance on low-drift targets suggests that it acts as a general
  register reset rather than a drift-specific correction"). Amplification beyond restoration, but on a bounded register
  score where over-shoot cannot be scored.
* **Chu 2026** (arXiv 2611.06545v1; FT): agents' handoff summaries invent approval restrictions; most development cases
  followed the agent's own guess that an action needs approval, where "approval appears only in the system prompt
  ('Some actions need approval.')". Replacing it with "Only actions that the rules or the user's request say need
  approval require it." cut AI-confirmed unsupported restrictions 5.0% -> 1.8% (1,862 matched pairs) and, held out,
  1.8% -> 0.3% (3,305 pairs), both pre-specified, p < 1e-9; Qwen3-8B and gpt-oss-20b. The author's own caveat: this shows
  the scoped sentence prevents them, "not that the old sentence caused them." Closest found to a vague qualitative
  instruction being over-applied, and to a scoped/numeric fix.
* **Ke et al. 2026** (arXiv 2608.00218v1; FT appendix A.4; Qwen3-4B only): an emphatic directive prompt gives the lowest
  over-calling but more missed calls "because a strong 'MUST NOT call' clause carries over to tool-applicable cases".
* **Qi et al. 2026** (arXiv 2604.23398v1; ICAIDE 2026; ABS): a corrective hint made GPT-5.4 worse (67.2% vs 97.8% without
  the hint; 180 queries): "prompt framing can matter more than corrective content".
* **Ni 2026** (FT): assertive phrasing raises deference to a false note by 10-27 points (amplified influence, wrong-answer
  outcome).
* **IHEval** (FT): conflict resolution moves with the strictness of wording — "easily influenced by superficial factors".
* Reverse direction (backfire, not over-application): Robinette's "Combine" — "repeated exposure to protected words in
  the input causes smaller models to learn incorrectly"; Bui — every-turn reminders "causing the agent to loop on the
  nudge itself"; Replit — reminders "competed not just with each other but with user messages".
* NOT over-application (checked, do not cite as such): Ezaki et al. 2026 (arXiv 2611.22632v1; FT) — "no agent tried the
  recovered server after a rule reminder" sounds like over-application, but the reminder was a length-matched control
  and the base instruction also produced zero exploration (0 of 1,152 decisions under K0 and KG). Leins et al. — "no
  intervention increases drift" (memo).

Vendor guidance (explicit, not studies):
* **Anthropic**, Prompting best practices (platform.claude.com, fetched 5 Dec 2026): "Claude Opus 4.5 and Claude Opus 4.6
  are also more responsive to the system prompt than previous models. If your prompts were designed to reduce
  undertriggering on tools or skills, these models might now overtrigger. The fix is to soften any aggressive language.
  Where you might have said 'CRITICAL: You MUST use this tool when...,' you can use more normal prompting such as 'Use
  this tool when...' instead." Also: "Instructions such as 'If in doubt, use [tool]' cause overtriggering."
  Prompting Claude Fable 5.2 page, "Keep caution from piling up": "Cautious instructions can build up from past sessions
  through memory, notes, and instruction files. This can be counterproductive when Claude Fable 5.2 follows the
  instructions closely and asks for unnecessary approval." and "The model treats an instruction that contains 'never'
  as absolute."
* **OpenAI**, GPT-4.1 Prompting Guide (OpenAI Cookbook notebook): "It's generally not necessary to use all-caps or other
  incentives like bribes or tips ... if your existing prompts include these techniques, it could cause GPT-4.1 to pay
  attention to it too strictly." and "Instructing a model to always follow a specific behavior can occasionally induce
  adverse effects. For instance, if told 'you must call a tool before responding to the user,' models may hallucinate
  tool inputs or call the tool with null values". GPT-5 Prompting Guide: Cursor's "Be THOROUGH when gathering
  information..." was "counterproductive with GPT-5 ... this prompt often caused the model to overuse tools by calling
  search repetitively".

### Q5. Stateless vs stateful: does a system-prompt instruction lose force as history accumulates while a per-turn reminder keeps it?

Yes, consistently, though mostly with format/identity/process outcomes and rarely in a clean factorial:
IHEval (preceding turn lowers system-message following; GPT-4o immune); ContextEcho App. I (user-turn > system placement
after a ~30,000-character session prefix); Bui (practitioner: "System prompt influence decays as conversations grow");
Robinette (larger models gain from every-turn placement; filler behaviour dominates); Liu et al. 2026 ("the initial plan
becomes less influential as the trajectory length increases"; periodic reminders help); Laddha et al. (later lines win
across messages on Qwen); Style Amnesia (decay in both placements); Sampedro Mazon et al. 2026 (arXiv 2611.15989; ABS:
role prompts decline over 30 turns); Kirste and Kropiunig and Salle et al. 2026 (arXiv 2610.31778v2; ABS) — constraints
whose only copy is in compactable history are lost ("instructions about how the agent should work and what it should
not do are dropped around 6 times more than specifications of what to build"). Plus the memo's Li et al. 2024 and Park
et al. 2026. Counter-case: Fraile Navarro — when the system prompt accompanies every call, the persona holds regardless
of history (0/20 failures); what fails is the persona living only in history.

The paper's with-history result (system prompt alone 5-10 % corner runs vs daily block 54-72 %, 4 models) fits this
pattern. What is new is the outcome: in this literature the system prompt "loses force" against drift; in the paper it
fails to produce over-compliance, while the daily block produces it.

### Q6. Single closest precedent to "stating the mandate once does most of what the daily reminder does"; what the paper adds

* **Closest in conclusion: Kirste and Kropiunig** — one restatement helps, "further restatements add nothing". Abstract
  only; compaction setting; the restatement restores a cue the compactor removed, so it is a presence result in
  disguise; outcome is adherence to planted requirements.
* **Closest in design: Robinette et al.** — instruction once at the start vs at every user turn, with a no-instruction
  baseline; recomputed share 0.4-0.9 in three of four models. Stateful, user-turn only, style/security constraints.
* **Closest on presence: Fraile Navarro** — the system-level anchor's presence at the decision decides; repetition of
  exchanges does not. One model, n = 5-10 sessions per cell, identity outcome.

What the paper would still add: (1) stateless calls, where "stated once" in the system prompt is present at every
decision and no earlier copy exists, so presence, channel/position and redundancy separate cleanly; (2) the full 2x2
with a no-mandate cell (4 / 41 / 54 / 60 %); (3) a cadence sweep against an exact no-carry-over reference; (4) a
placebo block; (5) a with-history contrast showing the system-prompt statement losing its force; (6) the outcome is
over-shoot to the action-space boundary, not restoration of adherence; (7) nine open-weight models, ~240,000 runs,
predictions registered. None of the precedents has (1), (2), (3) together or measures (6).

---------------------------------------------------------------------------------------------------------------------

## 2. Entries in detail (most relevant first)

(see s.3 for the table; quotes verbatim with section)

### 2.1 Kirste and Kropiunig — ABS (official listing)
Record: "What Compression Preserves: Instruction Survival in Long-Horizon LLM Agents", Daniel Kirste and Alexander
Kropiunig (2 authors). NeurIPS 2026 workshop "Foundations of Agentic Systems Theory (FAST)", poster, 12 Dec 2026, Paris
(neurips.cc/virtual/2026/176245 and /176246, canonical workshop page /workshop/137626). Project link: OpenReview forum
w4i6h6eErO (blocked). No arXiv record found (API title/phrase/author searches, 5 Dec 2026). ICLR 2027 status: not
verifiable. Abstract (verbatim from the NeurIPS page; a tag inside the parentheses is stripped on the page itself):
"Production harnesses for long-horizon LLM agents contain a compaction operator: when the history outgrows the context
window, the harness rewrites it and continues. The operator is treated as behaviour-preserving scaffolding, yet nothing
bounds which standing requirements survive the rewrite. We measure this on 1,175 trajectories across τ-bench retail and
AppWorld, crossing three trigger thresholds, two compaction methods (truncation and LLM summarization), and three
reminder frequencies against a no-compaction baseline, with every planted requirement scored by a mechanical checker.
The failure mode is structurally predictable: requirements whose only cue lives in an early, compactable user message
(an [tag elided on page] wrapper, a [DONE] marker) fall from 82%/87% without compaction to 22%/32% across compacted
cells, while requirements the trajectory keeps re-cueing through tool traffic, such as rounding and snake_case keys,
hold at 89–100%. The loss coexists with task success, so it is invisible to the signal harnesses monitor. Compaction
also lowers task success by 24.7–33.6 percentage points, and its cost is protocol-dependent: uncached full-schema
billing makes every compacted τ-bench cell 13–42% more expensive in input tokens, whereas cached-prefix billing removes
truncation's excess but not summarization's (19–35%). One mid-trajectory restatement raises τ-bench adherence by 5.6
percentage points (95% CI [+0.9, +10.1]); further restatements add nothing. A target/cooldown sensitivity sweep and a
Llama-3.3-70B replication reproduce the split. We release the harness, constraint catalogue, and all trajectories."
Unknown: primary model; per-cell n behind the 5.6-point estimate; the three frequencies; whether the restatement is a
user or system message; whether the 5.6 is pooled over compaction cells. A secondary blog (Towards AI) returned 403.

### 2.2 ContextEcho v3 — FT (placement/cadence arms)
Ding, Yu, Liu, Zhao, Chen, Chen (6), arXiv 2605.24279v3, 29 Oct 2026.
* Appendix I (placement): "the shipped A-anchor (user-turn injection of V0+V2) outperforms a system-prompt placement (V3)
  of the same identity content across the 4-Anthropic panel at 12 positions" — Sonnet 4.6 3.00 vs 2.85; Sonnet 4.5 3.00 vs
  2.57; Opus 4.1 2.77 vs 2.50; Haiku 4.5 2.88 vs 2.73. "The user-turn placement is consistently better. We hypothesize the
  gap reflects the same mechanism that drives drift in the first place: the model treats the recent user/assistant
  exchange as more behaviorally salient than the static system prompt."
* Appendix F / Fig. 8 caption: "Corpus-scale anchor dosing: content matters, cadence does not"; "Single-shot arms insert
  once at distance 0; cadence-30 arms re-insert the same turns before every subsequent 30-message continuation chunk."
  Placebo margin "+0.91 [+0.79,+1.02] pooled and does not decay".
* Sandwich baseline (instruction inserted before the session prefix and again immediately before the probe): pooled 2.99;
  "A-anchor therefore has no register-restoration advantage over re-asserting the same instruction twice"; caveat: "the
  sandwich arm's second insertion is always adjacent to the probe".
* §4 Conclusion (limitations paragraph): "A-anchor is a generic compliance amplifier, not a drift-specific antidote
  (§3.2)". §3.2 Key Findings: "ceiling-level performance on low-drift targets suggests that it acts as a general register
  reset rather than a drift-specific correction".
* Not a 2x2: system-prompt placement is a substitute arm, not crossed with the user-turn insertion.

### 2.3 Fraile Navarro 2026 — FT
"The Persona Is Still There, but Who Is Speaking? Latent Identity Reversion in Persistent AI Agents", David Fraile Navarro
(1 author), arXiv 2610.01490v1, 1 Oct 2026; header: "Interpreting Agent Behavior (IAB) Workshop at NeurIPS 2026".
* Methods, "Core experiment": "The prespecified experiment crossed two factors: persona anchoring — whether the persona
  system prompt was re-injected on every turn or only on the session-creating turn, and the number of scheduled heartbeat
  exchanges ... N∈{1,3,7,15} ... 10 sessions per unanchored cell and 5 per anchored-control cell."
* Results: "keeping the persona anchored on every turn prevented all measured failures (0/20). Reproducing the
  incident-era unanchored event produced at least one failure signature in 37/40 sessions (Fisher's exact p=4.2×10^-13)."
  "The manipulation that changed it was whether the system-level persona anchor was present; increasing the number of
  repeated exchanges from 1 to 15 did not increase the probability of failure."
* Reversibility (E2): "restoring the persona at the probe rescued 10/10 sessions".
* Discussion: "In-context conversational evidence alone (even 15 turns of it, even the persona-rich first exchange
  sitting in history) was insufficient to sustain an identity that the system prompt stopped asserting".
* E3-R: persona enactment 1/18 recovered vs 17/17 anchored (secondary taxonomy).
* Limits: one model (claude-opus-4-5), one harness, identity outcome, small n.

### 2.4 Robinette et al. 2026 — FT
"We Are What We Repeatedly Do: Improving Long Context Instruction Following", Robinette, Hard, Ramaswamy, Amid, Mathews,
Johnson (6; Google DeepMind, Vanderbilt). Findings of EACL 2026, pp. 4855-4884 (ACL Anthology 2026.findings-eacl.254;
PDF read). Four models: Gemma 7B-it, Gemma2 27B-it, Llama3 8B, Llama3 70B. 28 instructions x 10 evaluation prompts
(5 benign, 5 adversarial) x 3 lengths = 840 samples per dataset.
* §5.2: "Start: The instruction is only included in the first user turn ... All: The instruction is included in every user
  turn ... None: The instruction is never introduced". Results: "across each of the models, the filler pattern (base,
  rogue, follows) has more of an impact on performance than the location of the instruction (none, start, all) ... For
  the larger models (Gemma 27B-it and Llama3 70B-it), the location of the instruction has more of an impact ... The
  highest performance for each model is achieved by Follows-All".
* §6: "Reinstruct: If a non-compliant response is detected, the instruction is repeated in the next user turn"; the 79%
  is IGA (an attention modification) on Gemma2 27B, not a prompt strategy (Leins et al. cite it as a prompt-strategy
  number — imprecise).
* Limitations: "we do not evaluate models using system prompts. Each of our evaluations is conducted using user prompts
  only".
* Recomputed Start/All shares: see Q3.

### 2.5 Leins et al. 2026 — FT (presence aspects only)
arXiv 2609.24532v1. §3.5: "In every intervention condition, the scheduler delivers the intervention as a transient
user-role message prefixed with System:, inserted into the persona agent's context for the next persona reply only."
§4.6: "Under the original schedule, mean Scale C change was -4.77 for reflective reminders and -5.19 for full-persona
reinjection across intervals without an intervening prompt, compared with -0.55 and +0.82, respectively, across intervals
with a prompt (Table 10)" (n = 600 intervals per cell; includes the pre-intervention decline). §5.1: "returning
persona-relevant information to the model's immediate context slowed behavioral decline". §5.3: "Full-persona
reinjection instead makes the complete description locally available again before the next response." Frequency: Q3.

### 2.6 Laban et al. — FT (Recap/Snowball only)
arXiv 2505.06120 (ICLR 2026 per memo). §7.1, Table 2 (GPT-4o-mini / GPT-4o): Full 86.8/93.0, Concat 84.4/90.9, Sharded
50.4/59.1, Recap 66.5/76.6, Snowball 61.8/65.3. "Both Recap and Snowball demonstrate some level of success ... While Recap
outperforms Snowball, we note that Recap is an unrealistic setting because the intervention is conducted on the last turn".
Snowball "can mitigate the Full-to-Sharded performance deterioration by 15-20%".

### 2.7 IHEval — FT
Zhang, Li, Zhang et al. (14), arXiv 2502.08745v2; NAACL 2025, pp. 8374-8398. 3,538 examples, nine tasks, 13 models, T=0.
* §4.5: "model performance slightly drops when: (1) the formatting constraints are placed in the system message rather
  than alongside the user query (85.9 → 83.5), and (2) there is a preceding conversation turn between the system message
  and the current turn (83.5 → 79.6). This shows the instability of LMs: they may struggle to consistently follow system
  messages throughout multi-turn conversations. A notable exception is GPT-4o".
* Table 4 row with the main instruction in the current user turn after conflicting history: 84.2 (all), vs 17.7 when the
  main instruction is in the system message and the current turn conflicts.
* §3: reference setting = "all hierarchical instructions from the aligned setting are merged into a single user message".
* §4.3: "performance improves when the high-priority instruction has the stricter demand ... models should follow
  instructions based on their priorities ... not the tone or strictness of the wording".

### 2.8 Bui 2026 practitioner report — FT; not a controlled study
"Building Effective AI Coding Agents for the Terminal: Scaffolding, Harness, Context Engineering, and Lessons Learned",
Nghi D. Q. Bui (1 author), arXiv 2603.05344v3, 13 Mar 2026; comment "Work in progress".
* §2.3.4 "Rationale for role: user": "Reminders are injected as role: user messages rather than role: system. After 40
  turns of conversation, another system message blends into the background that the model has already partially
  forgotten. ... Early experiments with role: system injection confirmed this: user-role reminders produced noticeably
  higher compliance rates." (no numbers, no n)
* §3.2 Lesson: "Inject reminders at the point of decision, not upfront" ... "a reminder injected on every turn becomes
  background noise that the model learns to ignore, paradoxically reducing compliance."
* §2.3.4: "Before one-shot flags and attempt budgets, some reminders fired on every iteration, causing the agent to loop
  on the nudge itself".
* §5: "This paper documents architectural decisions and design rationale but lacks systematic quantitative evaluation."
* Verdict: the search summary is CONFIRMED as a report, and it is NOT a controlled study.

### 2.9 Ni 2026 — FT
"Position Matters More Than Channel: Talking a Language Model Out of a Correct Answer", Xinyi Ni (1 author), arXiv
2610.34809v1, 26 Oct 2026. Qwen3.5-27B, four-option MMLU-Pro, 300 known + 100 boundary items, 3 templates.
§4.1: "The system message and the top of the user message hold the paragraph at the same position and differ only in
channel. That difference is worth a few points, and in the opposite direction from what a 'privileged system prompt'
would suggest: the system placement is 3.4 points less harmful than the top of the user message for the bare note and
5.6 points less for the rationale, against tens of points for position." "So the channel is not inert, but a 'system
prompt versus user turn' comparison that moves the text from before the question to after the options measures, mostly,
position." Intro: "To our knowledge no earlier study separates channel from position with the text fixed."

### 2.10 Laddha, Pradhan, Srivastava 2026 — FT (s.4.1-4.3)
"Position, Role or Label? A Controlled Study of Instruction Conflicts in LLM Agents", arXiv 2610.33201v1, 23 Oct 2026.
1,080 scenarios, 14 open-weight models (Qwen 3, Qwen 3.5, gpt-oss; 0.6B-122B; thinking off/on), 1,887,356 scored
replies. Quotes in Q2. Conflicts between instructions, not adherence to one mandate.

### 2.11 Others (shorter)
* Neumann, Kirsten, Zafar, Singh, "Position is Power: System Prompts as a Mechanism of Bias in LLMs", arXiv 2505.21091v3
  (FT-skim): "system prompts consistently generate higher bias in demographic descriptions (RQ1) across all models, and
  this bias difference increases with model size. In resource allocation tasks (RQ2), system prompts can produce greater
  deviations from baseline rankings than user prompts." Venue: ACM FAccT 2025 (arXiv comment; ACM page not opened).
  Note the v3 comment: heat-map labels for user vs system had been swapped in an earlier version; "takeaways remain".
* Lin, Chiang, Lee, "Style Amnesia ...", arXiv 2512.23578v3, Findings of ACL 2026 (arXiv comment) (FT-skim): "Surprisingly,
  we find that most SLMs cannot follow the instructions placed in system messages."; "placing the instruction in user
  messages yields significantly better performance than placing it in system messages"; recall-on-request intact while
  expression fails. Five spoken LMs (three proprietary, two open).
* Wang, Jiang, Yu, Huang, "The Illusion of Role Separation", arXiv 2505.00626v2 (ABS): fine-tuned models identify roles by
  "(1) task type exploitation, and (2) proximity to begin-of-text" — position stands in for role; supports Ni.
* Salle, Bhatnagar, Bethge, Abdelnabi, Andriushchenko, "Benchmarks Are Surprisingly Compaction-Friendly", arXiv
  2610.31778v2 (ABS): see Q5.
* Liu, Dehghan, Ganhotra, Hirzel, Jabbarvand, "From Plan to Action: How Well Do Agents Follow the Plan?", arXiv
  2604.12147v3 (FT §5.3.2): "the Standard plan is periodically re-inserted into the context every five steps ... periodic
  plan reminders improve plan compliance for DeepSeek-V3 and maintain similar PC for the other models"; 21,120
  trajectories, four LLMs.
* Hsu, Ku, Chen, "Upstream Influence, Downstream Re-Anchoring in LLM Agent Chains", arXiv 2610.17723v1 (ABS): "keeping
  the comments in front of every agent sustains more of it" — presence sustains influence in agent chains.
* Xu, Li, Xu, "Delivered, Not Used", arXiv 2611.01718v1 (ABS): "in two systems most deliveries restated content the agent
  could still see"; resolve rates within 0.4 points of no memory (8,000 episodes) — redundant re-presentation adds little.
* Ren et al., "Persona Following Is Not Selective Control", arXiv 2609.35036v2 (ABS): unwanted persona influence "enters
  primarily at query time, when option evaluation reads the target persona directly" — decision-time access mechanism.
* Ezaki, Imura, Nishinari, arXiv 2611.22632v1 (FT, the reminder arm): a 73-word "reminder of rules already in it" (KG)
  vs base (K0): 0 of 1,152 decisions chose the recovered server under K0 and KG — restating rules already present
  changed nothing; a content-matched control, not over-application.
* Geng et al., "Control Illusion", AAAI-26 40(36):30816-30824, arXiv 2502.15851v4 (ABS).
* Mu, Lu, Lavery, Wagner, "A Closer Look at System Prompt Robustness", arXiv 2502.12197v1 (ABS): "models often forget to
  consider relevant guardrails".
* Qin et al., "SysBench", arXiv 2408.10943v2 (ABS): "multi-turn instability" named as one of three limitations.
* McMillan, "Instruction Adherence in Coding Agent Configuration Files: A Factorial Study ...", arXiv 2605.10039v1 (ABS):
  instruction position inside a config file — null after correction ("failures to reject"); 1,650 sessions.
* Lin, "Your Prompt Is Not the Only Prompt", arXiv 2608.08254v1 (ABS): system prompt vs user prompt vs schema placement of
  label definitions; schema can override.
* Cobbina and Zhou, "Where to show Demos in Your Prompt", EMNLP 2025 pp. 29560-29593 (ABS): demo position across system
  and user segments shifts predictions; demos, not instructions.
* Replit engineering blog, "Decision-Time Guidance: Keeping Replit Agent Reliable" (Jan 20, 2026; 6 named staff; vendor,
  not a study): "injecting a short prompt at the bottom of the trace led the agent to execute 15% more tools per loop than
  placing the same guidance in the system prompt." "Early experiments injecting multiple reminders at decision time
  showed diminishing returns after the third or fourth, and sometimes negative returns".
* SNIP only (not used): "Causal Probes for Interpreting Agent Behavior" (NeurIPS 2026 IAB poster): own-reasoning framing
  87.5% vs external directive 20.0% obedience — not opened.

---------------------------------------------------------------------------------------------------------------------

## 3. Table of the most relevant works

| # | citation | record checked | read | establishes | bearing |
|---|---|---|---|---|---|
| 1 | Fraile Navarro 2026, arXiv 2610.01490v1 (IAB @ NeurIPS 2026) | arXiv API + HTML | FT | system-level persona anchor present at each call: 0/20 failures; only in history: 37/40; exchange count 1-15 irrelevant | precedent (presence), stateful, n small |
| 2 | Kirste and Kropiunig 2026, NeurIPS FAST poster | NeurIPS virtual page | ABS | one restatement +5.6 pts [0.9, 10.1], more add nothing; tool-traffic re-cued requirements survive compaction | precedent (saturation); full text unavailable |
| 3 | Robinette et al., Findings EACL 2026 | ACL Anthology PDF | FT | instruction start-only vs every user turn; start gives ~0.4-0.9 of every-turn gain (my recomputation) | precedent (design); stateful, no system prompt |
| 4 | ContextEcho v3, arXiv 2605.24279v3 | arXiv API + abs page + HTML | FT | user-turn > system placement (4 models); single-shot ~ cadence-30; sandwich x2 ~ x1; "generic compliance amplifier" | neighbour/precedent |
| 5 | Ni 2026, arXiv 2610.34809v1 | arXiv API + HTML | FT | channel (system vs user, same position) = a few points; position = tens of points | neighbour; reframes the 2x2 |
| 6 | Laddha et al. 2026, arXiv 2610.33201v1 | arXiv API + HTML | FT | system role does not protect a first line on Qwen; does on gpt-oss; tool tasks: system < labelled user text in 26/26 | neighbour (Q2, family) |
| 7 | IHEval, NAACL 2025 | ACL page + arXiv HTML | FT | system vs user-merged 83.5 vs 85.9; preceding turn 79.6; GPT-4o immune | neighbour (Q2, Q5) |
| 8 | Leins et al. 2026, arXiv 2609.24532v1 | arXiv API + HTML | FT | transient (one-reply) interventions; gains only in intervals with a prompt; 5 vs 3 adds little | neighbour (presence, dose) |
| 9 | Laban et al. 2025/ICLR 2026, arXiv 2505.06120 | arXiv HTML | FT (s.7.1) | single final recap > per-turn snowball | neighbour (dose) |
| 10 | Bui 2026, arXiv 2603.05344v3 | arXiv API + HTML | FT | user-role > system-role reminders "noticeably"; every-turn reminders become noise; no quantitative evaluation | practitioner, not controlled |
| 11 | XSTest, NAACL 2024, arXiv 2308.01263v3 | arXiv HTML | FT | safety system prompts raise exaggerated refusal (Llama2 38% vs 14% full refusal) | contrast/precedent for over-application (safety) |
| 12 | Chu 2026, arXiv 2611.06545v1 | arXiv API + HTML | FT | vague "Some actions need approval." -> invented restrictions; scoped sentence cuts 5.0->1.8% and 1.8->0.3% | nearest over-application of a qualitative system-prompt line |
| 13 | Zheng et al., ICML 2024, arXiv 2401.18018v4 | arXiv API | ABS | safety prompts push all queries toward refusal, incl. harmless | over-application (safety) |
| 14 | Anthropic and OpenAI prompting guides | vendor pages, 5 Dec 2026 | FT (guidance) | over-triggering from "CRITICAL/MUST", all-caps "too strictly", "always" -> hallucinated tool calls, caution piling up | guidance, not studies |
| 15 | Neumann et al. 2025, arXiv 2505.21091v3 | arXiv API + HTML | FT-skim | system prompt amplifies demographic effects vs user prompt | neighbour (Q2/Q4) |

---------------------------------------------------------------------------------------------------------------------

## 4. Search log

arXiv API (export.arxiv.org, sortBy=submittedDate, generic UA, >= 6 s spacing, back-off on 429; several 429 bursts —
other passes share the IP; failed queries were re-run). Queries (abs: unless noted):
ti:"instruction survival"; ti:"compression preserves"; au:Kirste; au:Kropiunig; "instruction survival";
compaction AND instruction AND agents; "system prompt" AND "user prompt" AND placement; "instruction placement";
"instruction position"; "system message" AND "user message" AND instruction; "system prompt" AND reminder;
"reminder injection"; "system reminder"; "goal reminder"; "prompt repetition"; "repeating the instruction";
"instruction repetition"; "restating" AND instruction AND LLM; "re-injection" AND LLM; reinjection AND LLM;
"self-reminder"; "system prompt" AND "user message"; "system prompt adherence"; "system prompt" AND "multi-turn" AND
decay; "instruction persistence"; "multi-turn" AND reminder AND instruction; stateless AND "LLM agent" AND prompt;
overtrigger OR "over-trigger" OR overtriggering; "over-refusal" AND "system prompt"; "exaggerated safety" AND prompt;
emphasis AND prompt AND "instruction following"; "all caps" AND prompt; uppercase AND prompt AND LLM; sandwich AND
instruction AND LLM; "system prompt" AND repeated AND instruction; "instruction drift"; "persona drift"; "goal drift" AND
reminder; recency AND instruction AND "system prompt"; "instruction hierarchy" AND "multi-turn"; "system prompt" AND
persona AND placement; "risk preference" AND "system prompt"; "policy reminder" OR "constraint reminder" OR "rule
reminder"; "instruction salience" OR "instruction saliency"; restatement AND LLM; "re-prompting" AND instruction;
anchoring AND persona AND "system prompt"; reminder AND agent AND frequency AND LLM; reminder AND cadence; "prompt
placement"; "developer message" OR "system role" AND instruction; periodic AND reminder AND LLM; "context rot";
proximity AND instruction AND LLM AND position; "lost in the middle" AND instruction; "system prompt" AND "end of the
prompt"; "every turn" AND persona; "each turn" AND instruction AND repeated; "per-turn" AND reminder; "in front of" AND
agent AND instruction; salience AND instruction AND "decision time"; "system prompt" AND stateless; risk AND mandate AND
LLM AND agent; "over-compliance" AND instruction; redundant AND instruction AND prompt AND LLM; duplicated AND
instruction AND LLM; "instruction anchoring" OR "anchor prompt"; "system prompt" AND "user prompt" AND both AND persona;
"goal reminders"; "reminders" AND "long-horizon" AND agents.
Metadata look-ups (arXiv id_list) for about 45 candidate ids; raw outputs in t3_meta_1..6.txt and t3_search_A..G.txt
in this folder.

Web search (about 20 queries, incl. extended mode): the Kirste and Kropiunig title, GitHub release and ICLR 2027 status;
Anthropic over-triggering guidance; persona placement system vs user; XSTest; "The Art of Defending"; self-reminder
over-refusal; prompt-driven safeguarding; prompt repetition (Leviathan et al.); repeated-game persona restatement;
system-prompt decay vs per-turn reminder; just-in-time/decision-time guidance; emphatic wording and tool overuse;
"We Are What We Repeatedly Do"; ACL Anthology-restricted placement query; neurips.cc-restricted reminder query.

Fetched directly: NeurIPS virtual pages 137626 / 176245 / 176246; arXiv HTML of 2605.24279v3, 2603.05344v3, 2502.08745v2,
2609.24532v1, 2505.06120, 2610.01490v1, 2512.23578v3, 2308.01263v3, 2505.21091v3, 2604.20911v1, 2610.34809v1,
2611.22632v1, 2608.00218v1, 2611.06545v1, 2610.33201v1, 2604.12147v3; Robinette PDF (ACL Anthology); ACL pages
2024.findings-acl.776, 2025.naacl-long.425, 2025.emnlp-main.1503, 2026.emnlp-main.1537; Anthropic prompting pages
(best practices; Fable 5.2); OpenAI Cookbook GPT-4.1 and GPT-5 guides (raw notebooks from GitHub); Replit blog.

Could not reach / failed:
* OpenReview: forum, PDF and API all return a challenge (HTTP 403) — still blocked, as on 28 Nov.
* Semantic Scholar API: HTTP 429 on every attempt (3 tries).
* Towards AI article on compaction: 403. Replit via WebFetch blocked by domain policy (fetched with curl instead).
* SSRN and Google Scholar: not tried this pass (SSRN unreachable last time).
* arXiv API: intermittent 429s (shared IP with the other passes); every affected query was re-run and returned.

---------------------------------------------------------------------------------------------------------------------

## 5. Verdict on novelty

"Presence, not repetition" is **not new as a principle**. Practitioners state it ("Inject reminders at the point of
decision, not upfront" — Bui; Replit's "decision-time guidance"; Anthropic's turn-scoped system messages), and several
2026 studies show parts of it: the system-level anchor's presence at the decision governs persona enactment while
history and exchange count do not (Fraile Navarro); one restatement captures the benefit and more add nothing
(Kirste and Kropiunig, abstract only); cadence does not matter once content is present (ContextEcho); interventions act
in the intervals that contain them and a denser schedule adds little (Leins); a start-only instruction already gives
roughly 0.4-0.9 of the every-turn gain (Robinette, my recomputation); a single final recap beats per-turn restatement
(Laban); content kept in front of every agent sustains its influence (Hsu et al.); restating content still visible adds
little (Xu et al.; Ezaki et al.'s length-matched rule reminder).

What I found **no precedent for**: (a) a system-prompt x per-turn-block 2x2 with a no-mandate cell; (b) doing it in
stateless calls, where the "once" statement is present at every decision and no earlier copy exists, so presence,
channel/position and redundancy separate; (c) a cadence sweep in stateless calls against an exact 1/k no-carry-over
reference; (d) the same instrument showing the system-prompt statement potent without history and weak with it;
(e) the outcome being over-shoot to the boundary of the action space rather than restored adherence; (f) a reminder
literature result where the reminder amplifies a legitimate qualitative mandate beyond its target in a decision task.
Over-application by system prompts is documented, but for refusal (XSTest; Zheng et al.; Varshney et al.; Zhang et al.),
tool triggering (vendor guidance; Ke et al. appendix) and caution (Chu; Anthropic's "caution piling up").

Recommended wording: claim the controlled separation and the over-compliance consequence, not the principle. Cite Fraile
Navarro, Kirste and Kropiunig, ContextEcho and Robinette as convergent evidence for presence/saturation in stateful
settings, Ni and Laddha et al. for why the system-vs-block contrast is mostly position, and XSTest plus Chu plus vendor
guidance for over-application by system prompts.

Confidence: moderate (about 70 % that no close precedent for (a)-(c) exists in public arXiv/ACL/NeurIPS-listing text as
of 5 Dec 2026). Reasons for doubt: OpenReview full texts (ICLR 2027 submissions, the Kirste and Kropiunig paper) were
blocked; Semantic Scholar was rate-limited; the arXiv search ran on abstracts; vocabulary risk remains (e.g. agent-based
simulation papers that re-send a persona each step may contain an unreported placement ablation).
