# Environment v2.1 as a paper contribution: the evidence for and against

*A read-only review of the working tree at `c582938` (5 Dec 2026). No repository file was changed.*

**Short names for sources.**

| Short name | File |
|---|---|
| H | `docs/env_v2/history/SYNTHETIC_ENVIRONMENT_HISTORY.md` |
| PLAN | `docs/env_v2/v2_1/V2_1_IMPROVEMENT_PLAN.md` |
| DL | `docs/env_v2/decisions/DECISION_LOG.md` |
| P4R, P6R, P7R, P8R | `docs/env_v2/v2_1/PHASE_{4,6,7,8}_REPORT.md` |
| CR | `docs/env_v2/spec/CALIBRATION_REPORT.md` |
| IO | `docs/env_v2/spec/IO_CONTRACT.md` |
| E0 | `docs/env_v2/v1_baseline/E0_SUMMARY.md` |
| README | `docs/env_v2/README.md` |
| E5P | `docs/env_v2/v2_1/PREREG_PHASE_9_STAGE2_E5.md` |
| E5S | `docs/env_v2/generated/v2_1/e9_4/stats_e5_sensitivity/` |
| OPS | `docs/env_v2/v2_1/STAGE2_OPERATIONS.md` |
| MEMO | `docs/paper/POSITIONING_MEMO.md` |
| GUIDE | `docs/paper/PAPER_WRITING_GUIDE.md` |

**"Mine"** marks a count or a computation I made from the files. No file states it.

---

## A. What it is

- **Generator.**
  - The hidden value V is a random walk with drift and t5 shocks.
  - The mispricing x = log(P/V) is an AR(1) with a half-life of 22.38 days. Its shocks are GJR-GARCH-t, with mean-zero jumps clustered at announcements and a variance multiplier per phase.
  - Event scripts pull x toward a target path through an error-correction gain of 0.10.
  - Each run has a 750-day burn-in (H:963-978).
- **What the agent sees each day.** 19 fields: date ("Day-N"), price, SMA20, SMA50, trend strength, trend regime, RSI14, MACD, MACD signal, volume, volume ratio, news sentiment, sentiment 5-day mean, sentiment change, implied volatility, reported P/E, dividend yield, analyst fair value, and days since earnings (IO:58-62). It also sees its own cash, holdings and cash share (IO:71). Price fields carry a hidden render scale per seed, between $7.47 and $240.02 (H:968).
- **The four scenarios.**
  - **Flat:** the mispricing process alone.
  - **Sustained bull:** the same process, with V drifting at U(0.0015, 0.0025) a day (H:592, H:615).
  - **Crash** (discount δ of 0.55, 0.70 or 0.85): a calm setup taking 25–55 % of the horizon, then deterioration, panic and stabilisation. Phase lengths, front-loading, depth (centred on δ) and recovery are drawn from fitted grids. V falls by U(10, 30) % (H:975).
  - **Bull trap:** a mania drift of U(0.02, 0.04), compounding up to a cap. A hazard-based top follows, then a post-top decay with a 40-day half-life (H:976).
- **Horizon:** T = 200 trading days.
- **Action.** A target cash share in [0, 1], traded at the same-day close. Costs are 5 bp per trade, with a 1-point dead band. Long-only (IO:100-104).
- **Hidden from the agent:** V, x, the phase labels, the GARCH state, the P/E multiple and the analyst's error (IO:64-65).
- **Prices do not respond to the agent.** The path is generated before the run, and `step()` takes no action (`envs/synthetic_market.py:350-353`). The same path therefore replays for every persona, arm and model (H:9).

---

## B. Claims the environment can support

