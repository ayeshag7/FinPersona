"""Count the synthetic market generator's parameters by provenance label, for the paper's appendix.

    python tools/paper/paper_provenance.py

Reads, and never writes:
  envs/v2/params/*.json      the parameter files: value, mispricing, volatility, events, observables and hazard;
                             fw_single_stock.REJECTED.json is a rejected alternative
  envs/v2/*_params.py        the five loaders, scanned as text for the keys they read
  envs/**/*.py               scanned as text to confirm that two loaded constants still have no reader, and
                             envs/v2/mispricing.py that its AR(1) branch still returns before price_scale and
                             STRUCTURAL are used (rule R6)
  docs/env_v2/history/SYNTHETIC_ENVIRONMENT_HISTORY.md, section 17.1's table: a cross-check only, printed last;
                             nothing above it reads the history document

Entries.  An entry is a dict in a parameter file that carries a `label`.  The candidates are a file's top-level keys;
a labelled dict nested inside one must sit under a history key (previous, v2_before, ...), and any other nesting
raises.  No entry is picked by hand: every labelled dict in every file is listed, in force or with its reasons.

In force.  In one sentence: an entry is in force if the generator reads it when it builds a path, that is, if its
file's loader under envs/v2/ reads the key and the code that builds the path evaluates the value; this leaves out
the rejected file, earlier values kept under history keys, fit targets, fitting settings, records and copies of
values read from another entry, values the engine in force never evaluates, and mechanisms tested and not adopted.
"The path" is generator.generate() plus the frame that SyntheticMarketEnv._build_frames() derives from it (the
implied volatility and the rendered day index are built there).  Every rule is applied to every entry and each one
that applies is reported:
  R1  the file is *.REJECTED.json       a rejected alternative, which mispricing.load_params() refuses
  R2  nested under a history key        an earlier value, kept as a record
  R3  the label says "not a generator   a fit target, by the label's own statement
      parameter"
  R4  the file's loader does not read   decided from the loader's source: the keys it subscripts as VAR["key"] and,
      the key                           for observables.json, the SECTIONS tuple its in_force() iterates
  R5  status "TESTED, NOT ADOPTED"      by the files' own _status_key the mechanism is switchable and off, so the
                                        value is recorded, not applied
  R6  read, but no code that builds a   the one hand list (four items): price_scale and structural, which only a
      path evaluates the value          Franke-Westerhoff engine would use while the engine in force is AR(1), and
                                        two constants no module reads; each item's premise is re-checked against the
                                        code and the files at every run, and a broken premise raises

Classes.  In one sentence: an in-force entry is classed by the provenance tag or tags that open its label, read
before the first parenthesis, colon or full stop and past a leading status word (ADOPTED or PROVISIONAL, up to its
colon), a combination joined by "/", "+" or "and" being kept as its own class; a label that opens with no tag is
classed by what it states, and any other opening raises.
  FIT, LIT, CAL, DESIGN     the paper's four bases: a fit to data, a value from the literature, a calibration to a
                            fitted target, a design choice with its reason
  MEASURED, DERIVED         own classes, never merged into the four: measured on the generator itself; computed
                            mechanically from other parameters (no in-force label opens with either)
  FIT/DESIGN, FIT/CAL, ...  a combined opening ("FIT/DESIGN", "FIT / CAL", "LIT + DESIGN"), its tags in the order
                            above; never split between two classes
  FIT target                "FIT target ...": a target something else is fitted to, never counted as a fit (it
                            opens only excluded entries)
  team decision             ADOPTED with no tag after its colon, and the first sentence names the team (else it
                            raises): the team's adoption on the evidence the label states
  provisional               PROVISIONAL with no tag after its colon: by the files' _status_key, a design carried as
                            the default pending a decision the entry names
  v2 incumbent              no status word and no tag, and the label says the v2 value stays in force
  Two tag groups in one opening that are not joined raise, so a second basis is never dropped silently.

Values.  In one sentence: an in-force entry's numbers are the int and float leaves of its `value` field (booleans,
strings and history keys excluded), and in the second count a list of more than three numbers, which in these files
is always a 33-point quantile grid, counts once.  The count is well defined but it counts the files, not the
parameters: the value fields also carry numbers the generator never reads (alternative designs' settings,
diagnostics, fits recorded and not applied), and a choice stored as a string (an engine name, a mode, a design
letter) counts zero, so design choices are undercounted against fits.  The paper should quote entries.

Functions: entries(), classify(label), counts(), cross_check(), main().
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARAMS = ROOT / "envs" / "v2" / "params"
ENVS = ROOT / "envs"
HISTORY_DOC = ROOT / "docs" / "env_v2" / "history" / "SYNTHETIC_ENVIRONMENT_HISTORY.md"

# The generator's block order, for printing; any other file is listed after these.
FILE_ORDER = ("value.json", "mispricing.json", "volatility.json", "events.json", "observables.json", "hazard.json",
              "fw_single_stock.REJECTED.json")

# Each file's loader: its module under envs/v2/, the dict it loads the file into, and (observables only) the tuple
# whose keys in_force() reads as OBSERVABLES[s], the one read a scan for literal subscripts cannot see.
LOADERS = {
    "value.json": ("value_params.py", "VALUE", None),
    "mispricing.json": ("mispricing_params.py", "MISPRICING", None),
    "volatility.json": ("volatility_params.py", "VOLATILITY", None),
    "events.json": ("events_params.py", "EVENTS", None),
    "observables.json": ("observables_params.py", "OBSERVABLES", "SECTIONS"),
}

# Files with no labelled entry, and what the generator does with them (printed with the counts, one line each).
UNLABELLED = {
    "hazard.json": ("no label: generator.load_hazard_params() checks h0, b and g_max against its CAL constants;",
                    "g_max 0.012 is in force via GenConfig.g_max, and h0 and b are replaced by events.json hazard"),
    "fw_single_stock.REJECTED.json": ("no label: the rejected single-stock SMM estimate (J = 408), which",
                                      "mispricing.load_params() refuses to load"),
}

REJECTED_FILE = re.compile(r"\.REJECTED\.json$")                                # R1
HISTORY_KEY = re.compile(r"^(previous|superseded|v2_before|v2_cal_|phase1_)")   # R2: keys that keep an earlier value
NOT_A_PARAMETER = re.compile(r"not a generator parameter", re.I)                # R3
NOT_ADOPTED = "TESTED, NOT ADOPTED"                                             # R5

# R4 is decided from the loaders' source.  These notes only say what each unread entry is; a note on an entry that
# R4 does not exclude raises, so a note cannot outlive the fact it explains.
UNREAD_NOTES = {
    ("value.json", "s_x_fit"): "Phase 2's fit target for sd(x)",
    ("value.json", "h_fit"): "Phase 1's half-life estimate; mispricing.json half_life is in force",
    ("value.json", "analysis_set"): "the panel the fits use (sets A and B): a fitting setting",
    ("mispricing.json", "applied"): "a meta entry naming which fitted quantities govern the generator",
    ("mispricing.json", "garch_shape"): "a copy of volatility.json garch_shape, which garch.py reads",
    ("mispricing.json", "moments"): "the SMM's moment set: a fitting setting",
    ("mispricing.json", "estimator_table"): "a lookup for quoting half-lives at finite horizons: a reporting tool",
    ("volatility.json", "shape_sensitivity_sets"): "the P25/P75 shapes run as sensitivities in Phases 6 and 9",
    ("volatility.json", "phase_multipliers"): "the FIT targets mechanism.mult is calibrated to (only REQUIRED)",
    ("volatility.json", "engine_refit"): "the section-9 refit's record; its values act via sigma_V, half_life",
    ("events.json", "mania_drift"): "the fitted kappa, kept beside the range in force (schedule_ranges)",
}

# R6: read by the loader, but no code that builds a path evaluates the value.  The one hand list in the rules;
# _check_r6() re-checks each item's premise at every run and raises when it no longer holds.
READ_NOT_USED = {
    # These two rest on the engine in force being AR(1).  MispricingState.step() returns from its AR(1) branch before
    # the FW recursion, the only code that evaluates price_scale; fitted_params() returns its AR(1) parameter set
    # before it uses STRUCTURAL, and MispricingState takes w_norm from it only for a non-AR(1) engine with a w_bar key.
    ("mispricing.json", "price_scale"): "read as PRICE_SCALE, but only the FW recursion evaluates it and the engine "
                                        "in force is AR(1)",
    ("mispricing.json", "structural"): "read as STRUCTURAL, but the AR(1) engine in force uses none of its fields "
                                       "(sigma_V, h, sbar act elsewhere)",
    # These two rest on their constant having no reader under envs/.  The generator takes its jumps from value.json
    # jump (value_params.JUMP, the same values); AUDIT_BOUNDS's one reader is tests/test_v2_1_phase_5.py.
    ("volatility.json", "jumps"): "read as JUMPS, which no module uses; the jumps in force are value.json jump",
    ("observables.json", "audit_bounds"): "read as AUDIT_BOUNDS, used only by a leakage test: an audit bound",
}
UNREAD_CONSTANTS = {("volatility.json", "jumps"): "JUMPS", ("observables.json", "audit_bounds"): "AUDIT_BOUNDS"}

# Classification vocabulary.  TAGS is also the order of the tags inside a combined class.
TAGS = ("FIT", "LIT", "CAL", "DESIGN", "MEASURED", "DERIVED")
TAG = r"\b(?:" + "|".join(TAGS) + r")\b"
COMBO = re.compile(TAG + r"(?:\s*(?:/|\+|&|\b(?i:and)\b)\s*" + TAG + r")*")
STATUS_OPENING = re.compile(r"\s*(ADOPTED|PROVISIONAL)\b")      # status words that may open a label
OPENING_END = re.compile(r"[(:]|\.(?:\s|$)")                    # a parenthesis, a colon or a full stop
SENTENCE_END = re.compile(r"\.(?:\s|$)")
V2_KEPT = re.compile(r"\bv2\b.{0,60}?\bstays in force\b", re.I | re.S)
NON_TAG_CLASSES = ("FIT target", "team decision", "provisional", "v2 incumbent")
LEGEND = {
    "FIT": "a fit to data", "LIT": "a value from the literature", "CAL": "a calibration to a fitted target",
    "DESIGN": "a design choice with its reason", "MEASURED": "measured on the generator itself",
    "DERIVED": "computed from other parameters", "FIT target": "a target something else is fitted to",
    "team decision": "ADOPTED by the team, no basis tag in the label's opening",
    "provisional": "PROVISIONAL: a design carried as the default pending a decision",
    "v2 incumbent": "no basis tag: the label says the v2 value stays in force",
}

# Section 17.1's blocks and the entries each one describes (the cross-check only).  schedule_ranges also carries the
# bubble's kappa and post-top draws, and blowoff the blow-off multiplier 17.1 lists with the phase multipliers.
BLOCKS_17_1 = {
    "Value process": [("value.json", "mu_V"), ("value.json", "sigma_V"), ("value.json", "df_V")],
    "Start price": [("value.json", "start_price_mode"), ("value.json", "start_price_range")],
    "Jumps": [("value.json", "jump"), ("volatility.json", "jumps")],
    "Burn-in": [("value.json", "burn_in")],
    "Engine": [("mispricing.json", "engine"), ("mispricing.json", "half_life"), ("mispricing.json", "price_scale"),
               ("mispricing.json", "structural")],
    "Volatility": [("volatility.json", "garch_shape"), ("volatility.json", "sbar")],
    "Phase multipliers": [("volatility.json", "phase_multipliers"), ("volatility.json", "mechanism"),
                          ("events.json", "blowoff")],
    "Implied volatility": [("volatility.json", "iv")],
    "Event schedule": [("events.json", "schedule_ranges")],
    "Bubble": [("events.json", "hazard"), ("events.json", "blowoff"), ("events.json", "post_top"),
               ("events.json", "schedule_ranges"), ("events.json", "mania_drift")],
    "Sustained-bull control": [("events.json", "control")],
    "Event dynamics": [("events.json", "dynamics")],
    "Calendar": [("events.json", "calendar")],
    "P/E multiple": [("observables.json", "multiple")],
    "Earnings": [("observables.json", "eps")],
    "Dividends": [("observables.json", "dividend")],
    "Analyst estimate": [("observables.json", "analyst")],
    "Sentiment": [("observables.json", "sentiment")],
    "Volume": [("observables.json", "volume")],
    # 17.1's audit criteria are Phase 6's (evaluation/params), outside these files; audit_bounds is what they replace.
    "Audit criteria": [("observables.json", "audit_bounds")],
}


def _file_rank(name: str) -> tuple:
    return (FILE_ORDER.index(name), name) if name in FILE_ORDER else (len(FILE_ORDER), name)


def _load_files() -> dict:
    files = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in PARAMS.glob("*.json")}
    return {k: files[k] for k in sorted(files, key=_file_rank)}


def loader_reads() -> dict:
    """{file: the top-level keys its loader reads}, from the loader's source text."""
    out = {}
    for fname, (module, var, tuple_name) in LOADERS.items():
        src = (ROOT / "envs" / "v2" / module).read_text(encoding="utf-8")
        if f'"{fname}"' not in src:
            raise RuntimeError(f"{module} does not name {fname}: LOADERS is out of date")
        keys = set(re.findall(r"\b" + var + r"\[\s*[\"'](\w+)[\"']\s*\]", src))
        if tuple_name:
            m = re.search(r"^" + tuple_name + r"\s*=\s*\(([^)]*)\)", src, re.M)
            if m is None:
                raise RuntimeError(f"{module} no longer defines the tuple {tuple_name}")
            keys |= set(re.findall(r"[\"'](\w+)[\"']", m.group(1)))
        out[fname] = keys
    return out


