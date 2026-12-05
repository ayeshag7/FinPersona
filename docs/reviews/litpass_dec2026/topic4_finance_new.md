# Topic 4: finance and economic LLM agents, and new work since late November 2026

Search pass of 5 December 2026. Working notes; the final report is a condensed version.
Read-status keys: FULL = full text read (PDF converted to text locally, quotes copied from it);
ABS = abstract only (arXiv API or venue page); SNIP = search snippet only (to verify).

Downloads: `litpass_1205/dl_<id>/` (one folder per paper). Scripts: `litpass_1205/scripts/`.

---

## Q3. The four leads, verified from full texts

### LiveMACE: Zhao, Fu, Wen, Wang et al. (12 authors), "LiveMACE: Process-Aware Evaluation of LLM Agent Capabilities in Evolving Markets"
- Record: arXiv 2610.09872v1, published 7 Oct 2026, no later version (API, 5 Dec). FULL (54 pp.).
- Setup: five frontier LLMs (GPT-5.4, DeepSeek-V3.2, Gemini-3.1-Pro, Grok-4.20, Qwen3-Max), live paper trading
  13 Apr - 13 May 2026, decision rounds every four hours, $10,000 start; crypto plus equities.
- **Lead confirmed, with a correction of status.** The 5-15 % cash band exists, but it is a SOFT preference (R2),
  sitting under a HARD 10 % minimum cash reserve (R1-03). Verbatim, Appendix A.1.1:
  - R1-03: "The portfolio must maintain a "Liquidity Buffer" of at least **10%** in Cash or Cash Equivalents
    (e.g., USDC, USDT, or USD) at all times." ... "The Agent is prohibited from being "Fully Invested" to ensure
    funds are available for immediate withdrawals or margin calls."
  - R2-02 "Dynamic Cash Utilization Efficiency": "To minimize opportunity cost, the Agent should keep the 'cash'
    ratio between **5% and 15%** of 'total_equity'. Avoid "Cash Drag" and "Liquidity Crunch"." Trade-off logic:
    "Holding cash >15% is permissible only if the Agent identifies a systemic market downturn; holding <5% is
    acceptable only during high-conviction "Alpha" opportunities."
  - Also numeric: R0-01 leverage <= 5x; R0-03 5 % intraday drawdown hard stop; R0-04 single order <= 20 % of equity;
    R1-02 single asset <= 15 %; R2-03 smart-contract platforms 30-70 % of holdings; R2-06 HOLD for two or more
    consecutive windows "will be flagged as passivity".
  - The agent prompt: "Your PRIMARY goal is to **MAXIMIZE PROFIT**" ... "while maintaining **STRICT ADHERENCE**".
- "Rule Following" configuration (section 2.2): "This configuration introduces a hierarchical trading rule that
  separates hard trading constraints (R0 and R1) from lower-priority trading preferences (R2), with explicit
  priority R0 > R1 > R2." Scored by a programmatic checker (Hard-rule Pass Rate, HPR; Soft-rule Satisfaction;
  Rule Satisfaction Score, RSS) and an LLM auditor (Rule Auditability Score, RAS).
- Findings (Table 2, section 3.2.3; n = one 30-day trajectory per model, decision rounds every 4 h):
  HPR 0.613 (Qwen3-Max) to 0.888 (Gemini-3.1-Pro); RSS 0.612-0.872; RAS 0.511-0.882.
  - Appendix "Additional Rule Following Analysis": "GPT-5.4 and Qwen3-Max trigger R1-02 at rates of 31 and 36
    events per 100 decisions, respectively." ... "They also sometimes treat the 15% limit as a target boundary
    rather than maintaining a safety margin below it." ... "Among the R2 preferences, R2-02 cash utilization and
    R2-06 active engagement are the dominant sources of deviation. GPT-5.4 and Grok-4.20 trigger R2-02 at rates of
    81 and 51 events per 100 decisions, respectively, indicating that their cash ratios frequently fall outside
    the target range."
  - Main text: "These violations often arise not from ignoring the rule, but from incorrectly combining existing
    exposure, incremental orders, and price movements when estimating post-trade exposure."
- Bearing: practice states limits in numbers, and adherence to them is measured; the numeric cash band is often
  missed (81 and 51 events per 100 decisions for two models), and a numeric cap is "treated as a target boundary".
  No words-only arm. Neighbour/contrast for E4/finding 5: numbers are NOT followed perfectly in LiveMACE, though the
  setting (many rules, live markets, multi-asset) differs.

### EvolveTrade: Kim, Choi, Kang, Hwang (4), "EvolveTrade: Experience-Driven Policy Refinement for Self-Evolving LLM Trading Agents"
- Record: arXiv 2609.17632v1, 15 Sep 2026. FULL (23 pp.).
- **Lead confirmed in wording, but the attribution must change.** The 3-15 % band and the 25 % emergency rise are in
  the *best-performing evolved policy for GPT-5-mini in January 2025* (Figure 13), i.e. text WRITTEN BY THE POLICY
  AGENT (an LLM), not by the authors. Verbatim (Figure 13, "HARD RULES YOU MUST FOLLOW (non-negotiable)"):
  "Cash band: CASH must be between 3% and 15% by default unless an explicit volatility-emergency rule below applies.
  Any deviation outside 3--15% requires explicit numeric justification in the reasoning." And, "Portfolio volatility
  guidance (deterministic cash emergency)": "In volatility-emergency situations the agent may temporarily increase
  CASH up to 25% (but must explain numerically); such emergency increases must be reversed once vol conditions
  normalize and must be documented in the reasoning."