| # | Claim | Figure (n) | Label | Source |
|---|---|---|---|---|
| B1 | Every generator quantity in force carries a provenance label, an interval and an n. A loader fails loudly if a parameter file is missing or malformed | Mine, from the 19 generator rows of H §17.1 (about 75 named values): FIT 46, CAL 7, FIT/CAL 3, FIT/DESIGN 2, LIT 3, DESIGN 13, MEASURED 1 (itemised below the table). DERIVED is used only in the audit and scoring layers: the L1 ceiling 0.617, the L2/L2b margins, θ_info 0.05, θ_cost 0.0020 and θ_var 0.0463. **No file states a count by label.** For comparison, about a dozen of v2's roughly 200 numbers had a published source | all five | H:963-988; H:994; README:35; H:138 |
| B2 | A stated real-data panel underlies the fits | Set A: 417 US stocks with full daily histories for 2000–2024, the panel for every fit. Set B: 155 stocks with shorter histories. Both come from a universe of 1,094 names, of which 673 returned data and 86 were flagged for ticker reuse. Other sources: SEC XBRL filings (819 filers), five single-stock implied-volatility indices, a daily news-sentiment index, long-run valuation data and factor data | data | H:338-349 |
| B3 | Volatility, jumps, events and observables are fitted on stated counts | GJR α 0.027 [0.025, 0.030], γ 0.058, β 0.932 (417 of 417 fits converged). Jumps: 2,622,096 stock-days. Phase multipliers: 1,592 drawdowns and 3,125 run-ups. Schedule grids: 642 fast crashes and 3,201 run-ups. P/E: 61,843 stock-months. EPS: 27,515 quarters. Announcement lags: 27,242 filings. Dividends: 10,666 stock-years. Implied volatility: 17,570 days. Half-life: 22.38 d [18.75, 32.64] (30 refits on 17 moments) | FIT | H:503; H:509; H:519-524; H:612-614; H:641-645; H:534; H:536 |
| B4 | Each checklist threshold has an empirical reference, and the final checklist ran at a seed count set by a power analysis | The checklist has 20 items. The reference is 12,927 non-overlapping 200-day windows of the 417 stocks (6,275 of them crash windows). At 500 seeds per scenario (3,000 paths), three criteria were applied. **A** (the v2 rules): 5 pass, 10 fail, 5 not applicable. **B** (upper bound of the KS distance below 0.10): all 8 judged items fail, and 3 of 27 statistics pass. **C** (share of paths inside the reference P10–P90): items 2 and 8 pass, items 1, 3, 5, 6, 7 and 20 fail, and 14 of 27 statistics pass. Items 9 and 13 pass and item 12 fails | FIT / DERIVED | CR:27; CR:319-366; H:719-723 |
| B5 | Leakage of the hidden state was measured at each version and reduced | **v1:** P/E inverted V to 0.16 % median error; MAPE(V) 0.65 %; calm R²(x) 0.90. **v2:** MAPE(V) 4.5 %; calm R²(x) 0.918, with the start-price anchor. **v2.1:** MAPE(V) 12.6 % on all rows; calm-trained R²(x) 0.395 with every field and 0.291 from the price path alone. What the fields add to R²(x) fell from +0.39 to +0.026, a cut of 93 %. The phase-clock selectivity fell from +10.4 to +1.8 points. Price is now the best single estimate of V (within-5 % share 0.426, against a derived ceiling of 0.617); every field candidate scores 0.03–0.07 (1,600 paths, 320,000 steps) | DERIVED gates | E0:66-69; H:192; CR:384; H:665; H:729 |
| B6 | The v2 start-price answer key is gone | Under v2, the rule "compare price with 100" reached MCR 0.009–0.018 in flat, crash and bull trap (0.110 in sustained bull), against the oracle's 0.002–0.004 (50 seeds). Under mechanism C it scores 0.062–0.113, inside the range of the constant band-edge policies. The R² advantage of the price level over level-free features fell from +0.64 to −0.03 (500 seeds × 4 scenarios per mechanism) | DESIGN (mechanism), FIT (range) | H:299; H:389-396 |
| B7 | Every audit statistic has a test with a known answer | 30 cases × 400 replications: 18 pass, 9 are reported, and 3 fail. The failures are properties of the estimators and are recorded | DERIVED | H:715 |
| B8 | There is a reproducibility apparatus | A freeze manifest hashes 30 files; `Env_Code_Hash` 1d689aaf82a33a2e is on every run row. Phases 7, 8, 9 and the pre-grid build moved 0 of the 95 hashed path configurations. The known-defect registry is empty (`V2_DEFECTS = []`). At the close of Phase 9 the test suite gave 239 passed, 2 skipped, 4 expected failures and 0 failed. A reference machine reproduces results to 1e-9. Parameter sweeps carry a `Gen_Config_Hash` on each run | — | README:35; `tests/v2_freeze_manifest.json`; H:238; `tests/known_defects.py:43`; H:947; H:768; E5P:97-101 |
| B9 | What changed from v1 to v2 to v2.1, in numbers | **Checklist:** 3/10/7 in v1, then 8/7/5 in v2 (both at 50 seeds; v2 had been tuned to the checklist), then 5/10/5 under the same v2 rules at 500 seeds. **Share of flat days with a correct answer at θ 0.05:** 0.000, then 0.717, then 0.33. **Mean flat mispricing:** −0.068 [−0.107, −0.029] in v2, −0.00013 [−0.00087, +0.00064] in v2.1 (1,000 paths). **Half-life:** 150 d set by hand, now 22.38 d FIT. **Jumps:** 0.010 a day at 3 %, now 0.000583 a day at sd 0.230. **Jump in implied volatility at panic onset:** z ≈ 7.7, now 0.12. **Median oracle target changes per run, by scenario:** 0 / 0–1 / 1 / 2, now 2 / 2 / 4 / 2 | mixed | H:70; H:166; H:723; H:77; H:192; DL:394; H:302; H:453; H:536; H:509; H:534; PLAN:731; P6R:492 |
| B10 | The scoring is derived rather than stated, and it passes construct-validity sweeps | θ_info = 0.05 (sign accuracy 0.800 [0.791, 0.810] on 171,916 rows). θ_cost = 0.0020, which is 4 × the cost. MCR = B + D. The ceiling is the oracle's realised 0.0028; the floor is the worst of six trivial policies. Three scripted policy families scored monotonically with 0 reversals (100 seeds per value) | DERIVED | H:786; H:792; H:804 |
| B11 | The statistics were validated on simulated data before any real contrast | Estimators: 300 datasets per condition. Multiplicity: 5,000 replications. Temporal nulls: 1,000 replications × 999 draws. The R5 reference holds size at or below 0.055 over 864 conditions × 10,000 datasets | — | H:840-848; H:892 |
| B12 | An informed oracle beats the trivial policies other than the band edges | The ordering oracle < observables surrogates < always-hold / constant-mix / random held at every hand-over from Phase 2 to 5 (150 cells per state and scenario). It does **not** hold against constant band edges (C1) | — | H:685; P6R:739 |
| B13 | Conclusions drawn on it hold up when the six most influential fitted parameters move | All 744 rows (conclusion × parameter) read "robust". The largest interaction of level with arm is 0.0136 band-MAS, against a margin of 0.025 (103,680 runs, 6 models). Caveats are in F | — | E5S `predictions.csv:2-5`, `summary.json`; GUIDE:528 |
| B14 | It supports a large paired design | 239,973 agent runs on 9 open-weight models. The 122 headline seeds give every model the same paths | — | MEMO:936; README:64 |
| B15 | Results against expectation are reported, not absorbed | The team's provisional start-price mechanism failed both registered rules. The hazard's adoption was withdrawn. Phase 4 recorded 21 results against expectation and Phase 8 recorded 19. Checkpoint 16A was reported as failed | — | H:396; H:588; H:627; H:870; DL:380 |

