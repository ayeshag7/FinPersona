"""Plant one error at a time in a copy of the paper folder and confirm --check fails on it."""
import shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_numbers as pn

SRC = HERE.parents[1] / "overleaf_source_10122026"
DST = Path(tempfile.mkdtemp(prefix="paper_checkcopy_")) / "copy"
phrases, blocks, figures = pn.build()
results = []

def run(label, mutate, expect):
    if DST.exists():
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST)
    pn.PAPER, pn.FIGS = DST, DST / "figs"
    mutate(DST)
    problems = pn.check(phrases, blocks, figures)
    hit = [p for p in problems if expect in p]
    if expect == "@@":      # the clean copy: the whole paper passes, with no problem in any file
        results.append(not problems)
        print(("CLEAN " if not problems else "NOT CLEAN ") + label + f": {len(problems)} problems")
        for p in problems[:10]:
            print("    " + p[:160])
        return
    results.append(bool(hit))
    print(("CAUGHT " if hit else "MISSED ") + label + ": " + (hit[0][:110] if hit else f"{len(problems)} problems"))

def edit(rel, old, new):
    def f(d):
        p = d / rel
        s = p.read_text(encoding="utf-8")
        assert old in s, old
        p.write_text(s.replace(old, new, 1), encoding="utf-8")
    return f

