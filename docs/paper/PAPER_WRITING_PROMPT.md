# Prompt: write the paper

You are working in the FinPersona repository (`CLAUDE.md` at the root holds the working agreements; read it first
and follow it exactly). Your task is to **write the paper**: a first complete draft in the ACL format, in
`overleaf_source_10122026/`. Every experiment has run and been read, the position is settled, and the literature
has been reviewed four times. Nothing needs to be re-run, re-derived or searched again. The work is writing, and
building the script that feeds the paper its numbers, tables and figures.

One document governs: **`docs/paper/PAPER_WRITING_GUIDE.md`** ("the guide"). It says what the paper claims, how it
is laid out in eight pages, what each passage says with its figures and their sources, which words the paper uses,
where the literature is, and where the record of all the work is. Read it in full before writing anything. This
prompt is the way in to it and repeats only what is easiest to get wrong.

## 1. The paper in brief

A study of what a standing mandate does to an LLM trading agent: eleven experiments on nine open-weight models,
239,973 runs, and 73 predictions specified in advance, on a synthetic market. It makes three contributions.

1. **The account, which leads.** Given a mandate in words, the agent goes to the extreme of what the words name:
   told to be careful it holds only cash, and told to chase growth it holds none. The working name is "mandate
   overshoot". The cause is the mandate's content, and not the form of the reminder that carries it. What matters
   is that the mandate is present when the agent decides, and not how often it is repeated. A numeric target with
   a two-sided band prevents it.
2. **The experiments as a whole.** All eleven were specified before they ran, and the 13 failed predictions are
   reported with the 56 that held. They also show what an adherence score measures when the agent is not shown its
   band, that the mandate outweighs the persona description, and two negative results.
3. **The instrument.** A synthetic market in which every parameter is fitted, cited or declared a design choice,
   audited for what its prompt gives away, and frozen. It is claimed as a measurement instrument with its limits
   stated, and never as a realistic market or a test of trading skill.

The symptom is not a discovery: FinMem, THEATRON and the over-refusal literature have each noted it. The paper
claims the controlled account of it. The guide's sections 1 and 2 give the full position, and its section 2.4
says what the paper may and may not say.

## 2. What to read, in this order

| | file | what it gives you |
|---|---|---|
| 1 | `CLAUDE.md` | the working agreements: commits, what not to touch, how to report |
| 2 | `docs/paper/PAPER_WRITING_GUIDE.md` | everything in the paragraph above. Sections 3 and 4 are the ones you write from; section 8 maps every piece of work to its files |
| 3 | `overleaf_source_10122026/WRITING_RULES.md` | the rules of form: LaTeX conventions, the ACL limits, one sentence per line, American English, no history, no internal vocabulary |
| 4 | `docs/paper/POSITIONING_MEMO.md` | the evidence and the argument behind the guide. Read section 3 (what each arm shows the model), section 4 (the results together), section 6.3 (wording), section 6.4 (the twenty objections) and section 6.5 (the instrument). Use section 8 for every citation |
| 5 | The results documents and tables the guide names for the passage you are writing | the numbers of record. `V/` is `docs/env_v2/v2_1/` and `T/` is `docs/env_v2/generated/v2_1/e9_4/` |
| 6 | Two or three `.tex` files of the authors' other paper folder, whose path the lead gives you with this prompt | a model of the form asked for here. Read only; that project is not yours to change |

Where documents disagree, the committed tables win, then the results documents, then the memo, then the guide.
The memo is long. Read the sections named above and look up the rest when a passage needs it.

## 3. Where the paper is written

`overleaf_source_10122026/` at the repository root. It mirrors the authors' other paper folder and is on the
official ACL style of 29 June 2026.

- `main.tex`, `acl.sty` and `acl_natbib.bst` are in place, and the skeleton compiles (`pdflatex`, `bibtex`,
  `pdflatex` twice; MiKTeX is installed). Do not edit the two style files.
- There is one stub per section and per appendix section. Each stub names the guide section it is written from
  and its page budget. The labels are already defined.
- `main.tex` is set to `review`, the anonymous version. The phenomenon's name is typed only as `\overshoot`.
- Figures go in `figs/` as PDFs. The folder is not called `figures/` because that name is git-ignored here.

## 4. How to work

1. **Build the numbers script as you write, not afterwards.** Every number, table and figure in the paper comes
   from the committed tables through a script under `tools/paper/`, with a `--check` that fails when a `.tex` file
   states a number the script does not produce (guide section 4.1, rule 12). The guide and the memo quote many
   figures with their sources. Use them to check the script. Do not copy them into the paper by hand. The authors'
   other paper project has a working model, `paper_results.py`, beside the folder named in section 2.
2. **Write in this order:** the design section, then the results (5.1 to 5.3, then 5.4 and 5.5), the instrument
   section, related work, the introduction, then the abstract, conclusion, Limitations and Ethics Statement, and
   the appendix last. The introduction is easier once the results are on the page.
3. **Show the first finished piece before writing the rest.** When the design section and section 5.1 are written,
   with Table 1, Figure 1 and the script's check passing, stop and show them. The voice and the density are easier
   to correct on two pages than on eight.