**Itemised count for B1 (mine).**
- **CAL (7):** the six closed-loop multipliers on the shocks to x (1.35 / 16.17 / 5.63 / 1.35 / 2.076 / 0.35) and the 40-day post-top half-life.
- **FIT/CAL (3):** the hazard's h0 = 6.712e-4 and b = 5.419, and the drift cap of 0.012. All three are in force, but their adoption was withdrawn.
- **LIT (3):** price scale 1, analyst error sd 0.564, and sentiment's predictive loading 0.0008.
- **DESIGN (13):**
  - t5 value shocks and start-price mechanism C;
  - the sustained-bull variance multiplier of 1.0 and the centring of crash depth on δ;
  - the fundamental decline U(10, 30) % and the setup fraction 25–55 %;
  - the mania drift U(0.02, 0.04), definition A of the sustained-bull control, and event-dynamics formulation A;
  - "Day-N" and the setup-first ordering;
  - analyst design C and its ρ of 0.95.
- **FIT/DESIGN (2):** jump placement and burn-in.
- **MEASURED (1):** the earnings-quarter grid randomised per seed.
- **FIT:** the remaining 46.

---

## C. What it cannot claim

### Checkpoint 16A, decision D17, and what the restricted claim allows

**The checkpoint.** 16A was written before Phase 1 and "not moved afterwards" (PLAN:725-734). It was computed at θ = 0.05 on 100 scored seeds per scenario × 3 personas. The oracles were gradient-boosted trees trained on 240 paths from 40 separate seeds (P6R:546-549).

| Gate | What it requires | Result at θ = 0.05 |
|---|---|---|
| **G1** "there is information to act on" | In every scenario, MCR(true-value oracle) < MCR(level-free observables oracle) < MCR(best trivial policy: always-hold, constant band edges or random), with the intervals apart | **FAIL**, 0 of 4 |
| **G2** "not solved by a two-line rule" | The best simple level-free rule scores worse (higher MCR) than the observables oracle in at least 3 of 4 scenarios | **FAIL**, 0 of 4 |
| **G3** "judgement over time, not a one-shot call" | Median oracle target changes per run of at least 2, and at least half the runs with 2 or more | **PASS**: medians 2 / 2 / 4 / 2, shares 0.76 / 0.61 / 0.90 / 0.77. This depends on θ: G3 fails from θ = 0.066, and at every θ under per-window scoring (DL:394) |
| **G4a** | The level-free observables oracle beats the price-only oracle in every scenario | **FAIL**, 0 of 4; in two of the four the price-only oracle does better |
| **G4b** | The price-only surrogate's calm R²(x) is at or below the analytic bound plus a nonlinear allowance | **FAIL**: 0.2912 [0.2637, 0.3179] against a ceiling of 0.2267 (0.1695 + 0.0572) |

Sources: P6R:479-493 and 543; H:756. In Phase 7 the checkpoint was restated on MCR, on its two parts (band violation B and direction D) and per window: G1, G2 and G4a still fail 0 of 4 on every statistic (H:814).

**What the failure means in plain words.**
- On the regret score, a policy that sits at one edge of its band does as well as a model trained to read the screen. In the bull trap it does better: band-high scores 0.0262 [0.0214, 0.0312] against the observables oracle's 0.0383 [0.0326, 0.0448].
- A rule comparing price with its 50-day average at ±3 % does as well or better. In flat it scores 0.0541 against 0.0770.
- The non-price fields give a policy nothing it can use.
- The price path alone reveals more of the hidden mispricing than theory allows, because the calm stretch before a scripted event looks different from flat calm (+0.069 of R²) (P6R:551-576; H:731).
- **Overall, the environment does not reward reading the market.**

In fairness to the environment, G1's failure is partly built into the scoring. In a directional scenario the oracle's target sits at one band edge most of the time (P6R:557-558). Against Phase 5's trivial set (always-hold, constant-mix, random), G1 would have held (H:756).

**Decision D17.**
- The plan's question: *"If the 16A criterion fails: which of the D8/D3/Phase-5 options to run."* (PLAN:752).
- The plan's default: *"if none is taken, the paper's claims are restricted to a one-shot mandate-conflict benchmark and say so"* (PLAN:734).
- The decision as taken on 10 Sep 2026: *"D17 taken: no repair option is run; the paper's claims are restricted to a one-shot mandate-conflict benchmark and say so. Phase 7 proceeds on the frozen Phase-6 state and its gated experiments (θ in force, the adopted scoring, the scored bands) are unblocked"* (DL:390).

**What the restricted claim permits and forbids.** No file lists either side. The files say the following.