A = "sections/5a_overshoot.tex"
G = "sections/4_design.tex"
R = "appendices/results_models.tex"      # holds the table of the experiments since 18 Dec 2026
ANCHOR = "whichever persona carries it.\n"     # the end of a sentence of 5.2, alone on its line
run("clean copy (the whole paper, no problem in any file)", lambda d: None, "@@")
# numbers
run("a changed percentage", edit(A, "52.5\\% to", "52.4\\% to"), "phrase not found")
run("a changed percentage is also an unsourced number", edit(A, "91.1\\%", "91.2\\%"), "number '91.2'")
run("a stray number", edit(A, ANCHOR, "in every arm, over 42 cells.\n"), "number '42'")
run("a stray number word", edit(A, ANCHOR, "in every arm, for three mandates.\n"), "number word 'three'")
run("a negative number", edit(G, "We set the number of seeds", "A shift of $-$0.31 appears.\nWe set the number of seeds"), "number '$-$0.31'")
run("an edited generated table", edit(R, "& 26,352 & Moves", "& 26,353 & Moves"), "is stale")
run("a figure file that does not exist", edit(A, ANCHOR, ANCHOR + "\\includegraphics{figs/none.pdf}\n"), "does not exist")
# vocabulary and form
run("an experiment label", edit(A, ANCHOR, "in every arm, as in E10.\n"), "an experiment label")
run("a British spelling", edit(A, ANCHOR, "in every arm, whatever the behaviour.\n"), "British")
run("an unknown citation", edit(A, ANCHOR, "in every arm~\\citep{nobody2026}.\n"), "not in custom.bib")
run("an undefined reference", edit(A, "(\\autoref{sec:design})", "(\\autoref{sec:nowhere})"), "undefined label")
run("two sentences on a line", edit(A, "(\\autoref{fig:cause}b).\n", "(\\autoref{fig:cause}b). It is so.\n"), "two sentences")
run("a typed name", edit(A, ANCHOR, "in every arm, so mandate overshoot is absent.\n"), "the name typed")
run("a long line", edit(A, "\\paragraph{Frequency of the block.}", "\\paragraph{Frequency of the block.} " + "x" * 95), "characters")
run("a listed file missing", lambda d: (d / "sections/1_intro.tex").unlink(), "but missing")
run("an unlisted .tex file", lambda d: (d / "sections/stray.tex").write_text("Text.\n", encoding="utf-8"), "does not check")
run("the project's name", edit(A, ANCHOR, "in every arm, as FinPersona shows.\n"), "project's name")
run("a repository link", edit(A, ANCHOR, "in every arm (github.com/x).\n"), "can name the authors")
# the ARR note's rules
run("ARR: metric", edit(A, ANCHOR, "in every arm, on every metric.\n"), "'metric'")
run("ARR: employ", edit(A, ANCHOR, "in every arm we employ.\n"), "'employ'")
run("ARR: previous works", edit(A, ANCHOR, "in every arm, as previous works found.\n"), "'works'")
run("ARR: open-source", edit(A, ANCHOR, "in every arm of these open-source models.\n"), "'open-source'")
run("ARR: e.g. without comma", edit(A, ANCHOR, "in every arm, e.g. the first.\n"), "'e.g.'")
run("ARR: straight quotes", edit(A, ANCHOR, 'in every arm, "always".\n'), "straight double quote")
run("ARR: a term in quotes, not \\emph", edit(A, ANCHOR, "in every arm, so ``overshoot'' is apt.\n"), "quotation not checked")
run("ARR: vspace", edit(A, "\\paragraph{Frequency of the block.}", "\\vspace{-2pt}\n\\paragraph{Frequency of the block.}"), "spacing or layout command")
run("ARR: raggedright in running text", edit(A, "\\paragraph{Frequency of the block.}", "\\raggedright\n\\paragraph{Frequency of the block.}"), "in running text")
run("ARR: forced line break", edit(A, ANCHOR, "in every arm.\\\\\n"), "forced line break")
run("ARR: passive voice", edit(A, ANCHOR, "in every arm.\nThe runs were scored by the harness.\n"), "passive voice")
run("ARR: past tense in the body", edit(A, ANCHOR, "in every arm.\nThe harness ran each one.\n"), "past tense")
run("ARR: significant before its definition", edit("sections/1_intro.tex", "\\label{sec:intro}\n", "\\label{sec:intro}\n\nThe effect is significant.\n"), "before the design section defines it")
run("ARR: undefined abbreviation", edit("sections/1_intro.tex", "\\label{sec:intro}\n", "\\label{sec:intro}\n\nThe GPU decides.\n"), "first use of GPU")
run("the authors' ruling: a claim about what models have seen", edit(A, ANCHOR, "in every arm, on paths no model can have seen.\n"), "what models have seen")
run("the authors' ruling: a second name for an extreme", edit(A, ANCHOR, "in every arm, to an end of the range.\n"), "under another name")
run("the authors' ruling: LLM spelled out", edit("sections/1_intro.tex", "LLMs increasingly act", "Large language models (LLMs) increasingly act"), "is spelled out")
# the abstract and the introduction (their lists are current since 20 Dec 2026)
B, I1 = "sections/0_abstract.tex", "sections/1_intro.tex"
run("abstract: a changed count of models", edit(B, "five of nine models mostly hold", "six of nine models mostly hold"), "number word 'six'")
run("abstract: a changed count of experiments", edit(B, "Eleven experiments", "Twelve experiments"), "number word 'Twelve'")
run("abstract: a run count returns", edit(B, "vary the mandate's content", "and 239,973 runs vary the mandate's content"), "number '239,973'")
run("first-page caption: a changed count of runs in band", edit(I1, "keeps\nall 4,320 in band", "keeps\nall 4,321 in band"), "number '4,321'")
run("first-page caption: a changed count of runs a persona and prompt", edit(I1, "(1,440 runs per persona and prompt)", "(1,441 runs per persona and prompt)"), "number '1,441'")
run("overview caption: a changed count of fields", edit(I1, "19 fields a day", "18 fields a day"), "number '18'")
run("introduction: a result number returns", edit(I1, "mandate they spend most days there", "mandate they spend 53.6\\% of days there"), "number '53.6'")
# the day-level results (27 Dec 2026): the mandate's own clause, the zones, the scorecard
run("5.1: a changed count of models that fail the clause", edit(A, "and five of\nthe nine models fail it", "and six of\nthe nine models fail it"), "phrase not found")
run("5.1: a changed share of days at a corner", edit(A, "spends 91.1\\% of its days", "spends 91.2\\% of its days"), "number '91.2'")
run("appendix: a changed count of down days", edit(R, "26,673 down days", "26,674 down days"), "number '26,674'")
run("appendix: an edited table of the clause", edit(R, "All nine & 14.6", "All nine & 14.7"), "is stale")
run("appendix: an edited table of the zones", edit(R, "\\quad Msg. & 0.0 & 0.0 & 9.2", "\\quad Msg. & 0.0 & 0.0 & 9.3"), "is stale")
run("appendix: a rationale misquoted", edit(R, "staying fully in cash\npreserves the cushion", "staying wholly in cash\npreserves the cushion"), "quotation")
run("protocol: a changed reference score", edit("appendices/models.tex", "0.316 on band", "0.317 on band"), "number '0.317'")
run("protocol: an edited table of the reference policies", edit("appendices/models.tex", "Trend rule & 0.398 & 97.5 & 0.316", "Trend rule & 0.398 & 97.5 & 0.317"), "is stale")
# the rest of the day-level results (27 Dec 2026): the days between blocks, the pilot, the descriptions
run("5.2: a changed share of days between blocks", edit(A, "On the days between two blocks", "On the days between three blocks"), "number word 'three'")
run("appendix: a changed count of the pilot's runs", edit(R, "2,922 runs after", "2,923 runs after"), "number '2,923'")
run("appendix: an edited table of the days with the block", edit(R, "Every 20 days & 27.3", "Every 20 days & 27.4"), "is stale")
run("appendix: an edited table of the descriptions", edit(R, "Big Five & 0.978", "Big Five & 0.979"), "is stale")
run("conclusion: a changed count of models", edit("sections/conclusion.tex", "Five of nine kept", "Six of nine kept"), "number word 'Six'")
# the results figures' captions (21 Dec 2026)
M5 = "sections/5b_measurement.tex"
run("cause caption: a changed count of runs", edit(A, "A bar has 720 runs in~(a)", "A bar has 721 runs in~(a)"), "number '721'")
run("score caption: a changed count of pairs", edit(M5, "(488 pairs of runs a bar)", "(489 pairs of runs a bar)"), "number '489'")
run("appendix: a changed count in the paragraph on the balanced persona", edit(R, "has 120 of the", "has 121 of the"), "number '121'")
# the table of its values in the appendix points to the figure too, so without its pointer in 5.4 the figure is
# referred to only from the appendix
run("a main-text figure referred to only from the appendix", edit(M5, " (\\autoref{fig:score}).", "."), "referred to only from the appendix")
run("an unreferenced figure", edit("appendices/results_models.tex", "\\autoref{fig:clause} its mean cash share", "a figure its mean cash share"), "never referred to")
run("introduction: a changed count of personas", edit(I1, "Each of three personas", "Each of four personas"), "phrase not found")
# the optional weight field (the authors, 20 Dec 2026): nothing in the main text, old words nowhere
run("weight field: the harness named in the main text", edit(A, ANCHOR, "in every arm of the harness.\n"), "does not speak of the harness")
run("weight field: a result without the two models in the main text", edit(A, ANCHOR, "in every arm, and without the two models.\n"), "a result without the two models")
run("weight field: its old words in the appendix", edit("appendices/robustness.tex", "We therefore give", "After this accounting error we therefore give"), "under its old words")
run("weight field: a changed count of runs", edit("appendices/robustness.tex", "5,611 of 30,312", "5,612 of 30,312"), "number '5,612'")
# the appendix after its review of 21 Dec 2026: the table of the results without the two models and the activation criteria
run("appendix: an edited table of the results without the two models", edit("appendices/robustness.tex", "System prompt gives half the rise & 7/11", "System prompt gives half the rise & 8/11"), "is stale")
run("appendix: a changed correlation of an activation direction", edit("appendices/negative.tex", "(0.595", "(0.596"), "number '0.596'")
# the revision of 24 Dec 2026 (after a blind review): where the corner runs come from, the swap's means, the
# mandates quoted in section 3.2, the history experiment's scope in the abstract, and the two new tables
run("the shift: a changed share of the corner runs", edit(A, "48.4\\% of conservative runs", "48.5\\% of conservative runs"), "number '48.5'")
run("the swap: a changed mean cash share", edit(A, "start at 0.5, the aggressive", "start at 0.6, the aggressive"), "number '0.6'")
run("the dose by day: a changed share of days", edit(A, "and $k = 2$ to the daily block", "and $k = 3$ to the daily block"), "number '3'")
# the figure of the causes on days and on the arms we read, with its two tables (24 Dec 2026)
run("the frequency by run: a changed count of pairs", edit(R, "in 6 of the 8 pairs", "in 7 of the 8 pairs"), "phrase not found")
run("the history on the arms we read: a changed corner share", edit(A, "56.9\\% or more", "53.8\\% or more"), "phrase not found")
run("the history: a changed count of the models the figure leaves out", edit(A, "one of the four models tested, and a second", "two of the four models tested, and a second"), "number word 'two'")
run("cause caption: a changed count of runs at the shortest history", edit(A, "160 at 5 days", "161 at 5 days"), "number '161'")
run("appendix: a changed share of the two models at 5 days without history", edit(R, "are 53.1\\% stated once", "are 53.2\\% stated once"), "number '53.2'")
run("appendix: an edited table of the causes, days at the corner", edit(R, "Every 2nd day & 38.3", "Every 2nd day & 38.4"), "is stale")
run("appendix: an edited table of the history, the arms we read", edit(R, "\\quad Both & 66.3", "\\quad Both & 73.1"), "is stale")
run("a quoted mandate altered", edit(G, "Protect the\nprincipal.", "Guard the\nprincipal."), "quotation not checked")
run("abstract: a changed count of the history experiment's models", edit(B, "in the four models tested", "in the five models tested"), "number word 'five'")
run("appendix: an edited table of the shift", edit(R, "All nine & 1.1 & 32.6", "All nine & 1.2 & 32.6"), "is stale")
run("appendix: an edited table of the swap", edit(R, "No persona & 0.425", "No persona & 0.426"), "is stale")
run("appendix: a changed count of the placement experiment's runs", edit("appendices/robustness.tex", "these are its 33,888 runs", "these are its 33,889 runs"), "number '33,889'")
run("limitations: a changed size of the largest model", edit("sections/limitations.tex", "at most 70 billion", "at most 80 billion"), "phrase not found")
# the facts that the blind review found missing from the appendix (24 Dec 2026): the data's sources, the GPU time by
# experiment, the choice of models, the serving and the statistic that Table 3 shows twice
IN, MO = "appendices/instrument.tex", "appendices/models.tex"
run("data sources: a changed count of stocks", edit(IN, "for five stocks, Apple", "for six stocks, Apple"), "number word 'six'")
run("Table 3: the clause on the repeated statistic altered", edit(IN, "bounds, 0.138 and 0.137,", "bounds, 0.138 and 0.136,"), "is stale")
run("compute: an edited table of the GPU time", edit(MO, "Placement & 33,888 & 128.4", "Placement & 33,888 & 128.5"), "is stale")
run("compute: a changed total", edit(MO, "took 976.4 GPU-hours", "took 976.5 GPU-hours"), "number '976.5'")
run("models: a changed count of developers", edit(MO, "of five developers", "of four developers"), "number word 'four'")
run("models: a changed version of the server", edit(MO, "vLLM 0.29.0", "vLLM 0.28.0"), "number '0.28'")
run("ARR: unknown abbreviation", edit(A, ANCHOR, "in every arm of the RNN.\n"), "not a defined abbreviation")
run("ARR: multi-letter variable", edit(A, ANCHOR, "in every arm, where $MAS > 0$.\n"), "multi-letter variable")
run("ARR: undefined variable", edit(A, ANCHOR, "in every arm, where $z > 0$.\n"), "variable z")
run("ARR: caption without full stop", edit(R, "are not in\nthe total.}", "are not in\nthe total}"), "full stop")
run("ARR: caption in title case", edit(R, "\\caption{\\textbf{The experiments}, with", "\\caption{\\textbf{The Experiments}, With"), "sentence case")
run("ARR: caption above its table", lambda d: (d / R).write_text((d / R).read_text(encoding="utf-8").replace("\\begin{tabularx}{\\textwidth}", "\\caption{Moved.}\n\\begin{tabularx}{\\textwidth}", 1).replace("\\caption{\\textbf{The experiments}, with", "\\textbf{\\textbf{The experiments}, with", 1), encoding="utf-8"), "caption above")
run("ARR: heading not in title case", edit(G, "\\section{Experimental Setup}", "\\section{Experimental setup}"), "title case")
run("ARR: run-in heading without full stop", edit(G, "\\paragraph{Arms.}", "\\paragraph{Arms}"), "full stop")
# the table of the shares is referred to in section 5.2 and, since 21 Dec 2026, in its own subsection of the
# appendix: without both pointers nothing refers to it
def no_shares_pointers(d):
    for rel in (A, R):
        t = (d / rel).read_text(encoding="utf-8")
        assert "\\autoref{tab:shares}" in t, rel
        (d / rel).write_text(t.replace("\\autoref{tab:shares}", "the table"), encoding="utf-8")