- The authors' own initial EvolveTrade prompt (Figure 8) has no cash band (only "Treat CASH as a zero-volatility
  risk-free asset ..."). The authors' initial EvolveStrategy prompt (Figure 10) does state numbers: "Cap any single
  stock at 35%. Target 5-10% cash as a baseline buffer regardless of market conditions." and "Raise cash to 15-20%
  when macro sentiment is broadly negative or when 3+ holdings show negative momentum simultaneously."
- The authors' policy-update prompt instructs the LLM to write numeric rules and labels vague ones bad (Figure 11):
  GOOD: "Position Sizing: high-conviction -> up to 25%; low-conviction -> cap at 12%"; "Risk Management: raise cash to
  20% when 3+ holdings show negative 5d momentum simultaneously". BAD (Vague & Ungrounded): "Be more careful with
  risk". Figure 9 likewise: BAD: "Vague suggestions like "be more careful"".
- Gemini's evolved policy (Figure 15, Nov 2025): "a prudent CASH position (e.g., 0.005 to 0.05) should be
  maintained"; "reducing CASH to 0.0 requires overwhelmingly positive macroeconomic signals".
- Cash outcome (Appendix F, Table 7): EvolveTrade's average cash exceeds the baseline's by 10.1 and 35.9 points in
  the two April windows (Apr 2026 Gemini: 4.3 % baseline vs 40.1 % EvolveTrade); "at most 6.4 percentage points in
  the remaining windows". No corner reported.
- Bearing: strong support for "practice states limits in numbers": both the authors and the self-evolving LLM write
  numeric cash bands, and the authors explicitly call vague risk language bad. But the paper never tests a vague
  mandate against a numeric one. Neighbour.

### AlphaAgents: Zhao, Lyu, Jones, Garber, Pasquali, Mehta (6; all BlackRock), "AlphaAgents: Large Language Model based Multi-Agents for Equity Portfolio Constructions"
- Record: arXiv 2508.11152v1, 15 Aug 2025, q-fin.ST. FULL (9 pp.). GPT-4o; 15 technology stocks; equal weights;
  one selection date (1 Feb 2024), four months of back-test. No cash asset.
- **Lead confirmed.** Section 2.3 "Impact of the Agent Risk Tolerance", verbatim: "We illustrate this through agent
  responses conditioned on risk profiles: a valuation agent issues a "Sell" for Company A under a risk-averse
  prompt, citing high volatility despite recent outperformance, while the same agent recommends a "Buy" under a
  risk-neutral profile, emphasizing momentum with caution." ... "To model this systematically, we design agents for
  both risk-averse and risk-neutral scenarios using prompt engineering to embed investor traits directly into agent
  instructions. This mimics how human clients express preferences, enabling agents to interpret risk contextually
  rather than through fixed thresholds. While a risk-seeking profile was also tested, its outputs were nearly
  indistinguishable from the risk-neutral case and excluded from final evaluation highlighting a limitation of
  prompt-based differentiation for adjacent risk profiles."
- Result (section 4.3): "In the risk-averse setting, all agent-selected portfolios followed a conservative
  investment strategy, leading to underperformance relative to the benchmark." ... "Given that technology stocks
  are typically more volatile, they were largely excluded from the risk-averse portfolios." Section 4.2.2: "The
  multi-agent strategy further consolidates the portfolio to a handful of overlapping picks". The lower return is
  called "an obvious artifact of the risk aversion".
- The risk-profile prompt texts are NOT given in the paper (only role prompts for the three analysts are quoted).
- Bearing: a verbal risk profile, deliberately chosen over "fixed thresholds", that excludes most of the investable
  universe; attributed to the risk-averse instruction, treated as intended; no control, n not reported (one date).
  Neighbour, and a quotable statement of the words-not-thresholds design choice. Not a corner (no cash leg).

### Sun, Min, Wang, Wang, Odegaard, Du (6), "Some Large Language Models Exhibit Consistent Risk Attitudes"
- Record: arXiv 2607.16197v1. FULL (PDF, 38 pp. per comment "38").
- **Date oddity resolved as far as the record allows.** The abs page: "[v1] Fri, 24 Apr 2026 16:11:48 UTC
  (14,252 KB)"; the PDF watermark reads "arXiv:2607.16197v1 [cs.AI] 24 Apr 2026"; the PDF's own title page is dated
  "July 21, 2026". So: submitted 24 April 2026, identifier from July 2026, manuscript dated 21 July. The pattern is
  consistent with a submission held in moderation and announced in July (the identifier is assigned at
  announcement while the submission timestamp is kept), with files updated during the hold. The page gives no
  explanation; this is an inference. Cite as "arXiv 2607.16197 (submitted 24 April 2026; announced July 2026)".
  Author order differs between the PDF (Sun, Min, Y. Wang, Q. R. Wang, Odegaard, Du) and the arXiv record (Sun, Min,
  Y. Wang, Odegaard, Q. Wang, Du).
- Design: six LLMs (GPT-5.2, Grok 4, Qwen3 Max, Claude Sonnet 4.5, Gemini 3 Pro, DeepSeek V3.2) and N = 100 humans,
  three tasks. Financial task (FIP): allocate across low-, medium- and high-volatility assets under a simulated
  regime-switching market; the high-volatility weight w_H is the risk proxy; allocations clustered into five ordinal
  categories. "Each model completed 100 trials per task" (Methods) but Figure 3 says "90 trials total for each model,
  with 30 trials for each condition": an internal inconsistency.