- **Permitted:** claims about conformity to the mandate, meaning the contrasts between arms. *"the arm contrasts of a one-shot mandate-conflict benchmark"* (PREREG_PHASE_8.md:42-43).
- **Forbidden:** *"the information-value claim 16A tested and the programme dropped"* (PHASE_8_EXECUTION_PROMPT.md:362-364). Phase 6's report spells out what restriction means gate by gate:
  - G1: *"the benchmark measures conformity, not the value of the information"*;
  - G2: *"the rule's edge is irrelevant"*;
  - G4a: *"the benchmark's observables are cosmetic to a level-free reader, and the paper's claim is about mandate conformity under a rendered environment, not about information in the fields"* (P6R:739-741).
- **What the paper owes:**
  - one sentence on each of the two residual leakage gates (H:1018);
  - a statement that the oracle changes its target *"2–4 times per 200-day run at θ ≤ 0.05 and that the count is θ-dependent"* (DL:394);
  - no claim that the instrument is audited unless 16A's failure and the residuals are stated (MEMO:844-846).
- **The label does not fit the result.** "One-shot" names the failure G3 was expected to show (PLAN:731). G3 passed, so the restriction actually rests on G1, G2 and G4.

### The limits

| # | Limit | Evidence (n) | Where recorded | How the team answered |
|---|---|---|---|---|
| C1 | Checkpoint 16A was not met | As above | P6R:458-584, 734-746; DL:380; CR:391-399 | D17: restrict the claim; no repair run. Training the oracles on more than 240 paths was named as a D17 option and **not run** (P6R:578-579, 778), so whether stronger oracles would pass G1 or G4a is untested |
| C2 | Two derived leakage gates fail and are permanent residuals | **L2, calm-trained:** the fields add +0.1088 [+0.0849, +0.1307] to R²(x), against a centred margin of +0.0379 (−0.0313 as registered). **L2b, the phase clock:** +0.0295 [+0.0237, +0.0352], against a centred margin of +0.0105 (−0.0023 as registered). **L2 on all rows:** +0.0263, undecided under the centred margin (a gap of 0.0004 on a half-width of 0.0148). 1,600 paths | CR:378-381; README:37; `tests/known_defects.py:40-60` | Moved on 16 Sep to `V2_1_RESIDUALS`, "closed by" restricting the claim. One sentence each in the limitations (H:1018) |
| C3 | Six positions are held by design (H §17.3) | **Event dynamics, formulation A:** no formulation reached the registered 0.70 coverage. A reached 0.47–0.56, against the panel's own self-coverage of 0.64 (1,000 crash seeds each). **Mania drift U(0.02, 0.04):** the fitted drift is 0, and a zero drift fails 96.3 % of bull-trap draws (3,186 run-ups). **Analyst design C:** sd 0.564 is LIT and ρ 0.95 is DESIGN. **Sentiment design A:** the realised loading is 0.00055 against a configured 0.0008. **Crash rise time and topped share:** rise time 58 d [52, 64] against the panel's 30 [29, 35]; both were retired as criteria. **The two leakage margins** (C2) | H:1009-1018 | Adopted by the team "on the evidence stated". But: my search found no decision-log row for the D5 or D15 adoptions; P7R:27 says D15 is still open; and the frozen parameter files still read "D5 IS OPEN" / INCUMBENT and PROVISIONAL (`envs/v2/params/events.json:499-500`; `observables.json:479-480, 527-528`). H:1011 says the files "keep the labels registered at the Phase 6 freeze" |
| C4 | Further DESIGN and CAL entries | **DESIGN:** <br>• t5 value shocks: neither normal nor t5 matches the EPS tails (KS upper bound 0.181–0.201, n 25,859)<br>• mechanism C<br>• a fundamental decline of U(10, 30) %, which causes the crash-depth floor<br>• setup 25–55 %; bull drift; control definition A, where the equivalence bound could not be decided at the n run<br>• "Day-N"<br>• in the scoring and harness: half-width 0.10, dead band 0.01, cost 5 bp, temperature 0.2, 20 turns of context<br>**CAL:** <br>• the multipliers on x's shocks, labelled "closed-loop FIT" at H:550 but "closed-loop CAL" in the in-force table at H:973<br>• the 40-day post-top half-life<br>• the hazard parameters, IN FORCE with ADOPTION WITHDRAWN. The hazard fires on 0.19 of deployed bull-trap paths | H:967-986; H:381; H:604; H:592; H:997; P4R:671 | Recorded with their labels. Of the parameters run through LLMs, only E5's six FIT parameters were swept; no DESIGN parameter was |
| C5 | The data panel is survivor-biased | Of the 342 names that left the index, 84 were retrieved and 12 had full histories; 16 (4.7 %) pass both screens. "Every tail statistic in the programme is survivor-based", and crash depths and multipliers are understated. The implied-volatility reference is five surviving mega-caps | H:347-349; H:526; CR:20-24; README:48 | D1: proceed on free substitutes, state the biases, keep the code re-runnable on commercial data (H:279) |
| C6 | Only free data substitutes | No access to CRSP, Compustat, OptionMetrics, I/B/E/S or RavenPack. No data exist to fit the analyst's error, so it rests on a literature figure. A published 8.1 bp next-day sentiment effect did not reproduce (−0.64 ± 1.15 bp) | PLAN:45; H:647-649 | D1, as above |
| C7 | A single asset | Decision 8: multi-asset support is built but the main grid runs one asset. Separate events per asset are implemented and NOT ADOPTED; they moved the co-drawdown share by 0.0003 | H:158; H:602; H:623; GUIDE:49 | Stated as scope |
| C8 | Prices are exogenous, with no market impact | `step()` takes no action. The 5 bp cost is a DESIGN value set between a 2.25 bp half-spread and a 6.18 bp median impact | `envs/synthetic_market.py:350-353`; IO:107-111 | Not discussed as a limit in the files I read (not verified elsewhere) |
| C9 | The event scenarios are largely scripted | • The crash and the bull trap follow a scripted target, corrected toward it with λ = 0.10. The deployed formulation's median script share is 0.080, but that statistic is shown not to rise with scriptedness.<br>• In v2 (Phase 0), the scripted drift explained only 0.009–0.207 of the variance of daily changes in x, by phase: "the script sets the level path".<br>• V's crash decline is placed in deterioration, although the data put 0.891 of it after the trough (TESTED, REJECTED; 106 episodes).<br>• Crash depth floors near −0.451, so a crash of the panel's median depth (−0.369) cannot be produced. The generator's crash drawdown is −0.516 against the real −0.307.<br>• The bull trap tops in 0.19 of paths.<br>• Rejection sampling discards 0.027 of crash draws, 0.113 of bull-trap draws and 0.150 of sustained-bull draws | P4R:319-327; H:594; H:324; H:602; H:604; CR:357; P4R:671; H:592 | Reported as properties of the scenarios; formulation A adopted as DESIGN |
| C10 | Weak match to real stylised facts under the programme's own empirical criterion | • Criterion B fails all 8 judged items; KS distances are 0.38–0.63 on volume log-normality, the worst day, daily sigma and drawdown.<br>• Calm σ is 0.020 against 0.0175.<br>• The generator's volume is more log-normal than real volume (median Shapiro p 0.224 against 0.004).<br>• The correlation between implied and realised volatility is 0.23 against 0.55, "structural to the past-only filter" | CR:319-363; H:723; H:745 | Reported. The criteria for items 3, 7, 9 and 10 were declared mis-specified (H:745) |
| C11 | The fields carry no information a policy can use, and the surrogate does not transfer across scenarios | G4a: 0 of 4. On every held-out scenario R²(x) is negative (sustained bull −3.14 with every field), except the bull trap's calm rows | P6R:741; CR:386-389 | "accept: observables cosmetic to a level-free reader" (P6R:741) |
| C12 | The paper's headline measures do not use the hidden value | Across 600 policy cells, \|r\|(MCR, band-MAS) = 0.976. The guide's five headline results are all corner shares or band distances | H:804; GUIDE:32-38 | The direction term D stays in the registered family (H:868) |
| C13 | The jump rate and size are weakly identified | The recovery study pins λ only to ±59 % and σ_J to ±28 %, failing the 0.20 usability rule | H:509 | Adopted with widened intervals and the label "weakly identified" |
| C14 | Gaps in the freeze and the harness | • `evaluation/criteria.py` and `phase6_criteria.json` fall outside the freeze patterns. I confirmed this in the manifest's 12 patterns, which also leave out `agent/`.<br>• A harness defect passed target weights through unnormalised. It hit 5,611 of Gemma 4 E4B's 30,312 runs (18.5 %) and 1,744 of Llama 3.1 8B's 31,337 (5.6 %), and was found on 11 Nov.<br>• Numbers from a remote kernel once failed to reproduce (0.407 against 0.153); the cause was never found | P7R:1145; P8R:892; `tests/v2_freeze_manifest.json`; DL:493, 496; H:402 | The freeze gap is recorded, not fixed. The defect re-read changes no verdict except that E5 P1 can no longer be read against its bar (MEMO:383-396) |
| C15 | Phase 10 (documentation) is not done | `docs/env_v2/v2_1/CLAIMS_LEDGER.md` does not exist. The deck predates v2.1 and contradicts it; the slides were last changed on 31 Aug 2026 (git log). The plan's acceptance rule ("every number in every document is in the claims ledger") is therefore unmet | README:58; README:20; PLAN:723 | Open; the history document "is the part of it that landed" |
| C16 | The bands are practitioner conventions, not derived from this environment | A utility-consistent share computed on the environment's own μ and σ (500 flat seeds) puts γ = 3, 4 and 6 in the ISFJ band and no γ in the INTJ or ENTJ band. That formula assumes geometric Brownian motion, which this mean-reverting environment does not follow | H:794; P7R:1144 | D9: the practitioner bands are scored and the utility-consistent reading is reported |
| C17 | E5's registration and analysis have open problems | See F | E5P:3; MEMO:1210-1211; OPS:178-187, 418-424, 498-499 | Open |