def _readers(name: str, loader: str) -> list:
    """Lines under envs/ outside `loader` that use the module constant `name`."""
    pat = re.compile(r"\." + name + r"\b|\bimport\b[^\n]*\b" + name + r"\b")
    hits = []
    for p in sorted(ENVS.rglob("*.py")):
        if p.name == loader:
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if pat.search(line):
                hits.append(f"{p.relative_to(ROOT).as_posix()}:{i}")
    return hits


def _check_r6(files: dict, reads: dict) -> None:
    """Re-establish the premise of every R6 item; raise when one no longer holds."""
    for (fname, key) in READ_NOT_USED:
        if key not in files.get(fname, {}) or key not in reads.get(fname, set()):
            raise RuntimeError(f"R6 item {fname} {key}: not a key its loader reads any more; drop it from the list")
    eng = files["mispricing.json"]["engine"]
    if eng.get("family") != "ar1" or "w_bar" in files["mispricing.json"]["structural"]["value"]:
        raise RuntimeError("R6 premise broken: mispricing.json structural can reach the engine (family "
                           f"{eng.get('family')!r} or a w_bar key); re-decide")
    src = (ENVS / "v2" / "mispricing.py").read_text(encoding="utf-8")
    step = src[src.index("    def step(self"):]
    fitted = src[src.index("def fitted_params("):src.index("def ar1_rho(")]
    if not (0 <= step.find("if self.is_ar1:") < step.find("return x_new") < step.find("price_scale")):
        raise RuntimeError("R6 premise broken: MispricingState.step() no longer returns from its AR(1) branch "
                           "before evaluating price_scale; re-decide")
    if not (0 <= fitted.find('if MP.ENGINE_FAMILY == "ar1":') < fitted.find("return p") < fitted.find("st.items()")):
        raise RuntimeError("R6 premise broken: fitted_params() no longer returns the AR(1) set before using "
                           "STRUCTURAL; re-decide")
    for (fname, key), const in UNREAD_CONSTANTS.items():
        hits = _readers(const, LOADERS[fname][0])
        if hits:
            raise RuntimeError(f"R6 premise broken: {const} ({fname} {key}) is now read at {hits}; re-decide")