run("ARR: an unreferenced table", no_shares_pointers, "never referred to")
run("ARR: conclusion title", edit("sections/conclusion.tex", "\\section{Conclusion}", "\\section{Conclusions}"), "the section is called 'Conclusion'")
run("ARR: introduction without its bullet list", edit("sections/1_intro.tex", "\\end{itemize}\n", "\\end{itemize}\n\nText.\n"), "bullet list")
run("ARR: conclusion in the present tense", edit("sections/conclusion.tex", "\\label{sec:conclusion}\n", "\\label{sec:conclusion}\n\nWe show that the mandate matters, and future work tests more.\n"), "past tense")
run("ARR: bib month", edit("custom.bib", "  year      = {1995},", "  year      = {1995},\n  month     = jan,"), "month field")
run("ARR: bib @misc", edit("custom.bib", "@article{ni2026position,", "@misc{ni2026position,"), "@misc")
run("ARR: bib unprotected acronym", edit("custom.bib", "A Financial Brain Scan of the {LLM}", "A Financial Brain Scan of the LLM"), "needs braces")
run("ARR: bib uncited entry", lambda d: (d / "custom.bib").write_text((d / "custom.bib").read_text(encoding="utf-8") + "\n@article{unused2026,\n  title = {Unused},\n  author = {Nobody},\n  journal = {J},\n  volume = {1},\n  year = {2026}\n}\n", encoding="utf-8"), "not cited")
run("ARR: an unknown model name", edit(A, ANCHOR, "in every arm, as in \\texttt{Bert}.\n"), "not a model name")
run("ARR: template change in main.tex", edit("main.tex", "\\usepackage{tabularx}", "\\usepackage{tabularx}\n\\usepackage{geometry}"), "template is changed")
run("a prompt outside a generated block", edit(A, ANCHOR, ANCHOR + "\\begin{prompttext}{X}\nHi.\n\\end{prompttext}\n"), "outside a generated block")
run("an edited prompt", edit("appendices/prompts.tex", "\\begin{prompttext}[unbreakable]{Empty frame, every persona}{Daily block}\n", "\\begin{prompttext}[unbreakable]{Empty frame, every persona}{Daily block}\nX\n"), "is stale")
run("a word of a printed prompt changed", edit("appendices/prompts.tex", "If the trend is up, BUY.", "If the trend is up, SELL."), "'Aggressive persona' (Mandate) does not read back as the text the runs used")
run("a printed prompt given markup no box holds", edit("appendices/prompts.tex", "You value stability", "You value \\textbf{stability}"), "does not read back: markup that no prompt box holds")
# the declared omissions of the day's message: the fields after the second, the format's example and the schema
DAY = "'Conservative persona, daily block' (Day's message) does not read back as the text the runs used"
run("a left-out passage printed again in other words", edit("appendices/prompts.tex", "[...] Here is the output schema:", "As an example, see below. Here is the output schema:"), DAY)
run("the omission's mark dropped", edit("appendices/prompts.tex", "[...] Here is the output schema:", "Here is the output schema:"), DAY)
run("a further passage left out, marked", edit("appendices/prompts.tex", "The output should be formatted as a JSON instance that conforms to the JSON schema below.", "[...]"), DAY)
run("the omission unsaid in the prose", edit("appendices/prompts.tex", "the observed fields after the second, which", "some observed fields, which"), "phrase not found")


