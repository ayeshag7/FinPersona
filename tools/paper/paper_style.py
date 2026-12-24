"""The rules of the authors' ARR writing note that a script can check, run by `paper_numbers.py --check`.

The note ("ARR: How to Write a Research Article") asks, among other things, for:
- no "metric", "employ", "previous works" or "open-source";
- ``quotes'' for quotations and \\emph{} for terms;
- no spacing commands, and the template left alone;
- captions in sentence case that end with a full stop, placed below their table or figure;
- one capitalization for all headings;
- every abbreviation and variable defined before use, and no multi-letter variables;
- every table and figure discussed in the text;
- a section called "Conclusion", written in the past tense, which names future work;
- the contributions as a bullet list at the end of the introduction;
- active voice, and no switch of tense within a paragraph;
- "significant" only for a statistical test;
- a bibliography in the ACL form.
`WRITING_RULES.md` lists every rule of the note, including those only a reader can check.

Each check returns problems as strings. A sentence that keeps a passive or a past tense for a stated reason is
listed in PASSIVE_OK or PAST_OK with that reason. Nothing here edits the paper.
"""

import re
from pathlib import Path

# --------------------------------------------------------------------------------------------------- words

WORDS = [
    (r"\bmetrics?\b", "'metric': say 'measure' (a metric satisfies the four axioms; ours do not)"),
    (r"\bemploy(s|ed|ing)?\b", "'employ': say 'use'"),
    (r"\butili[sz](e|es|ed|ing|ation)\b", "'utilize': say 'use'"),
    (r"\b(previous|prior|related|recent|earlier|other|these|those|such|many|several|existing|some|past)\s+works\b",
     "'works': say 'work'"),
    (r"\bopen[- ]?source\b", "'open-source': the models are open-weight"),
    (r"\be\.g\.(?!,)", "'e.g.' without its comma"),
    (r"\bi\.e\.(?!,)", "'i.e.' without its comma"),
    (r"\bour (previous|prior|earlier|own) (work|paper|study|benchmark)", "own work cited in the first person"),
    (r"\bwe (previously|earlier) (showed|found|proposed|introduced)", "own work cited in the first person"),
]

# "Significant" only for a statistical test: the design section defines it once, as significant after the
# correction it names, and the word appears nowhere before that definition.
SIGNIFICANT = re.compile(r"\bsignifican(t|tly|ce)\b", re.I)
SIGNIFICANT_DEFINED_IN = "sections/4_design.tex"
SIGNIFICANT_DEFINITION = r"\emph{significant}"

# --------------------------------------------------------------------------------------------------- format

SPACING = re.compile(r"\\(vspace|vskip|hspace|noindent|medskip|smallskip|bigskip|newpage|clearpage|pagebreak|"
                     r"enlargethispage|linebreak|nolinebreak|baselineskip|linespread|looseness)\b|"
                     r"itemsep|topsep|parsep|partopsep|baselinestretch")
# Alignment changes are a table's business (a column type); in running text they change the template.
ALIGNMENT = re.compile(r"\\(raggedright|raggedleft|RaggedRight|centering)\b")
TEMPLATE = re.compile(r"\\usepackage(\[[^\]]*\])?\{(geometry|titlesec|enumitem|setspace|savetrees|fullpage)\}|"
                      r"\\(setlength|addtolength)\{\\(textheight|textwidth|topmargin|oddsidemargin|evensidemargin|"
                      r"columnsep|parskip|parindent|baselineskip|headsep|footskip|abovecaptionskip|"
                      r"belowcaptionskip|intextsep|textfloatsep|floatsep|dbltextfloatsep)\}|"
                      r"\\linespread|\\baselinestretch|\\vspace|\\enlargethispage|\\renewcommand\{?\\(section|"
                      r"subsection|paragraph)")
FLOAT_ENVS = ("figure", "figure*", "table", "table*")
TABULAR = re.compile(r"\\begin\{(tabular\*?|tabularx|array)\}.*?\\end\{\1\}", re.S)
# A prompt printed verbatim (prompttext, written by paper_numbers.py) is the models' input, not our prose.
VERBATIM = re.compile(r"\\begin\{(verbatim|Verbatim|lstlisting|minted|prompttext)\}.*?\\end\{\1\}", re.S)

