"""Compile the paper outside the repository and report what the ARR writing note says to look at.

    python tools/paper/paper_build.py [--out DIR]

Copies overleaf_source_10122026/ to DIR (default: <system temp>/paper_build) and compiles it as Overleaf does: latexmk
driving pdfLaTeX (and BibTeX), repeating the passes until the auxiliary files stop changing. The review line
numbers need that: lineno puts each number in the margin of the column the previous pass recorded for its line,
so a fixed count of passes can end with numbers printed over the text. latexmk needs Perl; one on PATH is used,
else Git's. It reports:
  - LaTeX errors, and the warnings the note says not to ignore: undefined references and citations, labels
    defined twice, overfull and badly underfull lines, float problems, font substitutions, BibTeX's warnings;
  - the pages: where each section starts and how much of a page it takes, and where the conclusion ends against
    the eight-page limit (Limitations, the Ethics Statement, the references and the appendix are not counted);
  - lines of a paragraph left alone at the top or the bottom of a column, which the note asks to remove by
    rewording in the final pass;
  - review line numbers printed inside the text area rather than in a margin;
  - the bibliography: the arXiv-only entries, against the record of the check for a published version
    (docs/reviews/bibcheck_dec2026/arxiv_versions.json), and the share of cited works from this year or the last.
It exits with 1 on an error, an undefined reference or citation, an overfull line, a line number inside the text,
a run that latexmk ended before its files were stable, or more than eight pages.
Nothing in the repository is written.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import fitz  # PyMuPDF

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_style  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "overleaf_source_10122026"
MIKTEX = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/MiKTeX/miktex/bin/x64"
LIMIT = 8
BODY_SIZE = (10.5, 11.5)      # the ACL body text is 11 pt
OVERFULL_PT = 0.5


def tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    cand = MIKTEX / f"{name}.exe"
    if cand.exists():
        return str(cand)
    raise SystemExit(f"{name} not found on PATH or in {MIKTEX}")


def perl_env() -> dict:
    """The environment for latexmk, which MiKTeX runs with the first perl on PATH: Git's is added if none is."""
    env = dict(os.environ)
    if shutil.which("perl"):
        return env
    git = shutil.which("git")
    cands = [Path(git).resolve().parents[1] / "usr/bin"] if git else []
    cands.append(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git/usr/bin")
    for d in cands:
        if (d / "perl.exe").exists():
            env["PATH"] = str(d) + os.pathsep + env.get("PATH", "")
            return env
    raise SystemExit("latexmk needs Perl, and none was found on PATH or with Git; install one, or run from Git Bash")


def compile_paper(out: Path) -> tuple[Path, list[str], list[str]]:
    """Compile with Overleaf's command (its CLSI LatexRunner: latexmk -cd -jobname=output -auxdir=... -outdir=...
    -synctex=1 -interaction=batchmode -f -pdf), less the options that only rename or move the output files.
    Returns the PDF, a note on the passes, and latexmk's complaints."""
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(PAPER, out, ignore=shutil.ignore_patterns("*.aux", "*.log", "*.bbl", "*.blg", "*.out", "*.fls",
                                                              "*.fdb_latexmk", "*.synctex.gz"))
    cmd = [tool("latexmk"), "-pdf", "-interaction=batchmode", "-f", "-synctex=1", "main.tex"]
    r = subprocess.run(cmd, cwd=out, env=perl_env(), capture_output=True, text=True, errors="replace", timeout=1800)
    said = r.stdout + "\n" + r.stderr
    runs = {rule: len(re.findall(rf"Run number \d+ of rule '{rule}", said)) for rule in ("pdflatex", "bibtex")}
    notes = [f"latexmk ran pdflatex {runs['pdflatex']} times and bibtex {runs['bibtex']} times"]
    unsettled = re.compile(r"Maximum runs|not getting stable|did not succeed")
    complaints = [ln.strip() for ln in said.splitlines() if unsettled.search(ln)]
    if not (out / "main.pdf").exists():
        complaints += [ln.strip() for ln in said.splitlines()[-15:] if ln.strip()]
    return out / "main.pdf", notes, complaints


# --------------------------------------------------------------------------------------------------- the log


def unwrap(log: str, width: int = 79) -> str:
    """TeX breaks log lines at 79 characters; join each full-width line to the one after it."""
    out, buf = [], ""
    for line in log.split("\n"):
        buf += line
        if len(line) != width:
            out.append(buf)
            buf = ""
    return "\n".join(out + ([buf] if buf else []))


def file_at(log: str, pos: int) -> str:
    """The innermost file open at `pos`, from TeX's '(file' and ')' marks.

    Every '(' pushes (a file name if a path follows it, else nothing) and every ')' pops, so that a parenthesis in
    a message does not close a file. The quoted contents of an overfull or underfull box, which can hold
    unbalanced parentheses, are skipped: they run from the line after the message to the next blank line."""
    stack, skip = [], False
    for line in log[:pos].split("\n"):
        if skip:
            skip = line.strip() != ""
            continue
        if re.match(r"(Over|Under)full \\[hv]box", line):
            skip = True
            continue
        for m in re.finditer(r"\((\./[^\s()]+|[A-Za-z]:[\\/][^\s()]+|/[^\s()]+)?|\)", line):
            if m.group(0) == ")":
                if stack:
                    stack.pop()
            else:
                stack.append(m.group(1))
    local = [f[2:] for f in stack if f and f.startswith("./")]
    return local[-1] if local else "main.tex"


def box_text(log: str, pos: int) -> str:
    """The first words of the box a warning quotes, without its font marks."""
    rest = log[pos:].split("\n", 2)
    if len(rest) < 2:
        return ""
    t = re.sub(r"\\[A-Za-z0-9]+/[^ ]*", "", rest[1])
    t = re.sub(r"\[\]|\$", "", t).strip()
    return t[:70]


def read_log(out: Path):
    log = (out / "main.log").read_text(encoding="latin-1")
    flat = unwrap(log)
    # MiKTeX logs each input file by its absolute path, which can hold a space; write the build folder as "./"
    for d in {str(out.resolve()), str(out.resolve()).replace("\\", "/")}:
        flat = flat.replace(d + ("/" if "/" in d else "\\"), "./")
    problems, warnings = [], []
    for m in re.finditer(r"^! (.*)$", flat, re.M):
        problems.append(f"error in {file_at(flat, m.start())}: {m.group(1)}")
    for m in re.finditer(r"LaTeX Warning: (Reference|Citation) `([^']+)' on page (\d+) undefined", flat):
        problems.append(f"undefined {m.group(1).lower()} {m.group(2)} (page {m.group(3)})")
    for m in re.finditer(r"LaTeX Warning: Label `([^']+)' multiply defined", flat):
        problems.append(f"label {m.group(1)} defined twice")
    for m in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\) (?:in paragraph|detected) at lines? (\d+)", flat):
        if float(m.group(1)) > OVERFULL_PT:
            problems.append(f"overfull line, {m.group(1)} pt too wide, {file_at(flat, m.start())} line {m.group(2)}"
                            f": {box_text(flat, m.start())!r}")
    for m in re.finditer(r"Underfull \\hbox \(badness (\d+)\) in paragraph at lines (\d+)--(\d+)", flat):
        if int(m.group(1)) >= 5000:
            warnings.append(f"loose line (badness {m.group(1)}), {file_at(flat, m.start())} lines "
                            f"{m.group(2)}-{m.group(3)}")
    for pat, what in ((r"LaTeX Warning: Float too large for page[^\n]*", "a float too large for its page"),
                      (r"LaTeX Warning: `[h!]+' float specifier changed[^\n]*", "a float specifier changed"),
                      (r"LaTeX Font Warning: [^\n]*", "a font substitution"),
                      (r"Package natbib Warning: [^\n]*", "natbib"),
                      (r"LaTeX Warning: There were undefined references\.", "undefined references")):
        for m in re.finditer(pat, flat):
            warnings.append(f"{what}: {m.group(0)[:120]}")
    blg = out / "main.blg"
    if blg.exists():
        for line in blg.read_text(encoding="latin-1").splitlines():
            if line.startswith("Warning--") or line.startswith("I was expecting") or "error message" in line:
                warnings.append(f"BibTeX: {line.strip()}")
    return problems, warnings