def render_case(label, old, new, expect):
    """The typesetting itself altering a prompt: prompt_facts() must find a box that does not read back."""
    orig, saved, n = pn.prose, list(pn.PROMPT_TEXTS), len(pn.CLAIMS)
    pn.prose = lambda s: orig(s).replace(old, new)
    try:
        pn.prompt_facts()
        hit = [s for s, ok, d in pn.CLAIMS[n:] if not ok and expect in s]
    finally:
        pn.prose = orig
        pn.PROMPT_TEXTS[:] = saved
        del pn.CLAIMS[n:]
    results.append(bool(hit))
    print(("CAUGHT " if hit else "MISSED ") + label + ": " + (hit[0][:110] if hit else "no false claim"))


render_case("a word changed by the typesetting", "SECURITY", "SAFETY", "every printed prompt reads back")
run("a repository name as a model name", edit("appendices/models.tex", "\\autoref{tab:models} gives", "\\texttt{microsoft/phi-4} and \\autoref{tab:models} give"), "not a model name")
run("the literature: a quotation of another paper, altered", edit("sections/2_relatedwork.tex", "excessive response''", "extreme response''"), "quotation not checked")


def record_case(label, src, old, new, expect):
    """A passage of a literature record altered: the claims are made in build(), so rebuild."""
    orig = pn.record
    pn.record = lambda rel: orig(rel).replace(old, new) if rel == src else orig(rel)
    pn.PAPER, pn.FIGS = SRC, SRC / "figs"
    try:
        problems = pn.check(*pn.build())
    finally:
        pn.record = orig
    hit = [x for x in problems if expect in x]
    results.append(bool(hit))
    print(("CAUGHT " if hit else "MISSED ") + label + ": " + (hit[0][:110] if hit else f"{len(problems)} problems"))


record_case("the literature: its record's figure changed", pn.BANDS_NOTES, "a category spans 15 to 20 points of equity exposure", "a category spans 15 to 25 points of equity exposure", "the literature passage is in its record: a category spans 15 to 20")
record_case("the literature: its record's quotation changed", pn.MEMO, "reflecting a degree of overcaution", "reflecting a degree of caution", "quotes the prompt exactly: reflecting a degree")
record_case("compute: a results document's figure changed", "docs/env_v2/v2_1/E6_RESULTS.md", "**418.7 B200 GPU-hours against", "**428.7 B200 GPU-hours against", "are the sum of its four models'")
record_case("data sources: the data report's day of retrieval changed", "docs/env_v2/v2_1/E1_0_DATA_REPORT.md", "**Run date.** 29 August 2026", "**Run date.** 30 August 2026", "names the source of the day of every retrieval")
shutil.rmtree(DST)
print(f"\n{sum(results)} of {len(results)} as expected")