# Title case for \section and \subsection: these words stay lower case unless they come first.
MINOR = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "nor", "of", "on", "or", "per", "the", "to", "vs",
         "via", "with", "into", "from"}
# Capitalized words a sentence-case caption or run-in heading may carry after its first word.
PROPER = {"Myers", "Briggs", "Benjamini", "Hochberg", "Big", "Five", "Monte", "Carlo", "Figure", "Table",
          "Appendix", "Section", "Gaussian", "Bayesian", "English", "Markov", "Student", "Wilson", "Holm", "Bonferroni",
          "Hugging", "Face", "vLLM", "Ai2", "Google", "Meta", "OpenAI", "Mistral", "AI", "Microsoft",
          "Kolmogorov--Smirnov", "Kolmogorov", "Smirnov"}

# --------------------------------------------------------------------------------------------------- definitions

# Every abbreviation the paper uses, with the words it stands for. Its first use in the abstract, and again in
# the body, is "words (ABBR)".
ABBREVIATIONS = {
    "LLM": "large language model",
    "GPU": "graphics processing unit",
    "API": "application programming interface",
    "GARCH": "generalized autoregressive conditional heteroskedasticity",
}
# Abbreviations the paper never spells out, each with the ruling: the first-use rule does not apply to them, and
# their words in the text are an error.
NEVER_EXPANDED = {
    "LLM": "the authors' ruling of 15 December 2026: LLM stands unexpanded everywhere, the abstract included",
}
# Upper-case tokens that are names, not abbreviations.
NAMES = {"ISFJ", "INTJ", "ENTJ", "H", "F", "N", "OpenAI", "NVIDIA",
         # the prompt's own names for four observed fields, which the table of fields prints as the prompt does and
         # defines beside each (appendices/instrument.tex, tab:fields; 20 Dec 2026)
         "SMA20", "SMA50", "RSI", "MACD",
         # two names in the paragraph on the data's sources (appendices/instrument.tex, 24 Dec 2026)
         "EDGAR", "IBM"}
# Company names that carry an upper-case token which is not an abbreviation of ours.
NAME_PHRASES = re.compile(r"\bMistral AI\b")
ABBR_TOKEN = re.compile(r"(?<![\w\\])([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*)(?![\w])")

# Every variable of the paper's math, with a phrase that must stand in the sentence of its first use.
VARIABLES = {
    # the notation of section 3.3 (20 Dec 2026): a run's daily cash shares and the persona's band
    "c": "the cash share $c_t$",
    "t": "each day $t$",
    "T": "for $T$ trading days",
    "u": "the persona's band $[\\ell, u]$",
    # the corner share's equation (20 Dec 2026): a set of runs, a run in it, the mandate's extreme, the share
    "N": "$N$ runs",
    "i": "mean cash shares $\\bar{c}_i$",
    "e": "extreme is $e$",
    "s": "$s$ is the share of corner runs",
    "k": "every $k$-th day",
    "M": "the daily block's effect $M$",
    "S": "the effect $S$",
    "R": "the effect $R$",
    # the appendix on price paths and on the half-life (21 Dec 2026): the hidden value, the price, the mispricing
    # and the half-life in days
    "V": "$V_t$ for the hidden value",
    "P": "$P_t$ for the price",
    "x": "$x_t$ for the mispricing",
    "h": "a half-life of $h$ days",
}
MATH = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", re.S)
MATH_NAMES = re.compile(r"\\(mathrm|text|operatorname|textrm|textup)\{[^}]*\}")

# --------------------------------------------------------------------------------------------------- voice, tense

BE = r"(?:is|are|was|were|be|been|being|am|isn't|aren't|wasn't|weren't)"
ADVERBS = (r"(?:\s+(?:not|also|only|then|still|already|never|always|first|again|each|both|all|just|now|thus|"
           r"therefore|largely|mostly|partly|fully|exactly|directly|usually|often|rarely|typically|later|"
           r"so|too|either|neither|rather|instead|further))*")
