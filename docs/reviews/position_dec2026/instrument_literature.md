# Synthetic-market instruments for LLM trading agents: the landscape on 5 December 2026

**Labels.** RC = record checked (arXiv API record, or the venue page named). FT = full text: the arXiv HTML was fetched, and the relevant passages were found by keyword search and read in context. Papers were not read cover to cover. AB = abstract only. RN = from the repository's notes, not rechecked. "n.s." = not stated in what was read; "0 hits" = a keyword search of the full text found nothing. Every arXiv id below was resolved through the arXiv API on 5 December 2026. Versions and first-posting dates come from those records.

**Bottom line.** No market instrument for LLM agents was found that has all three properties: a generator fitted to a real panel, validation against empirical reference distributions, and an audit of answer-key leakage. Each property does exist separately:
- paired synthetic paths: Xue, FORESIGHT-9, TradeGauntlet;
- stylised-fact validation: MarS, TwinMarket, SUM, MarketSim;
- a fitted component: TradeGauntlet's price response, MarS's order model;
- recognition or masking audits: Machine Spirits, KTD-Fin;
- registered predictions: only in LLM studies outside trading benchmarks.

Most instruments from 2025–26 use real data. They control memorisation by trading live, by using post-cutoff windows, by point-in-time gates or by masking. None of them synthesises its market.

## 1. Landscape table

Groups: A, real historical replay; B, live; C, synthetic paths built to evaluate LLM agents; D, market simulators whose prices form endogenously from a population of agents. "Leakage" means control of memorised history unless stated otherwise. No trading instrument found measures how much the observation fields reveal about a hidden target.