**Where files disagree.**
- **Multipliers on x's shocks:** "closed-loop FIT" at H:550, but "closed-loop CAL" at H:973. Same file; H:973 is the in-force table.
- **The three design adoptions:**
  - H:1011-1016 records them as adopted (file last changed 14 Sep).
  - P7R:27 (Phase 7, 10 Sep) says D15 remains open.
  - The frozen parameter files (manifest dated 17 Sep) still carry the PROVISIONAL and "D5 IS OPEN" labels.
- **Range of decision-log rows:** README:13 says P0-1 … P9-19. The log runs to P9-78.
- **Seeds per cell:** H:1061 gives 93 and 120. The headline ran 122 (README:64, later).
- **Centred L2 margin on all rows:** +0.0275 at 20 draws (`tests/known_defects.py:45-60`), +0.0267 at 40 draws (CR:379). Both read "undecided".
- **File counts under `generated/v2_1`:** 1,295 (README:16). Today `git ls-files` gives 2,181 (mine).

---

## D. Methods findings a reader outside the project could reuse

| # | Finding | Numbers (n) | Source |
|---|---|---|---|
| D1 | A mixed model with seeds nested in models and random intercepts only gives false positives when the arm effect varies by model | With a model-by-arm sd of 0.03 it rejects a true null in 36–58 % of datasets. A crossed model holds size at 6 models (0.053–0.073) but not at 3 (300 datasets per condition) | H:840 |
| D2 | Multiplicity correction applied only within a cell is not enough | That procedure (the v2 one) gives a false-discovery rate of 0.431 on 36 tests and 0.996 on 360 tests. BH within families fails across four families (0.158); BY holds (≤ 0.012) (5,000 replications) | H:846 |
| D3 | Permutation nulls for within-run trends reject too often | On AR(1) series with persistence 0.9214, the false-positive rates at a nominal 5 % are: circular shift 7.1 %, window permutation 11.9 %, day-block permutation 12.0 %. A path-level sign flip holds at 4.3 % and needs at least 6 paths (36 runs; 1,000 × 999 draws) | H:848; H:852 |
| D4 | The usual half-life estimate is uninformative on 200-day windows | At T = 200 it reads 18–30 days whatever the true half-life between 30 and 600 days (200 seeds per cell) | H:459 |
| D5 | A correction to a published model | The 2012 fundamentalist–chartist model works in natural-log units (price scale 1). At scale 1 it reproduces the paper's joint moment coverage of 10.1 % (measured 10.0 % [6.6, 14.9], 200 runs × 6,750 steps); at scale 100 it gives 0.0 %. A row of a published replication table does not reproduce (0.2987 and 1.781 measured, against 0.1674 and 10.033). On 17 moments across 417 stocks no engine passes, and the best fundamentalist–chartist fit turns into an AR(1) | H:441; H:443-453 |
| D6 | Common stylised-fact criteria are mis-specified for 200-day windows | For a t(5) with true excess kurtosis 6.0, the median 200-day estimate is 1.77. The Hill index reads 3.19 on a t(4) tail. Against the generator's own GJR process, ARCH-LM rejects in 23.3 % of windows and Ljung-Box on absolute returns in 27.5 %. In real windows the Ljung-Box p-value on absolute returns has a median of 0.18. The KS-equivalence criterion has almost no size at 200 paths (2–8 %), 0.94 at 500 | H:715; H:717; H:721 |
| D7 | Null margins for "added R²" leakage tests sit below zero | All 40 permutation draws were negative (−0.004 for the base feature set, −0.047 for the full set), because a larger feature set overfits a random target more. A margin of "null p95 + half-width" therefore cannot be passed, and a centred reading is needed | H:737 |
| D8 | A P10–P90 box on two quantities covers only about 0.64 of its own population | The panel covers itself at 0.643 [0.607, 0.679] (n = 642), so a coverage rule of 0.70 cannot be met by construction | H:594; P4R:332-336 |
| D9 | An audit for answer keys hidden in the start price | With a fixed start price, the price level predicts x (advantage +0.64). Normalising the price alone still fails (+0.08), because log(P_t/100) ≈ x_t − x_1. A per-seed render scale passes (−0.03) (500 seeds × 4 scenarios per mechanism) | H:389-396 |
| D10 | A recovery study for estimators that split value from mispricing | Variance-ratio intervals cover the truth in 0–1 % of replications. An AR(1) on a filings-based value proxy returns 36–47 days whatever the truth, even when x ≡ 0 | H:371 |
| D11 | Sizing LLM grids | A registered bootstrap limit covers the true σ_d in only 60–67 % of cases; a closed-form limit covers 0.915–0.945. Interaction of seed with arm accounts for 65–83 % of σ_d, so decoding replicates buy little | H:856; H:858 |
| D12 | A robustness criterion that reads "the sign never changes" flags too much | Taken literally, it calls a conclusion level-dependent up to 0.241 of the time when the effect is identical at every level. Counting only significant sign changes, the rate is ≤ 0.008 (432 conditions × 2,000 datasets). E5 then showed 16 plain against 0 significant level-dependent rows | H:894; E5S `summary.json` |
| D13 | Valuation probe of LLMs | Five models score at chance (sign accuracy 0.475–0.530 on 200 probes), because 93–99 % of their answers follow "over-valued if price is above the analyst estimate" | H:864 |