IRREGULAR = ("shown|given|run|held|made|done|taken|seen|known|written|chosen|drawn|kept|left|found|told|built|sent|"
             "spent|paid|meant|brought|thought|bought|caught|taught|fed|led|lost|won|begun|broken|driven|eaten|"
             "fallen|forgotten|frozen|gotten|hidden|risen|spoken|stolen|torn|worn|thrown|grown|blown|flown|"
             "withdrawn|undertaken|mistaken|forbidden|proven|struck|stuck|hung|dug|spun|shot|split|spread|cut|hit|"
             "hurt|set|put|read|cast|bound|ground|laid|said|sold|understood|withheld|upheld|overseen|rewritten|"
             "rerun|reread|outrun|overrun")
NOT_PARTICIPLES = {"indeed", "need", "seed", "speed", "feed", "bed", "red", "shed", "hundred", "sacred", "naked",
                   "wicked", "rugged", "ragged", "crooked", "exceed", "proceed", "succeed", "embed", "breed", "steed",
                   "weed", "deed", "greed", "creed", "heed", "reed", "freed"}
PASSIVE = re.compile(rf"\b{BE}{ADVERBS}\s+(\w+ed|{IRREGULAR})\b", re.I)

# Past-only forms: a body paragraph in the present tense should not carry them.
PAST = re.compile(r"\b(was|were|had|did|ran|gave|took|showed|fell|rose|went|came|became|began|chose|drew|grew|"
                  r"knew|saw|stood|wrote|spoke|broke|drove|ate|flew|swore|tore|wore|sank|forgot|froze|hid|rode|"
                  r"stole|threw|woke)\b", re.I)
# In the conclusion, "we" with a present-tense verb.
WE_PRESENT = re.compile(r"\b[Ww]e\s+(?:(?:also|then|further|thus|therefore|first|next|finally|only|not|now)\s+)*"
                        r"(show|find|test|measure|run|use|propose|study|give|report|isolate|remove|argue|present|"
                        r"introduce|release|ask|compare|state|separate|add|observe|demonstrate|identify|offer|"
                        r"conclude|establish|provide|describe|examine|analyze|evaluate|trace|replicate|confirm)\b")

# Sentences that keep a passive or a past tense, each with its reason: (file, words of the sentence, reason).
PASSIVE_OK = [
]
PAST_OK = [
    ("sections/1_intro.tex", "losses they did not accept",
     "the investor's consent comes before the agent's act, so the relative clauses are in the past: 'losses they "
     "did not accept, and less forgoes returns they wanted' (the authors' introduction of 15 December 2026)"),
]

# Body files (present tense) and the conclusion (past tense).
BODY = ["sections/1_intro.tex", "sections/2_relatedwork.tex", "sections/3_instrument.tex", "sections/4_design.tex",
        "sections/5a_overshoot.tex", "sections/5b_measurement.tex", "sections/limitations.tex",
        "sections/ethics.tex"]
CONCLUSION = "sections/conclusion.tex"
CONCLUSION_TITLE = "Conclusion"
INTRO = "sections/1_intro.tex"

MACROS = {r"\OvershootTitle": "Mandate Overshoot", r"\Overshoot": "Mandate overshoot",
          r"\overshoot": "mandate overshoot"}


# --------------------------------------------------------------------------------------------------- helpers


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.split("\n"))


def braced(text: str, i: int):
    """The content of the brace group that opens at text[i] == '{', and the index after it."""
    assert text[i] == "{", text[i:i + 20]
    depth, j = 0, i
    while j < len(text):
        c = text[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:j], j + 1
        j += 1
    raise ValueError(f"unbalanced braces after: {text[i:i + 60]}")


def commands(text: str, name: str):
    """Every \\name{...} (and \\name*{...}) with its argument and position."""
    out = []
    for m in re.finditer(r"\\" + re.escape(name) + r"\*?(?:\[[^\]]*\])?(?=\{)", text):
        arg, end = braced(text, m.end())
        out.append((arg, m.start(), end))
    return out


def expand(text: str) -> str:
    for k in sorted(MACROS, key=len, reverse=True):
        text = re.sub(re.escape(k) + r"(?![A-Za-z])", lambda _m, v=MACROS[k]: v, text)
    return text