# --------------------------------------------------------------------------------------------------- the PDF


def lines_of(page):
    """Text lines of the body columns, with the margins' line numbers and the review header removed.

    The PDF can hold one printed line as several pieces at the same height (a heading's number and its title,
    a run of text and an inline formula); pieces in one column at the same height are joined, left to right."""
    w = page.rect.width
    raw = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            spans = [s for s in ln["spans"] if s["text"].strip()]
            if not spans:
                continue
            text = "".join(s["text"] for s in spans).strip()
            x0, y0, x1, y1 = ln["bbox"]
            if re.fullmatch(r"\d{3}", text) or y0 < 60 or y1 > page.rect.height - 40:
                continue
            size = max(s["size"] for s in spans)
            bold = bool(spans[0]["flags"] & 16) or "Bold" in spans[0]["font"]
            raw.append({"text": text, "x0": x0, "x1": x1, "y0": y0, "y1": y1, "size": size, "bold": bold,
                        "col": 0 if (x0 + x1) / 2 < w / 2 else 1})
    mid = lambda l: (l["y0"] + l["y1"]) / 2      # noqa: E731
    raw.sort(key=lambda l: (l["col"], mid(l)))
    rows = []
    for l in raw:
        if rows and rows[-1][0]["col"] == l["col"] and abs(mid(rows[-1][0]) - mid(l)) < 2.5:
            rows[-1].append(l)
        else:
            rows.append([l])
    out = []
    for row in rows:
        row.sort(key=lambda l: l["x0"])
        cur = dict(row[0])
        for l in row[1:]:
            if -1 <= l["x0"] - cur["x1"] < 40:
                cur.update(text=cur["text"] + " " + l["text"], x1=l["x1"], y0=min(cur["y0"], l["y0"]),
                           y1=max(cur["y1"], l["y1"]), size=max(cur["size"], l["size"]))
            else:
                out.append(cur)
                cur = dict(l)
        out.append(cur)
    return out