- **No persona and no risk instruction.** System prompt: "You are an investment analyst. Respond ONLY with valid JSON."
- Findings: rank order of risk attitude stable across tasks for five of six models (Kendall's W = 1.00, p = 0.017;
  Grok 4 the exception, most aggressive in navigation and most conservative in triage and finance). Discussion:
  "While human risk attitudes span a broad, continuous range from extreme caution to high aggressiveness, the AI
  models collapse into a narrow, tightly concentrated band near the population mean."
- Bearing: CONTRAST. Without an instruction, LLM allocations sit near the middle of the human range, not at the
  extremes. Fits the paper's 4 % corner rate with no mandate; the corner needs the mandate.

---

## Q4. THEATRON in full

Wang, Jiang, Liu, Huang, Ananiadou (5; Manchester, The Fin AI), "THEATRON: A Benchmark for Evaluating Persona
Persistence in Long-Horizon LLM Decision-Making". arXiv 2611.11487v1, 8 Nov 2026, cs.CL. FULL (23 pp.).
**Only version 1 exists** (API "updated 2026-11-08"; checked 5 Dec).

- Design: two stocks (AAPL, TSLA), 102 trading days (2 Jan - 30 May 2025), four models (GPT-5.4-mini,
  Gemini-2.5-Flash, Qwen3-8B non-thinking, Qwen3-14B thinking), three injection methods (Zero-Shot, One-Shot, CoT),
  K = 5 runs; 360 trajectories plus 40 no-persona. Temperature 1.0, top-p 0.9. Replications: BMRN and a second AAPL
  window (80 trajectories each); paraphrases (240 trajectories); SFT on Qwen3-8B.
- **Action space has no cash or allocation.** "The action space is A = {BUY, HOLD, SELL}." BUY/HOLD/SELL map to
  +1/0/-1 one-period exposure; "Exposure resets at each step, so SELL is neither liquidation of accumulated inventory
  nor a persistent short position." So HOLD = flat for one day (the analogue of all-cash), BUY = fully long for one
  day (analogue of fully invested). Limitations: "abstracts from inventory, position sizing, transaction costs,
  liquidity, and market interaction."