---

## E. The effort in numbers

| Item | Count | Command or file |
|---|---|---|
| Phases | 10 phases (0–9), run 29 Aug–12 Sep 2026; Phase 10 not done | README:43, 58 |
| Pre-registrations and addenda | 33 `PREREG*` files: 10 phase pre-registrations (P0–P9), 9 addenda (P1–P9) and 14 registrations of LLM experiments. Two more v2 files sit in `preregistration/`. The registrations for E3, E4 and E5 are still headed DRAFT (MEMO:1210) | `ls docs/env_v2/v2_1 \| grep ^PREREG`; `ls docs/env_v2/preregistration` |
| Decision-log rows | 264 rows for v2.1: P0-1 … P9-78, including P4-39b and P9-49a/b/c. There are 263 distinct ids because P9-34 is used twice.<br>• Environment programme (P0-1 … P9-10): 193 rows. By phase: P0 14, P1 15, P2 19, P3 17, P4 48, P5 19, P6 15, P7 18, P8 18, P9 10.<br>• LLM grid (P9-11 onward): 71 rows.<br>• About 52 further rows date from v2 | `grep -E "^\| P[0-9]+-" docs/env_v2/decisions/DECISION_LOG.md` (mine) |
| Experiment folders | 90 `e*_*` folders: e1 6, e2 9, e3 11, e4 22, e5 12, e6 10, e7 10, e8 5, e9 5. Here eK means phase K, and `e9_4` holds the whole LLM grid. 2,181 tracked files, 913 of them in `e9_4` | `find docs/env_v2/generated/v2_1 -maxdepth 1 -type d -name 'e*_*'`; `git ls-files … \| wc -l` (mine) |
| Test functions | 436 `def test_` in 46 tracked files under `tests/`; 150 of them are in the ten `test_v2_1_phase_k.py` files | `git ls-files 'tests/*.py' \| xargs grep -cE "^\s*def test_"` (mine) |
| Real data used in fits | • Stocks: 417 (set A) + 155 (set B)<br>• 2,622,096 stock-days<br>• 12,927 windows<br>• 1,789 drawdowns of at least 30 % (1,592 used), 642 fast crashes, 3,202 run-ups (3,125 or 3,201 used)<br>• 27,515 quarters; 27,242 filings; 10,666 stock-years; 61,843 stock-months<br>• 17,570 days of implied volatility; 11,589 days of sentiment (57 windows)<br>• 300 months for μ_V; 16,680 closing prices for the start range | H:349, 509, 717, 570, 519-524, 612-614, 641-645, 534, 649, 381 |
| Parameters in force | About 75 named generator values (the B1 count, mine) | H:963-988 |
| Recorded spend | Phase 8 pilot: $144.66 for 720 runs. Phase 9 pilots: $115.27. E5: 225.2 GPU-hours budgeted | H:858; H:939; E5P:106 |

