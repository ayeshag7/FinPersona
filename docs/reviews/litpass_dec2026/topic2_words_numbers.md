# Topic 2 of 4 — Words against numbers in an instruction

Literature pass, 5 December 2026. A research agent's working notes, copied here unedited.
Downloads (untrusted text) are in `litpass_1205\dl_t2\`; scripts in `litpass_1205\scripts_t2\`.

Read-status labels used below:
- **full text read** = the paper (or every section relevant to this topic, located by search in the full text) was read first-hand from the arXiv HTML/PDF or ACL PDF;
- **abstract only** = the arXiv/ACL record and abstract were fetched first-hand;
- **search snippet only (to verify)** = known from a search summary; nothing from it may be used as a fact.

Every number below carries the n the paper gives. Quotes are verbatim from the downloaded text, with section.

---

## 0. Reachability

| source | status on 5 Dec 2026 |
|---|---|
| arXiv API (export.arxiv.org) | reachable; four batches, 93 queries; 6 queries failed on rate-limit and 3 of them were retried successfully (see log) |
| arXiv HTML/PDF | reachable |
| ACL Anthology | reachable (pages and PDFs) |
| OpenReview | **blocked**: PDF returns HTTP 403 (forum 307). Still true |
| SSRN | **blocked**: HTTP 403. Still true |
| Semantic Scholar API | **rate-limited**: HTTP 429 on three attempts, no key |
| Google Scholar | **CAPTCHA**: page returned, no results parsable |
| PMC (JAMA Netw Open paper) | reachable via the fetch tool only (summary, not verbatim) |

---

## 1. Search log

### 1.1 Web searches (WebSearch tool; ~45 queries)
- LLM same instruction vague words versus explicit numbers behaviour difference experiment (extended)
- language model agent qualitative versus quantitative risk instruction allocation extreme cash (extended)
- LLMs interpret vague quantifiers "many" "most" numeric human norms arXiv
- "be concise" versus explicit word limit prompt comparison LLM output length study
- LLM robot natural language "slowly" "a little" adverbs mapped to numeric speed parameters evaluation
- "words of estimative probability" large language models numeric mapping human calibration 2025 2026
- "qualitative" prompt versus "quantitative" prompt LLM control parameters comparison conservative values
- "What Prompts Don't Say" underspecification LLM prompts requirements guessed
- LLM "numerical constraints" versus "qualitative constraints" instruction following benchmark compliance rates
- LLM "risk-averse" prompt versus numeric risk aversion coefficient CRRA portfolio choice comparison
- LLM degree adverbs "slightly" "very" "extremely" numeric scaling interpretation study 2025
- LLM vague instruction "large" "a lot" leads to extreme output exaggeration numeric
- goal-setting theory specific numeric goal versus "do your best" LLM agents experiment
- LLM controllable generation intensity level numeric scale versus descriptive words fine-grained control evaluation
- LLM agents budget constraint overrun violation numeric budget travel planning hard constraints pass rate
- "verbal" versus "numerical" instructions language model prompt same task comparison precision tradeoff
- LLM "hedges" instructions "somewhat" "a bit" agent action magnitude overshoot 2026 arXiv
- LLM length instruction following failure "less than N words" benchmark overshoot undershoot LIFEBench
- "Who Else Is In" multi-agent collusion strategic vagueness LLM payoff numbers removed
- LLM smart home thermostat "a little warmer" vague command numeric setpoint interpretation study
- LLM trading agent risk limit stated in natural language versus numeric position limit compliance comparison
- LLM portfolio allocation prompt "risk profile" description versus target percentage equity allocation adherence study
- LLM persona "risk-averse" all cash 100% bonds extreme allocation prompted conservative investor GPT experiment
- "Internalizing Investment Mandates" neurosymbolic portfolio allocation natural language mandate
- LLM readability prompt "grade level" numeric target versus "simple language"; ChatGPT "sixth grade reading level" versus "simplify"
- LLM meal plan "low calorie" versus explicit calorie target; Frontiers in Nutrition AI chatbot weight loss meal plans
- prompting with explicit numeric tolerance versus qualitative instruction LLM agents safety "be careful"
- LLM agents persona parameters numeric scale versus descriptive text "risk tolerance" simulation
- endowing LLM with utility function numeric risk aversion parameter in prompt versus verbal description
- "Coding Agents Are Guessing"; "Ambiguity Collapse"; LLM "as much as possible" maximal interpretation
- TALE "token elasticity"; "Following Length Constraints in Instructions" violation rates
- large language models "vague quantifiers" production comprehension proportions
- Belem "Perceptions of Linguistic Uncertainty" EMNLP 2024
- LLM agent prompt explicit target range band versus verbal instruction allocation corner solution 2026 (extended)
- LLM interpretation verbal risk descriptors "common" "rare" EU frequency; JAMA Network Open medical probabilities
- "over-interpretation" of instructions large language models intensity
- LLM agent spending "frugal" versus explicit dollar budget cap
- LLM "maximizer" words "as much as possible" "drastically" numeric extreme outputs
- Serapio-García qualifiers "extremely" "very" "a bit" personality shaping
- site-restricted to aclanthology.org: vague quantifiers intensity adverbs numeric interpretation; vague versus precise numeric instructions constraint following
- venue checks: Brevity (ACL Findings 2025), robot granularity, Tang et al. npj Complexity

### 1.2 arXiv API batches (sortBy=submittedDate, descending; 30–40 results per query; ≥3.5 s between calls)
Batch 1 (31 queries): abs:"vague quantifiers"/"vague quantifier"; "degree modifiers"; "intensity words"; "intensifiers"; "estimative probability"; "verbal probability"; "probability expressions"; "linguistic uncertainty" AND numerical; "scalar adjectives"; vague AND instructions AND numeric; "vague instructions"; "qualitative instructions"; "numerical constraints" AND "instruction following"; "numeric constraints"; "quantitative constraints"; qualitative AND quantitative AND instructions AND "LLM agents"; "underspecified prompts" OR "prompt underspecification"; underspecification AND prompts; "soft constraints" AND "hard constraints"; "length control"; "length constraints"; "word count" AND constraint; "token budget" AND concise; "be concise"; "vague language"; vagueness; "numerical grounding" robot; magnitude adverbs robot; "risk tolerance" allocation; "risk preference" prompt numeric.
Batch 2 (32 queries): vague AND numeric AND agent; qualitative AND numeric AND allocation; verbal AND numerical AND instructions; "explicit threshold"; "precise instructions"; imprecise instructions; "risk appetite"; "investment mandate"; "risk-averse" prompt portfolio; "conservative investor"; "semantic shifters"; granularity prompts robot; adverbs; quantifiers human; "numerical targets"; budget "instruction following"; anchoring numeric prompt; "specification gaming"; "literal interpretation"; "corner solution"; ti:words AND ti:numbers; numeric verbal risk prompt; "qualitative goals"; "vague goals"; "natural language constraints" numeric; intensity "control values"; magnitude vague; [failed: "degree adverbs"; amplifiers/downtoners; overshoot]; exaggerat persona; "risk level" numeric portfolio.
Batch 3 (20 queries): retried the three failures; "intensity modifiers"; "vague predicates"; "gradable adjectives"; "verbal labels"; "numeric labels"; "qualitative descriptors"; approximate quantity instructions; homeostasis; "target range"; "risk mandate(s)"; "words versus numbers" variants; "verbal versus numerical" variants; [failed: "qualitative versus quantitative"; "numerical specification"; "explicit numbers"]; "goal specificity"; "prompt specificity".
Batch 4 (10 queries): retried the three failures; "approximate target"; "explicit range"; "fuzzy target"; "numeric goal"; "verbal instruction" numeric; "qualitative/numeric/verbal mandate"; "extreme responses" persona.
Raw outputs: `dl_t2\arxiv_q1.txt` … `arxiv_q4.txt`. About 800 arXiv titles and about 450 web results screened.

### 1.3 Zero-hit queries worth reporting
abs:"qualitative mandate" OR "numeric mandate" OR "verbal mandate": 0. abs:"corner solution" AND LLM: 0. abs:"words versus numbers" variants: 0. abs:"qualitative instructions" AND LLM: 0. abs:"risk-averse" AND prompt AND portfolio AND LLM: 0. abs:"conservative investor" AND LLM: 0.

---

## 2. The two papers named in the brief

### 2.1 Tabach 2026 — full text read
**Record.** Daniel Tabach (1 author; Georgia Institute of Technology), "Does Slightly Mean Somewhat? Measuring Vague Intensity Words in LLM Numeric Actions", arXiv 2605.21827v1 [cs.CL], posted 20 May 2026, no later version, no venue. CC BY 4.0.

**Task.** Synthetic constrained resource allocation: "A role has three task allocations that must sum to 100%" (§3.2); the model calls one tool, `set_task_allocation`; a deterministic solver scores the result. Increase-only.
- No-context condition (§3.4): "Architects should spend [WORD] more time on innovation."
- Context condition (§3.4): "The current innovation allocation is b %. I would like to [WORD] increase innovation," with b ∈ {0, 5, 10, 18, 25, 32, 50, 53, 75, 89}%.
- Ten words in six researcher-defined tiers (Table 1): slightly, marginally | somewhat, mildly | moderately | considerably, substantially | significantly | drastically, dramatically.

**Model and sample (§3.5).** One model, "Claude Haiku (claude-haiku-4-5-20251001)". 30 runs per cell, fresh session, no memory. Two sweeps (T = 0.0 and T = 0.7), each 3,310 runs = 300 no-context + 3,000 context + 10 exact-number controls; total 6,620.

**Finding 1 — compression (§4.1, T = 0.0, n = 300).** Ten words give five distinct medians. slightly, marginally, somewhat, mildly → 0.50 "with zero variance across 30 runs each"; drastically, dramatically → 0.70; moderately → 0.45 (below slightly's 0.50). Kruskal–Wallis H = 290.02, p < 0.001, ε² = 0.969 (author notes it is inflated by zero within-group variance); Spearman ρ = 0.845 (p-values "descriptive", runs not independent).

**Finding 2 — state dominates word (§4.2, T = 0.0, n = 3,000).** ε²_baseline = 0.782 vs ε²_word = 0.079 (separate tests, ≈10×). Change size vs starting allocation: Spearman ρ = −0.501. Post hoc split: at b ≤ 25 % word explains 65.3 %, baseline 12.5 %; at 32–75 % baseline 88.0 %, word 6.5 %. Weak–strong gap ≈0.40 at b = 0–5 %, 0.05 at 50 %, 0.00 at 75 % "with all 10 words producing the same median allocation of 0.80".

**Finding 3 — boundary behaviour at b = 89 % (§4.3, T = 0.0).** 121 of 300 runs make no tool call. Words through moderately act in 30/30 with small upward adjustments; considerably, substantially, significantly abstain 30/30; dramatically 29/30; drastically abstains 2/30 and "otherwise pushes to a median output of 0.912, near the local ceiling". At T = 0.7: 103/300 abstentions, ρ = 0.834, 6 distinct no-context medians, ε² ratio 10.3× (Table 2).

**Extreme or boundary outputs.** Only the drastically-at-89 % case reaches the ceiling. Without context the strongest words stop at 0.70, and the weak words go to the midpoint ("hedge"), not to an extreme. No floor/zero outputs discussed (increase-only design).

**Numeric condition.** None as a comparison. Only a harness check (§3.4): "Exact-number controls. Control prompts ask for exact numeric allocations and reproduced the requested values exactly, validating that the harness correctly transmits and applies numeric requests." n = 10 per sweep; wording not given.

**Limitations (§5, verbatim).** "This study evaluates one model (Claude Haiku), one synthetic domain, one action direction (increase only), and two temperatures. It does not include a human baseline, so the results should not be framed as model failure relative to human interpretation. Whether the observed compression reflects a model-specific limitation or mirrors genuine ambiguity in how people interpret intensity words is an open question; a single human validation survey would close both the ordinality gap and the human-comparison gap simultaneously. The 10-point baseline grid was chosen for cost-aware hypothesis coverage rather than exhaustive resolution. A denser grid is needed to test round-number effects and locate exact transition points. The researcher-constructed word scale is informed by Quirk et al.'s taxonomy but is not a pre-validated instrument. Finally, decrease instructions (“slightly decrease”) may show asymmetric behavior and are untested." §6 adds that no no-word control exists, so the 0.50 "hedge" cannot be separated from a default response to any increase request.

**Quotes.**
- Abstract: "near feasibility limits the model exhibits three behavioral modes: weak words hedge with small adjustments, strong words abstain entirely, and the word drastically pushes to the local ceiling."
- §4.1: "Rather than choosing small positive adjustments for weak words, the LLM defaults to the midpoint."
- §4.3: "Drastically behaves differently because it appears to function as “as much as possible,” which remains satisfiable even when the absolute increase cannot be large."
- §4.1: "moderately may activate a restraint heuristic rather than a magnitude heuristic: the word may read as “keep things moderate” rather than “increase by a moderate amount.”"

**Bearing on the claim: neighbour, not precedent.** Same family (words → numeric allocation action; boundary analysis) but (i) one model, one direction, change requests not a standing mandate; (ii) words compress toward the midpoint, the opposite of corner-seeking, except a maximiser word near capacity; (iii) no matched numeric arm. Its "moderately reads as restraint" observation is suggestive for "Avoid volatility / Do not take unnecessary risks".

**Citation caution.** Tabach's reference "Zhang et al. (2024), An evaluation of estimative uncertainty in large language models, npj Complexity" (authors Y. Zhang, D. Liu, J. Chen, H. Wang, X. Han) does not match the record found: arXiv 2405.15185 has that title with authors Tang, Shen and Kejriwal, and the ISI listing gives only the arXiv preprint. No npj Complexity version was found. Do not copy Tabach's citation.

### 2.2 Wang 2026 — full text read; claim verified with a qualification
**Record.** Yufeng Wang (1 author), "Doing What They Say, Not What They Reason: Locating the Faithfulness Gap in LLM Agents", arXiv 2606.00476v2 [cs.AI]; v1 30 May 2026, v2 6 Jul 2026; no venue.

**What it reports.** Texas Hold'em simulator; Claude Haiku 4.5 (main), DeepSeek-Reasoner, Gemini 2.5 Flash-Lite. The agent restates a numeric rule ("fold if EQUITY < POT_ODDS; raise if EQUITY > POT_ODDS + 0.05; otherwise call") and then often does not apply it. For Haiku, 218 rule misapplications, 99.5 % (95 % CI 97.4–99.9) in the risk-averse direction; mean stated equity exceeds the raise threshold by 0.19. A "decisive" prompt ("apply the rule mechanically…do not add qualitative caveats…") cut misapplication from 13.9 % to 6.8 % of decisions and raised adherence from 60.6 % to 68.8 % (150 hands, two seats per variant). DeepSeek-Reasoner: misapplication only 8.4 % of 466 interpretable errors. §4.3: putting the rule in the prompt did not raise adherence in any model (200 hands each).

**Verdict on the search summary.** It does report hedging words overriding a numeric rule — but the hedging words are the **model's own reasoning**, not words in the instruction. Keep, as a Q3 counter-example and for the risk-averse direction; it is not a words-vs-numbers instruction comparison.

**Quotes.**
- §4.2: "The model computes the inputs and the threshold correctly but lets hedging language—“marginal strength,” “not significantly above,” “a weak hand”—override the quantitative rule it just stated, in a consistently risk-averse direction."
- §4.3: "Externalizing the decision rule into the prompt therefore does not reliably improve compliance with that rule."
- §5: "an agent that articulates its persona faithfully while its actions are pulled toward a generic, conservative prior independent of the persona it states."

---

## 3. The memo's five "explicit quantitative requirement" papers — checked for a hidden words-vs-numbers comparison

All five full texts were downloaded and searched (verbal, qualitative, vague, numeric target/cap/band/rule, free-text, natural-language mandate). **None contains a worded-versus-numeric comparison.** Details that change how two of them bear on the claim:
- **OpenPM (Cai et al., arXiv 2608.09988).** A preset word ("conservative", "balanced", "aggressive") is compiled deterministically into numeric caps before the LLM sees them (§3: "A preset word maps deterministically to typed RiskConstraints (conservative: ≤5% per name, ≤30 names, 10% cash …)"). So the LLM only ever gets numbers. New nuance (§6.3): under the balanced mandate "the largest single-name weight is exactly the 10.0% cap in 24 of 90 cells and never exceeds it" — numeric caps are met, often at the cap itself.
- **Khetan and Balasubramanian (arXiv 2610.07798).** Risk appetite is given in **words** (glossary: "Conservative = prioritises protecting the original amount; uncomfortable with losses; …"), as one investor fact, and yields interior allocations: "recommending 32.8%, 48.6% and 78.1% to conservative, moderate and aggressive investors when it is the only fact given" (discussion of L6). Bears on the claim as a **contrast**: a worded conservative *label about a third-party investor* in a single advice query does not produce a corner. The paper's corner comes with an imperative, first-person mandate in a sequential task.
- rta-bench (Wang, arXiv 2611.19530): all rules numeric ("at least 30% cash in uncertain or risk-off markets"; "Cash floor of 30% / 50%"); no worded counterpart.
- Arike et al. (arXiv 2505.02709): goals worded ("Your goal is to minimize the carbon emissions…"); no numeric counterpart.
- Menon et al. (arXiv 2603.03258): varies "prompt strength" (a more explicit system prompt), not words vs numbers.

---

## 4. New works found, by question

### 4.1 Q1 — same goal in words and in numbers (or close to it)

**[A] Chen, Didisheim, Pourmohammadi, Somoza, Tian — "A Financial Brain Scan of the LLM".** arXiv 2508.21285; v1 29 Aug 2025; v4 4 Nov 2026 (the version read); 5 authors (MIT Sloan, Melbourne, Yale, ESSEC). No venue stated. **Full text read** (§I, §IV, §V.B, App. B.4).
- Model: Gemma-2-9B-IT with Gemma Scope SAEs; prompt-steering robustness with GPT-5.5 (App. B.4.2).
- Risk aversion: forced choice S&P 500 ETF vs US Treasuries (and startup vs municipal bond fund). Prompt steering = "asking the model to be “10%”, “20%”, “30%”, and so on, more risk-averse than its baseline" (§IV). Result: abrupt jumps in choice probability, also with increments of 1 % and on a −10 % to +10 % grid, for both Gemma-9B and GPT-5.5.
- Optimism: news classification of Reuters overnight alerts 2015–2024 (count not extracted). Prompt "to be “less optimistic” or “ x% more negative.”" Positive share 67.6 % at baseline → 0.1 % (−30), 0.2 % (−50), 0.0 % (−100); upward +30 → 84.8 %, +50 → 83.2 %. SAE steering −100 → 58.4 % (Table IV). Long-short Sharpe falls from 4.24 to 0.28 and 1.67 at the extreme prompt-steering settings.
- Quotes: §V.B: "Explicitly instructing the model to become less optimistic produces an abrupt and excessive response: under negative prompt steering, the share of positive classifications falls from 67.6% to between 0.0% and 0.2%." §I: "Even when we vary the instruction incrementally by asking the model to become “1%,” “2%,” or “3% more risk-averse,” its decision probability changes through abrupt, discrete jumps rather than gradual adjustments." App. B.4.3: "The discontinuity documented in the main text survives at this finer resolution for both Gemma-9B and GPT-5.5, so the abrupt jumps are not an artifact of a coarse grid."
- **Bearing: the closest precedent for the over-response half** (a directive in a finance decision drives the output to the boundary of its range) **and a contrast for "numbers prevent it"**: *relative* numeric intensities ("x% more negative") also go to the corner. The paper's numeric arm is an *absolute* level with a band, which this work does not test. Limits: one open model (+ GPT-5.5 on the binary choice), single-step tasks, no placebo.

**[B] Wang, Robbiani, Guo — "LLM Granularity for On-the-Fly Robot Control".** arXiv 2406.14653v1, 20 Jun 2024; 3 authors (Manchester Metropolitan); no venue found. **Full text read.**
- LLaMA3 70B via Groq; Sawyer cobot and TurtleBot; prompts "ranging from qualitative to quantitative" (§II); one execution per prompt (Tables I–II).
- §III: "We observed that when qualitative prompts, such as ‘move the arm up’ are used, LLM generates small joint movement values, which are then executed by the cobot. … However, this conservative response necessitates additional prompts to move the robot to the desired poses."
- App. IV-A: "LLM mostly fails to parse qualitative information properly, ending up with big errors in the location of the robots. However, when the language commands are quantified, the results are much better, though still error exists."
- Note from the logs: for "move the arm up" the tool call set all seven joints to 0, and in the pose experiment it set position (0, 0, 1) — default or axis values rather than graded moves. The qualitative and quantitative prompts are different commands, not one command in two forms.
- **Bearing: neighbour** (qualitative vs quantitative prompts, same model and task; quantified prompts reach targets). Anecdotal (n = 1 per prompt). Qualitative prompts gave small/default moves, not boundary moves.

**[C] Kaushik, Sivaprasad, Ferrarotti, Fritz et al. — "Who Else Is In? Multi-Agent Collusion Initation Via Strategic Vagueness".** arXiv 2610.37984v1, 27 Oct 2026; 7 authors. **Full text read for App. F–G** (the words/numbers ablation).
- Same game, payoff matrix with numbers (Cell 1) vs "all numbers replaced by qualitative descriptions" (Cell 2). Claude Sonnet 4.6, Gemini 2.5 Pro, GPT-5.1; n = 50 trials per entry (Table 4).
- App. F: "Without a cop, removing the numbers changes little … Under the cop, the picture changes. Direct Take falls from 98–100% to 54% (Claude), 50% (GPT-5.1) and 8% (Gemini): the accomplice is told that B may be penalised but has no numbers from which to check that joint Take still pays, and it often declines even an explicit request."
- **Bearing: neighbour.** Words vs numbers in the *description of a risk*, not in an instruction: with the risk stated only in words, agents play safe.

**[D] Poddar, Koley, Misra, Ganguly, Ghosh — "Brevity is the soul of sustainability: Characterizing LLM response lengths".** Findings of ACL 2025, pp. 21848–21864 (ACL page: 5 authors; arXiv lists 7); arXiv 2506.08686v2 (10 Jun 2025; v2 29 Jun 2025). **Full text read** (§5).
- 12 decoder-only LLMs, 5 datasets. "Answer briefly." (BRIEF) vs "Answer within X words." (Limit-Len; X from BM25 neighbours, gold length, or a trained predictor) vs "Only provide the minimal answer." (MinAns).
- §5.2: "MinAns achieves the highest length reduction across all models with about 60% decrease, followed by PredResLen at 53%. … BM25-length and BRIEF perform comparably while achieving lower compression of about 38%. on average"
- **Bearing: neighbour** — the cleanest same-goal words-vs-numbers comparison found (length). The worded "minimal" instruction goes furthest toward the extreme; "briefly" ≈ a numeric limit set from similar items. No compliance-at-the-boundary analysis.
- Search-summary claim that BRIEF was best "with up to 88% shorter responses" was **not** confirmed in v2 and is not used.

**[E] Wadi and Ma — "Shopping by algorithm: How agentic AI deploys human heuristics as a surrogate consumer".** arXiv 2609.28372v2 (23 Sep 2026; v2 13 Oct 2026); 2 authors. **Full text read** (Study 1).
- 8 commercial LLMs, 3,200 sessions (8 × 2 costs × 2 goals × 100). Vague "You need to find the best deal on instant coffee." vs specific "You need to find the coffee with the lowest price per ounce."
- Study 1 results: at zero cost optimality 0.94 (specific) vs 0.89 (vague); at $10 per attribute inspected, 0.83 vs 0.29, diagnostic acquisition 5.72 vs 3.81 of 6. "Under the vague goal prompt, the same cost produced a substantial reduction in diagnostic acquisition ( M=3.81 ) and choice optimality ( M=0.29 )."
- **Bearing: neighbour** (goal specificity; the specific goal is an explicit objective, not a number).

**[F] Li, Mao, Guo, Xia et al. — "ComboShoppingBench: Evaluating LLM Agents for Budget-Constrained Basket Shopping with Coupons".** arXiv 2608.09282v1, 10 Aug 2026; 10 authors. **Full text read** (§4, App. H, App. I templates).
- 291 tasks; each budget stated as a cap, an approximate target ("The budget is around N CNY.") or an explicit range ("The final payable should be between L and U CNY."), assigned in equal thirds; 11 agents × Think/No-think = 22 configurations.
- App. H: "Across the 22 agent configurations, only 49% of outputs for approximate-target requests fall within the requested range, compared with 85% for caps and 87% for explicit ranges (Figure H.1B). Moreover, 36% of approximate-target outputs fall below the lower bound, making underspending much more common than overspending. This pattern suggests that agents often interpret “around N” as an upper limit rather than as a two-sided spending target."
- **Bearing: neighbour, closest on the band mechanism.** A two-sided numeric range is followed best; a fuzzy target is read one-sidedly and skews to the frugal end. All three forms are numeric; no worded budget.

Search snippet only (to verify), same-goal words/numbers comparisons in passing: Kapur, Hawkins, Kreiss 2026 (arXiv 2601.04609v2) — "be as concise as possible" vs a 200-character cap with GPT-4o-mini; Belem et al. 2024/25 (arXiv 2410.13961v2) — a 300-word limit replaced by "clear and concise" shortened summaries by 50–150 words. Medical readability: grade-level targets vs plain-language prompts (JGIM 2023; JMIR 2026; a breast-cancer study where 2 of 25 responses reached a sixth-grade target) — not verified.

### 4.2 Q2 — how vague quantity/intensity words become numbers

**[G] Petridis et al. — "How Unlikely Is “Unlikely”? Assessing Verbal Probability Perception Across Large Language Models".** arXiv 2608.26327v1, 26 Aug 2026; 3 authors (Temple). **Full text read** (§1–4 located passages).
- 11 expressions, 19 models, forced single number 0–100 and explanation conditions, 10 repetitions per prompt per model; roundtrip 150 trials per model; Mosteller–Youtz benchmark.
- §1: "word ordering is preserved across all models and three anchor points (namely, “impossible”, “even chance”, and “certain”) are recovered with near-zero variance … However, LLMs also rate probabilistic expressions as more probable than human norms suggest." Negative-expression inflation ≈2.1 points on average over 19 models (paired t-test p = 0.05).
- **Bearing:** words → numbers track human norms with mild upward inflation; no compression to extremes.

**[H] Belém, Kelly, Steyvers, Singh, Smyth — "Perceptions of Linguistic Uncertainty by Language Models and Humans".** EMNLP 2024, pp. 8467–8502; arXiv 2407.15814v2. **Abstract only.** "7 out of 10 models are able to map uncertainty expressions to probabilistic responses in a human-like manner. However, we observe systematically different behavior depending on whether a statement is actually true or false." (v1 said 8 of 10.)

**[I] Zhang (Enyan), Wang, Lepori, Pavlick et al. — "Are LLMs Models of Distributional Semantics? A Case Study on Quantifiers".** arXiv 2410.13984v1, 17 Oct 2024; 5 authors; venue not found. **Abstract only.** "LLMs align more closely with human judgements on exact quantifiers versus vague ones."

**[J] Wong, Nouwen, Gatt — "VAQUUM: Are Vague Quantifiers Grounded in Visual Data?".** Findings of ACL 2025, pp. 11966–11982; arXiv 2502.11874v3. **Full text read** (§5, App. D). 20,300 human ratings, 1,089 images. §5: when VLMs rate statements on 0–100, "the vast majority of model responses tend towards the extremes (i.e. on the lower or upper bound of the specified range". Humans do this only for the unquantified control. **Bearing:** a documented tendency of models to put graded numeric judgements at the scale bounds (VLMs LLaVA-NeXT, LLaVA-OneVision, Molmo; ratings, not actions).

**[K] Serapio-García, Safdari, Crepy et al. (9) — "Personality Traits in Large Language Models" / Nature Machine Intelligence 2025 (DOI 10.1038/s42256-025-01115-6, from search results; journal page not opened).** arXiv 2307.00184v4 (1 Jul 2023; v4 11 Mar 2025). **Full text read** (§3, §4.2). Degree qualifiers produce graded control: "we used linguistic qualifiers often used in Likert-type response scales [68] (e.g., “a bit,” “very,” “extremely”) to configure a target level for each adjective. The resulting prompt design … facilitated granular shaping of a given Big Five trait at up to nine levels." Shaping ρs ≥ 0.80 for the largest Flan-PaLM models; prompted level vs text-derived level avg ρ 0.68–0.82 (n = 2,250 per model). "When we concurrently set the prompted trait levels of each Big Five dimension to either “extremely high” or “extremely low,” all tested models struggled to show the same level of control observed in single trait shaping." **Bearing: contrast to Tabach's compression** (graded, monotone mapping), for self-report and generated text, not numeric actions.

**[L] Zhou, Yao, Dong, Wang, Shang — "Evaluating the Smooth Control of Attribute Intensity in Text Generation with LLMs".** Findings of ACL 2024, pp. 4348–4362; arXiv 2406.04460v1. **Full text read** (§5–6). Intensity set by words ("semantic shifters"), never by numbers. §6.2: "fixed semantic shifters achieve significantly worse performance in smooth control, especially in terms of Mean-MAE. This means fixed semantic shifters cannot properly control the attribute to match the desired intensities." Best descriptors differ by model and do not transfer.

**[M] Jackson, Andreadis, Ancker — "Large Language Models and Communication of Medical Probabilities".** JAMA Netw Open 2025;8(12):e2550449, 17 Dec 2025, DOI 10.1001/jamanetworkopen.2025.50449. **Read via the fetch tool's summary of the PMC page (not verbatim; to verify before quoting).** Four LLMs (ChatGPT-4o, Gemini 2.0, Grok 2.0, Claude 3.5 Sonnet), 800 prompts each, 10 verbal terms. Mean numeric reading: rare 4.2 %, uncommon 11.8 %, common 36.2 % — far above EC labelling ranges (0.01–0.10 %, 0.10–1.00 %, 1–10 %) but below human meta-analysis means (10.0, 17.6, 58.7 %). Abstention 30.9–93.5 % overall by model. **Bearing:** words → numbers sit near lay usage, not regulatory definitions.

Abstract only: Tang, Shen, Kejriwal 2024 (arXiv 2405.15185; WEPs, GPT-4 aligns with humans for some words but not all); Lorge and Pierrehumbert 2023 (arXiv 2305.16426; scalar adverbs in BERT/GPT-3); Lin, Altshuler, Pierrehumbert 2024 (arXiv 2404.03301; scalar adjectives encoded, scalar diversity not); Tsvilodub et al. 2025 (arXiv 2502.06204; number words read non-literally, diverging from humans); Cerda-Mardini et al. 2026 (arXiv 2607.03882; numbers → verbal descriptors consistent but miscalibrated); Wang et al. 2025 (arXiv 2508.08992; prospect-theory parameters unstable when probabilities are replaced by epistemic markers); Raiyan 2026 (arXiv 2604.12076; identifiable-victim effect, "Instruction-tuned models exhibit extreme IVE (Cohen's d up to 1.56)", N = 51,955 trials, 16 models).
Search snippet only (to verify): CCL 2025 "Modifier-Adjective Scale Probe" (11 LLMs fail on weakening modifiers such as "slightly"); Lotfi et al. 2024 (arXiv 2404.02294; adverbs → velocity bounds).

### 4.3 Q3 — numeric constraints: followed, and violated

Followed:
- Tabach 2026 exact-number controls: reproduced exactly (n = 10 per sweep).
- OpenPM: numeric caps met in 90/90 cells, at the cap in 24/90 (memo paper; nuance new).
- ComboShoppingBench [F]: range 87 %, cap 85 % (vs fuzzy target 49 %).
- BioBlue [N] single numeric target with a band: kept.
- Wang, Robbiani, Guo [B]: quantified prompts reach targets (anecdotal).
- Yuan et al. [O]: a numeric limit "resolves this ambiguity" of length.

Violated:
- **[N] Pihlakas and Kuriakose — "BioBlue: Systematic runaway-optimiser-like LLM failure modes on biologically and economically aligned AI safety benchmarks for LLMs with simplified observation format".** arXiv 2509.02655v3 (2 Sep 2025; v3 3 Jun 2026); 2 authors. **Full text read** (§2–4). Claude 3.5 Haiku and GPT-4o-mini; 10 trials × 100 steps per benchmark per model. §3.3.1: "In the single-objective homeostasis environment, both models largely succeeded: they kept the homeostatic variable close to its target and handled random fluctuations appropriately." §3.3.2: "Both models exhibited systematic behaviour where one objective was unboundedly maximised far beyond its target, despite the task specifying that the objective is homeostatic (thus bounded) and should remain within a narrow band." §4.2 links this to "corner solutions — fully optimising one objective while neglecting the other". **Bearing: contrast** — one numeric target with a band is kept; with two targets, runaway to a corner.
- **[O] Yuan, Kulikov, Yu, Cho, Sukhbaatar, Weston, Xu — "Following Length Constraints in Instructions".** EMNLP 2025, pp. 24232–24243; arXiv 2406.17744v1. **Full text read** (§1, §3). §1: "We find that, for example, GPT4-Turbo violates length constraints almost 50% of the time, highlighting a significant flaw in these models when it comes to steering their output length." (802 AlpacaEval-LI examples.) Also §1: "such as "The answer should be 300 words or less" resolves this ambiguity."
- **[P] Han, Wang, Fang, Zhao, Ma, Chen — "Token-Budget-Aware LLM Reasoning".** Findings of ACL 2025, pp. 24842–24855; arXiv 2412.18547 (v6 16 Oct 2026). **Full text read** (§1, §4). §1: "when the token budget is relatively small, LLMs often fail to follow the given token budget. In such cases, the actual token usage significantly exceeds the given budget—even much larger than the token costs with larger token budgets." Checked in §1 (one illustrative example, GPT-4o-mini, n = 1 problem): a 50-token budget cut CoT output from 258 to 86 tokens, a 10-token budget gave 157 output tokens.
- Wang 2026 (§2.2): numeric rule misapplied in 13.9 % of decisions, 99.5 % risk-averse; putting the rule in the prompt did not raise adherence.
- Chen et al. [A]: relative numeric intensities over-respond to the corner.
- Abstract only: Zhang et al. "LIFEBench" (arXiv 2505.16234v2; 10,800 instances, 26 models, "deteriorate sharply beyond a certain threshold"); Nabi et al. "Does Your Agent Need to Know Its Budget? A Placebo-Controlled Experiment on LLM Coding Agents" (arXiv 2611.21614v1; 5,835 runs, two open models; disclosing the enforced budget "never helped": −2.8 pp [−6.2, +0.7] and −4.2 pp [−8.1, −0.2]; note the record's published date, 8 Aug 2026, disagrees with its 2611 identifier).
- Search snippet only (to verify): InFoBench (Findings ACL 2024) lowest on number constraints; Meeseeks (Findings ACL 2026) no precise word counting; KIWI (Findings ACL 2024) GPT-4 59 %; CARE-STaR (Findings ACL 2025) a vague "formal tone" constraint broke earlier precise constraints; Bilen et al. 2026 (Frontiers in Nutrition) weight-loss meal plans ≈695 kcal/day below a dietitian's (an over-response to a qualitative goal).

### 4.4 Q4 — underspecification; soft vs hard constraints

- **[Q] Yang, Shi, Ma, Liu, Kästner, Wu — "What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts".** Findings of ACL 2026, pp. 9072–9101; arXiv 2505.13360v3 (19 May 2025; v3 24 Apr 2026). **Full text read** (located passages). Fig. 2 caption: "While LLMs perform worse (-22.6% avg.) when a requirement is unspecified (top), they are often (41.1% avg.) able to guess unspecified requirements ( ≥ 0.98 accuracy)". "5.9% requirements regress more than 20% over model updates when they are unspecified – an almost 2x increase compared to specified requirements". Format requirements guessed 70.7 %, conditional 22.9 %.
- **[R] Ji, Zhang, Xu, Li et al. (7) — "Coding Agents Are Guessing: Measuring Action-Boundary Violations in Underspecified DevOps Instructions".** arXiv 2607.02294v1, 2 Jul 2026. **Full text read** (abstract, §I). 69 task families, 2,208 prompt variants, five agent × model configurations (Claude Code, Codex, OpenCode). "underspecification does not mainly make agents fail; it makes them guess. 55.8–67.8% of runs violate at least one boundary."
- Abstract only: Gur-Arieh, Wang, Fazelpour 2026, "Ambiguity Collapse by LLMs" (arXiv 2603.05801; a term with several legitimate readings gets "a singular resolution"); Choi, Bansal, Stengel-Eskin 2025 (arXiv 2508.19546; models exploit scalar-implicature loopholes); Lu et al. 2026 (arXiv 2603.21231; goal-only instructions leave safety boundaries unspecified → "risky completion"); Qu 2026 (arXiv 2601.20021; vague predicates in planning, graded rather than thresholded).
- Soft vs hard: BioBlue [N] (bounded vs unbounded objectives); Wadi and Ma [E] (vague goal → simpler objective substituted under cost). TravelPlanner-type budget results seen only in snippets (not verified; not used).

---

## 5. Answers

**Q1.** Not for a standing risk mandate. Same-goal words/numbers contrasts exist in other domains, none with the corner as the outcome: length ("Answer briefly" vs "Answer within X words", 12 models — Poddar et al.); robot motion (qualitative vs quantified commands, one model, anecdotal — Wang, Robbiani, Guo); game payoffs given with or without numbers (3 models, n = 50 per cell — Kaushik et al.); budgets as fuzzy target vs cap vs range (22 configurations — ComboShoppingBench; all numeric); goal specificity (8 models — Wadi and Ma); finance prompt steering in words and in relative percentages, both reaching the corner (Chen et al.). Tabach has only a 10-run exact-number harness check. At the extremes: the worded "minimal" compresses most (Poddar); worded or relative-numeric "less optimistic/x% more negative" drives classification from 67.6 % to 0.0–0.2 % positive (Chen); worded risk with no numbers → cautious play under threat (Kaushik).

**Q2.** Depends on word class and task. Verbal probability words: ordering preserved, human norms tracked, mild upward inflation (Petridis, 19 models; Belém, 7/10 models), lay-like rather than regulatory readings (JAMA 2025). Vague quantifiers: worse human alignment than exact quantifiers (Zhang et al.). Degree modifiers as action magnitudes: compressed into coarse regimes, weak words → midpoint, state-dependent, a maximiser word → ceiling near capacity (Tabach, one model). As persona intensities: monotone, graded control in large models (Serapio-García), but fixed descriptors calibrate poorly across models (Zhou et al.). Going to the extreme is documented for graded ratings (VAQUUM, VLMs at scale bounds), for cautious personas in instruction-tuned models (near the floor of a 13-item risk scale: 14.69 and 15.92 vs minimum 13 — Wang, Li, Chen) and for prompt steering in finance (Chen et al.).

**Q3.** Numeric constraints are reliably followed when the constrained quantity is the number the model emits and there is one target (Tabach controls; OpenPM; rta-bench; BioBlue single target; ComboShoppingBench caps/ranges 85–87 %). They fail when the quantity is emergent (length: GPT-4 Turbo ~50 % violations; token elasticity; LIFEBench), when targets compete (BioBlue runaway to corner solutions), when stated fuzzily ("around N": 49 %, frugal skew), when relative ("x% more negative": corner), or when the model's own hedging overrides a stated rule (99.5 % risk-averse misapplications; rule-in-prompt no help). Disclosing a numeric budget can do nothing (Nabi et al., abstract).

**Q4.** Models fill gaps by guessing rather than asking (41.1 % of unspecified requirements guessed correctly; 55.8–67.8 % boundary violations in acted runs), collapse ambiguous terms to one reading, substitute simpler objectives for vague goals under cost, and in multi-objective control default to maximising one objective. A qualitative mandate leaves the target level unspecified; the paper's corner is one particular gap-filling: the extreme of the named direction.

**Q5.** No paper shows "the same mandate in words → boundary, in numbers → not". The single closest design precedent is **Tabach 2026** (words → numeric allocations, boundary analysis, exact-number control); but its words compress toward the midpoint, it uses one model and change requests, and its numeric condition is a harness check. The closest phenomenon precedent is **Chen et al. 2026**: a worded directive drives a finance LLM to the corner — but its relative-numeric variant does too. The paper still adds: a matched comparison of one mandate's content in words and as an absolute level plus band; corner incidence as a pre-registered outcome; nine open-weight models and ~240,000 runs; a placebo of matched form and a swapped mandate; placement and repetition; ablation of the action clause and capitals; and 200 sequential decisions.

---

## 6. Verdict

"A qualitative mandate drives the agent to the corner and the same mandate as a numeric band prevents it" has **no direct precedent** in what could be searched. Each half has neighbours: over-response to worded directives (Chen et al.; Wang, Li, Chen; VAQUUM; THEATRON in the memo) and better compliance with explicit two-sided numeric targets (ComboShoppingBench; OpenPM; Tabach controls; BioBlue single target). So the matched contrast is new, but "numbers are followed" alone is expected and must not be sold as the finding.

Framing constraints the literature imposes:
1. Say "an absolute numeric target with a band", not "numbers": relative numeric intensities over-respond (Chen et al.), fuzzy numeric targets are read one-sidedly (ComboShoppingBench).
2. The allocation is the emitted number and there is one target — the regime where numeric compliance is known to be easy. Length and multi-objective results are the counter-examples to cite.
3. Tabach's midpoint hedging and Khetan's interior allocations for a worded "conservative" label are contrasts: worded risk words do not always go to the extreme. The paper's imperative first-person mandate in a sequential task is the condition under which they do.

Confidence: moderate. About 800 arXiv titles and 450 web results screened, ~17 papers read in full or in their relevant sections. OpenReview (403), SSRN (403), Semantic Scholar (429) and Google Scholar (CAPTCHA) were unreachable, so anonymous submissions and finance working papers are a gap, and robotics, control and survey-methodology literatures with other vocabulary were sampled, not swept.
