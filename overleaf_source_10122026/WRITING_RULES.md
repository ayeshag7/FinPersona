# Writing rules

These apply to every file in this folder. They cover form. The rules on content (what the paper may claim, the
words it uses, how each result is written) are in `docs/paper/PAPER_WRITING_GUIDE.md`, sections 2.4, 2.7 and 4.1.

This folder follows the same layout and rules as the authors' other paper folder, whose location the lead gives.
Read its `.tex` files for worked examples of the form asked for here.

## The authors' rules

1. All text is written in LaTeX (`.tex`), ready to drop into the Overleaf project.
2. Benchmark and system names are set with `\textsc{}`, spelled as their authors spell them: `\textsc{THEATRON}`,
   `\textsc{FinMem}`, `\textsc{PortBench}`.
3. Never type the phenomenon's name. Write `\overshoot` (or `\Overshoot` at the start of a sentence). Both are
   defined in `main.tex` with `\xspace`, so a following space or punctuation mark needs nothing extra. The name is
   not yet fixed, and this keeps it a one-line change. Headings and the title use `\OvershootTitle`, its title-case
   form.
4. The instrument has no proper name yet. Write "the market" or "the instrument". If it is named, it gets one macro,
   `\ourbench`, in `main.tex`.
5. A citation is tied to the word before it with a tilde, never a space: `reminders~\citep{li2024measuring}`. The
   same holds for every cross-reference: `in~\autoref{fig:arms}`, never `in \autoref{...}`.
6. "LLM" and "LLMs" are never spelled out, in the abstract or anywhere else (the authors, 15 December 2026)
   **[script: `NEVER_EXPANDED`]**.

## Conventions

- `\citep{}` for parenthetical citations, several keys in one command (`\citep{a, b}`); `\citet{}` when the authors
  are part of the sentence.
- Cross-references with `\autoref{}`, tied with a tilde. Labels carry a prefix: `sec:`, `subsec:`, `fig:`, `tab:`,
  `eq:`, `appendix:`. A subsection of an appendix is the one exception: write `Appendix~\ref{appendix:paths}`, which
  prints "Appendix B.1", since `\autoref` would print "subsection B.1" and break it across lines.
- Two numbered heading levels, `\section` and `\subsection`, in title case. Each heading stands on its own line
  with its `\label` on the next. Few subsections.
- Below them, run-in headings with `\paragraph{Title.}`: the first sentence follows the heading on the same source
  line.
- A new paragraph is a blank line. No `\noindent`, `\\` or `\vspace` in running text.
- Numbers: thousands with a comma (`239,973`); percent as `\%`; ranges in tables as `0.48--1.32`; em dash as `---`.
- Quotation marks as ``` ``this'' ```, never straight double quotes; `e.g.,` with its comma.
- Model names in `\texttt{}`, spelled as their developers write them (`\texttt{Llama 3.1 8B}`, `\texttt{Phi-4}`),
  and never wrapped across lines.
- Tables use `booktabs` rules. Captions go below figures and tables, in sentence case, ending with a full stop.
  Every caption opens with a short phrase in bold that says what the table or figure shows, and the header row of
  every table is bold; `tools/paper/paper_numbers.py` sets both for the tables it writes (`caption(text, lead)`,
  `bold_header`). A table that groups its rows sets each group's name in bold, in a column of its own
  (`tab:fields`) or on a line above the group's rows (`tab:checklist`, `tab:cost`, `tab:history`,
  `tab:readability`), and separates
  the groups by a thin rule (`\midrule`), never by a rule under every row.
  Figures must read in greyscale. Every figure and table is discussed in the text.

## From the ACL instructions (`formatting.md` in this folder)

- The style is the official one: `acl.sty` and `acl_natbib.bst` here are from github.com/acl-org/acl-style-files,
  master at `d5adc82` (29 June 2026), unmodified. Do not edit them. Check for a newer version before submission.
- A long paper has eight pages of content in the review version. References and appendices do not count, but the
  paper must be self-contained without the appendix.
- The abstract is at most 200 words. By convention it has no citations and no references to sections, figures or
  tables.
- The review version is anonymous: no names, affiliations, acknowledgements, or links to a repository that names
  the authors. The authors' own prior work is cited in the third person. The public preprint is not prior
  work: it is the team's own earlier release of this same project, which the paper continues with more work,
  so the paper keeps the benchmark's name and never cites it. Its subtitle is "A Benchmark for Persona and
  Mandate Adherence in LLM Trading Agents" since 24 December 2026 (the authors, after the blind review: the
  first release's subtitle named a longitudinal psychometric stability that the paper does not measure).
- References carry DOIs where they exist, or ACL Anthology links.
- A Limitations section is required after the conclusion and is not counted. The Ethics Statement is not counted
  either.

## From the ARR writing note

The authors' note "ARR: How to Write a Research Article" (`ARR_ How to Write a Research Article.docx`, at the
repository's top level) applies in full. Its rules are below, grouped as the note groups them. **[script]** marks
a rule that `tools/paper/paper_style.py` checks on every `--check`; the others are for the reading pass, which
goes through this list section by section.

**Use of AI.**
- The note says not to use AI to write text, only to polish text the authors wrote. This draft was written with an
  AI assistant, so every sentence has to be read, and rewritten where needed, by an author before submission, and
  the submission form's question on AI assistance answered as it happened.