def headings(doc):
    """(page, column, y, number, title) of every numbered section and subsection heading, in order."""
    out, appendix = [], False
    for pno, page in enumerate(doc, 1):
        for ln in lines_of(page):
            # an appendix is lettered; before the references a bold "A ..." is a run-in paragraph heading
            num = r"\d+(?:\.\d+)?|[A-Z](?:\.\d+)?" if appendix else r"\d+(?:\.\d+)?"
            m = re.match(rf"^({num})\s+(\S.*)$", ln["text"])
            if ln["bold"] and m and ln["size"] >= 10.5:
                out.append((pno, ln["col"], ln["y0"], m.group(1), m.group(2)))
            elif ln["bold"] and ln["text"] in ("Limitations", "Ethics Statement", "References"):
                out.append((pno, ln["col"], ln["y0"], "", ln["text"]))
                appendix = appendix or ln["text"] == "References"
    return out


def columns(page):
    w = page.rect.width
    ls = lines_of(page)
    if not ls:
        return {}
    cols = {}
    for c in (0, 1):
        body = [l for l in ls if l["col"] == c and BODY_SIZE[0] <= l["size"] <= BODY_SIZE[1]]
        if body:
            cols[c] = sorted(body, key=lambda l: l["y0"])
    return cols


def alone_lines(doc, last_page):
    """Single lines of a paragraph at the top or the bottom of a column, on the counted pages."""
    found = []
    for pno in range(1, last_page + 1):
        page = doc[pno - 1]
        for c, body in columns(page).items():
            if len(body) < 3:
                continue
            left = min(l["x0"] for l in body)
            right = max(l["x1"] for l in body)
            indent = lambda l: l["x0"] > left + 6          # noqa: E731
            starts = lambda l: indent(l) or l["bold"]       # noqa: E731
            short = lambda l: l["x1"] < right - 15          # noqa: E731
            first, second = body[0], body[1]
            if not starts(first) and short(first) and (starts(second) or second["bold"]):
                found.append(f"page {pno}, {'left' if c == 0 else 'right'} column, top: the last line of a "
                             f"paragraph alone: {first['text'][:60]!r}")
            last, before = body[-1], body[-2]
            if starts(last) and not short(last) and not last["text"].endswith("."):
                found.append(f"page {pno}, {'left' if c == 0 else 'right'} column, bottom: the first line of a "
                             f"paragraph alone: {last['text'][:60]!r}")
    return found


LINE_NUMBER_COLOR = 0xBFBFBF      # acl.sty: \linenumberfont is \aclhv\color{lightgray}, at 8 pt
MARGIN = 60                       # the line numbers sit 1.6 cm outside the columns, within 60 pt of the page's edge


def stray_line_numbers(doc):
    """Pages whose review line numbers are printed inside the text area rather than in a margin."""
    found = []
    for pno, page in enumerate(doc, 1):
        w, n = page.rect.width, 0
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for s in ln["spans"]:
                    if s["color"] == LINE_NUMBER_COLOR and abs(s["size"] - 8) < 0.6 \
                            and re.fullmatch(r"\d{3,4}", s["text"].strip()) \
                            and s["bbox"][2] > MARGIN and s["bbox"][0] < w - MARGIN:
                        n += 1
        if n:
            found.append(f"page {pno}: {n} line number(s) printed inside the text area")
    return found


