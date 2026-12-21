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
  `bold_header`). A table that groups its rows sets each group's name in bold, in a column of its own (`tab:fields`,
  `tab:history`) or on a line above the group's rows (`tab:checklist`, `tab:cost`, `tab:readability`), and separates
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
  so the paper keeps its title and never cites it.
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
- Statistical tests are reported with the test named. The conclusion is one section, "Conclusion and Future Work"
  **[script]**, which restates the contributions and names future work **[script]**.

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
- In the results, every paragraph opens with its finding, supports it in a few sentences with numbers, and ends
  on what follows from it or what bounds it (the authors, 21 December 2026, after the results of their other
  paper): no paragraph opens by saying what a table holds or how a quantity is defined, a list of numbers that
  the main table or a figure shows is not given again, and a caveat is a paragraph's last sentence or stands in
  the appendix, not a paragraph of its own. Run-in headings there are short noun phrases. Section 5.2 opens
  with its answer in one sentence and runs content, wording, presence, dose, history; the corner's threshold
  stands under Robustness in 5.5; the definitions of the stating and repeating shares stand in
  `appendices/results_models.tex`.

**Formatting.**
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
- Subsections of the appendix on the market (`appendices/instrument.tex`), one for each paragraph of section 3.1,
  which points to each once (since 20 December 2026): `appendix:paths` (the price process, the fit of the
  half-life, the scenarios), `appendix:fields` (the 19 observed fields), `appendix:provenance` (the data and the
  basis of each parameter), `appendix:audit` (what the prompt reveals), `appendix:realism` (the comparison with
  real windows), `appendix:scope` (the check that the market rewards information) and `appendix:sensitivity` (the
  market-fit test). `appendix:measures` (`appendices/measures.tex`) supports section 3.3.
- Equations: `eq:corner` (section 3.3, the corner share) and `eq:distance` (section 3.3, band distance);
  `tools/paper/paper_numbers.py` holds the text of each as a phrase, so a change to an equation fails the check.
- Add each new label here when it is defined, with the script that produces its numbers.
- Figures, each drawn by a script of its own (`figs/README.md`); the first two are floats in
  `sections/1_intro.tex`, the other two in the results:
  - `fig:first` (`tools/paper/first_page_figure.py`): the share of each persona's runs at an extreme and inside
    its band, under four prompts.
  - `fig:overview` (`tools/paper/overview_figure.py`): the market, the agent and the measures; at the top of
    page 3, referred to at the opening of section 3.
  - `fig:cause` (`tools/paper/results_figures.py`, in `sections/5a_overshoot.tex`, section 5.2): the corner
    share of the three personas by the daily block's content (a), by how often the block appears (b) and by the
    days of history (c); the paragraphs on the content, the dose and the history point to (a), (b) and (c). Its
    caption's numbers are phrases of `phrases_cause`, from `cause_facts` (`dose_all`, `hist_all`,
    `e2_balanced_top`), and the script draws from the same facts.
  - `fig:score` (`tools/paper/results_figures.py`, in `sections/5b_measurement.tex`, section 5.4): the daily
    block's change in band distance by model and persona. It has no heading: its caption opens with what the
    axis measures (the authors, 21 December 2026). Its caption's numbers are phrases of `phrases_measure`.
  - `fig:threshold` (`tools/paper/results_figures.py`, a full-width float in `appendices/robustness.tex`): each
    persona's runs by the range their mean cash share lies in, under the first-page figure's four prompts; the
    counts of the paragraph on the corner's threshold (`e11_facts`: `bins`, and `bins_balanced` for the balanced
    persona). Its caption's number is a phrase of `phrases_threshold`.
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
    share by the history each call carries, for the three personas since 21 December 2026.
  - `tab:cause_personas` and `tab:score` (in `appendices/results_models.tex`, 21 December 2026): the values
    behind the results section's two figures, which print whole percentages and six of 27 values. The first
    gives the three personas' corner share by the daily block's content and by how often the block appears
    (`table_cause_personas`); the second the daily block's effect on band distance by model and persona with
    its interval (`table_score`). The two figures' captions point to them.
  - `tab:main` (in `sections/5a_overshoot.tex`, the main table of results and the results section's only table):
    two parts with the same columns, the mean cash share and the corner share, by model and persona under five
    arms: no mandate, the mandate stated once, the daily block, both, and the numeric target. Since 20 December
    2026 it shows the mean cash share (two models have a corner share of 0 in every entry, and the table shows a
    value for every model) and the arm both (it is an arm of its own and stands beside the numeric target). The
    models stand in order of size (`by_size`), and the row "Six with target" holds the first-page figure's own
    counts, which the script checks.
    It is set in 8 pt, a point under the other tables, with a wider gap between the personas' groups of columns
    (the authors, 20 December 2026: five columns a persona were cramped at 9 pt, and the five columns stay).
  - `tab:corners_models` (in `appendices/results_models.tex`): corner share by model, persona and arm, for the
    four placements of the mandate, with the row without the two models; its models stand in the main table's
    order.
  - `tab:provenance` was removed on 20 December 2026 (a table only where one is needed): the appendix's paragraph on
    the basis of each parameter gives the count of each basis and names every parameter that is not a plain fit,
    from `tools/paper/paper_provenance.py`.
  - `tab:fields` (in `appendices/instrument.tex`, since 20 December 2026): the 19 fields of the day's message, in
    the overview figure's groups, with what each shows and how the market generates it; every row is checked
    against the code.
  - `tab:cost` (in `appendices/results_models.tex`; section 5.1 points to it): return and largest drawdown
    under the daily block against no mandate, paired, with and without the two models; no claim.
  - `tab:models` (in `appendices/models.tex`): each model's developer, repository and pinned revision.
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
`python tools/paper/test_check.py` plants 82 errors, each of which the check must catch, and requires the clean
copy to pass with none.