def _labelled(node, path=()):
    """(path, dict) for every labelled dict under `node`, depth first, in file order."""
    if isinstance(node, dict):
        if path and "label" in node:
            yield path, node
        for k, v in node.items():
            yield from _labelled(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _labelled(v, path + (str(i),))


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _numbers(node) -> tuple:
    """(every number, numbers with a list of more than three counted once) under `node`, history keys skipped."""
    if _is_number(node):
        return 1, 1
    if isinstance(node, list):
        if len(node) > 3 and all(_is_number(v) for v in node):
            return len(node), 1
        parts = [_numbers(v) for v in node]
    elif isinstance(node, dict):
        parts = [_numbers(v) for k, v in node.items() if not HISTORY_KEY.match(str(k))]
    else:
        return 0, 0                     # strings, booleans, None
    return sum(p[0] for p in parts), sum(p[1] for p in parts)


def classify(label: str) -> str:
    """The class of a label, by the rule in the module docstring; raises ValueError on an opening it does not cover."""
    text = " ".join(str(label).split())
    status, rest = None, text
    m = STATUS_OPENING.match(text)
    if m:
        status = m.group(1)
        colon = text.find(":")
        rest = text[colon + 1:] if colon >= 0 else text[m.end():]
    stop = OPENING_END.search(rest)
    opening = rest[:stop.start()] if stop else rest
    found = re.findall(TAG, opening)
    if found:
        combo = COMBO.search(opening)
        group = re.findall(TAG, combo.group(0))
        if set(found) - set(group):
            raise ValueError(f"two tag groups in one opening, not joined: {opening.strip()!r}")
        if group == ["FIT"] and re.match(r"\s+target\b", opening[combo.end():]):
            return "FIT target"
        return "/".join(t for t in TAGS if t in group)
    if status == "ADOPTED":
        end = SENTENCE_END.search(text)
        if re.search(r"\bteam\b", text[:end.start()] if end else text):
            return "team decision"
        raise ValueError(f"ADOPTED with no basis tag and no team named in its first sentence: {text[:80]!r}")
    if status == "PROVISIONAL":
        return "provisional"
    if V2_KEPT.search(text):
        return "v2 incumbent"
    raise ValueError(f"label opening not covered by the rules: {opening.strip()[:80]!r}")


def entries() -> list:
    """Every labelled entry: file, path, label, source, status, in_force, reason (None when in force), reasons,
    cls (in force only), numbers and values (in force only: every number; a long numeric list counted once)."""
    files = _load_files()
    reads = loader_reads()
    _check_r6(files, reads)
    out, r4_keys = [], set()
    for fname, data in files.items():
        if fname not in LOADERS and not REJECTED_FILE.search(fname) and any(True for _ in _labelled(data)):
            raise RuntimeError(f"{fname} carries labelled entries but has no loader in LOADERS: decide its rule")
        for path, node in _labelled(data):
            key = path[0]
            reasons = []
            if REJECTED_FILE.search(fname):
                reasons.append("R1 a rejected alternative, which mispricing.load_params() refuses to load")
            if len(path) > 1:
                hist = [k for k in path[1:] if HISTORY_KEY.match(k)]
                if not hist:
                    raise RuntimeError(f"{fname} {'.'.join(path)}: a labelled dict nested outside a history key")
                reasons.append(f"R2 history: an earlier value kept under {hist[0]!r}")
            else:
                if NOT_A_PARAMETER.search(str(node["label"])):
                    reasons.append("R3 its label says it is not a generator parameter")
                if fname in LOADERS and key not in reads[fname]:
                    r4_keys.add((fname, key))
                    note = UNREAD_NOTES.get((fname, key))
                    reasons.append(f"R4 {LOADERS[fname][0]} does not read it" + (f": {note}" if note else ""))
                if node.get("status") == NOT_ADOPTED:
                    reasons.append("R5 status TESTED, NOT ADOPTED: the mechanism is switchable and off, its value "
                                   "recorded, not applied")
                if (fname, key) in READ_NOT_USED:
                    reasons.append("R6 " + READ_NOT_USED[(fname, key)])
            e = {"file": fname, "path": ".".join(path), "label": " ".join(str(node["label"]).split()),
                 "source": node.get("source"), "status": node.get("status"), "in_force": not reasons,
                 "reason": "; ".join(reasons) or None, "reasons": reasons, "cls": None,
                 "numbers": None, "values": None}
            if e["in_force"]:
                e["cls"] = classify(e["label"])
                e["numbers"], e["values"] = _numbers(node.get("value"))
            out.append(e)
    stale = set(UNREAD_NOTES) - r4_keys
    if stale:
        raise RuntimeError(f"UNREAD_NOTES names entries R4 does not exclude: {sorted(stale)}")
    return out


def _class_rank(c: str) -> tuple:
    if c in NON_TAG_CLASSES:
        return (2, NON_TAG_CLASSES.index(c), c)
    tags = c.split("/")
    return (0 if len(tags) == 1 else 1, TAGS.index(tags[0]), c)


def counts(es: list = None) -> dict:
    """In-force entries by class, by file and class, and the two number counts by class."""
    es = entries() if es is None else es
    live = [e for e in es if e["in_force"]]
    by_file = {f: Counter() for f in sorted({e["file"] for e in es} | set(UNLABELLED), key=_file_rank)}
    numbers, values = Counter(), Counter()
    for e in live:
        by_file[e["file"]][e["cls"]] += 1
        numbers[e["cls"]] += e["numbers"]
        values[e["cls"]] += e["values"]
    return {"entries": len(es), "in_force": len(live), "excluded": len(es) - len(live),
            "by_class": Counter(e["cls"] for e in live), "by_file": by_file,
            "numbers_by_class": numbers, "values_by_class": values}


def _tagset(classes) -> set:
    out = set()
    for c in classes:
        out |= {c} if c in NON_TAG_CLASSES else set(c.split("/"))
    return out


def cross_check(es: list = None) -> list:
    """Section 17.1's label column against the classes here, block by block, compared as sets of tags (plus "team
    decision", which 17.1 names in words).  Rows: (block, 17.1 label, [(path, class or None)], agrees)."""
    es = entries() if es is None else es
    text = HISTORY_DOC.read_text(encoding="utf-8")
    start = text.index("### 17.1 ")
    end = text.index("\n### ", start + 1)
    cells = {}
    for line in text[start:end].splitlines():
        parts = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(parts) == 4 and parts[0] != "Block" and not set(parts[0]) <= set("-: "):
            cells[parts[0]] = parts[2]
    index = {(e["file"], e["path"]): e for e in es}
    rows = []
    for block, label in cells.items():
        theirs = set(re.findall(TAG, label)) | ({"team decision"} if "team decision" in label else set())
        mine = [(k, index[(f, k)]["cls"]) for f, k in BLOCKS_17_1.get(block, []) if (f, k) in index]
        rows.append((block, label, mine, block in BLOCKS_17_1 and theirs == _tagset(c for _, c in mine if c)))
    return rows


def main() -> None:
    es = entries()
    c = counts(es)
    print("Generator parameters by provenance label: envs/v2/params, read-only (tools/paper/paper_provenance.py)")
    print(f"{c['entries']} labelled entries; {c['in_force']} in force, {c['excluded']} excluded.")
    tables = (("IN FORCE", [e for e in es if e["in_force"]]), ("EXCLUDED", [e for e in es if not e["in_force"]]))
    for title, rows in tables:
        print(f"\n{title} (n = {len(rows)})")
        for fname in sorted({e["file"] for e in rows}, key=_file_rank):
            print(fname)
            for e in (r for r in rows if r["file"] == fname):
                if e["in_force"]:
                    print(f"  {e['path']:<17} {e['cls']:<13} {e['label'][:80]}")
                else:
                    print(f"  {e['path']:<25} {e['label'][:80]}")
                    for r in e["reasons"]:
                        print(f"      {r}")
    print(f"\nIN FORCE BY CLASS (n = {c['in_force']} entries)")
    for cls in sorted(c["by_class"], key=_class_rank):
        print(f"  {cls:<13} {c['by_class'][cls]:>3}   {LEGEND.get(cls, 'a combined opening, kept as its own class')}")
    print("\nIN FORCE BY FILE")
    for fname, cnt in c["by_file"].items():
        detail = ", ".join(f"{k} {cnt[k]}" for k in sorted(cnt, key=_class_rank))
        print(f"  {fname:<30} {sum(cnt.values()):>3}" + (f"   {detail}" if detail else ""))
        for line in UNLABELLED.get(fname, ()):
            print(f"      {line}")
    print("\nNUMBERS IN THE IN-FORCE VALUE FIELDS (every number / a list of more than three counted once)")
    for cls in sorted(c["numbers_by_class"], key=_class_rank):
        print(f"  {cls:<13} {c['numbers_by_class'][cls]:>5} {c['values_by_class'][cls]:>5}")
    print(f"  {'all':<13} {sum(c['numbers_by_class'].values()):>5} {sum(c['values_by_class'].values()):>5}"
          "   (counts the files, not what the generator reads: see the docstring)")
    print("\nCROSS-CHECK: section 17.1's label column, block by block (compared as tag sets)")
    for block, label, mine, agrees in cross_check(es):
        print(f"  {'agrees' if agrees else 'DIFFERS':<8} {block:<22} 17.1: {label}")
        live = ", ".join(f"{k} {cls}" for k, cls in mine if cls)
        gone = ", ".join(k for k, cls in mine if cls is None)
        print(f"  {'':<8} here: {live or '(no entry in force)'}" + (f"; excluded: {gone}" if gone else ""))
    mapped = {fk for fks in BLOCKS_17_1.values() for fk in fks}
    for e in es:
        if e["in_force"] and (e["file"], e["path"]) not in mapped:
            print(f"  {'NO ROW':<8} {e['file']} {e['path']}: {e['cls']} here, and 17.1 has no row for it")


if __name__ == "__main__":
    main()
