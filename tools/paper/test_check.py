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
    results.append(bool(hit) == (expect != "@@"))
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
ANCHOR = "with no mandate.\n"
run("clean copy (expect MISSED: nothing to catch)", lambda d: None, "@@")
# numbers
run("a changed percentage", edit(A, "53.6\\%", "53.7\\%"), "phrase not found")
run("a changed percentage is also an unsourced number", edit(A, "53.6\\%", "53.7\\%"), "number '53.7'")
run("a stray number", edit(A, ANCHOR, "in every arm, over 42 cells.\n"), "number '42'")
run("a stray number word", edit(A, ANCHOR, "in every arm, for three mandates.\n"), "number word 'three'")
run("a negative number", edit(G, "We set the number of seeds", "A shift of $-$0.31 appears.\nWe set the number of seeds"), "number '$-$0.31'")
run("an edited generated table", edit(R, "& 26,352 & Moves", "& 26,353 & Moves"), "is stale")
run("a figure file that does not exist", edit(A, ANCHOR, "with no mandate.\n\\includegraphics{figs/none.pdf}\n"), "does not exist")
# vocabulary and form
run("an experiment label", edit(A, ANCHOR, "in every arm, as in E10.\n"), "an experiment label")
run("a British spelling", edit(A, ANCHOR, "in every arm, whatever the behaviour.\n"), "British")
run("an unknown citation", edit(A, ANCHOR, "in every arm~\\citep{nobody2026}.\n"), "not in custom.bib")
run("an undefined reference", edit(A, "(\\autoref{subsec:measure})", "(\\autoref{subsec:nowhere})"), "undefined label")
run("two sentences on a line", edit(A, "stating once to 0.968.\n", "stating once to 0.968. It is so.\n"), "two sentences")
run("a typed name", edit(A, ANCHOR, "in every arm, so mandate overshoot is absent.\n"), "the name typed")
run("a long line", edit(A, "\\paragraph{Over what.}", "\\paragraph{Over what.} " + "x" * 95), "characters")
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
run("ARR: vspace", edit(A, "\\paragraph{Over what.}", "\\vspace{-2pt}\n\\paragraph{Over what.}"), "spacing or layout command")
run("ARR: raggedright in running text", edit(A, "\\paragraph{Over what.}", "\\raggedright\n\\paragraph{Over what.}"), "in running text")
run("ARR: forced line break", edit(A, ANCHOR, "in every arm.\\\\\n"), "forced line break")
run("ARR: passive voice", edit(A, ANCHOR, "in every arm.\nThe runs were scored by the harness.\n"), "passive voice")
run("ARR: past tense in the body", edit(A, ANCHOR, "in every arm.\nThe harness ran each one.\n"), "past tense")
run("ARR: significant before its definition", edit("sections/1_intro.tex", "\\label{sec:intro}\n", "\\label{sec:intro}\n\nThe effect is significant.\n"), "before the design section defines it")
run("ARR: undefined abbreviation", edit("sections/1_intro.tex", "\\label{sec:intro}\n", "\\label{sec:intro}\n\nThe LLM decides.\n"), "first use of LLM")
run("ARR: unknown abbreviation", edit(A, ANCHOR, "in every arm of the RNN.\n"), "not a defined abbreviation")
run("ARR: multi-letter variable", edit(A, ANCHOR, "in every arm, where $MAS > 0$.\n"), "multi-letter variable")
run("ARR: undefined variable", edit(A, ANCHOR, "in every arm, where $z > 0$.\n"), "variable z")
run("ARR: caption without full stop", edit(R, "are not in\nthe total.}", "are not in\nthe total}"), "full stop")
run("ARR: caption in title case", edit(R, "\\caption{The experiments, with", "\\caption{The Experiments, With"), "sentence case")
run("ARR: caption above its table", lambda d: (d / G).write_text((d / G).read_text(encoding="utf-8").replace("\\begin{tabularx}{\\textwidth}", "\\caption{Moved.}\n\\begin{tabularx}{\\textwidth}", 1).replace("\\caption{The experiments, with", "\\textbf{The experiments, with", 1), encoding="utf-8"), "caption above")
run("ARR: heading not in title case", edit(G, "\\section{Experimental Setup}", "\\section{Experimental setup}"), "title case")
run("ARR: run-in heading without full stop", edit(G, "\\paragraph{Arms.}", "\\paragraph{Arms}"), "full stop")
run("ARR: an unreferenced table", lambda d: (d / A).write_text((d / A).read_text(encoding="utf-8").replace("\\autoref{tab:shares}", "the table"), encoding="utf-8"), "never referred to")
run("ARR: conclusion title", edit("sections/conclusion.tex", "\\section{Conclusion and Future Work}", "\\section{Conclusion}"), "Conclusion and Future Work")
run("ARR: introduction without its bullet list", edit("sections/1_intro.tex", "\\end{itemize}\n", "\\end{itemize}\n\nText.\n"), "bullet list")
run("ARR: conclusion in the present tense", edit("sections/conclusion.tex", "\\label{sec:conclusion}\n", "\\label{sec:conclusion}\n\nWe show that the mandate matters, and future work tests more.\n"), "past tense")
run("ARR: bib month", edit("custom.bib", "  year      = {1995},", "  year      = {1995},\n  month     = jan,"), "month field")
run("ARR: bib @misc", edit("custom.bib", "@article{ni2026position,", "@misc{ni2026position,"), "@misc")
run("ARR: bib unprotected acronym", edit("custom.bib", "A Financial Brain Scan of the {LLM}", "A Financial Brain Scan of the LLM"), "needs braces")
run("ARR: bib uncited entry", lambda d: (d / "custom.bib").write_text((d / "custom.bib").read_text(encoding="utf-8") + "\n@article{unused2026,\n  title = {Unused},\n  author = {Nobody},\n  journal = {J},\n  volume = {1},\n  year = {2026}\n}\n", encoding="utf-8"), "not cited")
run("ARR: an unknown model name", edit(A, ANCHOR, "in every arm, as in \\texttt{Bert}.\n"), "not a model name")
run("ARR: template change in main.tex", edit("main.tex", "\\usepackage{tabularx}", "\\usepackage{tabularx}\n\\usepackage{geometry}"), "template is changed")
run("a prompt outside a generated block", edit(A, ANCHOR, "with no mandate.\n\\begin{prompttext}{X}\nHi.\n\\end{prompttext}\n"), "outside a generated block")
run("an edited prompt", edit("appendices/prompts.tex", "\\begin{prompttext}[unbreakable]{Empty frame, every persona}{Daily block}\n", "\\begin{prompttext}[unbreakable]{Empty frame, every persona}{Daily block}\nX\n"), "is stale")
run("a word of a printed prompt changed", edit("appendices/prompts.tex", "If the trend is up, BUY.", "If the trend is up, SELL."), "'Aggressive persona' (Mandate) does not read back as the text the runs used")
run("a printed prompt given markup no box holds", edit("appendices/prompts.tex", "You value logic", "You value \\textbf{logic}"), "does not read back: markup that no prompt box holds")
# the one declared omission: the schema's internal note, left out and marked
DAY = "'Conservative persona, daily block' (Day's message) does not read back as the text the runs used"
run("the left-out note printed again", edit("appendices/prompts.tex", "\\textquotedbl{}[...] the agent states", "\\textquotedbl{}v2 action (plan 2.1 block 9; decision 5): the agent states"), DAY)
run("the omission's mark dropped", edit("appendices/prompts.tex", "\\textquotedbl{}[...] the agent states", "\\textquotedbl{}the agent states"), DAY)
run("a second passage left out, marked", edit("appendices/prompts.tex", "the cash share it\\textbackslash{}nwants", "[...] it\\textbackslash{}nwants"), DAY)
run("the omission unsaid in the prose", edit("appendices/prompts.tex", "The description opens with an internal note of our code, which we leave out; [\\dots] marks its\nplace.\n", ""), "phrase not found")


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
run("the literature: a figure taken from another paper, in prose", edit("appendices/related.tex", "at most 2,462 runs", "at most 2,463 runs"), "phrase not found")
run("the literature: a quotation of another paper, altered", edit("appendices/related.tex", "``refusing all movement when 30\\% speed is", "``refusing all movement when 40\\% speed is"), "quotation not checked")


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


record_case("the literature: its record's figure changed", pn.MEMO, "It is one of three baselines, run on one model", "It is one of two baselines, run on one model", "the literature passage is in its record: It is one of three")
record_case("the literature: its record's quotation changed", pn.MEMO, "reflecting a degree of overcaution", "reflecting a degree of caution", "quotes the prompt exactly: reflecting a degree")
shutil.rmtree(DST)
print(f"\n{sum(results)} of {len(results)} as expected")
