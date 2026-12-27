# Related work: sentences (27 December 2026)

Nothing here is in the paper.

## (a) One sentence per candidate

- `belem2024perceptions`: Seven of ten language models map expressions such as "highly unlikely" to numbers much as people do, though prior knowledge biases models more than people.
- `ross2024llm`: Asking GPT-4 directly to be risk-averse or risk-seeking does not reliably change its choices in gambles; one worked example does.
- `gupta2024bias`: Socio-demographic personas lower reasoning performance on many datasets, to varying extents, in all four models tested.
- `hu2024quantifying`: Persona variables explain under 10% of the variance in subjective annotations, and prompting with them improves predictions modestly.
- `xiao2024tradingagents`: A multi-agent trading framework has agents with risk-seeking, neutral and risk-conservative perspectives debate and adjust the trader's plan.
- `yu2024fincon`: A multi-agent trading system turns its manager risk-averse for the day when a measure of tail losses worsens.
- `filippas2024large`: Models given endowments and preferences in prompts reproduce several classic economic experiments qualitatively, though with some differences.
- `lopezlira2025can`: GPT-4o agents in a simulated market trade as their strategy prompts say, even when doing so loses money.

## (b) Proposed addition

Paragraph "Personas and mandates.", after the sentence that ends `weeber2026one, guo2025personality}.` and before
"\ourbench sets a persona against a mandate ...":

```latex
Prompts to be risk-averse do not reliably change GPT-4's choices in
gambles~\citep{ross2024llm}, yet GPT-4o traders follow their instructions even at a
loss~\citep{lopezlira2025can}.
```

- A trial build in a scratch copy adds four typeset lines and no undefined citation. **It does not fit as the paper
  stands**: the last four lines of the conclusion move to page 9. About four lines must come out of the main text.
- Both halves rest on one model each (GPT-4, GPT-4o), and the sentence names it. Keep the names.
- "Even at a loss" is Lopez-Lira's own statement ("even if doing so results in financial losses").
- "Do not reliably change" is about direct prompts. One worked example did change GPT-4's choices.

If only one work fits, keep Ross et al. (not built):

```latex
Prompts to be risk-averse do not reliably change GPT-4's choices in gambles~\citep{ross2024llm}.
```

## (c) Arike et al.

Yes: "All of our evaluations are performed in a single simulated stock trading environment" (published version).

```latex
\citet{arike2025goal} also use a simulated stock-trading environment, but they give the agent a goal
(profit or low emissions), press it with a competing goal, and score how much less of its budget goes
to goal-aligned stocks than in a baseline run.
Their scores set any movement toward the goal to zero, while \ourbench gives a persona and a risk
mandate and scores the cash share against a two-sided band, so it registers an agent that goes
too far.
```

They set movement toward the goal to 0 by design, as "neutral or beneficial behavior". Overshoot is what that rule leaves out,
which is the clearest contrast with this paper. Two limits on the claim: they report that such movement was "an uncommon
occurrence" in their setup, and strong wording of the goal reduced drift there. Their agents keep a growing context; most of ours
carry no history. They also count saving the budget as drift, so cash is not a neutral choice in their scores.

Short form for the main text, if room is found (not built; paragraph "Drifting from an instruction.", after "All of this work
studies ..."):

```latex
\citet{arike2025goal} also simulate stock trading, but score only drift away from a goal; our band
counts movement past the mandate too.
```

## (d) What not to cite, and why

- **Cite:** Ross et al. and Lopez-Lira. They bear directly on whether a risk or strategy prompt moves a model.
- **Belém et al., optional:** the next choice. It covers probability words, not amounts such as "a large cash cushion", so it
  supports the point only by analogy.
- **TradingAgents and FinCon, skip in Section 2:** systems aimed at returns, not tests of adherence. TradingAgents would suit an
  appendix sentence on where risk-profile prompts are used. FinCon's risk stance follows recent losses, not an investor's mandate.
- **Gupta et al. and Hu and Collier, skip:** reasoning accuracy and annotation, not decisions; the paragraph already cites five
  works on what personas move.
- **Horton, skip:** it concerns simulating people in economic experiments, and its author list differs by version.