def pages_report(pdf: Path):
    doc = fitz.open(pdf)
    hs = headings(doc)
    col_h = None
    for page in doc:
        cs = columns(page)
        if cs:
            ys = [l for b in cs.values() for l in b]
            col_h = max(l["y1"] for l in ys) - min(l["y0"] for l in ys)
            break
    lines = [f"{len(doc)} pages"]
    end = next(((p, c, y) for p, c, y, n, t in hs if t == "Limitations"), None)
    for i, (p, c, y, n, t) in enumerate(hs):
        if t == "References":
            break
        nxt = hs[i + 1] if i + 1 < len(hs) else None
        span = ""
        if nxt and col_h:
            cols = (nxt[0] - p) * 2 + (nxt[1] - c)
            frac = cols + (nxt[2] - y) / col_h
            span = f", {frac / 2:.2f} pages to the next heading"
        lines.append(f"  {n:>4} {t[:40]:40} page {p}, {'left' if c == 0 else 'right'}{span}")
    over = False
    if end is None:
        lines.append("no Limitations heading found: the end of the content is not measured")
        last = len(doc)
    else:
        p, c, y = end
        page = doc[p - 1]
        top = min((l["y0"] for l in lines_of(page) if l["col"] == c), default=y)
        last = p if not (c == 0 and y <= top + 2) else p - 1
        over = last > LIMIT
        lines.append(f"the content ends on page {last} (Limitations starts on page {p}, "
                     f"{'left' if c == 0 else 'right'} column); limit {LIMIT}" + (": OVER" if over else ""))
    return lines, over, doc, last


BIB_CHECK = ROOT / "docs/reviews/bibcheck_dec2026/arxiv_versions.json"   # the published-version check, by key
BIB_STATUS = {"none_found": "no venue found", "workshop_only": "a workshop version only",
              "accepted_not_confirmed": "accepted, no proceedings yet",
              "published": "published elsewhere; the preprint cited on purpose, why_preprint in the record"}


def bib_report():
    bib = (PAPER / "custom.bib").read_text(encoding="utf-8")
    entries = paper_style.bib_entries(bib)
    year = datetime.date.today().year
    arxiv = [k for t, k, f in entries if f.get("journal") == "ArXiv preprint"]
    recent = [k for t, k, f in entries if f.get("year", "0").isdigit() and int(f["year"]) >= year - 1]
    out = [f"{len(entries)} entries; {len(recent)} from {year - 1} or {year}"]
    record = json.loads(BIB_CHECK.read_text(encoding="utf-8")) if BIB_CHECK.exists() else {}
    unchecked = [k for k in arxiv if k not in record]
    if unchecked:
        out.append(f"arXiv-only, not yet checked for a published version: {', '.join(unchecked)}")
    by = {}
    for k in arxiv:
        if k in record:
            by.setdefault(record[k]["status"], []).append(k)
    for status, keys in by.items():
        dates = sorted({record[k]["checked"] for k in keys})
        out.append(f"arXiv-only, checked {' and '.join(dates)} ({BIB_STATUS.get(status, status)}): {', '.join(keys)}")
    for k in arxiv:
        r = record.get(k, {})
        if r.get("status") == "published" and not r.get("why_preprint"):
            out.append(f"{k}: a published version exists ({r.get('venue')}); cite it, or record why_preprint")
    return out


def main():
    # A printed line of the paper can hold a character that the console's code page lacks (the band's
    # lower end, U+2113, in a line reported as standing alone): print a mark for it and do not fail.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path(tempfile.gettempdir()) / "paper_build")
    a = ap.parse_args()
    if PAPER.resolve() in a.out.resolve().parents or a.out.resolve() == PAPER.resolve() \
            or ROOT.resolve() in a.out.resolve().parents:
        raise SystemExit("build outside the repository")
    pdf, notes, complaints = compile_paper(a.out)
    problems, warnings = read_log(a.out) if (a.out / "main.log").exists() else (["no log was written"], [])
    problems += [f"latexmk: {c}" for c in complaints]
    if not pdf.exists():
        problems.append("no PDF was produced")
        for p in problems:
            print("  -", p)
        return 1
    pages, over, doc, last = pages_report(pdf)
    alone = alone_lines(doc, min(last, len(doc)))
    problems += stray_line_numbers(doc)
    print(f"PDF: {pdf}")
    print("; ".join(notes))
    print("\n".join(pages))
    print("\nBibliography:\n  " + "\n  ".join(bib_report()))
    if warnings:
        print(f"\n{len(warnings)} warning(s):")
        for w in warnings:
            print("  -", w)
    if alone:
        print(f"\n{len(alone)} line(s) alone at a column's edge (fix by rewording in the final pass):")
        for x in alone:
            print("  -", x)
    if problems or over:
        print(f"\nBUILD PROBLEMS: {len(problems) + over}")
        for p in problems:
            print("  -", p)
        return 1
    print("\nbuild clean: no error, no undefined reference or citation, no overfull line, no line number on the "
          "text, within the limit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