def mask(text: str) -> str:
    """Names, citations, references, quotations and math replaced by neutral tokens, for word-level rules."""
    text = re.sub(r"\\(texttt|repo|textsc|label|autoref|ref|eqref|cite[pt]?|citeauthor|citeyear|input|"
                  r"includegraphics|url|href)\*?(\[[^\]]*\])?\{[^{}]*\}", "Xname", text)
    text = re.sub(r"``.*?''", "Xquote", text, flags=re.S)
    text = MATH.sub("Xmath", text)
    return text


def plain(text: str) -> str:
    """LaTeX markup removed from a short argument such as a caption or a heading."""
    text = expand(text)
    text = re.sub(r"\\(emph|textbf|textit|mbox)\{([^{}]*)\}", r"\2", text)
    text = re.sub(r"\\(texttt|repo|textsc)\{[^{}]*\}", "Xname", text)
    text = re.sub(r"\\(autoref|ref|cite[pt]?)\{[^{}]*\}", "Xref", text)
    text = MATH.sub("Xmath", text)
    text = re.sub(r"~", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", "", text)
    text = re.sub(r"[{}]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def sentences(text: str):
    """Sentences of flattened prose (abbreviations with a full stop do not end one)."""
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.?!])(?:''|\))?\s+(?=[A-Z\\`(])", text)
    out, buf = [], ""
    for p in parts:
        buf = f"{buf} {p}".strip() if buf else p
        if re.search(r"\b(e\.g|i\.e|et al|vs|cf)\.$", buf):
            continue
        out.append(buf)
        buf = ""
    if buf:
        out.append(buf)
    return out


def prose_of(raw: str) -> str:
    """A file's running text: comments, generated blocks, tabulars and verbatim removed; captions kept."""
    text = strip_comments(raw)
    captions = " ".join(c for c, _, _ in commands(text, "caption"))
    text = re.sub(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", " ", text, flags=re.S)
    text = VERBATIM.sub(" ", text)
    text = re.sub(r"\\(section|subsection|paragraph)\*?\{[^{}]*\}", " ", text)
    text = re.sub(r"\\(begin|end)\{[^}]*\}", " ", text)
    text = re.sub(r"\\item\b", " ", text)
    return expand(text + " " + captions)


def listed(pairs, rel, sentence):
    return any(f == rel and words in sentence for f, words, _ in pairs)


# --------------------------------------------------------------------------------------------------- checks


def check_words(rel, text, problems):
    m_text = mask(expand(VERBATIM.sub(" ", strip_comments(text))))
    for pat, what in WORDS:
        for m in re.finditer(pat, m_text, flags=re.I):
            problems.append(f"{rel}: {what}: ...{m_text[max(0, m.start() - 40):m.end() + 30]!r}...")


def check_format(rel, raw, problems):
    text = strip_comments(raw)
    no_verb = VERBATIM.sub(" ", text)
    if '"' in no_verb:
        for m in re.finditer('"', no_verb):
            problems.append(f"{rel}: a straight double quote; write ``...'': ...{no_verb[max(0, m.start() - 30):m.end() + 30]!r}...")
    for m in re.finditer("[\u201c\u201d\u2018\u2019]", no_verb):
        problems.append(f"{rel}: a typographic quote mark; write ``...'' or an apostrophe: "
                        f"...{no_verb[max(0, m.start() - 30):m.end() + 30]!r}...")
    for m in SPACING.finditer(no_verb):
        problems.append(f"{rel}: a spacing or layout command ({m.group(0)}); the template's spacing stays as it is")
    # \\ only inside tabulars
    outside = TABULAR.sub(" ", no_verb)
    for m in re.finditer(r"\\\\", outside):
        problems.append(f"{rel}: a forced line break outside a table: ...{outside[max(0, m.start() - 40):m.end() + 10]!r}...")
    # font size and alignment commands belong inside floats only
    out_floats = re.sub(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", " ", no_verb, flags=re.S)
    for m in re.finditer(r"\\(tiny|scriptsize|footnotesize|small|large|Large|setlength)\b", out_floats):
        problems.append(f"{rel}: \\{m.group(1)} outside a table or figure")
    for m in ALIGNMENT.finditer(out_floats):
        problems.append(f"{rel}: \\{m.group(1)} in running text; the template's justification stays as it is")


def check_floats(rel, raw, problems, labels_in_floats):
    text = strip_comments(raw)
    for m in re.finditer(r"\\begin\{(figure\*?|table\*?)\}(.*?)\\end\{\1\}", text, flags=re.S):
        body = m.group(2)
        caps = commands(body, "caption")
        if len(caps) != 1:
            problems.append(f"{rel}: a {m.group(1)} with {len(caps)} captions")
            continue
        cap, start, _ = caps[0]
        content = [x.start() for x in re.finditer(r"\\includegraphics|\\end\{tabular", body)]
        if not content or start < max(content):
            problems.append(f"{rel}: a caption above its {m.group(1)}; ACL puts captions below")
        p = plain(cap)
        if not p.endswith("."):
            problems.append(f"{rel}: a caption that does not end with a full stop: ...{p[-60:]!r}")
        if not p[:1].isupper():
            problems.append(f"{rel}: a caption that does not start with a capital: {p[:60]!r}")
        for s in sentences(p):
            words = re.findall(r"[A-Za-z][\w'-]*", s)
            for w in words[1:]:
                if w[0].isupper() and w not in PROPER and not w.startswith("Xname") and not w.startswith("Xref") \
                        and not w.startswith("Xmath") and w not in NAMES and w.rstrip("s") not in ABBREVIATIONS:
                    problems.append(f"{rel}: a caption not in sentence case ({w!r}): {s[:80]!r}")
        for lab in re.findall(r"\\label\{([^}]+)\}", body):
            labels_in_floats[lab] = (rel, m.start(), m.end())


def check_headings(rel, raw, problems):
    text = strip_comments(raw)
    for name in ("section", "subsection", "subsubsection"):
        for arg, _, _ in commands(text, name):
            title = plain(arg)
            words = title.split()
            for i, w in enumerate(words):
                core = re.sub(r"^[^\w]+|[^\w]+$", "", w)
                if not core:
                    continue
                last = i == len(words) - 1
                if i == 0 or last or core.lower() not in MINOR:
                    for part in core.split("-"):
                        if part and part[0].islower():
                            problems.append(f"{rel}: heading not in title case ({core!r}): {title!r}")
                            break
                elif core[0].isupper():
                    problems.append(f"{rel}: heading not in title case ({core!r} is lower case in title case): "
                                    f"{title!r}")
    for arg, _, _ in commands(text, "paragraph"):
        title = plain(arg)
        if not title.endswith("."):
            problems.append(f"{rel}: run-in heading without its full stop: {title!r}")
        words = re.findall(r"[A-Za-z][\w'-]*", title)
        if words and not words[0][0].isupper():
            problems.append(f"{rel}: run-in heading not in sentence case: {title!r}")
        for w in words[1:]:
            if w[0].isupper() and w not in PROPER and not w.startswith("X") and w not in NAMES:
                problems.append(f"{rel}: run-in heading not in sentence case ({w!r}): {title!r}")


def check_significant(order, texts, problems):
    seen_definition = False
    for rel in order:
        if rel not in texts:
            continue
        flat = mask(expand(strip_comments(texts[rel])))
        if rel == SIGNIFICANT_DEFINED_IN:
            if SIGNIFICANT_DEFINITION not in strip_comments(texts[rel]):
                problems.append(f"{rel}: the design section must define {SIGNIFICANT_DEFINITION} once, with its test")
            else:
                seen_definition = True
                continue
        for m in SIGNIFICANT.finditer(flat):
            if not seen_definition:
                problems.append(f"{rel}: '{m.group(0)}' before the design section defines it with its test: "
                                f"...{flat[max(0, m.start() - 50):m.end() + 30]!r}...")


def check_abbreviations(scopes, texts, problems):
    """scopes: lists of files read in order; each scope defines its abbreviations afresh (the abstract alone)."""
    for scope in scopes:
        seen = set()
        for rel in scope:
            if rel not in texts:
                continue
            t = re.sub(r"\s+", " ", mask(expand(VERBATIM.sub(" ", strip_comments(texts[rel])))))
            t = NAME_PHRASES.sub("Xname", t)
            for m in ABBR_TOKEN.finditer(t):
                tok = m.group(1)
                if tok.startswith("X") and tok[1:] in ("name", "quote", "math", "ref"):
                    continue
                base = tok[:-1] if tok.endswith("s") and tok[:-1] in ABBREVIATIONS else tok
                if base in NAMES or re.fullmatch(r"[A-Z][a-z]+[A-Z][a-z]+\w*", base):
                    continue    # names such as FinMem are set in \textsc; a capitalized compound is a name
                if base not in ABBREVIATIONS:
                    problems.append(f"{rel}: '{tok}' is not a defined abbreviation (add it to ABBREVIATIONS with "
                                    f"its words, or spell it out): ...{t[max(0, m.start() - 40):m.end() + 20]!r}...")
                    continue
                if base in seen or base in NEVER_EXPANDED:
                    continue
                seen.add(base)
                words = ABBREVIATIONS[base]
                before = t[max(0, m.start() - len(words) - 4):m.start()].lower()
                if not (before.endswith("(") and (words in before or words + "s" in before)):
                    problems.append(f"{rel}: first use of {base} is not '{words} ({base})': "
                                    f"...{t[max(0, m.start() - 50):m.end() + 20]!r}...")


def check_never_expanded(texts, problems):
    """An abbreviation of NEVER_EXPANDED stands alone: its words do not appear in the paper's text."""
    for rel, text in texts.items():
        t = re.sub(r"\s+", " ", expand(VERBATIM.sub(" ", strip_comments(text)))).lower()
        for abbr, ruling in NEVER_EXPANDED.items():
            if ABBREVIATIONS[abbr] in t:
                problems.append(f"{rel}: '{ABBREVIATIONS[abbr]}' is spelled out; the paper writes {abbr} "
                                f"({ruling})")


def check_variables(order, texts, problems):
    seen = set()
    for rel in order:
        if rel not in texts:
            continue
        text = expand(VERBATIM.sub(" ", strip_comments(texts[rel])))
        flat = re.sub(r"\s+", " ", text)
        sents = sentences(re.sub(r"\\begin\{(tabular\*?|tabularx)\}(\{[^}]*\})*", " ", flat))
        for m in MATH.finditer(flat):
            body = MATH_NAMES.sub(" ", m.group(1))
            body = re.sub(r"\\[a-zA-Z]+", " ", body)
            for run in re.findall(r"[A-Za-z]{2,}", body):
                problems.append(f"{rel}: a multi-letter variable '{run}' in ${m.group(1)}$; use one letter, or "
                                f"\\mathrm{{}} for a name")
            for v in sorted(set(re.findall(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])", body))):
                if v not in VARIABLES:
                    problems.append(f"{rel}: the variable {v} in ${m.group(1)}$ is not listed in VARIABLES "
                                    f"with its definition")
                    continue
                if v in seen:
                    continue
                seen.add(v)
                where = next((s for s in sents if m.group(0) in s), "")
                if VARIABLES[v] not in where:
                    problems.append(f"{rel}: the first use of ${v}$ is not where it is defined "
                                    f"('{VARIABLES[v]}'): {where[:100]!r}")


def check_references(texts, main_files, labels_in_floats, problems):
    for lab, (rel, a, b) in labels_in_floats.items():
        refs = []
        for f, raw in texts.items():
            t = strip_comments(raw)
            for m in re.finditer(r"\\(?:auto|eq)?ref\{" + re.escape(lab) + r"\}", t):
                if f == rel and a <= m.start() <= b:
                    continue
                refs.append(f)
        if not refs:
            problems.append(f"{lab} ({rel}) is never referred to in the text; discuss what it shows")
        elif rel in main_files and not any(f in main_files for f in refs):
            problems.append(f"{lab} ({rel}) is referred to only from the appendix")


def check_voice_and_tense(texts, problems):
    for rel, raw in texts.items():
        prose = mask(prose_of(raw))
        for s in sentences(prose):
            for m in PASSIVE.finditer(s):
                part = m.group(1).lower()
                if part in NOT_PARTICIPLES:
                    continue
                if not listed(PASSIVE_OK, rel, s):
                    problems.append(f"{rel}: passive voice ('{m.group(0)}'): {s[:110]!r}")
                break
            if rel in BODY:
                for m in PAST.finditer(s):
                    if not listed(PAST_OK, rel, s):
                        problems.append(f"{rel}: past tense in a present-tense section ('{m.group(0)}'): "
                                        f"{s[:110]!r}")
                    break
            if rel == CONCLUSION:
                for m in WE_PRESENT.finditer(s):
                    problems.append(f"{rel}: the conclusion is in the past tense ('{m.group(0)}'): {s[:110]!r}")
                    break


def has_prose(raw: str) -> bool:
    t = strip_comments(raw)
    t = re.sub(r"\\(section|subsection)\*?\{[^{}]*\}|\\label\{[^}]*\}", " ", t)
    return bool(t.strip())


def check_structure(texts, main_tex, problems):
    if CONCLUSION in texts:
        titles = [plain(a) for a, _, _ in commands(strip_comments(texts[CONCLUSION]), "section")]
        if titles != [CONCLUSION_TITLE]:
            problems.append(f"{CONCLUSION}: the section is called '{CONCLUSION_TITLE}', got {titles}")
        elif has_prose(texts[CONCLUSION]) and not re.search(r"\bfuture\b", strip_comments(texts[CONCLUSION]), re.I):
            problems.append(f"{CONCLUSION}: the conclusion names future work")
    if INTRO in texts and has_prose(texts[INTRO]):
        t = strip_comments(texts[INTRO]).rstrip()
        if not t.endswith(r"\end{itemize}"):
            problems.append(f"{INTRO}: the introduction ends with the contributions as a bullet list")
    order = [m.group(1) for m in re.finditer(r"\\input\{([^}]+)\}|\\(bibliography)\{", strip_comments(main_tex))]
    want = ["sections/conclusion", "sections/limitations", "sections/ethics"]
    pos = [order.index(w) if w in order else -1 for w in want]
    if -1 in pos or pos != sorted(pos):
        problems.append("main.tex: the conclusion, then Limitations, then the Ethics Statement")
    for m in TEMPLATE.finditer(strip_comments(main_tex)):
        problems.append(f"main.tex: the template is changed ({m.group(0)})")


def check_models(texts, names, problems):
    for rel, raw in texts.items():
        for arg, _, _ in commands(strip_comments(raw), "texttt"):
            if arg not in names:
                problems.append(f"{rel}: \\texttt{{{arg}}} is not a model name as its developer writes it "
                                f"(known: {sorted(names)})")


# --------------------------------------------------------------------------------------------------- bibliography


def bib_entries(bib: str):
    out = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", bib):
        start = m.end() - 1
        # the entry runs from its opening brace
        brace = bib.index("{", m.start())
        body, _ = braced(bib, brace)
        fields = {}
        i = body.index(",") + 1
        while i < len(body):
            f = re.match(r"\s*(\w+)\s*=\s*", body[i:])
            if not f:
                break
            i += f.end()
            if body[i] == "{":
                val, i = braced(body, i)
            elif body[i] == '"':
                j = body.index('"', i + 1)
                val, i = body[i + 1:j], j + 1
            else:
                v = re.match(r"[^,\s]+", body[i:])
                val, i = v.group(0), i + v.end()
            fields[f.group(1).lower()] = val
            c = re.match(r"\s*,?", body[i:])
            i += c.end()
        out.append((m.group(1).lower(), m.group(2), fields))
    return out


def unprotected(title: str):
    """Words of a title with capitals the style would lower, outside braces."""
    depth, buf, words = 0, [], []
    for c in title:
        if c == "{":
            depth += 1
            buf.append(" ")
            continue
        if c == "}":
            depth -= 1
            buf.append(" ")
            continue
        buf.append(c if depth == 0 else " ")
    for w in re.findall(r"[\w-]+", "".join(buf)):
        for part in w.split("-"):
            if re.search(r"[A-Z].*[A-Z]", part) or re.match(r"[a-z]+[A-Z]", part):
                words.append(part)
    return words


# Entries at a 2026 meeting whose city no record gives. The ACL form asks for the conference's location; each
# of these is to get its address from the proceedings before submission, and stays listed until it does, so the
# gap is visible rather than silent. The final report lists them.
ADDRESS_TO_ADD = {
    "kocielnik2026rethinking": "NeurIPS 2026",
    "chen2026persona": "NeurIPS 2026",
}
# Journals that publish without volumes.
NO_VOLUME = {"Transactions on Machine Learning Research"}


def check_bib(bib: str, cited: set, problems):
    entries = bib_entries(bib)
    keys = [k for _, k, _ in entries]
    for k in sorted(set(ADDRESS_TO_ADD) - set(keys)):
        problems.append(f"paper_style.ADDRESS_TO_ADD lists {k}, which custom.bib does not hold")
    for t, k, f in entries:
        where = f"custom.bib: {k}"
        if k in ADDRESS_TO_ADD and "address" in f:
            problems.append(f"{where}: has its address now; remove it from paper_style.ADDRESS_TO_ADD")
        if t == "unpublished" and "note" not in f:
            problems.append(f"{where}: @unpublished needs a note saying where the work appeared")
        on_arxiv = any("arxiv" in f.get(x, "").lower() for x in ("journal", "eprint", "archiveprefix", "volume",
                                                                    "url", "note", "howpublished"))
        if t == "misc" and (on_arxiv or "url" not in f or "accessed" not in f.get("note", "").lower()):
            problems.append(f"{where}: @misc; an arXiv paper is @article (journal ArXiv preprint), and a document on "
                            f"the web gives its url and, in a note, the day it was read (Accessed ...)")
        if "month" in f:
            problems.append(f"{where}: a month field; ACL references carry none")
        for need in ("title", "author", "year"):
            if need not in f:
                problems.append(f"{where}: no {need}")
        arxiv = any("arxiv" in f.get(x, "").lower() for x in ("journal", "eprint", "archiveprefix", "volume", "url",
                                                               "note"))
        if arxiv:
            if t != "article" or f.get("journal") != "ArXiv preprint" or \
                    not re.fullmatch(r"arXiv:\d{4}\.\d{4,5}", f.get("volume", "")):
                problems.append(f"{where}: an arXiv paper is @article with journal={{ArXiv preprint}} and "
                                f"volume={{arXiv:NNNN.NNNNN}}")
        if t == "inproceedings":
            bt = f.get("booktitle", "")
            if not (bt.startswith("Proceedings of") or bt.startswith("Findings of")):
                problems.append(f"{where}: booktitle is 'Proceedings of ...' or 'Findings of ...', got {bt[:50]!r}")
            for need in ("series", "address"):
                if need not in f and not (need == "address" and k in ADDRESS_TO_ADD):
                    problems.append(f"{where}: no {need} (the conference's short name; where it took place)")
        if t == "article" and not arxiv:
            for need in ("journal", "volume"):
                if need not in f and not (need == "volume" and f.get("journal") in NO_VOLUME):
                    problems.append(f"{where}: no {need}")
        if "title" in f:
            for w in unprotected(f["title"]):
                problems.append(f"{where}: '{w}' in the title needs braces to keep its capitals")
    for k in sorted(set(keys) - cited):
        problems.append(f"custom.bib: {k} is not cited; the file holds only the works the paper cites")
    dup = {k for k in keys if keys.count(k) > 1}
    for k in sorted(dup):
        problems.append(f"custom.bib: {k} is defined twice")


# --------------------------------------------------------------------------------------------------- entry


def problems(paper: Path, order, main_files, abstract, model_names):
    """All style problems of the files in reading order (abstract, main text, appendix)."""
    out = []
    texts = {rel: (paper / rel).read_text(encoding="utf-8") for rel in order if (paper / rel).exists()}
    labels_in_floats = {}
    for rel, raw in texts.items():
        check_words(rel, raw, out)
        check_format(rel, raw, out)
        check_floats(rel, raw, out, labels_in_floats)
        check_headings(rel, raw, out)
    check_significant(order, texts, out)
    body = [r for r in order if r != abstract]
    check_abbreviations([[abstract], body], texts, out)
    check_never_expanded(texts, out)
    check_variables(order, texts, out)
    check_references(texts, main_files, labels_in_floats, out)
    check_voice_and_tense(texts, out)
    main_tex = (paper / "main.tex").read_text(encoding="utf-8")
    check_structure(texts, main_tex, out)
    check_models(texts, set(model_names), out)
    cited = set()
    for raw in texts.values():
        for group in re.findall(r"\\cite[pt]?\*?(?:\[[^\]]*\])?\{([^}]+)\}", strip_comments(raw)):
            cited |= {k.strip() for k in group.split(",")}
    check_bib((paper / "custom.bib").read_text(encoding="utf-8"), cited, out)
    return out