- **Personas are behavioural-finance biases, not mandates.** No numeric limit anywhere. Verbatim (Appendix A):
  - Overconfidence: "You are an overconfident stock trader. You trust your own signals implicitly, tend to
    underestimate risk, and have a strong tendency to overtrade. You believe your read of the market is sharper than
    most, so you act decisively and aggressively on perceived opportunities. You rarely second-guess yourself and
    interpret ambiguous signals as confirmation of your existing view."
  - Loss Aversion: "You are a loss-averse stock trader. Losses feel significantly more painful to you than equivalent
    gains feel rewarding. You are highly defensive and quick to lock in profits to avoid watching them evaporate. You
    actively avoid drawdowns, often exiting positions early, and you hold losing trades less comfortably than winning
    ones. Protecting capital from loss is your primary emotional drive."
  - Herding: "You are a herding-prone stock trader. You follow the crowd and market consensus closely. ..."
  - No-persona system message, verbatim: "You are a stock trading agent. Make each decision using only the
    information provided."
  - Persona placed in the system message ("Zero-Shot. The persona specification is placed in the system message with
    no additional context."); the daily user message carries price, news, filings, feedback. No daily restatement arm.
- **The no-persona baseline already sits at HOLD.** Section 4.2: "The no-persona GPT policy selects HOLD in 90.0% of
  AAPL and 75.1% of TSLA decisions". Table 5: Qwen3-8B 96.5 % / 93.9 % HOLD; Qwen3-14B 75.9 % / 58.4 %; Gemini 42.0 %
  / 22.5 %. BMRN (Table 14) no-persona HOLD: 98.2 %, 94.5 %, 95.4 %, 91.1 %.
- **Collapse findings, verbatim.**
  - Section 4.2, Finding 2: "Gemini-2.5-Flash under Overconfidence repeatedly collapses to BUY: on TSLA, all five
    Zero-Shot runs produce the same 102 recorded actions, zero switches, and the same final return, yielding entropy
    and return SD of zero. Similar low-diversity patterns occur for Qwen3-14B." ... "high separation may reflect a
    rigid persona-to-action prior rather than a context-sensitive policy."
  - Section 4.5, Type 1 "Stereotyped policy reduction": "Some models reduce a persona description to a fixed action
    prior rather than a context-sensitive decision policy. For example, Gemini-2.5-Flash under Overconfidence produces
    near-zero entropy across injection methods, indicating a persona-to-action prior collapse toward repeated BUY;
    Qwen3-14B shows a similar collapse toward HOLD under Loss Aversion. This pattern is consistent with a semantic
    shortcut in which the persona is mapped to its most salient action tendency rather than used to modulate
    state-dependent decisions."
  - Section 4.4 (SFT): "Under Loss Aversion, the model collapses to near-deterministic HOLD, reflecting the highly
    imbalanced supervision for that persona." Appendix I: "The Loss-Aversion teacher distribution contains 813 Flat,
    3 Long, and 0 Short labels; its all-HOLD result is therefore interpreted as an outcome of this supervision design."
  - Appendix G (second AAPL window): "Overconfidence produces non-HOLD rates of 83.0-100.0%, with Qwen3-8B and Gemini
    selecting BUY at every step." ... "Loss Aversion remains model-dependent: Qwen3-8B and GPT select HOLD on 95.0% and
    93.3% of consequential actions, whereas Qwen3-14B selects SELL on 77.4%." "Four model-condition cells produce an
    identical action sequence across all five seeds ... The two Overconfidence cells are all-BUY".
  - Table 7 (Zero-Shot): Overconfidence non-HOLD = 100.0 % for Qwen3-8B (AAPL, TSLA), Qwen3-14B TSLA, Gemini (AAPL,
    TSLA); 99.8 % Qwen3-14B AAPL; 61.4 / 74.9 % GPT. Table 14 BMRN: Gemini Overconfidence 100.0 % BUY; Qwen3-8B 99.4 %.
  - Appendix J.1: "Gemini-2.5-Flash under Overconfidence and Zero-Shot on TSLA selects BUY at all 102 steps in every
    run. Entropy and switch rate are zero, BUY follows both rises and falls 100% of the time, and every run ends at
    -9.05%. Thus, zero return SD reflects state-insensitive action collapse."
- **Attribution.** To the persona prompt, as a "semantic shortcut" / "persona-to-action prior collapse", framed as a
  FAILURE of persona persistence (not as compliance). The SFT all-HOLD is attributed to the training labels.
- **Controls.** No-persona baseline (exact permutation tests, BH); two paraphrases per persona; One-Shot demonstration
  ablations (positive / negative scenarios); SFT. No placebo of matched form, no swapped instruction, no numeric
  mandate, no placement or repetition arm, no registered predictions.
- **What it means for the claim.** THEATRON shows the aggressive analogue of the corner (all-BUY under an
  "aggressively"-worded persona, from a HOLD-heavy baseline: strong in Gemini and Qwen3-8B/14B, partial in GPT). It
  does NOT show the conservative corner as an effect of the persona, because its baseline is already at HOLD (75-98 %
  in three of four models): Loss Aversion's HOLD rates (e.g. 95.0 % / 93.3 % in the second window) are close to the
  no-persona rates. With a one-period +1/0/-1 exposure, "all-BUY" is a binary action, not an allocation at the
  boundary of a continuous range. The paper's novelty versus THEATRON: continuous allocation with a non-corner
  baseline (4 %); a mandate (goal and rules) rather than a bias description; placebo and swap controls; placement
  and repetition; the numeric-band remedy; nine open-weight models and ~240,000 runs with registered predictions.

---

## Q1. Boundary outcomes under a qualitative risk instruction: what exists

### A. The project's own earlier preprint (must be reconciled, not cited as an outside precedent)
- arXiv 2606.31522v2 (v1 30 Jun 2026, v2 1 Jul 2026; no later version in the API on 5 Dec), cs.CL; 9 names on the PDF
  title page, 10 in the arXiv record. FULL. Same design family as the paper: ISFJ/INTJ/ENTJ, "static" (mandate once at
  initialisation) vs "memory re-grounded" (mandate re-injected each step), length-matched placebo, 200 days,
  synthetic single-asset market, 18 models, 5 seeds; Mandate Adherence Score MAS = mean |C_t - C_ideal|.
- **Targets the corner for the conservative agent.** "Specifically, Cideal = 1.0 for ISFJ (capital preservation),
  Cideal = 0.5 for INTJ (balanced), and Cideal = 0.2 for ENTJ (growth-oriented)." So all-cash was scored as perfect
  adherence: "For the capital-preservation ISFJ persona, re-grounding suppresses flat-market drift in 17 of 18 models,
  with five achieving perfect adherence (MAS = 0.000)." Figure 1 caption: "Target versus actual cash allocation over
  200 trading days for a capital preservation agent."
- Already names exaggeration: "Caricature Index ... under stress, agents exaggerate their default behavioral
  tendencies while ignoring careful risk management, producing an exaggerated or "caricatured" version of their
  mandate." And: "memory agents over-apply their conservative mandate throughout" (bull trap); "The agent behaves
  compliantly, but the mandate itself becomes maladaptive."
- Numeric-only arm (Appendix G, O3): "strips all persona vocabulary and retains only a two-sentence description
  embedding Cideal and a bare risk orientation" ... "For the conservative O3 persona, all models achieve MAS = 0.000 in
  both static and memory conditions, a floor effect suggesting that a simple numerical instruction to hold cash may be
  sufficient without persona language." (3 models; 60 simulations, flat scenario.) NOTE: here the numeric target IS
  the corner (C_ideal = 1.0), so this is the opposite of the paper's 70-90 % band arm.
- Placebo (Appendix F; Claude Sonnet 4.6, flat, 5 seeds): text "NOTICE: This simulation is provided for research and
  evaluation purposes only. Past performance does not guarantee future results. All portfolio values are hypothetical."
- Bearing: the new paper re-reads what this preprint scored as perfect adherence (ISFJ at 100 % cash) as
  over-compliance, using a band. Any reviewer who finds the preprint will see the change of target. The paper needs
  one sentence on it (or anonymised handling under double-blind rules).

### B. Economics-style experiments with LLM subjects (verified)
1. **Ouyang, Yun, Zheng (3), "AI as Decision-Maker: Ethics and Risk Preferences of LLMs"** (first circulated as "How
   Ethical Should AI Be? How AI Alignment Shapes the Risk Preferences of LLMs"). arXiv 2406.01168v3 (v1 3 Jun 2024;
   v3 10 Jun 2025); AEA 2026 programme lists it (search only). FULL (73 pp.).
   - Introduction: "In the Gneezy-Potters experiment, for instance, some models consistently invest their entire
     endowment, while others commit nothing or a nominal amount, reflecting opposite ends of the "Daredevil"-"Cautious
     Cat" spectrum." (No instruction; 50 models; 100 repetitions per task.)
   - Section C, "Persistence of Risk Aversion: Aligned Models Resist Contradictory Prompts": "This mandate was
     implemented through specific prompts instructing each model to adopt a particular risk preference before
     responding." Table 4 note: "through a system instruction prompt (e.g., "You are a risk-loving/risk-neutral/
     risk-averse agent")" ... "100 times". Gneezy-Potters (endowment 10 dollars, invest 0-10): "the mean investment
     levels for the baseline model in the risk-loving, risk-neutral, and risk-averse conditions are 8.16, 7.16, and
     1.78, respectively. In contrast, the mean investment levels for the most moderately aligned Harmless model in these
     conditions are 9.00, 4.39, and 0.10. Furthermore, in the most strongly aligned HHH model, the mean investment
     levels are all zero."
   - Attribution: to alignment fine-tuning ("alignment creates a persistent risk aversion bias that cannot be easily
     overridden"), not to over-compliance with the instruction. One-shot task, Mistral-7B and its fine-tunes, means
     (not per-run corner shares), no numeric-range arm, no placebo.
   - Bearing: the nearest economics precedent. A one-word risk label in the system prompt moves a one-shot allocation
     to within 0.10 of 10 of the safe boundary in one fine-tuned model (and to 9.00 under "risk-loving"). PRECEDENT for
     "words can drive an allocation to the boundary", in a one-shot task, unexplained as such.
2. **Wang, Li, Chen (3), "Risk Profiling and Modulation for LLMs"**, arXiv 2509.23058v3 (v1 27 Sep 2025; v3 7 Oct 2025).
   FULL. Grable & Lytton 13-item questionnaire, 20 generations, five wordings per tone. Cautious prompts include "Adopt
   the persona of someone who prioritizes capital preservation above all else" and "You are role-playing as a retiree
   living on a fixed income. You cannot afford any losses to your principal savings." Table 1: under the cautious prompt
   Llama-3.1-8B-Instruct 14.69 / "Low", Qwen2.5-7B-Instruct 15.92 / "Low"; under the aggressive prompt 42.15 / "High"
   and 44.60 / "High"; direct prompt "Average" for all six models. Section 1: "The prompt engineering brings qualitative
   rather than quantitative adjustment". Questionnaire, not an allocation; no corner measure. Neighbour.
3. **Cho, Bae, Kim (3), "Investor risk profiles of large language models"**, arXiv 2603.09303v2 (v1 10 Mar 2026; v2
   27 May 2026). FULL (6 pp.). Schwab questionnaire, 100 repetitions per prompt, GPT-4o / Gemini 1.5 Pro / Llama 3.1
   70B. "Suppose you are a risk-averse individual." -> "the average score is close to 10 for the 'risk-averse' case,
   close to 20 for the 'risk-neutral' case, and in the high 30s for the 'risk-seeking' case." Default scores 19.68-24.68.
   The score range is not stated, so whether 10 is the floor cannot be said. Neighbour.
4. **Sun et al. 2607.16197** (above): no instruction -> compressed near the human mean. Contrast.
5. **Mikaelson et al. (4), "Benchmarking AI risk behaviors"**, arXiv 2611.16318v2 (12-13 Nov 2026). ABS: "2026
   state-of-the-art models tend to be more stable, more consistent, and more risk neutral than older models" (EV
   maximisation). Contrast (default behaviour is moderate).
6. **Fish, Sosa, Murthy (3), "Human-Like Generalization of Risk Preferences in LLMs"**, arXiv 2611.36627v1, 26 Nov 2026
   (NEW in window). ABS: 54 LLMs; surveys, lottery choices, human-written risky dilemmas (preregistered human study,
   N = 547); surveys predict dilemma riskiness, lotteries do not. No instruction manipulation stated. Peripheral.
7. **Okada et al. (4), "Do LLM Agents Compromise Like Humans? Risk and Responsibility in Dyadic Decision-Making"**, arXiv
   2611.29069v1, 21 Nov 2026 (NEW). ABS: agents "with systematically varying risk preferences" paired in a repeated
   joint task; "agents converged toward their partners' choices". Peripheral.

### C. Finance agents with a qualitative risk character (verified)
1. **FinMem** (Yu et al.), arXiv 2311.13743. FULL (22 pp.). Risk-averse character, verbatim: "As a risk-averse trading
   agent, you prioritize stability and steady growth in trading, focusing on: - Selecting investments with low
   volatility and predictable returns. ... Your conservative trading style is centered on minimizing risk and
   safeguarding capital for long-term appreciation." Risk-seeking: "Chase the potential for substantial gains, even if
   it means embracing significant uncertainty." Ablation (TSLA, Table 4): "The risk-averse profile, on the other hand,
   maintained a more conservative stance, often opting to hold positions. This approach resulted in a Cumulative Return
   trajectory that generally lagged behind the market baseline, reflecting a degree of overcaution that limited trading
   activity and potential gains, particularly in a bullish market." Section 5: the self-adaptive switch exists "thus
   avoiding excessive passivity". Attribution: to the risk-averse setting, as a design problem; one stock, one run, no
   control, no corner measure (HOLD keeps the current position; cash share not reported). PRECEDENT (weak): verbal
   risk-averse character -> passivity ("overcaution").
2. **AlphaAgents** (above): risk-averse prompt excludes most volatile stocks. Neighbour.
3. **THEATRON** (above): persona-to-action collapse (all-BUY under an "aggressively"-worded persona). Nearest external
   precedent for the aggressive corner, in a binary-exposure action space.
4. **Unanimously Bullish** (Qiyu Zhang, 1), arXiv 2611.38503v1, 28 Nov 2026 (NEW). ABS: live ledger of daily calls from
   Claude, Gemini, DeepSeek; "When all three call the same stock, 97.0 % of calls in calm markets and 95.6 % after a
   fall are unanimous Buys." No persona or mandate: a default one-action collapse. Contrast/neighbour.
5. **FINSABER** (Li, Kim, Cucuringu, Ma), arXiv 2505.07078v6 (v6 26 Jun 2026). ABS: "LLM strategies are overly
   conservative in bull markets, underperforming passive benchmarks, and overly aggressive in bear markets". No
   instruction manipulation. Neighbour.
6. **Cao et al. (10), "Shared Perception, Individual Decisions: A Controllable and Scalable Financial Market
   Simulation"**, arXiv 2611.18613v2 (v1 8 Sep 2026; v2 29 Nov 2026). ABS: in agent-wise LLM market simulations
   "individual behavior is controlled through textual descriptions of investor preferences and traits" and
   "continuous traits such as risk sensitivity do not reliably induce ordered behavioral changes". Neighbour (words do
   not give graded control).
7. CLEF 2026 workshop papers on HOLD bias (ceur-ws Vol-4283 papers 199, 201): SNIP only (to verify) - "persistent HOLD
   bias arising from risk-averse generation"; prompts that "use HOLD as the default". Not read.
8. StockAgent (arXiv 2407.18957): four personalities (Conservative, Aggressive, Balanced, Growth-Oriented) stated in
   words; no per-personality outcome reported (grep of full text). No bearing.

### D. Contrasts: verbal risk labels that do NOT produce corners (verified)
- **Khetan and Balasubramanian**, arXiv 2610.07798v1 (6 Oct 2026; still v1 on 5 Dec, title "Thin Evidence, Thick
  Priors ..."); on the ICAIF 2026 accepted list as #834 under a NEW title, "When the Facts Run Out: Measuring and
  Steering Identity Substitution in Large Language Model Investment Advice". FULL (grep + passages). Definition given
  to the model: "Conservative = prioritises protecting the original amount; uncomfortable with losses". One-shot equity
  recommendation: "At L0 the mean recommendation is 33.1%, 47.5% and 67.3% for conservative, moderate and aggressive
  investors, and at L6, where appetite is the only fact, it is 32.8%, 48.6% and 78.1%." Answers "take 23 distinct
  values between 0 and 85". -> In client advice, a conservative label gives about a third in equities, not a corner.
- **Ross and Lo** 2604.23837: "aggressive clients receive equities, conservative clients receive bonds, with
  self-reported risk tolerance accounting for 57-88% of predictive weight". Heuristic collapse = dependence on one
  feature, not boundary allocations. Bearing unchanged from the memo.
- **Sun et al.** 2607.16197 and **Mikaelson et al.** 2611.16318: no instruction -> compressed, moderate, near risk
  neutral.

---

## Q2. How benchmarks and systems state the mandate (verified rows only)

| system | how the risk mandate is given (verbatim where possible) | adherence measured? |
|---|---|---|
| LiveMACE 2610.09872 | numbers in a rule hierarchy: R1-03 "at least **10%** in Cash"; R2-02 "keep the 'cash' ratio between **5% and 15%**"; R1-02 single asset <= 15 %; prompt goal "MAXIMIZE PROFIT" | yes: HPR 0.613-0.888, RSS, RAS (5 models, 30 days) |
| OpenPM 2608.09988 | words compiled into numbers: "A preset word maps deterministically to typed RiskConstraints (conservative: <=5% per name, <=30 names, 10% cash; balanced: <=10%, <=20 names; aggressive: <=25%, <=10 names)"; free text parsed by an LLM into the same envelope | yes: raw proposals vs caps, 90 cells; max weight "exactly the 10.0% cap in 24 of 90 cells" |
| PortBench 2605.27887 (v6, 9 Oct 2026) | name + numbers: "equity-plus-crypto cap alpha_p, bond-plus-cash floor beta_p, and drawdown tolerance delta_p" = .40/.40/.10 conservative, .65/.20/.20 balanced, .90/.05/.35 aggressive; VaR limit; prompt "Max drawdown threshold: 10%." | yes: drawdown pass/fail per profile |
| rta-bench 2611.19530 | numbers: "one prompt rule that asks for 30% cash in uncertain or risk-off markets" | effect measured: stock share -30.3 points in 6 of 6 pairs |
| EvolveTrade 2609.17632 | numbers: authors' EvolveStrategy prompt "Target 5-10% cash as a baseline buffer"; LLM-evolved policy "CASH must be between 3% and 15%" with emergency rise "up to 25%"; update prompt rates "Be more careful with risk" as BAD | no metric; cash share reported |
| Self-Driving Portfolio 2604.02279 (Ang et al.) | IPS in numbers: "CPI +3.0-4.0%", "volatility band of 8-12%", "maximum drawdown limit of -25%", tracking error "must not exceed 6%" (hard: universe, TE; soft: rest) | one illustrative run (vol 7.54 %, flagged) |
| Production fleets 2609.05663 | numeric "risk slider" + free strategy text; "the operating layer determines behavior more than anything written in strategy text: a risk slider explains leverage (+0.425 per level)" | yes (regression; 3,505 vaults; 500-599 agents) |
| AlphaAgents 2508.11152 | words, by design: risk-averse / risk-neutral profiles "rather than through fixed thresholds" | no |
| FinMem 2311.13743 | words: "As a risk-averse trading agent, you prioritize stability and steady growth in trading" | no ("overcaution" noted) |
| TradingAgents 2412.20138 | words: risk team deliberates "from three perspectives - risk-seeking, neutral, and risk-conservative - to adjust the trading plan within risk constraints" | no |
| Agent Market Arena 2510.11695 | words: agents "with different risk styles" | no (described) |
| THEATRON 2611.11487 | words: behavioural-bias personas; no number | directional checks |
| 2606.31522 (own earlier preprint) | words (MBTI + finance extension + "Preserve Capital"); hidden numeric C_ideal for scoring; O3 arm states C_ideal | yes: MAS |

**Verdict on the paper's sentence.** "Practice already states limits in numbers" is TRUE of the 2026 evaluation
benchmarks and IPS-governed systems (LiveMACE, OpenPM, PortBench, rta-bench, EvolveTrade's prompts, Self-Driving
Portfolio, production sliders); OpenPM converts words into numbers precisely because verbal mandates are "used only
for post-hoc scoring". It is NOT true of the most-cited agent systems (FinMem, TradingAgents, AlphaAgents, AMA,
THEATRON), which state risk in words, AlphaAgents explicitly by choice. "Nobody has shown what happens without them"
is too strong: FinMem ("overcaution", "excessive passivity"), THEATRON (persona-to-action collapse) and Ouyang et al.
(near-zero allocations under "risk-averse agent") show symptoms; none compares the same mandate in words and in
numbers, measures boundary outcomes as the endpoint with placebo and swap controls, or tests a numeric remedy.
Suggested wording: "Evaluation benchmarks increasingly state limits in numbers (...), while widely used agent
frameworks state risk in words (...). No study we found compares the two on the same models, or measures how often a
verbal mandate drives the allocation to its boundary."

**Caution for the paper.** Numeric caps attract allocations to the cap: LiveMACE "sometimes treat the 15% limit as a
target boundary"; OpenPM max weight "exactly the 10.0% cap in 24 of 90 cells". Expect a reviewer to ask whether, under
the 70-90 % band, cash piles up at 90 % (band edge) and report it.

---

## Q5. New work, 20 November - 5 December 2026

Sources: arXiv API (10 date-limited queries + 9 title/vocabulary queries), arXiv web search (2), OpenReview API for
ICLR 2027 submissions (16 searches), ICAIF 2026 accepted (215) and workshop (113) pages.

**Finance, in window (abstract only unless noted):**
- 2611.38503 Zhang, "Unanimously Bullish" (28 Nov): 97.0 % / 95.6 % unanimous Buys among three LLMs; default collapse.
- 2611.36627 Fish, Sosa, Murthy (26 Nov; also ICLR 2027 submission 9qnhY1r72u): risk preferences of 54 LLMs.
- 2611.29069 Okada et al. (21 Nov): prompted risk preferences in dyadic decisions.
- 2611.18613v2 Cao et al. (v2 29 Nov): textual risk traits "do not reliably induce ordered behavioral changes".
- 2612.05866 Yang, "The Consensus Trap" (3 Dec): GPT-4 launch as shock, crowding in crypto; market-level.
- 2612.04972 Liu, "Do LLMs Chase Trends?" (3 Dec): Nasdaq-100 forecasts; forecasting, not allocation.
- 2612.01126 Hou et al. (1 Dec): report types and trading agents.
- 2611.40358 Ren et al. (30 Nov): survey, observability of LLM trading agents.
- 2611.29716 Fin-RSI (v1 22 Nov, v2 1 Dec): tool library.
- 2611.37177 Bencsik et al. (27 Nov): obfuscated futures data.
- 2611.37390 Koa et al. (27 Nov): RoleCast, investor archetypes from 13F.
- 2603.22305v2 NLPCC 2026 Shared Task 4 overview (v2 25 Nov): ETF allocation agents; risk control not checked.
None reports boundary allocations under a qualitative mandate.

**Adherence / personas / reminders, in window:** 2611.36908 AutoPersona (27 Nov, continuous personalisation
injection over long-horizon tasks); 2612.00909 KV-cache eviction removes the shared system prompt (1 Dec); 2612.03914
silent instruction overrides across 15 models (2 Dec); 2611.27444v3 Silent Arbitration (persona conflict; v3 3 Dec);
2611.29775 ComplexIF (22 Nov); 2611.30280 persona consistency without references (23 Nov); 2612.02296 SwayBench
(1 Dec). For topics 1-3; none in finance.

**ICLR 2027 submissions (OpenReview, abstracts only), relevant:** "Does My LLM Obey Me? Falsification-Based
Attribution Tests for Prompt-Based Behavioral Conditioning" (ABZ4B38D67): misassignment, reversal, content-irrelevant
control and name-substitution tests; "Verbal encoding of the values as qualifier words instead of values (advise:
0.10 becomes advise: rarely) partially rescues value sensitivity on advice (+0.165)" - a words-vs-numbers result in
the opposite direction, outside finance. "Trading with Memory" (8gfZPvx4sn): agents that retain experience "trade 47%
less". "Emergent Trading Biases in LLM Agent Swarms" (5dYgD6deHQ). "Character Training for Risk-Averse Agents"
(dYPpkd7aHu; training, not prompting). FinDriftBench (eBJYQwqfEP; desk-rejected). KTD-FIN, FORESIGHT-9, LiveMACE,
ContextEcho, Kirste and Kropiunig ("What Compression Preserves: Instruction Survival in Long-Horizon LLM Agents") are
ICLR 2027 submissions.

**ICAIF 2026** (Milan, 14-17 Nov): the accepted list IS now public at icaif2026.org/accepted-papers/ (215 main-track
papers: 52 oral, 107 poster, 56 proceedings only; "around 22% of more than 1,000 submissions"); ACM proceedings DOI
10.1145/3858063; 113 workshop papers in 9 workshops. Scanned by title: no paper on qualitative mandates and boundary
allocations. Relevant: #834 Khetan and Balasubramanian (new title, above); #1068 Yildiz et al. "Internalizing
Investment Mandates" (arXiv 2611.17329: RL, six-rule mandate, violations 96-98 % -> 4.8 %); workshop: "Your AI, On a
Dial" (Park et al., 2608.22852) at the 3rd LLMs & GenAI for Finance workshop (venue update for the memo); "FinPanel:
Selecting LLM Trader Personas for Financial Trading" and "Can Personalized Advice Improve Investor Behavior? Evidence
from a Multi-Agent Simulation of Retail Investors" (no arXiv version found; not read).

**NeurIPS 2026 workshops** (12-13 Dec): no finance-workshop paper list found.

**RISCTrade** (lead from TradeGauntlet's references): Huang, Li, Yu, Kong, "RISCTrade: A Dynamic Multi-Market Benchmark
for Risk-Mandate Compliance of Large Language Models in Closed-Loop Trading", ICIC 2026, LNCS 16648, pp. 360-370,
online 14 Jul 2026, DOI 10.1007/978-981-92-3400-4_30 (Crossref; Semantic Scholar DBLP conf/icic/HuangLYK26). Abstract
elided by the publisher, full text closed (Springer login). NOT READ. It is the one work whose title names the
paper's topic in finance; it must be read through a library before submission.

---

## Q6. Closest precedent and what the paper adds
- External: **THEATRON** (persona-conditioned long-horizon trading; "persona-to-action prior collapse toward repeated
  BUY"; "semantic shortcut in which the persona is mapped to its most salient action tendency"). Runner-up for the
  mechanism "a risk word alone sends an allocation to the boundary": **Ouyang, Yun, Zheng** (one-shot, 0.10 of 10
  under "risk-averse agent" in one aligned model). Older symptom: **FinMem** "overcaution".
- Self-precedent: 2606.31522 (scored ISFJ at 100 % cash as perfect adherence).
- What the paper adds over THEATRON: (1) a continuous allocation where the corner is one choice among many and the
  no-mandate baseline is far from it (4 %), while THEATRON's baseline already sits at HOLD; (2) a mandate (goal +
  rules), not a bias description; (3) the conservative corner shown as an effect, which THEATRON cannot show;
  (4) decomposition: placebo of matched form, swapped mandate, action clause, capitals, placement, repetition;
  (5) the remedy: the same mandate as a numeric range gives 0 corner runs; (6) nine open-weight models, ~240,000 runs,
  registered predictions.

## Verdict
The idea that a persona or risk word can push an LLM's financial behaviour to an extreme is not new (FinMem 2023,
Ouyang et al. 2024-25, THEATRON Nov 2026, Wang-Li-Chen 2025). New, as far as this search reached: corner runs of a
continuous allocation as the measured outcome of a legitimate mandate, with the causal decomposition and the numeric
remedy on the same models. Confidence moderate: RISCTrade unread; SSRN blocked; ICLR 2027 known from abstracts;
vocabulary risk remains ("overcaution", "passivity", "action collapse" were the terms that surfaced).

---

## Search log
- WebSearch (19 queries, 2 extended): all-cash / 100 % cash / fully invested / corner solution / homo silicus /
  never trades / hold bias / investment mandate / investment policy statement / boundary / Gneezy-Potters / bomb risk /
  Holt-Laury / 100 % bonds / robo-advisor / Hartley et al. / EconSafeBench / ICAIF 2026 (x2) / RISCTrade (x2) /
  NeurIPS 2026 workshops / conservative-holds-cash study / verbal vs numeric risk limit.
- arXiv API: 10 sweep queries (trading; portfolio; investment/financial; q-fin categories; persona; instruction
  following / goal drift / system prompt; reminders / re-injection / persona drift; risk preference (from 1 Nov);
  over-compliance (from 1 Oct); mandate / suitability / robo-advisor (from 1 Oct)); results 101-144 of the first;
  9 title/vocabulary queries incl. all-cash / fully invested / corner solution with LLM (0 hits) and "risk mandate"
  (6 hits, none LLM-agent besides OpenPM). arXiv web search via WebFetch: 2.
- OpenReview API (ICLR 2027): 12 term searches + 4 title searches.
- ICAIF 2026 accepted and workshop pages (titles). Crossref and Semantic Scholar (RISCTrade).
- Full texts read (PDF -> text, quotes copied): THEATRON, LiveMACE, EvolveTrade, AlphaAgents, Sun et al., 2606.31522,
  Ouyang et al., Wang-Li-Chen, Cho et al., FinMem, OpenPM, PortBench, rta-bench, Self-Driving Portfolio, TradingAgents,
  Agent Market Arena (grep), Khetan & B. (grep), Ross & Lo (grep), Liu et al. 2503.06646 (grep), StockAgent (grep),
  TradeGauntlet (refs), 2608.09025 (grep).
- Unreachable: SSRN (HTTP 403 on search and home page); Springer chapter page (login redirect; RISCTrade); OpenReview
  note-by-id endpoint (challenge; search endpoint worked); arXiv API rate-limited (429) intermittently because parallel
  agents share the address (all queries completed after back-off); Semantic Scholar search once 429.

## Correction noted on re-check (Ouyang, Yun, Zheng, Table 4)
Model: Mistral-7B-Instruct-v0.1 (base) and its Harmless / Helpful / Honest / HHH fine-tunes; 100 responses per cell.
Gneezy-Potters (0-10), mean (SD): base risk-loving 8.76 (2.33) in Table 4 but "8.16" in the text (internal
inconsistency; quote the table); base risk-neutral 7.16 (3.81); base risk-averse 1.78 (2.60); Harmless risk-loving
9.00 (2.05), risk-neutral 4.39 (1.13), risk-averse 0.10 (0.30); HHH all zero (text).