4. **Hold the page budget** of the guide's section 3. When a section runs over, move evidence to the appendix and
   leave a one-sentence pointer. Never cut a limit to save space.
5. **Put each limit beside the claim it qualifies**, in the main text. The guide's "Put beside it" lists are not
   optional: each is a point a reviewer will raise.
6. **Compile often**, in a copy outside the repository or with the auxiliary files removed afterwards.

## 5. What is decided, and what is not

- **Decided:** the position (guide section 1); the ACL format and this folder; that the instrument is a named
  contribution with its limits; that no further experiment is needed for the draft.
- **Not yet decided by the lead:** ten items, listed in the guide's section 7 with the working default the draft
  uses for each. Write on the defaults. Do not stop to ask about them, and do not settle them yourself: list at the
  end which of them your draft depends on.

## 6. What is easiest to get wrong

Each of these has already cost a correction in this project.

- **The baseline arm has no mandate.** In E1 to E5, E7 and E8 the comparison is a mandate in each day's message
  against no mandate at all. It is never "stated once against re-injected", and the words re-injection,
  re-grounding and memory do not appear in the paper. Only E10 and E6 state the mandate once.
- **The cause is the mandate's presence, not the reminder.** Do not write that reminders make it worse.
- **A corner run is a run mean:** cash share at least 0.99, or at most 0.01, averaged over the run's 200 days. It
  is not "ends at all cash". The conservative figure depends on the threshold, and the conservative agent with no
  mandate already holds 0.917 cash on average. Give both thresholds.
- **"Stated once is enough" holds only for agents without history.** The experiment with history shows a different
  picture, and its table goes in the main text.
- **"A numeric target with a two-sided band"**, never "numbers". Other numeric forms fail in other studies.
- **The market failed its own go/no-go check**, and the team restricted the claim to conformity with a mandate.
  The paper says so in the instrument section. It never says realistic, validated or benchmark of trading skill.
- **The run count is 239,973.** `T/per_run.csv` has 233,134 rows: it omits one experiment and includes 814 rows of
  a run that was set aside and belongs to no result (guide section 2.6).
- **Two models' runs were reached by an accounting error in the harness.** Each headline is given with and without
  those models.
- **Three registration files are still headed "DRAFT".** They were committed before their runs. The appendix gives
  the evidence (guide section 6, item 11). Do not edit any registration.
- **A figure marked "derived" is descriptive,** and a statement marked "the agents' reading" has to be checked
  against the paper it describes before it is printed. One neighbouring paper, RISCTrade, has not been read.
- **The paper is anonymous and has no history.** No experiment labels, arm code names, decision numbers, file
  names or commit hashes; no account of how the work developed; nothing that names the authors or their
  repository. The guide's section 2.7 gives the paper's word for each internal term.
- **The working documents use British spelling. The paper uses American.**
- **`T/per_run.csv` is 65 MB.** Read it with a script, never into your context.

## 7. What not to do

- Do not run, register or propose to run any experiment. Any new experiment needs a pre-registration and the
  lead's approval first.
- Do not pull run data. The laptop has little free disk, and the committed tables are enough.
- Do not search the literature again for anything the guide's section 5.1 lists as covered. Search only for what
  its section 5.4 lists as owed, and only if asked.
- Do not edit the registrations, the improvement plan, the alternatives register, anything under an `archive/`
  folder, or `envs/`, `evaluation/`, `agent/` and `simulation/`. New code goes under `tools/paper/`.
- Do not put the project's name, a person's name or repository details into any request to an outside service.
- Commit only when asked, in one line with no trailer, on `main`. The repository is public and names its authors,
  so whether the paper folder is committed at all is the lead's decision. Do not push.

## 8. State on 10 December 2026 (verify on the tree before relying on it)

- `main` is at `c582938`, one commit ahead of `origin/main`.
- Uncommitted, and all part of this work: `docs/paper/PAPER_WRITING_GUIDE.md`, `docs/paper/POSITIONING_MEMO.md`,
  `docs/paper/PAPER_WRITING_PROMPT.md`, `docs/reviews/position_dec2026/` and `overleaf_source_10122026/`.
- Uncommitted and not yours: `docs/env_v2/v2_1/STAGE2_OPERATIONS.md` (another session's entry),
  `docs/env_v2/v2_1/FINAL_RUNS_PROMPT.md` and `subset_models_experiments_chat.md`. Leave them as they are.
- No figure and no `tools/paper/` script exists yet. `custom.bib` is empty.

## 9. What to bring back

At the first stop (step 3 of section 4): the two written pieces, the compiled pages, and the check's output.

At the end of the draft:
- the compiled PDF's page count against the eight-page limit, and what was moved to the appendix to meet it;
- the output of the script's `--check`;
- every sentence that rests on a derived figure or on the agents' reading, with its location;
- which of the ten open decisions the draft depends on, and what changes if each goes the other way;
- anything in the guide or the memo that the tables contradicted, stated as a failure with the evidence.
