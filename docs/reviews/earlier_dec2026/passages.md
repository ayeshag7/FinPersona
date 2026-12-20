# The earlier benchmark's own words: passages for the paper's appendix J

The paper's appendix J (`overleaf_source_10122026/appendices/earlier.tex`) states what the earlier benchmark
claimed, in the third person (guide section 7, decision 4; memo section 4.6). Every figure it takes from that
benchmark's text rests on one passage below, and `tools/paper/paper_numbers.py` (`EARLIER_PRINTED`) checks that the
passage stands here and that its figure is the passage's. The appendix paraphrases: these passages use words the
paper's prose may not (the checker's FORBIDDEN list), so none is quoted.

**Source.** `docs/paper/COLM_FinPersona_Bench_Post_Rebuttal.pdf`, 29 pages, sha256
`4afa3ecb8e336c316a574aead4ed61343cea3edbb32629717dc4f6f00a10da20`. Pages are the PDF's own. The text is pdfplumber's
`extract_text(x_tolerance=1, y_tolerance=3)` with whitespace collapsed; at that tolerance every passage below is found
on exactly one page, and `python tools/paper/earlier_passages.py` repeats the check. Where a subscript sits in a
sentence the extraction gives a space or drops the subscript ("W = $10,000" is W_0; "EPS t" is EPS_t; "Pt" is P_t).

**Which version this is.** The post-rebuttal PDF is the closest local text of arXiv 2606.31522v2 (v1 30 June 2026,
v2 1 July 2026), not a copy of it: it was compiled in August 2026 and no arXiv copy is in the repository. Every
passage that the December literature pass quotes from arXiv v2 is in it verbatim
(`docs/reviews/litpass_dec2026/topic4_finance_new.md` l.196-199). One look at the arXiv PDF before submission
settles it. The April draft (`docs/paper/paper_text_april.txt`) is not the public version: it reports 14 models,
and its extraction lost most spaces, so no passage is taken from it.

Read 13 December 2026.

## The design

- p.5: In the static baseline architecture, the agent operates as a stateless predictor
- p.6: W = $10,000 is the initial capital
- p.6: We measure mandate adherence during a Flat Market using a target cash
- p.7: (Cideal = 0.2) to strict capital preservation (Cideal = 1.0)
- p.7: We evaluate the 18 models
- p.7: three synthetic market scenarios (flat, crash, bull trap)
- p.7: each configuration is replicated across five independent random seeds
- p.17: The theoretical intrinsic value (Ground Truth). Hidden from the Agent.
- p.17: Valuation Reported P/E Pt/EPS t where EPS t = Vt/15, capped at 200.0
- p.22: A literal enum ∈ {BUY, SELL, HOLD}. • Quantity (q): A continuous float ∈ [0.0, 1.0], representing the percentage of available capital to deploy
- p.22: temperature = 0.0, top_p = 1.0

## Its claims

- p.1: In crash scenarios, the behavioral gap between static agents and those receiving periodic mandate re-grounding grows 4.4× from the first to the final quarter of the simulation.
- p.1: as market context accumulates over long horizons, these mandates gradually lose their behavioral influence
- p.2: a placebo control indicating that re-grounding works through mandate content rather than text position
- p.8: In Flat Markets, re-grounded agents reduce MAS deviation by 12.7% (p = 0.028)
- p.8: Under Crash Conditions, static agents suffer 12.6% greater maximum drawdown (p = 0.002)
- p.8: the gap in cumulative capital drawdown grows monotonically from 1.0× in Q1 to 4.4× by Q4
- p.9: For the capital-preservation ISFJ persona, re-grounding suppresses flat-market drift in 17 of 18 models, with five achieving perfect adherence (MAS = 0.000).
- p.9: Re-grounding worsens mandate adherence in flat markets for 16 of 18 models, with deterioration reaching up to 156.4%.
- p.9: the balanced INTJ persona yields a mixed outcome (11/18)
- p.9: shows that persona content dictates re-grounding success
- p.10: a Big Five validation suggests that MSD is not an artifact of the MBTI framework
- p.23: we ran a three-arm controlled experiment on Claude Sonnet 4.6 in the flat scenario across all three personas and five seeds (N = 15 pairs, T = 200)
- p.24: For the conservative O3 persona, all models achieve MAS = 0.000 in both static and memory conditions, a floor effect
- p.24: The OCEAN experiment runs across three representative models (Claude Sonnet 4.6, GPT-4o-mini, and Gemini 2.5 Flash), three scenarios, and five seeds (180 simulations total)
- p.24: the O3 ablation covers the flat scenario only (60 simulations)

## What the appendix does not take from it

- Its title's claim, longitudinal psychometric stability: a framing, not a finding. Its runs start all in cash, so
  its personas cannot separate on day 1 (`docs/env_v2/generated/e0_gate_v1_per_model.csv`: 0 of 18 models pass).
- A single linear persona direction in the activations: an internal report's claim
  (`docs/mech_interp/FinPersona_MechInterp_Report.pdf` p.1), not the public paper's, which names mechanistic work as
  future work (p.10, p.29).
- The crash's "N = 270 pairs per metric": its runs give 263 pairs at the default discount
  (`docs/env_v2/generated/e0_rescore_v1_runs.csv`; one model has 108 of its 150 runs), and its printed means and
  deviations match 263.