- No "supercazzola": no torrent of serious-sounding jargon. Plain words; every term defined; a sentence that says
  nothing concrete is cut.

**Structure.**
- Limitations is required and not counted. The note advises putting only minor limits there in the review version
  and the major ones in the camera-ready version. **That conflicts with the guide** (section 3 lists nine, and the
  writing prompt forbids dropping a limit), and the body states each limit beside its claim in any case. The draft
  keeps the guide's nine, written as scope in a measured tone; the choice is the lead's.
- An Ethics Statement, not counted: human subjects (none), the data's licenses, compute, misuse.
- The title says what the paper contributes, not only its topic.
- The abstract says what we did, why it matters and what the reader learns.
- The introduction ends with the contributions as a bullet list **[script]**, each saying what the reader learns,
  not what we did. The abstract and the conclusion make the same points.
- Related work says how each work relates to ours, the same or different, and is no list of who did what. Most
  works cited are from this year or the last.
- Method and design: every choice comes with its reason. Evaluation: each measure and each baseline is explained
  and motivated, and the results are discussed for what they teach.
- Statistical tests are reported with the test named. The conclusion is one section, "Conclusion"
  **[script]** (the authors, 21 December 2026; the ARR note's "Conclusion and Future Work" is not used), one
  paragraph that opens with the benchmark and why we built it, restates the contributions and names future work
  in the same paragraph **[script]**.

**Style.**
- Active voice **[script: "be" with a participle]**. A passive kept for a reason is listed in `PASSIVE_OK` with it.
- One tense per paragraph. The body is in the present tense **[script: past-only forms]**; the conclusion is in the
  past tense, "we showed" **[script]**. A past tense kept for a reason (a date, an event before the runs) is listed
  in `PAST_OK` with it.
- Every abbreviation is spelled out at its first use in the abstract and again in the body **[script:
  `ABBREVIATIONS`]**, except LLM, which the authors' rule 6 leaves unexpanded **[script: `NEVER_EXPANDED`]**.
- Every variable is defined where it is first used **[script: `VARIABLES`]**, and no variable has more than one
  letter **[script]**; a name in math is set in `\mathrm{}`.
- Every table and figure is referred to in the text **[script]** and the text says what it shows, never only
  "the results are in Table 2".
- No claim beyond what the runs show (the authors, 21 December 2026, after a review of the whole paper for
  overstatement). A finding is scoped to the models, scenarios and arms that support it ("in the six models we
  test", "in all four scenarios"), and where the evidence allows another reading the text says "appears",
  "suggests" or "mainly", not "is", "shows" or "decides". The numeric target is never "the remedy" and never
  "removes", "prevents" or "solves" the overshoot: it is a mitigation in the setting we test, and the text states
  the limits of its evidence (six of the nine models, one numeric form, in place of the mandate's words, without
  history, runs that start at the stated target, one model that mostly does not trade, a band that the score
  uses). "Remedy" stays only for the reminder, the usual remedy for drift.
- In the results, every paragraph opens with its finding, supports it in a few sentences with numbers, and ends
  on what follows from it or what bounds it (the authors, 21 December 2026, after the results of their other
  paper): no paragraph opens by saying what a table holds or how a quantity is defined, a list of numbers that
  the main table or a figure shows is not given again, and a caveat is a paragraph's last sentence or stands in
  the appendix, not a paragraph of its own. Run-in headings there are short noun phrases. Section 5.2 has no opening
  sentence (the authors, a second pass on 21 December 2026: it repeated the first paragraph's lead) and runs
  "Mandate content and block form." (the content-free blocks and the swap), "The balanced mandate.",
  "Robustness to rewording.", "Presence, not repetition.", "Frequency of the mandate." and "History in the
  context."; section 5.1 runs "Corner runs.", "Size of the shift.", "Across market scenarios." and "Overshoot or
  compliance." and section 5.5 "Negative results." and "Robustness." (since 24 December 2026). Section 5.3 is "A Numeric Target"
  (it was "The Remedy"), with "Corner runs under a numeric target.", "Where runs settle." and "A mitigation, not a
  solution." (no run-in heading of the main text says "limits" or "limitations": that section comes later). A heading there names the finding or its subject in plain words, and no two
  headings name the same thing. The corner's threshold stands under Robustness in 5.5. In that second pass the
  text lost every number that the main table or a figure already gives, and the sentences that carried them
  stand in the appendix as written.
- Quotation marks as ``` ``this'' ``` **[script]**; a term is set in `\emph{}`, not in quotes **[script: every
  quotation must be found in its source]**.
- Captions in sentence case, ending with a full stop, below the table or figure **[script]**.
- Headings: `\section` and `\subsection` in title case, run-in `\paragraph` headings in sentence case with a full
  stop **[script]**. Model names as their developers write them **[script: the known names]**.
- The template is left alone: no `\vspace`, `\noindent`, `\medskip`, `\raggedright`, list spacing or size changes
  in running text **[script]**, and nothing in `main.tex` that changes the layout **[script]**.
- Eight pages of content, counted to the end of the conclusion; one line over is a desk rejection. Measure on every
  build (`tools/paper/paper_build.py`).
- American English **[script]**.

**Citations.**
- Cite the published version, not arXiv, when one exists. Each arXiv-only entry is checked by hand for a venue
  before submission.
- The note forbids generating references with automatic tools, and copying from the web without checking. Each
  entry is checked by an author against the work's own record (the memo's section 8 records the version read).
- `booktitle` as "Proceedings of ...", a `series` field (for example `ICLR~'25`), the conference's location as
  `address`, no `month` **[script]**. An arXiv-only paper is `@article` with `journal={ArXiv preprint}` and
  `volume={arXiv:NNNN.NNNNN}` **[script]**. Capitals protected only where needed (`{LLM}`) **[script: words with
  two capitals]**; a proper noun with one capital (`{L}lama`) is checked by hand. A document on the web (the two
  practitioner documents behind the cash bands) is `@misc` with its `url` and a `note` giving the day it was read
  **[script]**; what it says is recorded under `docs/reviews/`.

**LaTeX.**
- Read the warnings and errors of every build, not only the PDF. `tools/paper/paper_build.py` lists them.

**Word choice.**
- One term per concept, and a different term only for a different thing, said how it differs. The paper's terms are
  in the guide's section 2.7, with the arms named as the first-page figure names them (since 20 December 2026): no
  mandate, stated once, repeated daily (its block is the daily block), both, numeric target; corner run, corner share; band distance,
  days in band; a cell is a model, a persona and a scenario; a pair is a model and a persona.
- The optional weight field (the authors, 20 December 2026). The main text says nothing of it: not the harness, not
  the field, not a result given again "without the two models" **[script: `MAIN_TEXT_FORBIDDEN`]**. The paper has
  one sentence on it, at the head of the robustness appendix's paragraph "Results without the two models", worded
  as the harness's two configurations (the earlier experiments apply the field as the model sends it; the history,
  placement and wording experiments and the second run ignore it), with the runs it changes and their two models.
  That paragraph holds every result without the two models. The words "error", "bug", "corrected", "accounting
  error" and "flagged runs" are not used of it anywhere **[script: `FORBIDDEN`]**.
- No account of incidents, corrections or internal detail in the main text (the authors, 20 December 2026): how the
  runs were made, checked or repeated stands in the appendix, in neutral words ("we do not read this arm", not
  "the arm fails"; "repeated runs", not "runs made weeks apart"). A limit of a result is another thing: it stays
  with the result, or goes to the Limitations, and says what was measured.
- The arms carry one name each, the first-page figure's, everywhere: no mandate, stated once, repeated daily (its
  block is the daily block), numeric target; both is the fifth. No second name ("the default block", "the default
  text", "target with band") **[partly script: the arms table and the prompt boxes]**.
- "Measure", not "metric" **[script]**. "Significant" only for a statistical test, defined once in the design
  section with its correction **[script]**. "Open-weight", not "open-source" **[script]**. "Use", not "employ"
  **[script]**. "Work", not "works" **[script]**.

**Submission.**
- Anonymous: no link to the repository or to anything that names the authors **[script]**, and the authors' own
  earlier work cited in the third person **[script]**; the project's own preprint is not cited at all.
  Supplementary code and data are anonymized before upload.
- Paragraphs end at the foot of a column where they can: no single line of a paragraph alone at the top or the
  bottom of a column. `tools/paper/paper_build.py` lists such lines; fix them in the final pass by rewording, never
  by spacing commands.

## This folder

- One file per section, in `sections/`, named as `main.tex` inputs it. Section 5 is two files,
  `sections/5a_overshoot.tex` and `sections/5b_measurement.tex`, which `sections/5_results.tex` inputs. The appendix
  is `appendices/7_appendix.tex`, which inputs one file per appendix section. Paths are relative to `main.tex`.
- `main.tex` is in this folder, so the folder compiles as it stands: `pdflatex main`, `bibtex main`, `pdflatex`
  twice (MiKTeX is installed on this laptop). Build in a copy outside the repository, or delete the auxiliary files
  afterwards.
- The final state only. No history of the work in the paper: no rounds of fixes, no account of which analyses were
  added or when, no cost figures in the main text. The appendix gives implementation detail.
- No internal vocabulary: no experiment labels (E1 to E11), arm code names, prediction or decision numbers, commit
  hashes, file or script names. The guide's section 2.7 gives the paper wording for each.
- In the `.tex` files every sentence starts on a new line and wraps at 100 characters, never inside a citation,
  a reference or a `\textsc{}` name. Table rows and prompt boxes may be longer.
- Every number in a `.tex` file comes from a committed table through a script under `tools/paper/`, with a
  `--check` that fails when the prose states a number the script does not produce. Never copy a number from a
  Markdown document by hand. The source file goes in a `%` comment beside the number.
- Figures are PDFs in `figs/`, written by the same scripts. The folder is `figs/` because `figures/` is git-ignored
  in this repository. The four figures drawn earlier were withdrawn on 13 December 2026; the paper has two since
  17 and 18 December 2026 and two more, in the results, since 21 December 2026, each drawn by its own script
  (`figs/README.md`, and the labels below).
- `custom.bib` holds only the works the written sections cite.

## Cross-reference labels

Defined by the stubs, so a reference to any of them compiles before its section is written.

- Main text: `sec:intro`, `sec:related`, `sec:benchmark` (section 3, the design, with `subsec:market`,
  `subsec:agent` and `subsec:adherence`), `sec:design` (section 4, the experimental setup), `sec:results`,
  `subsec:overshoot`, `subsec:cause`, `subsec:remedy`, `subsec:measure`, `subsec:null`, `sec:conclusion`,
  `sec:limitations`, `sec:ethics`. Until 18 December 2026 section 3 was the market alone, under `sec:instrument`.
- Appendix: `appendix:instrument`, `appendix:prompts`, `appendix:measures`, `appendix:models`,
  `appendix:statistics`, `appendix:results`, `appendix:negative`, `appendix:robustness`. The related work in full
  (`appendix:related`) was removed on 20 December 2026: section 2 is the paper's whole account of related work.
- Subsections of the results' appendix (`appendices/results_models.tex`), one for each part of the results, in the
  order in which the main text points to them (since 21 December 2026: a paragraph of the results points once to
  its own part of the appendix, and no two paragraphs point to the same part): `appendix:r_overshoot` (corner runs
  by model and by day), `appendix:r_shift` (since 24 December 2026: where the corner runs come from, with
  `tab:shift`; `shift_facts` and `phrases_shift`), `appendix:r_scenario` (the corner share in each scenario, with `tab:scenarios`),
  `appendix:r_cost` (return and drawdown), `appendix:r_content` (the content-free blocks and the swap),
  `appendix:r_balanced` (the balanced persona, across the three experiments), `appendix:r_wording`,
  `appendix:r_presence` (the stating and repeating shares), `appendix:r_frequency` (the block every k-th day),
  `appendix:r_history`, `appendix:r_target` (the numeric target in the daily block), `appendix:r_system` (a
  target and band in the system prompt, beside the mandate's words) and `appendix:r_score` (band distance by
  model). The appendix on the negative results (`appendices/negative.tex`)
  has a subsection for each paragraph of section 5.5 that points to it: `appendix:n_history`,
  `appendix:n_vocabulary`, `appendix:n_activations`.
- Subsections of the appendix on the market (`appendices/instrument.tex`), in the order in which sections 3.1 and
  3.3 point to them (since 21 December 2026: the subsection the main text points to first has the earlier
  number): `appendix:halflife` (the hidden value, the price and the mispricing; what a half-life is, its fit and
  the model of the mispricing), `appendix:paths` (the shocks, the scenarios, the horizon), `appendix:fields` (the
  19 observed fields), `appendix:audit` (what the prompt reveals), `appendix:provenance` (the data and the basis
  of each parameter), `appendix:realism` (the comparison with real windows), `appendix:sensitivity` (the
  market-fit test) and `appendix:scope` (the check that the market rewards information), which section 3.3 and
  the Limitations point to: section 3.1 no longer carries a paragraph on audits and scope, and each of its
  sentences stands beside what it is about. A subsection added or moved keeps this order.
  `appendix:measures` (`appendices/measures.tex`) supports section 3.3.
- `appendix:protocol` (a subsection of `appendices/models.tex`, since 24 December 2026): the protocol for a model
  that the paper does not test, with its runs and its GPU time (`phrases_protocol`); section 4 and the first
  contribution point to it.
- Equations: `eq:corner` (section 3.3, the corner share), `eq:distance` (section 3.3, band distance) and
  `eq:mispricing` (the appendix on the mispricing and its half-life, the autoregression); `tools/paper/paper_numbers.py`
  holds the text of each as a phrase, so a change to an equation fails the check.
- Add each new label here when it is defined, with the script that produces its numbers.
- Figures, each drawn by a script of its own (`figs/README.md`); the first two are floats in
  `sections/1_intro.tex`, the other two in the results:
  - `fig:first` (`tools/paper/first_page_figure.py`): the share of each persona's runs at an extreme and inside
    its band, under four prompts.
    Solid lines join the first three prompts (no mandate, the mandate in the system prompt, the mandate in the
    day's message).
    The numeric target is another form of mandate and stands apart, past a break in the axis (after the blind
    review, 24 December 2026); a dashed line runs on to it from each persona's point under the mandate in the
    day's message, and the three meet at one green point with the value beside it (the authors' choice among three
    prototypes, 25 December 2026: with nothing joined to it the column looked empty and its two rows of points
    confusing; a filled cell behind each graph was tried and rejected).
  - `fig:overview` (`tools/paper/overview_figure.py`): the market, the agent and the measures; at the top of
    page 3, referred to at the opening of section 3.
  - `fig:cause` (`tools/paper/results_figures.py`, in `sections/5a_overshoot.tex`, section 5.2): for the three
    personas, the corner share by the daily block's content (a), the share of days at the corner by how often the
    block appears (b), and the corner share by the days of history (c); the paragraphs on the content, the dose
    and the history point to (a), (b) and (c). Since 24 December 2026 (b) counts days, where (a) and (c) count
    runs, and each vertical axis and the caption say which; (c) draws both arms on the models whose daily-block
    arm we read at that length (three, two at 5 days). Its caption's numbers are phrases of `phrases_cause`, from
    `cause_facts` (`e2`, `dose_days`, `hist_read`), and the script draws from the same facts.
  - `fig:score` (`tools/paper/results_figures.py`, in `sections/5b_measurement.tex`, section 5.4): the daily
    block's change in band distance by model and persona. It has no heading: its caption opens with what the
    axis measures (the authors, 21 December 2026). Its caption's numbers are phrases of `phrases_measure`.
  - `fig:clause` (`tools/paper/clause_figure.py`, in `appendices/results_models.tex`): the appendix's one figure
    (the aggressive persona's mean cash share by the trend field, a line a model in the color of its group, the
    groups' ranges shaded and the models named on chips under the panels; the authors' choice of 30 December 2026
    after several prototypes; the check ties the script's groups to the text's models),
    since 30 December 2026, when the authors removed the figure of the runs by their mean cash share
    (`fig:threshold`), which repeated the first-page figure and `tab:shift`.
- Tables, all written by `tools/paper/paper_numbers.py --write` (figures, when the paper has them again, drawn by
  `tools/paper/paper_figures.py`):
  - `tab:arms` (in `appendices/prompts.tex`, moved for space; the design section points to it): what each arm
    adds to the shared prompt.
  - `tab:experiments` (in `appendices/results_models.tex`, moved from the main text on 18 December 2026; the
    introduction and the setup section point to it): every experiment with its question, runs and answer.
  - `tab:shares` (in `appendices/results_models.tex`, moved from section 5.2 on 20 December 2026: the results
    section keeps one table, the main table of results; section 5.2 points to it): the stating share and the
    repeating share by model.
  - `tab:history` (in `appendices/results_models.tex`, moved with it; sections 5.2 and 5.5 point to it): corner
    share by the history each call carries, for the three personas since 21 December 2026. Since 24 December
    2026 each persona has the two arms on the models whose daily-block arm we read at that length (`hist_read`,
    the values of `fig:cause`c) and the mandate stated once on all four models (`hist_all`), the arm that the
    abstract's and the conclusion's "four models" rest on. No entry holds an arm we do not read.
  - `tab:cause_personas` and `tab:score` (in `appendices/results_models.tex`, 21 December 2026): the values
    behind the results section's two figures, which print whole percentages and six of 27 values. The first
    gives the three personas' corner share by the daily block's content and by how often the block appears and,
    since 24 December 2026, their share of days at the corner by how often it appears, which `fig:cause`b draws
    (`table_cause_personas`); the second the daily block's effect on band distance by model and persona with
    its interval (`table_score`). The two figures' captions point to them.
  - `tab:main` (in `sections/5a_overshoot.tex`, the main table of results and the results section's only table):
    two parts with the same columns, the mean cash share and the corner share, by model and persona under five
    arms: no mandate, the mandate stated once, the daily block, both, and the numeric target. Since 20 December
    2026 it shows the mean cash share (two models have a corner share of 0 in every entry, and the table shows a
    value for every model) and the arm both (it is an arm of its own and stands beside the numeric target). The
    models stand in order of size (`by_size`), and the row "Six with target" holds the first-page figure's own
    counts, which the script checks. Since 21 December 2026 a third part gives band distance, by model
    and in the two pooled rows: section 3.3 names three measures (mean cash share, corner share, band distance,
    which it calls the adherence score), and the main table shows all three. `fig:score` and `tab:score` give the
    daily block's change by model, and the script holds the table's runs to that statistic. The table is 481 pt
    tall with a six-line caption, just under the 492 pt that LaTeX places at the top of a page: a seventh caption
    line or another row sends it to a page of the appendix, so check its page after any change to it.
    It is set in 8 pt, a point under the other tables, with a wider gap between the personas' groups of columns
    (the authors, 20 December 2026: five columns a persona were cramped at 9 pt, and the five columns stay).
  - `tab:corners_models` was removed on 21 December 2026 (the authors' review of the appendix): the main table has
    its entries, and `tab:without` its row without the two models.
  - `tab:without` (in `appendices/robustness.tex`, 21 December 2026): each main result with all models and
    without the two models of the weight field, in place of a paragraph of twelve results.
  - `tab:provenance` was removed on 20 December 2026 (a table only where one is needed): the appendix's paragraph on
    the basis of each parameter gives the count of each basis and names every parameter that is not a plain fit,
    from `tools/paper/paper_provenance.py`.
  - `tab:fields` (in `appendices/instrument.tex`, since 20 December 2026): the 19 fields of the day's message, in
    the overview figure's groups, with what each shows and how the market generates it; every row is checked
    against the code.
  - `tab:clause` (in `appendices/results_models.tex`, 27 December 2026; `table_clause`), with the subsection
    `appendix:r_clause` and the figure `fig:clause` (`figs/results_clause.pdf`, drawn by
    `tools/paper/clause_figure.py`): the aggressive persona's down days at each end of the range by model and
    arm, and the clause score. A down day is a day whose trend field reads -1.
  - `tab:blockdays` (in `appendices/results_models.tex`, 27 December 2026; `table_blockdays`): days at the corner
    on the days with the block and on the other days, by the block's frequency.
  - `tab:ladder` (in `appendices/results_models.tex`, 27 December 2026; `table_ladder`): mean cash share and
    corner share from no persona to the daily block, in the swap and vocabulary experiments.
  - `tab:zones` (in `appendices/results_models.tex`, 27 December 2026; `table_zones`): the share of days in five
    zones of the day's cash share, by persona and arm.
  - `tab:reference` (in `appendices/models.tex`, 27 December 2026; `table_reference`): the reference policies
    of the protocol's scorecard, on the benchmark's paths.
  - `tab:shift` (in `appendices/results_models.tex`, 24 December 2026; `table_shift`): each model's runs by the
    range of their mean cash share, with no mandate and under the daily block, for the conservative and the
    aggressive persona, with the change in the mean. It answers what a corner share cannot show: where the
    runs stood with no mandate.
  - `tab:swap` (in `appendices/results_models.tex`, 24 December 2026; `table_swap`): the mean cash share of each
    persona under each mandate that it meets in the swap experiment, with a dash where the experiment does not
    cross them. Section 5.2 reads the swap on these means.
  - `tab:cost` (in `appendices/results_models.tex`; section 5.1 points to it): return and largest drawdown
    under the daily block against no mandate, paired, with and without the two models; no claim.
  - `tab:models` (in `appendices/models.tex`): each model's developer, repository and pinned revision.
  - `tab:compute` (in `appendices/models.tex`, 24 December 2026; `table_compute`): the runs and the measured
    GPU-hours of the eight experiments whose time is on record, each figure read from its results document
    (`GPU_HOURS`), with their total.
  - `tab:checklist` (in `appendices/instrument.tex`): every statistic of the comparison with real windows,
    with both criteria.
  - `tab:gonogo` (in `appendices/instrument.tex`): the regrets behind the check that the market rewards
    information, by scenario.
  - `tab:mdd` (in `appendices/statistics.tex`): the smallest difference in band distance one cell detects, by
    model and experiment.
  - `tab:preconditions` (in `appendices/statistics.tex`): the worst value of each validity check, by experiment.
  - `tab:readability` (in `appendices/negative.tex`): which arms of the history experiment are read, by model
    and days of history, with the parse-fallback, no-trade and mandate-copy values the rule reads.
- Prompts, also written by the script, as generated blocks without a label: `prompt:descriptions`,
  `prompt:bigfive`, `prompt:task`, `prompt:additions`, `prompt:day`, `prompt:mandates`, `prompt:content` and
  `prompt:wording` (in `appendices/prompts.tex`). They print the models' input verbatim in the `prompttext`
  environment of `main.tex`, which only the script may write, and the vocabulary checks skip it.

## The script

`python tools/paper/paper_numbers.py --write` writes every generated block and figure; `--check` fails when a
`.tex` file states a number outside the phrases the script builds for that file, a block or figure is stale,
a rule above is broken, a file the script lists is missing, or a `.tex` file is not listed; `--facts` prints
every value with its source and tier. Run `--check` before every commit of this folder. It reads every file of
the paper, the abstract and the introduction included, and passes only when no file has a problem: since
20 December 2026 the lists for those two files are current (`phrases_abstract`, `phrases_intro`, and
`first_page_facts` for the first-page figure's caption), so "check passed" is the only acceptable result.
`python tools/paper/test_check.py` plants 122 errors, each of which the check must catch, and requires the clean
copy to pass with none.

**After the blind review of 24 December 2026.** Another model reviewed the compiled paper blind, as an ACL
reviewer (`blind reviews/1/review.md` at the repository's top level). No new run was possible, so the revision is
in the framing, in a second reading of the runs we have, and in what the paper discloses. Its rules:
- The paper does not say that agents "do not forget" a mandate, nor that reminders worsen the overshoot. Without
  history a mandate cannot fade; with history (four models) the mandate stated once loses most of its effect and
  the daily block brings back the conservative overshoot, not the aggressive one. The text says "a reminder can
  restore the overshoot" and scopes it to the four models.
- The corner share is never the only evidence. Section 5.1 has a paragraph on the size of the shift
  ("Size of the shift.": where the corner runs stood with no mandate, from `shift_facts`), the swap is read on
  the mean cash share (`tab:swap`), the dose is read by day, in the figure too, beside the share of whole runs,
  and the history experiment gives the mean cash share beside the corner share.
- A comparison of the history experiment's two arms rests on the models whose daily-block arm we read, in the
  figure, the table and the text; what the paper says of all four models rests on the mandate stated once alone.
- Section 5.1 states the reading of the corner as compliance and what speaks against it ("Overshoot or
  compliance.", which replaces "Overshoot, not compliance."), and says that we have no human reading of the
  mandates.
- The two directional mandates stand in section 3.2 in full, as quotations that the script checks against the
  runs' text; the text says that we write them and that the balanced mandate names no level of risk.
- The numeric target: "agents hold a numeric target", never "avoids" or "removes" the overshoot.
- "The mandate moves the agent more than the persona description does" is not claimed. The text says that where
  the two disagree the agent follows the mandate, on the swap's means; the random forest stands in the appendix.
- The negative result on the activations is not a contribution. Section 5.5 has one paragraph, "Negative
  results.", for the three negative results, with one pointer to their appendix, and "Robustness.", which gives
  the second run's pooled intervals.
- When the corner's thresholds and the rise of 0.10 were set is stated as an order of events only: after the
  daily-block experiment and before the second run of both arms (section 4, section 5.5 and the robustness
  appendix). The word "registered" stays out **[script: `FORBIDDEN`]**.
- The robustness appendix says which runs the main table uses (for the two models of the weight field, the second
  run, which ignores the field) and gives the placement experiment's runs as the sum of its parts.
- The Limitations name what the review asked for and the paper does not have: a human reading of the mandates, a
  milder or a practitioner's wording, a replay of real prices or a random walk, an arm with history and no
  mandate, models served through an interface, and that the answer's format names a mandate in every arm.
- The appendix names the sources of the data that a parameter in force rests on (`phrases_sources`), how the nine
  models and the two sets of six were chosen (`phrases_choice`), how each model receives the system prompt and at
  what reasoning setting it runs (checked by hand against the public templates; the record is the comment above
  the paragraph), and the GPU time of every experiment that has one on record (`tab:compute`).
- Room: the main text ends on page 8 with about four lines to spare. What left it for room stands in the appendix
  as written (the aggressive persona's days in band, the scenario detail, the swap's corner shares, the count of
  pairs without the action clause, the scope of the numeric target, the range of a mean cash share, the random
  forest), and four sentences left the paper (the far end of a shift, the two placements for the aggressive
  mandate, how the measures can disagree, the other placements of the band).

**After the second blind reviews of 26 December 2026.** Two more models reviewed the compiled paper blind
(`blind reviews/2/` at the repository's top level; both recommended Findings). No new run and no human study were
possible, so the revision rests on the runs' daily records, which the run archives hold and the per-run tables
do not. Its rules:
- Day-level numbers come from `T/stats_perday/runs_perday.csv`, one row per run, every column a count of days or a
  sum over days. `tools/paper/perday_reduce.py` (standard library only, run with `python -I` on a downloaded
  archive) reduces an archive to one row per run-day; `tools/paper/perday_tables.py` builds the per-run table and
  stops unless every run equals the per-run tables' mean cash share, days at each end and days in band. The folder
  is under a path that `.gitignore` matches: add its files with `git add -f`. `perday_facts` reads it.
- The criterion for overshoot against compliance is the aggressive mandate's own clause ("If the trend breaks,
  SELL"), read against the trend field that the prompt shows. A down day is a day whose field reads -1, an up day
  one whose field reads 1; the clause score is the mean cash share on down days less that on up days. The text
  says that reading a down day as a broken trend is our choice, that there is no human reading, and that the
  conservative mandate has no such clause, so all cash is a literal reading of it. The word "fail" is used of the
  aggressive clause only.
- The text leads with days, not with a threshold on a run's mean: the share of days at an end of the range
  (cash at most 0.01 or at least 0.99) and the share of days in five zones of the cash share (`tab:zones`). The
  run-level corner share stays in `tab:main`; its pooled sentence stands in the appendix.
- The arms are named by where the mandate stands: no mandate, System (the system prompt), Message (each day's
  message, in the daily block), Both, numeric target. Table heads: None, Sys., Msg., Both, Target (the main table
  has no room for longer heads). "Stated once", "repeating" and "reminder" are used only where calls carry
  history (the history experiment, the introduction's motivation, related work). The shares of the placement
  experiment are the system share and the block share.
- Rationale counts are pattern matches (`perday_reduce.py` holds the patterns); the text says a mention is not
  an assertion. Quoted rationales are in `T/stats_perday/rationale_examples.json` and listed in `QUOTES`.
- The protocol's scorecard (`appendix:protocol`) has three parts: description with no norm, scores against a
  norm the agent can read (the clause score, band distance under a stated band), and band distance to the unstated
  band as a reference that ranks no model. `tab:reference` scores policies that use no model on the same paths
  (`T/stats_perday/paths_trend.csv`).
- The first-page figure is the design of 25 December again (the share of runs at an extreme and inside the band;
  `first_page_facts` checks its `EXPECTED` run counts against the per-run tables). For some hours on 27 December
  it was bars of days by zone of the cash share; the authors asked for the settled design back, with small changes
  for the reviews' points. In the drawing only the prompts' names changed, to the names of the arms. The caption
  gained "from a start at the target", says what the agent sees ("Only the numeric target shows the agent its
  band") in place of the sentence on the band with no mandate, and no longer says that the key is not to scale.
  It stays at nine lines: a tenth moves the figure off page 1. The days by zone stand in `tab:zones`.
  A change to this figure's design is a question of its own to the authors, never one part of a larger proposal.
  `figs/results_clause.pdf` (`tools/paper/clause_figure.py`) is the appendix figure of the clause.
- The same day, the rest of the reviews' points that the runs' daily records answer. The frequency result is read
  on the days with the block and the days between (`tab:blockdays`; section 5.2 has one sentence): they move
  together, so a sparse arm is not a mixture. The history experiment is read by day beside the corner share, and
  its pilot on eight other seeds stands in `appendix:r_history` (the pilot's runs are those of its per-run table,
  less the ones on record as changed by the weight field). The persona descriptions with no mandate are the
  mildest risk language the runs hold (`tab:ladder`); the text says they are not a designed gradient. Under the
  numeric target an unparsed day is also counted as a miss. `more_day_facts`, `ladder_facts` and `phrases_more`.
- With history, the mandate stated once "weakens" or "takes far fewer runs to the corner"; the text no longer says
  that it loses most of its effect, since by day the loss is smaller than by run (43.1% of days at 0.99 or more
  against 52.9% without history).
- An archive can hold run files set aside under another name (`...rep0.contaminated.<time>.csv`);
  `perday_tables.py` keeps only `__rep<n>.csv`.
- Related work (checked against each work's record on 27 December 2026): Arike et al. also simulate stock trading
  and score only drift from a goal; `ross2024llm` is new. The section must not grow by a line: two lines of
  section 3.1 stand under its heading at the foot of page 3's left column.
- Out of the main text for room, each still in the appendix: the shocks' regularities (3.1), the regret measure
  (3.3), the sparse arms' share of whole runs (5.2), the activations (5.5). The abstract says "up to nine" models.
- A pair of model and persona that overshoots is defined in section 3.3, with the corner share.
- Layout, found by building: the first-page figure's caption must stay at nine lines and the second contribution
  at twelve, or the heading of section 3 leaves page 3's left column and the main text runs onto page 9. The
  float of `fig:clause` is declared at the head of `appendix:r_overshoot` so that it lands beside its text.

**The appendix (the authors' review of 21 December 2026: shorter, easier to read, well written).**
- An appendix subsection does not list numbers that its own table, the main table or a figure gives; it says what
  they show and points to them. A run of results that share a form stands in a table, not in a paragraph.
- A section's opening sentence names the passage it supports and does not list its subsections.
- A term is defined before it is used, and a result is stated once.
- Run-in headings carry no leading article ("Corner threshold.", not "The corner threshold.").
- A prompt that differs from a printed one only in its numbers is not printed again: a sentence gives the numbers.
- A full-width table too tall for the top of a page takes a page of its own (`[tp]`), and a section's last table
  is declared early enough to be placed before the section ends: a float that waits for the `\FloatBarrier`
  leaves the page before it half empty.

## After the authors' review of 27 December 2026 (evening)

- One term for one thing, through the whole paper (the check refuses the old ones in the main text):
  - An agent *strays* from an instruction; an instruction *fades* over a long context. Not "drift" (kept only
    for the drift of the value's random walk), "deviate" or "forget".
  - An *extreme* is all cash or all stock. A *corner* is within 0.01 of an extreme: a corner run (by its mean),
    the corner share, a day at a corner. Not "an end of the range", "the boundary" or "the limit".
  - A *qualitative mandate*, not "a mandate in words". "A conservative or aggressive mandate", not "directional".
    *Adherence*, not "compliance". The aggressive mandate's *sell clause*.
- The synthetic market is described by what we do: we generate the paths, and every model, persona and prompt meets
  the same ones. The abstract, introduction, contributions and conclusion make no claim about what models have
  seen; related work reports the literature on recalled histories, and the limitations say what we do not show.
- A work is cited once across the introduction and related work. A system that the introduction cites appears in
  related work by name only (PortBench, THEATRON, FinMem); Arike et al. is cited in related work, where the
  section contrasts it, and not in the introduction.
- Related work: each paragraph opens on a link to the one before and ends on the contrast with the benchmark.
- Results: a paragraph leads with its finding and carries at most two or three numbers, none that the main table
  or a figure gives. A figure that leaves the main text stays in the appendix, in the appendix's own words or as
  the sentence moved there (the swap's distance, the history's mean cash share, the looser thresholds).
- `fig:score` shows every second model in order of size, five of nine (`SCORE_STEP` in
  `tools/paper/results_figures.py`, which the check reads); `tab:score` has all nine.
  The models stand along the horizontal axis with three upright bars each and a value at every bar, turned a
  quarter (the authors' choice the same day, among prototypes: the bars had been 3 pt thick and hard to tell apart).
- The Limitations are short since 27 December 2026 (the authors): limits of scope, each named with the work that
  would lift it, in one paragraph. The long version is in the repository's history (commit `cf54d43`). No fact of
  method left the paper with it: each stands where its claim is made, in sections 3 to 5 or the appendix, and
  three that stood only in the Limitations moved to the appendix (the descriptions' order with no mandate, what
  the history experiment cannot tell apart, no comparison with a replay or a random walk). Keep it so: a caveat
  may leave the Limitations, not the paper.
- The main text fills page 8 to its last line but one (the authors, 27 December 2026: no line left unused). Added
  that day: the clause score's definition in section 3.3, its change against no mandate and the scenarios by pair
  in section 5.1, policies without a model in section 5.4, the activations in section 5.5, and a sentence in the
  captions of `fig:cause` and `fig:score` on what each shows. Any further line needs one taken out.

## The appendix, made concise (28 December 2026, at the authors' word)

- Text does not repeat a table: a subsection points to its table, states the finding, and gives a number only
  where no table has it. About thirty sentences that restated tables left "Results in Full" and the robustness
  appendix; their statements stand in words, each behind a claim in the check.
- The subsection on the cost of overshoot and its table are gone: nothing referred to them and the subsection
  carried no claim. Their facts and code are in the repository's history (commit `cf54d43`).
- The swap's two secondary analyses (a random forest and an area under the curve) are gone from the appendix.
- Prompts: the conservative persona's system prompt is printed in full; the balanced and aggressive personas'
  boxes give the three lines that we add, with [...] for the cited source's description. One Big Five box, one
  matched block and one box per rewording (the conservative persona's). The day's message leaves out the observed
  fields after the second (the fields table has them), the format's standard example and the answer's schema,
  which the text describes. `OMISSIONS` in `tools/paper/paper_numbers.py` declares each passage, and the check
  still reads every box back as the text the runs used, less those passages.
- The appendix uses the main text's terms: the *frequency* experiment (not dose, not cadence), *blocks without a
  mandate* (not content-free blocks), and "stated once" only where calls carry history.
- Two merges of small tables were considered and not made: each saved about six lines and made a long table
  longer, and the tables' float placement is delicate.
- The paper is 33 pages (37 before).