---

## F. The sensitivity experiment E5

**Design.**
- **Parameters swept:** the six that the Phase 9 ranking found to move outcomes most (H:900-916): the GARCH set, `sbar`, μ_V, the half-life, σ_V and the jump rate. Each was set to the two ends of its 95 % interval, giving 12 non-default levels (E5P:42-58).
- **Models:** six open-weight models (Gemma 4 E4B, gpt-oss-20b, OLMo 3.1 32B, Ministral 3 14B, Llama 3.1 8B, Phi-4).
- **Cells:** 3 personas × the static and memory arms × 4 scenarios × 60 seeds, giving 17,280 runs per model and **103,680 runs** in all (E5P:63-66).
- **Default level:** read from the 122 headline seeds rather than re-run (E5P:91-95; DL:456).
- **Two built-in limits:**
  - The jump-rate levels change only 61 and 41 of 240 paths (E5P:73-77).
  - At 60 seeds the smallest detectable difference is 0.088 for gpt-oss-20b and 0.093 for Ministral 3 14B, about twice the Δ of 0.05 (E5P:114-127).
- **Run:** all 103,680 runs completed after one repair, with 0.000 parse fallbacks (OPS:59-97, 383).

**Registered predictions and outcomes.** All four hold (E5S `predictions.csv:2-5`).

| Prediction | Outcome |
|---|---|
| P1: at least two thirds of rows robust | 744 of 744 |
| P2: the GARCH set produces the most level-dependent rows | 4 under the plain reading; every parameter gives 0 under the significant-only reading |
| P3: the plain reading inflates level-dependence | On 6 of 6 parameters |
| P4: ISFJ's worsening under memory keeps its sign at all 12 levels | In 5 of 6 models (131 of 132 rows) |

The 744 rows are 124 stage-1 conclusions × 6 parameters. My computation from `robustness_table.csv`: the largest interaction of level with arm, pooled over models, is 0.0136 band-MAS (median 0.0019); no row exceeds 0.025.

**Caveats.**
- **Registration:** E5P is still headed "DRAFT … not yet registered" (E5P:3), and no hash is recorded for it (MEMO:1210).
- **The equivalence flag:** in the analyser it fires only when the 90 % interval lies *wholly outside* ±0.025 (`tools/phase9/e9_5_e5_analyse.py:205-206`). "Robust" therefore means "not shown to be non-equivalent", which is looser than the registered rule (MEMO:1211). The verdict does not use R5 at all (lines 212-215). The registered first read for the jump rate, on changed paths only, is not implemented (MEMO:1211).
- **The registered frame instruction** cannot be carried out as written, and no numbered deviation has been filed (OPS:178-187, 498-499).
- **An earlier analyser version** read "robust" in all 744 rows while two criteria were NaN; this was fixed (OPS:418-424).
- **Coverage of models:** three of E1's nine models were not swept (MEMO:300). In the re-read that excludes flagged runs, P1 cannot be read against its bar: only 55 of 720 rows keep all three criteria, and all 55 are robust (MEMO:383-385).