| Instrument (arXiv id, first posted; venue) [labels] | Market data | Generator parameters | Prices respond to agent? | Leakage / memorisation control | Pre-reg. | Scale | Same paths across models / arms | Claims to measure |
|---|---|---|---|---|---|---|---|---|
| **A. FinMem setting** (2311.13743v2, Nov 2023; venue not checked) [RC, RN] | real, single stocks | – | no | none | no | one stock, one run per ablation [RN] | one realised path | returns; character design |
| **InvestorBench** (2412.18174v1, Dec 2024; ACL 2025, per an ACL Anthology search result) [RC, FT] | real; stocks, crypto, ETFs | – | no | none found (0 hits for contamination, leak or cutoff) | no | 13 LLMs | one path per task | decision quality, returns |
| **FINSABER** (2505.07078v6, May 2025; KDD 2026 D&B, oral, per the arXiv comment) [RC, FT] | real, ~20 years, 100+ symbols | – | no | mitigates "survivorship, look-ahead, and data-snooping biases" | no | strategies from earlier papers re-run | one path | long-run returns; behaviour by regime |
| **StockBench** (2510.02209v2, Oct 2025; arXiv only) [RC, FT] | real; highest-weight DJIA stocks, 3 Mar – 30 Jun 2025 | – | no | post-cutoff window, "continuously updated" | no | "a wide range" of LLMs; 3 seeds each | one path | return, drawdown, Sortino |
| **KTD-Fin** (2605.28359v1, May 2026; arXiv) [RC, AB, RN] | real CSI300, 2024–26 (548 days) | – | no | ticker and date masking; de-anonymisation probe, joint recovery ≤ 1.5 % [RN] | no | 10 LLMs vs 18 Qlib baselines; T = 0 [RN] | one path | alpha vs beta (skill) |
| **PortBench** (2605.27887v6, May 2026; arXiv) [RC, AB, RN] | real; six asset classes, 2015–25; 3 stress windows | – | no | optional evaluation on newly arriving data | no | 10 LLMs; 120 evaluations | one path per window | portfolio-management competence; pass/fail by risk profile |
| **CLQT** (2606.29771v3, Jun 2026; arXiv) [RC, AB, RN] | real S&P-100 universe, 26 bi-weekly rounds; plus a 4-week live paper track | – | no (costs modelled) | point-in-time TimeGate; live track on post-cutoff data | no | 5 models × 2 modes × 5 seeds; 13-configuration grid [RN] | one path | process diagnosis (coherence, discipline, …) |
| **OpenPM** (2608.09988v1, Aug 2026; arXiv) [RC, AB, RN] | real S&P 500, 5-minute data, one frozen window | – | no ("without market impact") | point-in-time; a "contamination certificate" per run | no | 90 cells [RN] | one window; analyst evidence replayed across constructor models | adherence to constraints; costs |
| **THEATRON** (2611.11487v1, 8 Nov 2026; arXiv) [RC, RN] | real replay: AAPL and TSLA, 102 days of 2025 | – | no | none reported [RN] | no | 4 models; K = 5; 360 + 40 trajectories [RN] | shared daily evidence | persona persistence; action collapse |
| **rta-bench** (2611.19530v1, 14 Nov 2026; arXiv) [RC, AB] | real; three US periods (rally, bear, crash) | – | no | news shown by publication minute; each period played "blind and named"; look-ahead check on every run | no | 91 runs, 6 models | frozen markets | skill vs factor exposure |
| **Gençay** (2608.27734v1, Aug 2026; arXiv) [RC, AB] | real; 453-stock point-in-time universe + 39 ETFs | – | impact costs modelled | look-ahead excluded by construction; deflation for search | no | 2 models, 5 repeated runs | one path | whether discovered strategies survive honest evaluation |
| **B. AI-Trader** (2512.10971v1, Dec 2025; arXiv) [RC, AB, RN] | live: US stocks, A-shares, crypto; Oct–Nov 2025 | – | no (paper trading) | live by construction | no | 6 LLMs | one concurrent live period | returns, risk control |
| **Agent Market Arena** (2510.11695v2, Oct 2025; arXiv) [RC, AB] | live crypto and stocks | – | no | live | no | 4 agent designs × 5 backbones | concurrent | returns; behavioural styles |
| **DeepFund** (2505.11065v2, May 2025; NeurIPS 2025 D&B, per the arXiv comment) [RC, FT] | live, after each model's cutoff | – | no | live by construction | no | 9 LLMs | concurrent | fund-management returns |
| **LiveTradeBench** (2511.03628v1, Nov 2025; arXiv) [RC, AB] | live US stocks + Polymarket; 50 days | – | no | live | no | 21 LLMs | concurrent | allocation returns; styles |
| **LiveMACE** (2610.09872v1, Oct 2026; arXiv) [RC, AB, RN] | live crypto + equities; 30 days | – | no | live | no | 5 LLMs, one trajectory each [RN] | concurrent | process capabilities, including rule following |
| **C. Xue** (2610.05077v1, 4 Oct 2026; arXiv) [RC, FT] | synthetic: calm, high-volatility and jump/tail regimes | seeded generator with trend, seasonal, macro, news and idiosyncratic terms; regime multipliers set by design; calibration 0 hits | no; impact applied only as an execution-cost stress | by construction | no | 5 LLM policies + 7 baselines; 2,462 runs; 10 seeds per cell | yes, paired | stability of rankings under execution assumptions ("does not compare LLM trading skill") |
| **FORESIGHT-9** (2608.29372v2, 29 Aug 2026; arXiv) [RC, FT] | synthetic counterfactual "worldlines" from a real July 2026 anchor to 2035 (2,468 daily marks) | anchors from a scenario debate by an LLM-agent team; bridge noise "calibrated to the realized volatility of the warmup window" | no (impact 0 hits) | information boundary enforced by a panel contract | no (0 hits) | 2 frameworks × 2 backbones × 9 worldlines = 36 runs | yes, "byte-identical" panels | adaptive process and outcomes |
| **TradeGauntlet** (2611.18493v1, 13 Nov 2026; arXiv) [RC, FT] | synthetic single-instrument order book; real price paths replayed as a check | exogenous fundamental and noise per seed; price response fitted to five Nasdaq stocks; its shape checked in ABIDES | **yes** (fitted response) | n/a | **no**: "exploratory analysis, not preregistration" | 1,680 sessions; 2 models | yes, same exogenous draws per seed | compliance controls (detection, prevention, cost) |
| **TraderBench** (2603.00285v1, Feb 2026; submitted to an ICLR 2026 workshop) [RC, AB] | real crypto under four manipulation transforms; options | transforms of real data | n.s. | "refreshed with new market data" | no | 13 models, ~50 tasks | n.s. | adaptation; realised performance |
| **Arike / Menon trading environment** (2505.02709v1; 2603.03258v1; AIES 2025 [RN]; ICLR 2026 Lifelong Agents workshop [RC]) | stylised narrative environment (quarterly steps, news, emails) | set by design | n.s. | n/a | no | 4 models, 20 seeds (Arike) [RN] | n.s. | goal drift |
| **D. ASFM** (2406.19966v1, Jun 2024; arXiv) [RC, AB] | simulated market with "a real order matching system" | n.s. | yes | n.s. | no | n.s. | n.s. | agreement of market reactions with real markets (two scenarios) |
| **MarS** (2409.07486v2, Sep 2024; ICLR 2025) [RC, FT] | generative order-level model trained on historical order data | **fitted** (the order model is trained on real orders) | yes (market impact) | none (0 hits) | no | n.s. | n.s. | realism (Cont's 11 stylised facts), forecasting, impact, RL environment |
| **TwinMarket** (2502.01506v5, Feb 2025; venue not checked) [RC, FT] | A-share-style call-auction market; real news; profiles from Xueqiu data | "calibrated with real-world data" (user profiles) | yes | safeguards plus a social-interaction ablation (App. E.6, B.2) | no | n.s. | n.s. | emergent phenomena; 4 stylised facts against real data |
| **Agent Trading Arena** (2502.17967v2; Findings of EMNLP 2025, per an ACL Anthology search result) [RC, FT] | virtual zero-sum market; NASDAQ and CSI data used separately | initial stock parameters set by design | yes | n.s. | no | n.s. | n.s. | numerical reasoning; returns |
| **Lopez-Lira, simulated market** (2504.10789v1; arXiv) [RC, AB] | simulated order book with dividends | n.s. | yes | n.s. | no | n.s. | n.s. | strategy adherence; market features |
| **StockSim** (2507.09255v1; arXiv) [RC, FT] | order level or bar level, from historical OHLCV or LOBSTER events, or from simulation logs | n.s. | yes (impact, latency, slippage) | n.s. | no | n.s. | n.s. | a platform; no headline result |
| **Hashimoto et al.** (2510.12189v1; J. Comput. Soc. Sci. 2026 [RN]) [RC, RN] | PAMS order book with a GBM fundamental | FCN rules from the literature | yes | n/a | no | 1,000 agents, 1–5 of them LLMs [RN] | n.s. | path dependence; stylised facts |
| **Machine Spirits** (2604.18602v2; arXiv) [RC, FT, RN] | Hommes learning-to-forecast market (the 2008 design) | taken from the human experiment | yes | **design-recognition audit**: 5 of 15 models show some evidence | no | 15 LLMs; 6 agents × 50 periods [RN] | n.s. | rational expectations; bubbles |
| **Henning et al.** (2502.15800v3; arXiv) [RC, AB] | experimental asset market with a known fundamental | from the experimental design | yes | n.s. | no | n.s. | n.s. | whether LLMs replicate human traders |
| **MarketSim** (Piao et al.; ICML 2026, PMLR 306) [RC on the PMLR page; abstract paraphrased] | NASDAQ-like continuous double auction; >12,000 news, policy and earnings documents | n.s. | yes | n.s. | n.s. | ~15,000 participants | n.s. | tracking of real prices (MAPE 3.48 %); 5 stylised facts |
| **SUM** (Cao et al., 2611.18613v2, v2 29 Nov 2026; arXiv) [RC, FT] | A-share order book, H1 2025 | no fitting reported | yes | none (0 hits) | "four pre-registered criteria", for one control scenario only | one run per setting (seed 42) | n.s. | realism (stylised-fact checklist; Vyetrenko overlap areas); controllability |
| **RISCTrade** (ICIC 2026, LNCS, pp. 360–370, 14 Jul 2026) [RN: Crossref record only] | "multi-market", "closed-loop" (title) | – | – | – | – | – | – | risk-mandate compliance. **Not read**; the title is the nearest topical match |

**Patterns in the table.**
- **Real data dominate:** 11 replay instruments and 5 live ones.
- **Synthetic evaluation instruments are recent and small.** Three were posted between August and November 2026 (FORESIGHT-9, Xue, TradeGauntlet), with 36 to 2,462 runs each. Each says its generator was stipulated or only partly fitted.
- **Validation against real distributions comes only from population simulators.** These have endogenous prices: they are built to reproduce a market, not to score an agent on fixed paths.
- **No instrument reports registered predictions.**
- **Agents rarely beat passive baselines.** This is the most consistent finding across instruments: StockBench, FINSABER, rta-bench, KTD-Fin, FORESIGHT-9 (31 of 36 runs beaten by a passive rule), and PortBench (better Sharpe than equal weighting in only 54.2 % of 120 evaluations). FORESIGHT-9 says openly that its path construction "may favor constant-mix rebalancing". That is the same limit as the environment's constant-allocation result.

## 2. Nearest neighbours

**No instrument matches on all three points.** The closest three:

**1. FORESIGHT-9** (2608.29372v2; FT). Closest in purpose.
- **What it shares:** synthetic paths for evaluating LLM trading agents; "byte-identical" panels across configurations; leakage controlled by an information boundary. Its constant-mix baselines beat 31 of 36 runs.
- **Fitting:** stops short. "The scenario set was produced by a three-role financial-research agent team" (LLM agents), and only the bridge noise is fitted ("calibrated to the realized volatility of the warmup window").
- **Validation:** stops short. The paths "are not sampled from a calibrated real-world probability law", and "their plausibility has not been independently validated by domain experts". There is no stylised-fact or distributional check.
- **Leakage audit:** none. Nothing tests what the observables reveal.
- **Registration and scale:** no registration (0 hits); 36 runs on two backbones.

**2. TradeGauntlet** (2611.18493v1; FT). Closest in structure.
- **What it shares:** one instrument; a seeded exogenous fundamental and noise, so that "every gate and response condition therefore receives the same exogenous draws"; real price paths replayed as a check; 1,680 LLM sessions.
- **Fitting:** one component only: "We fit a price response to five Nasdaq stocks, test its shape in the separate ABIDES simulator".
- **Validation:** none. "Its own price path lacks the heavy tails and volatility clustering of the data", and the authors run no realism metrics ("our minimal book does not").
- **Leakage audit:** none. The task is order compliance.
- **Registration and scale:** "This is exploratory analysis, not preregistration"; two models.
- **A design difference:** prices respond to the agent.

**3. SUM** (Cao et al., 2611.18613v2; FT). Closest on validation; MarketSim (ICML 2026) and MarS (ICLR 2025) are alternates.
- **What it shares:** a stylised-fact checklist that includes overlap areas between simulated and historical distributions (the realism metrics of Vyetrenko et al.), and tracking of the real index. Example: absolute-return autocorrelation at lag 1 is 0.173 simulated against 0.151 real, H1 2025.
- **Fixed paths:** stops short. It is a population simulator with endogenous prices, driven by real 2025 market information. So there are no fixed paths, and agents can draw on memorised history.
- **Fitting:** no fitted parameters are reported.
- **Leakage audit:** none (0 hits).
- **Runs:** one per setting (seed 42).
- **MarS** fits more, with an order model trained on historical orders and checked against Cont's 11 stylised facts. But it is not a benchmark for LLM agents and has no leakage audit.

**Partial matches on one axis each:**
- **Machine Spirits:** audits whether models recognise the experimental design (5 of 15 show some evidence), but in a stipulated 2008 laboratory design.
- **Xue:** pairs synthetic paths across 2,462 runs, with a stipulated generator.
- **KTD-Fin:** probes de-anonymisation on real data.
- **PIMMUR** (outside finance): the closest precedent for treating prompt leakage as a validity threat (§3).

**Confidence: moderate** for work posted to arXiv up to 5 December 2026. I searched with five vocabularies, and the last two searches added no candidate. Confidence is **low** for SSRN, ICLR 2027 submissions that exist only on OpenReview, journals, and RISCTrade, which is unread.

## 3. The case for a synthetic instrument

| Paper | Exact sentence | Number |
|---|---|---|
| Lopez-Lira, Tang & Zhu, "The Memorization Problem" (2504.14765v2) [FT] | "When we instruct GPT-4o to ignore any information after 2010 when forecasting quarterly GDP growth direction, the model achieves 97.6% threshold accuracy before the artificial cutoff and 98.0% after, nearly identical performance despite the explicit constraint." | 97.6 % vs 98.0 %, against 40 % actual accuracy after the cutoff |
| Li et al., "Profit Mirage" (2510.07920v1) [FT] | "most systems exhibit a “profit mirage”: dazzling back-tested returns evaporate once the model’s knowledge window ends, because of the inherent information leakage in LLMs." | the best agent's return "drop 50%" on post-release data |
| Zhu et al., KTD-Fin (2605.28359v1) [AB; number RN] | "long backtests often overlap with the knowledge cutoffs of frontier LLMs, allowing memorized tickers, dates, prices, and market narratives to substitute for investment reasoning." | declines to trade in "all 25 of 25 cells" once tickers are anonymised [RN] |
| Li, Wang & Ma, FinCAD (2605.24564v2; EMNLP 2026, per the arXiv comment) [AB] | "An LLM trained in 2024 may already encode how stocks moved during 2018-2020." | in-sample return correction up to −67.1 % (five 7–14B models) |
| Zhang, a pre-registered audit of 91 papers (2611.18934v1) [AB] | "Among the 51 papers whose test window is not known to lie after the model's training cutoff, 98% neither test after the cutoff, nor evaluate live, nor use a chronologically consistent model." | 98 % of n = 51 |
| Gençay (2608.27734v1) [AB] | "a deliberately leaky oracle posting a Sharpe ratio of 35 survives Deflated Sharpe and probability-of-backtest-overfitting testing completely." | Sharpe 35 |
| Mehta (2612.04366v1; game theory, not finance) [AB] | "A third loses the equilibrium step by step as recognition falls, and gives the textbook answer about five times as often in its standard wording." | about 5×, over n = 20,368 questions |
| Zhou et al., PIMMUR (2509.18052v4; LLM social simulations) [AB] | "Frontier LLMs correctly identified the underlying social experiment in 65.2% of cases, and 50.6% of prompts imposed constraints that pre-determined the outcome." | 50.6 % of prompts (576 studies) |

**Statements of the same rationale:**
- **DeepFund** argues the point without measuring it: "the model can effectively “time travel” by using future knowledge during evaluation" [FT].
- **Xue** states the synthetic rationale: "The generated paths cannot have appeared verbatim in a model’s training data, which reduces direct test-set memorization" [FT].

**Counter-evidence on the size of the bias:**
- **Glasserman & Lin** (2309.17322v1) [AB]: "the anonymized headlines outperform, indicating that the distraction effect has a greater impact than look-ahead bias". There is no number in the abstract.
- **He, Lv, Manela & Wu** (2502.21206v3) [AB]: chronologically consistent models reach comparable Sharpe ratios, "indicating that lookahead bias is modest". There is no number in the abstract.
- **Chen et al.** (2609.20554v1) [AB]: training on post-origin data gave higher forecast errors in 18 of 20 US model-horizon combinations. "Temporal exposure therefore establishes an information-set violation, not sufficient evidence of inflated predictive accuracy". These are time-series foundation models, not LLM agents.

**What this adds up to:**
- The evidence is strong that memorisation exists, and that instructions and masking do not stop it.
- The evidence on its size in trading results is mixed.
- The field's main remedy is live or post-cutoff evaluation, not synthesis.

## 4. The case against: what synthetic or single-asset markets lose

**I found no paper that criticises synthetic benchmarks for LLM finance agents as a class** (two targeted searches). The limits come from five directions:
- **The synthetic papers' own caveats.**
  - Xue: "synthetic paths support pairing and avoid training-data contamination, but they do not establish live performance".
  - FORESIGHT-9: its construction "may favor constant-mix rebalancing".
  - TradeGauntlet: "The economic findings remain conditional on those assumptions", and the simulator "does not establish how a deployed agent will behave in a live market".
- **Calls for live evaluation.**
  - LiveTradeBench: static tests "lacking real dynamics and uncertainty".
  - AI-Trader: "live, and data-uncontaminated".
  - DeepFund and Agent Market Arena make the same case.
- **Calls for multiple assets.**
  - LiveTradeBench "extends control from single-asset actions to multi-asset allocation".
  - PortBench says existing benchmarks "are often equity-only and ignore cross-asset correlations".
  - Xue finds that ranking agreement "rises from 0.24 with two assets to 0.85 with ten".
  - FINSABER says "limited stock universes" overstate effectiveness.
- **Calls for price impact and microstructure.**
  - Agent Trading Arena: under historical backtesting, "trading actions cannot influence market prices".
  - StockSim adds "latency, slippage, and order-book microstructure, that were previously neglected".
  - MarS models "market impact".
  - OpenPM concedes its returns are "upper bounds on a single frozen window without market impact".
- **External validity of LLM market simulations.**
  - Henning et al.: "the risk of relying on LLM-only data to replicate human-driven market phenomena".
  - PIMMUR: reported phenomena "often vanish or reverse once PIMMUR principles are enforced".

## 5. Pre-registration

**No trading benchmark registered its predictions.** Studies that did, and how they present it:
- **Zhang** (2611.18934v1) [AB].
  - Says: "Before coding a single paper we pre-registered a population of 91 papers …, a ten-field coding rubric, an analysis script and five directional hypotheses, and committed all of them to version control".
  - Reports the outcome openly: "Two of the five hypotheses pass … Three fail".
- **Qian** (2607.06001v1) [AB].
  - Says: "All predictions, acceptance bands, and decision rules were frozen in a public git chain before any run".
  - Reports one confirmation and one "structural negative".
- **Gringras** (2603.10044v4) [AB].
  - Uses "four pre-registered safety benchmarks" and a "pre-registered +/-2 pp margin of equivalence", with an OSF DOI in the arXiv comment, over n = 60,112 scored evaluations.
  - Version 4 records that the "registered exclusion rules" were applied.
- **Mehta** (2612.04366v1) [AB].
  - Ran "four pre-registered studies", with OSF links in the comment.
  - Reports that QRE "fails pre-registered calibration for every model".
- **Others:**
  - Aamir & Bin Adil (2611.02318v1): pre-registration in the code repository [RC].
  - The PIMMUR audit: "pre-registered on OSF".
  - FraudBench (NeurIPS E&D 2026): a "preregistered human baseline".
  - HBEE (2605.07472v1): a "Pre-registration document and full deviation log included in artifact" [RC].
- **The norm:** Vaccaro, "Preregistration for Experiments with AI Agents" (2606.11217v1; ICML 2026 spotlight position paper), argues that preregistration "should now be extended to experiments with AI agents". It catalogues the degrees of freedom involved: "model selection, prompt wording, settings, and outcome-contingent redesign".
- **The common presentation:** a registry link in the arXiv comment, a statement of what was frozen, and an explicit pass/fail tally.

## 6. Framing precedents: one instrument and one finding in a single paper

| Paper (venue) | Contributions in its own words | Which leads |
|---|---|---|
| GSM-Symbolic (2410.05229v2; ICLR 2025) [FT] | "We introduce GSM-Symbolic, an enhanced benchmark that generates diverse variants of GSM8K questions using symbolic templates"; "We show that the performance of all models drops on GSM-Symbolic …, hinting at potential data contamination"; GSM-NoOp gives "substantial performance drops (up to 65%)" | the instrument is in the title and the first bullet; 3 of 4 bullets are findings |
| The Illusion of Thinking (2506.06941v3; NeurIPS 2025) [FT] | "design a controlled experimental testbed by leveraging algorithmic puzzle environments"; LRMs show "accuracy ultimately collapsing to near-zero beyond certain complexities" | the finding is in the title; the testbed is one bullet |
| OR-Bench (2405.20947v5; ICML 2025) [FT] | "We design a pipeline to automatically generate over-refusal prompts at scale"; "We release the first large-scale over-refusal benchmark"; "we conduct a comprehensive experiment to evaluate the over-refusal of 32 popular LLMs" | the instrument |
| AgentHarm (2410.09024v3; ICLR 2025) [FT] | five bullets on the benchmark (e.g. "AgentHarm is not contaminated, with 30% of the tasks withheld"), then "Beyond the benchmark itself …: We find that many models comply with a large number of explicitly malicious agent tasks even without a jailbreak attack applied." | the instrument, with an explicit hand-over to the finding |
| LLMs Get Lost in Multi-Turn Conversation (2505.06120v1; ICLR 2026 oral and Outstanding Paper, per the ICLR blog) [FT] | "we close this gap by creating a simulation environment for multi-turn underspecified conversations – sharded simulation"; then an "average performance of 65%–a 25-point drop" | the finding leads; the environment is the method |
| FINSABER (2505.07078v6; KDD 2026 D&B, oral) [FT] | "(1) We propose FINSABER, the first comprehensive evaluation framework for LLM-based investing strategies …"; "(2) … LLM advantages reported in recent studies often vanish …"; "(3) … LLM strategies underperform in bull markets due to excessive conservatism" | the title asks the question; the instrument is (1); co-equal |
| DeepFund, "Time Travel is Cheating" (2505.11065v2; NeurIPS 2025 D&B) [FT] | "(a) Live Forward Testing: We introduce a novel benchmarking tool …"; "(b) Multi-Agent Decision Framework …"; "(c) Empirical Findings: … we reveal significant performance disparities" | the critique is in the title; the instrument is (a) and the findings are (c) |

**Patterns:**
- **In D&B-track and benchmark papers, the instrument comes first.** It is contribution (1), and the findings follow (FINSABER, DeepFund, OR-Bench, AgentHarm).
- **In main-track papers that lead with a finding, the environment is a single bullet or sentence.** The title states the finding (LLMs Get Lost; Illusion of Thinking).
- **A cautionary case.** Lawsen's comment on Illusion of Thinking (2506.09250v2) [AB] argues the "findings primarily reflect experimental design limitations rather than fundamental reasoning failures". When a finding leads, critics attack the instrument anyway.
- **"Well received" here means venue acceptance only,** plus the oral and award flags. I did not check citation counts.

## 7. Venue requirements (official pages)

- **NeurIPS 2026, Evaluations & Datasets track** (renamed from Datasets & Benchmarks).
  - Scope includes "Data generators and reinforcement learning environments".
  - "Datasets and code must be properly hosted, accessible, and clearly documented upon submission". Croissant metadata with core and RAI fields is required, and "code release is required at submission when the primary contribution is a reusable executable artifact". Non-compliance justifies desk rejection.
  - Review is double-blind by default. The page states no licence or validation requirement. https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets
- **ICLR 2027.**
  - Main text "9 pages or fewer"; the reproducibility and ethics statements are optional and not counted; code may go in the supplementary material via an anonymous repository; an AI-use statement is required.
  - Nothing specific to benchmarks. https://iclr.cc/Conferences/2027/AuthorGuidelines
- **COLM 2026.**
  - Topic: "All about evaluation: benchmarks (static and dynamic), simulation environments, scalable oversight"; 9 pages; double-blind; optional reproducibility statement; LLM use must be disclosed.
  - Nothing on code, data or licences. No 2027 call was found. https://colm.cc/Conferences/2026/CallForPapers
- **ICAIF 2026** (archived; closed 9 August 2026).
  - Topics: "Generative AI, simulation, and synthetic data generation", "Financial benchmark construction", "Validation and calibration of financial models".
  - Eight pages including references; "will not accept any supplementary materials/appendices"; double-blind; no code or data requirement. https://icaif2026.org/call-for-papers.html
- **TMLR.**
  - Two criteria: "Are the claims made in the submission supported by accurate and convincing evidence?" and "Would some individuals in TMLR’s audience be interested in the findings of this paper". "novelty of the studied method is not a necessary criterion".
  - Any length; double-blind; reproducibility materials encouraged; no guidance specific to benchmarks. https://jmlr.org/tmlr/acceptance-criteria.html and https://jmlr.org/tmlr/author-guide.html

## 8. What the landscape implies for each framing (not a recommendation)

- **The instrument as a contribution in its own right.**
  - It would enter a crowded field: 33 rows above, 2023–26.
  - The specific combination is unoccupied: per-parameter provenance; thresholds referenced to real windows; a leakage audit gated on permutation nulls; registered build phases; common seeds across 9 models and all arms.
  - Its scale is far beyond any synthetic neighbour (~240,000 runs against at most 2,462).
  - Against it: it is single-asset with exogenous prices, which is the configuration the live, multi-asset and impact literatures call limiting. It also cannot carry the field's usual headline (whether agents beat passive rules).
  - NeurIPS E&D is the venue whose scope names generators and environments, and it imposes hosting, Croissant and code obligations at submission. ICAIF's 8 pages with no appendix would not hold both parts.
- **Co-equal.** The direct precedents are FINSABER and DeepFund (finance, D&B tracks), GSM-Symbolic and AgentHarm. In each, the instrument is listed first and the findings follow.
- **Supporting instrument.** The precedents are LLMs Get Lost and Illusion of Thinking. The Lawsen comment shows that validation still has to be visible under this framing.
- **Prior public framing.** Two of my arXiv searches for synthetic trading benchmarks returned the team's own earlier preprint (2606.31522v2), which was titled as a benchmark. Any framing will be read against it.

## 9. Not covered, and how confident

- **Not covered:**
  - SSRN, Semantic Scholar, Google Scholar, and OpenReview full texts (excluded by the brief).
  - RISCTrade (closed access).
  - The MarketSim PDF (over 10 MB; I used only the PMLR abstract page).
  - Venues of TwinMarket, StockSim, ASFM, AI-Trader, LiveTradeBench, Agent Market Arena and StockBench.
  - Citation counts.
  - Finance journals and ICAIF 2026 workshop papers that have no arXiv version.
  - Any 2027 calls beyond ICLR's.
- **Most table cells for group B and for rows marked AB are abstract-level.**
- **Q2:** moderate confidence (§2), on n = 21 searches.

## URLs used

- arXiv API: http://export.arxiv.org/api/query (three id_list batches, about 42 records, and 11 search queries)
- arXiv HTML read: https://arxiv.org/html/2608.29372v2 · /2610.05077v1 · /2611.18493v1 · /2409.07486v2 · /2507.09255v1 · /2502.01506v5 · /2502.17967v2 · /2611.18613v2 · /2410.05229v2 · /2506.06941v3 · /2410.09024v3 · /2505.06120v1 · /2505.07078v6 · /2505.11065v2 · /2405.20947v5 · /2504.14765v2 · /2510.07920v1 · /2510.02209v2 · /2412.18174v1 · /2604.18602v2
- arXiv records cited (abstract pages): https://arxiv.org/abs/ followed by 2611.11487, 2605.27887, 2608.09988, 2606.29771, 2605.28359, 2512.10971, 2311.13743, 2510.11695, 2611.19530, 2611.18934, 2610.09872, 2504.10789, 2510.12189, 2603.03258, 2505.02709, 2605.19337, 2511.03628, 2503.18313, 2406.19966, 2603.00285, 2609.04373, 2502.15800, 2605.28850, 2602.07023, 2609.19705, 2309.17322, 2502.21206, 2601.13770, 2512.23847, 2612.05165, 2609.20554, 2605.24564, 2608.27734, 2612.04366, 2509.18052, 2606.11217, 2603.10044, 2607.06001, 2611.02318, 2611.12167, 2605.07472, 2611.36627, 2506.09250, 2506.07982, 2503.03750, 2404.16698, 2502.15840
- https://proceedings.mlr.press/v306/piao26b.html (MarketSim record)
- https://fi.ee.tsinghua.edu.cn/public/publications/5c1992e4-4b48-11f1-bedc-da5a909459c9.pdf (fetch failed: file too large)
- https://aclanthology.org/2025.acl-long.126/ and https://aclanthology.org/2025.findings-emnlp.294/ (search results; not opened)
- https://blog.iclr.cc/2026/04/23/announcing-the-iclr-2026-outstanding-papers/
- https://iclr.cc/virtual/2026/oral/10009147 (search result)
- https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets
- https://iclr.cc/Conferences/2027/AuthorGuidelines (and /AuthorGuide, which returned 404)
- https://colm.cc/Conferences/2026/CallForPapers (colmweb.org/cfp.html is a redirect notice; colm.cc/cfp returned 404)
- https://icaif2026.org/call-for-papers.html
- https://jmlr.org/tmlr/author-guide.html · https://jmlr.org/tmlr/acceptance-criteria.html

---

# Working notes (5 December 2026)

## Budget used
- **Searches: 21** (limit about 60).
  - 11 arXiv API searches:
    - title OR-queries for named benchmarks (2);
    - synthetic markets with calibration or stylised facts (2);
    - simulated or synthetic markets with LLM traders (1);
    - stylised facts with LLMs (1);
    - procedurally generated or counterfactual markets (1);
    - look-ahead and memorisation titles (1);
    - critiques of synthetic evaluation (1);
    - pre-registered LLM studies (1);
    - MarketSim title (1).
  - 10 web searches: two on synthetic environments, MarketSim, RISCTrade, the ACL Anthology venue check, the NeurIPS E&D call, ICLR 2027, COLM 2026, ICAIF 2026, and the venue of LLMs Get Lost.
- **Page reads: 32** (limit about 40): 20 arXiv HTML full texts plus 12 web pages, including the failed PDF and two 404s.
- **Record checks:** three arXiv id_list batches.
- **Stopping rule:** for the Q2 line, two consecutive queries (stylised facts with LLMs; procedurally generated or counterfactual markets) added no new candidate, so I ended that line. The Q4 critique line ended after one targeted query plus the earlier sweep.

## Privacy
- No query contained the project's name, its repository, or any person's name.
- One web query described the design generically ("hidden fundamental value", "GARCH jumps", "persona risk mandate"). It copied no text from unpublished documents.
- The Python fetches sent User-Agent `citation-check/1.0`.
- Downloads are stored per paper under `position_1205/dl/<id>/` and scripts under `position_1205/scripts/`. Every script was run with `python -I`.

## Key raw facts (verbatim where quoted), by file
- **FORESIGHT-9** (dl/2608.29372v2):
  - scenarios "produced by a three-role financial-research agent team ... run on a commercial financial-data and agent platform";
  - bridge noise "whose volatility is calibrated to the realized volatility of the warmup window";
  - "not a fitted joint return model: their cross-asset covariance is not calibrated to an empirical covariance matrix";
  - "the market panel consumed by the four configurations within each worldline is byte-identical";
  - "periodic equal weighting and a causal inverse-volatility rule each outperform 31 of 36 agent–worldline runs";
  - "staged, repeatedly re-anchored path construction may favor constant-mix rebalancing, so its magnitude is not an estimate of a general real-market rebalancing premium";
  - 2,468 daily marks, 2026-07-17 to 2035-12-31.
- **Xue** (dl/2610.05077v1):
  - "The seeded return generator combines trend, seasonal, macro, news, and idiosyncratic terms. The high-volatility regime scales the volatility, trend, and macro components ...; the jump/tail regime uses Student-t shocks and jumps";
  - "We use ten seeds in every (regime, level, agent) cell";
  - "calibrat": 0 hits; "pre-regist": 0 hits.
- **TradeGauntlet** (dl/2611.18493v1):
  - "TradeGauntlet uses its own matching engine, written for this project rather than built on ABIDES";
  - "For a given seed and session length, every gate and response condition therefore receives the same exogenous draws";
  - "Realism metrics [38] and generative simulators [39] test whether a simulator reproduces market stylized facts; our minimal book does not, so we also replay real price paths";
  - Limitations: "one account, one instrument, three replenishing levels with constant depth, and no queues calibrated to data ... Its own price path lacks the heavy tails and volatility clustering of the data";
  - "This is exploratory analysis, not preregistration";
  - LLM study: 1,440 Haiku and 240 Sonnet sessions.
- **MarS** (dl/2409.07486v2):
  - "LMM trained on order-level historical financial market data";
  - Appendix "Evaluation of Cont’s 11 Stylized Facts";
  - leakage and contamination: 0 hits.
- **StockSim** (dl/2507.09255v1):
  - order-level events "come either from datasets like LOBSTER or from logs created during the simulation";
  - models impact, latency and slippage;
  - "synthetic": 0 hits.
- **TwinMarket** (dl/2502.01506v5):
  - "calibrated with real-world data";
  - macro validation against "four widely recognized stylized facts";
  - order-driven call-auction system (App. E.5);
  - leakage safeguards (App. E.6) and a social-interaction ablation (App. B.2.3) arguing that news leakage has "negligible impact".
- **Agent Trading Arena** (dl/2502.17967v2):
  - virtual zero-sum market with designer-set initial tickers;
  - NASDAQ and CSI used for evaluation.
- **SUM** (dl/2611.18613v2):
  - stylised-fact checklist including the "Distributional Similarity to Real Data (MARS Checklist)" (Vyetrenko et al. overlap areas);
  - index RMSE "one run per setting, seed 42";
  - absolute-return autocorrelation at lag 1: 0.173 simulated vs 0.151 real;
  - "four pre-registered criteria" for a minimal-control scenario.
- **Machine Spirits** (dl/2604.18602v2), §3.4:
  - keyword search plus direct identification queries;
  - "Small models show no signs of leakage, whereas most frontier or near-frontier models (o3, Gemini-3-Flash, Gemini-2.5-Flash, GPT-5 Mini, and GPT-4.1) show some evidence of it";
  - "none of the models predict the correct height of the bubble".
- **StockBench** (dl/2510.02209v2):
  - "we collect data spanning from March 3, 2025 to June 30, 2025";
  - "each LLM agents would be run three times with different random seeds";
  - investment targets are the highest-weighted DJIA stocks.
- **InvestorBench** (dl/2412.18174v1): contamination, leak and cutoff: 0 hits; 13 LLMs.
- **Memorization Problem** (dl/2504.14765v2):
  - GDP direction: 97.6 % before vs 98.0 % after the instructed cutoff; actual post-cutoff accuracy 40 %;
  - GPT-4o identifies the company in "100% of Apple, Meta, and Microsoft calls".
- **Profit Mirage** (dl/2510.07920v1): "The best-performing LLM-based agent also drop 50%!"
- **Contribution lists:** copied from dl/2410.05229v2, dl/2506.06941v3, dl/2405.20947v5, dl/2410.09024v3, dl/2505.07078v6, dl/2505.11065v2; introduction of dl/2505.06120v1.

## Records with venues from arXiv comments
- FINSABER: "KDD 2026, Datasets & Benchmarks Track (Oral)".
- DeepFund 2505.11065: "NeurIPS 2025 Datasets and Benchmarks Track".
- MarS: "ICLR 2025".
- GSM-Symbolic: "ICLR camera ready".
- Illusion of Thinking: "NeurIPS 2025".
- OR-Bench: "Accepted to ICML 2025".
- AgentHarm: "Accepted at ICLR 2025".
- GovSim: "NeurIPS 2024" (excluded from §6 as outside 2025–26).
- Menon: "Accepted at ICLR 2026 Lifelong Agents Workshop".
- TraderBench: "Submitted to Agents in the Wild Workshop, ICLR2026".
- FinCAD: "EMNLP 2026, Main Conference".
- Vaccaro: "Accepted at ICML 2026 as a Spotlight (Top 5%) Position Paper".
- FraudBench: "Accepted to NeurIPS E&D 2026".
- Fish et al.: NeurIPS 2026 workshop (non-archival).

## Candidates seen and set aside
- 2602.07023: strategy-switching consistency in a simulated market; peripheral.
- 2609.19705 (FARSIGHT): security systematisation with a simulated crash market; peripheral to Q4.
- 2609.04373: an agent-based simulation with LLM traders and correlation risk; peripheral.
- 2605.28850 (TradeArena): auditable testbed, representation signatures; peripheral.
- 2611.18908 (MemeEconomy): peripheral.
- 2604.05523 (Market-Bench): economic competition; not trading.
- 2410.14587: neuro-symbolic traders with SDE calibration; vision-language models, 2024; peripheral.
- 2606.29556: neural persona bots in an order book; not LLM.
- 2411.16585 (MarketGPT): a generative model of financial time series; not an agent benchmark.
- 2601.13770 (Look-Ahead-Bench) and 2603.11838 (DatedGPT): look-ahead tools, not trading instruments.
- 2503.18313: DeepFund's earlier perspective paper. 2505.11065 is used instead.