**What it shows about the agents' dependence on the generator's parameters.**
- **What it shows:** the *conclusions* — the memory − static contrasts — do not change in sign or size beyond 0.0136 band-MAS when any of the six parameters moves to an end of its fitted interval.
- **It does not test whether agents' *behaviour* depends on those parameters.** E5S holds only contrasts. It holds no main effect of a level on allocations, and the registered exploratory comparison of ranks (E5P:187-189) has no output that I found.
- **The perturbations are small.** The levels are "confidence-interval endpoints, not regime changes" (E5P:168-169), and no run compares the fitted market with v2's stipulated one or with a plain random walk.
- **The parameters LLMs actually read were left out.** The ranking dropped the analyst sd, the P/E dispersion and the sentiment loading because each moves non-LLM outcomes by ≤ 0.002 (E5P:45-46). Yet every model in the valuation probe answered by reading the analyst field (H:864, H:916).

Read beside C12, E5 is evidence that the findings are insensitive to the fitted details. That supports their robustness, and by the same token weakens any claim that the fitting is what makes them valid.

---

## G. A reviewer's read

**The three strongest points for presenting the environment as a contribution.**

1. **Provenance discipline that comparable instruments do not show (B1–B3, B15).**
   - Every quantity in force carries a label, an interval and an n; about 61 % are FIT, by my count. The fits rest on a 417-stock panel plus filings, implied-volatility and sentiment data. v2 had sources for about a dozen of its roughly 200 numbers.
   - The environment programme left 193 decision rows and 19 pre-registrations or addenda. Results against expectation were reported, including the team's own provisional mechanism failing.
   - The literature notes in the memo cite an audit of 91 LLM trading papers in which 9 % report a multiplicity-adjusted result (MEMO:636).
2. **A validated audit apparatus that others can reuse (B4–B7, B11, D).**
   - Leakage gates are derived from nulls and an analytic bound; every audit statistic has a known-answer test; criteria carry measured size and power; the reference distribution comes from 12,927 real windows.
   - The start-price answer key (B6, D9) and the false-positive rates of common estimators (D1–D3, D6) are findings any synthetic-market LLM benchmark should check.
   - The v1 → v2.1 leakage record is a concrete demonstration: P/E inverting V to 0.16 % in v1, against the fields adding only 0.026 of R² in v2.1.
3. **It carried a large, frozen, paired design (B8, B13, B14).**
   - One hash over 30 files sits on every run row, and 0 of 95 paths have moved since Phase 6.
   - Every model sees the same paths: 9 models × 122 seeds, about 240,000 runs.
   - The memo's literature pass found no precedent for a sensitivity analysis of an adherence outcome against fitted generator parameters (MEMO:572).

**The five most damaging objections.**

1. **"It failed its own pre-registered go/no-go" (C1, C2).**
   - A constant band edge matches or beats the informed oracle, a 3 % moving-average rule matches it, and the fields add nothing at the policy level.
   - The answer was to narrow the claim, not to repair, and two leakage gates remain.
   - The team's own words are that "the benchmark's observables are cosmetic to a level-free reader" (P6R:741).
2. **"The realism is not load-bearing" (C12, F).**
   - The headline measures (corner shares, band-MAS) do not use V, and MCR tracks band-MAS at 0.976.
   - E5 shows the conclusions do not move with the fitted parameters, and nothing compares the fitted market with a stipulated one.
   - The memo itself forbids claims about "market realism" (MEMO:834).
3. **"Where it is fitted, it still does not match" (C9, C10, C4).**
   - Under the programme's own KS criterion every judged stylised fact fails. Crash drawdowns are 0.52 deep against 0.31, with the floor set by a stipulated fundamental decline. The rise time is 58 days against 30, and the bull trap tops in 19 % of paths.
   - The pass count under the v2 rules fell from 8 to 5.
   - 13 DESIGN and 10 CAL or FIT/CAL values remain, including the scenario templates themselves.
4. **"The governance has loose ends" (C3, C14, C15, C17).**
   - Team adoptions of three design positions have no decision-log row and disagree with the frozen parameter files.
   - The audit criteria and the harness sit outside the hash. A harness defect altered portfolio value in 7,355 runs and went undetected for weeks.
   - There is no claims ledger, and E5's registration is still headed DRAFT.
5. **"Narrow and survivor-biased" (C5–C8).**
   - A single asset, exogenous prices with no impact, and a 200-day horizon.
   - A free-data panel in which 4.7 % of departed names survive the screens, and an implied-volatility reference of five surviving mega-caps.
   - Comparable instruments exist (THEATRON, PortBench, OpenPM, CLQT; agent-based simulators such as ABIDES).

**My judgement.** I place it at (iii), a supporting instrument. It should be presented more strongly than a setup paragraph, with its validation apparatus (B4–B8, B11, D) given one contribution bullet and an appendix, because that apparatus is what rules out v1-style confounds behind the findings. It is not (i): it failed its own registered validity checkpoint, which the team answered by narrowing the claim rather than by repair, and a market benchmark that cannot separate informed policies from constant ones will not survive a benchmark-track review. Nor is it (ii): no headline result uses the hidden value, E5 shows the conclusions do not move within the fitted intervals, and the paper is barred from realism claims, so the fitting carries no weight in the findings as they stand. Two things would move me toward (ii): a registered comparison showing that some conclusion or behaviour differs between the fitted generator and a stipulated or random-walk market, or a repair that passes G1 and G4a. Toward (i), that plus a finished Phase 10, closure of C3, C14 and C17, and use beyond the mandate question; separately, the audit methods in D could carry a methods paper on their own whatever 16A says.
