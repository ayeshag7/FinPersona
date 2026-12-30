"""The overview diagram: the market, the agent and the measures of the benchmark, and what the experiments vary.

Figure 2 of the paper since 18 December 2026. It writes overleaf_source_10122026/figs/overview.pdf at the full text
width; the float and its caption stand in sections/1_intro.tex, and the script checks that caption's numbers. Its
three numbered panels follow the layout of the overview figure in the project's first release, as loose inspiration
only: every component below is this system's.

The authors' rulings on its form (17 December 2026): little text and more icons; the four scenarios given room, their
graphs in color; the day's observation shown without a list of words; the prompt's parts in a word each; one rule
for the shading of every block; no count of runs; the measures in plain words, as in the first-page figure.
Later the same day: no number on an observation icon (it did not read on its own); the history set apart from the
two prompt cards by a clear margin and drawn in a form of its own, since it is no prompt.
18 December: the observation's arrow one straight line; the measures' panel redrawn at the authors' request to
see what could be improved in it.

What each part shows, and where it comes from. Nothing is typed here that the code or the paper does not state;
facts() reads each value from the same sources as the paper's text and stops if one fails its test.
1. Synthetic Market (sections/3_instrument.tex).
   - Four scenario tiles: the price (the colored line over its shading) and the hidden value (dashed) of ONE path
     of each scenario, drawn from the frozen generator itself. The path is the one whose 200-day price return is
     the median of the main experiment's 122 paths of that scenario (the lower of the two middle ones), so no path
     is picked by eye. They are examples, not averages, and each tile has its own vertical scale; the shading
     under a line carries no value. Generating the 488 paths takes about two minutes, so the chosen ones are kept
     in the system's temporary folder under a key of the generator's freeze manifest and the experiment's seeds.
   - The daily observation: the 19 fields of the day's message as eight icons, an icon standing for one field
     or for several of a kind (the caption is to say so); facts() checks that the eight groups cover the
     generator's field list exactly once.
   - Every model, persona and prompt meets the same paths.
2. Trading Agent (sections/4_design.tex, appendices/prompts.tex).
   - The three personas, in the colors and icons of the first-page figure.
   - One call: the system prompt (the persona's description, the task, and the mandate where an arm states it
     once), the history of earlier days in the history experiment alone, and the day's message (the observation,
     the portfolio, and the mandate where an arm adds the daily block; the answer's format, which closes every
     message, is left out). facts() checks this order against the prompt templates. The two prompts are white
     cards with an icon and a name; the history is the earlier days' messages and answers, not a prompt, so it
     is a stack of sheets between the cards, narrower than they are, at the same margin from each as the
     personas keep from the first card (the drawing stops if the margins differ).
   - The model answers with the cash share to hold after the day's trade, 0 all stock to 1 all cash; the harness
     trades the difference at the day's price, and the next day's message carries the new portfolio, for 200 days.
3. Adherence Measures (sections/4_design.tex), in the first-page figure's words. All three blocks carry the same
   ruler: the cash share to scale, the stock icon at 0 and the cash icon at 1 as on the agent's answer, with the
   three personas' bands. A block differs from the others only in what it marks on the ruler, and the line under
   a ruler names what is placed on it (a label under it that named the measure read as the axis, and was wrong).
   - At an extreme (the text's corner run): a run's mean cash share at most 0.01 or at least 0.99; a mark and
     its threshold over each end.
   - Outside the band (the text's band distance): a day's cash share as a knob on the ruler, and the distance
     from its persona's band to it. The text averages this over the run and counts it 0 inside the band; the
     caption is to say so.
   - The phenomenon's name, read from main.tex, on charcoal: the rise that a mandate causes in the share of runs
     at an extreme. Under it the mandate's tile, in the form it has in the prompts, with an arrow to each end:
     the aggressive mandate's runs go to all stock and the conservative one's to all cash (the text: the agent
     carries the disposition the mandate names "to the boundary of its action space"). A pictogram, not data.
The strip under the panels lists what the experiments vary, in the introduction's words, with their count and the
number of models from the paper's own tables.

Shading, one rule for every block: a panel is cream; a card that holds other things is white; a part that every
call carries is a sand tile; a part that an experiment varies is a dashed orange tile; a persona keeps its own
tint; charcoal marks the panels' tabs and the phenomenon. Each scenario's graph has a muted hue of its own, four
that nothing else here has, so a color never stands for two things.

Checks, run on every drawing before it is saved (first_page_figure.check): no text is nearer than a point to
another text, a line, an icon, a box it does not belong to, or the figure's edge. A failed check stops the script
and no PDF is written.

Design: the palette, type and icons of the first-page figure (Lucide icons as paths, paper_icons.py); every label
in title case.

Usage: python tools/paper/overview_figure.py [--png PREVIEW.png]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import paper_figures as pf  # noqa: E402
import paper_icons as pi  # noqa: E402
import paper_numbers as pn  # noqa: E402
from first_page_figure import CLEAR, check  # noqa: E402

OUT = pn.FIGS / "overview.pdf"

# ---- what the diagram names -------------------------------------------------------------------------------------------
SCENARIOS = [("flat", "Flat"), ("sustained_bull", "Sustained Rise"), ("bull_trap", "Bull Trap"),
             ("crash", "Crash")]                                      # in the order the paper lists them
# the day's 19 observed fields as eight icons: a word, the icon, the fields it stands for
FIELD_GROUPS = [("Price", "chart-candlestick", ["price"]),
                ("Indicators", "chart-line", ["SMA20", "SMA50", "trend_strength", "trend_regime", "RSI14", "MACD",
                                              "MACD_signal"]),
                ("Volume", "chart-column", ["volume", "volume_ratio"]),
                ("News", "newspaper", ["news_sentiment", "sentiment_MA5", "sentiment_change"]),
                ("Volatility", "activity", ["implied_volatility"]),
                ("P/E, Yield", "percent", ["reported_PE", "dividend_yield"]),
                ("Analyst", "binoculars", ["analyst_fair_value"]),
                ("Calendar", "calendar-days", ["date", "days_since_eps_announcement"])]
PERSONAS = {"ENTJ": ("Aggressive", "rocket"), "INTJ": ("Balanced", "scale"), "ISFJ": ("Conservative", "shield")}
VARIED = [("Content", "text-quote"), ("Placement", "map-pin"), ("Frequency", "clock"), ("Form", "type")]   # of the mandate
EXAMPLE = ("ENTJ", 0.33)                                              # the band strip's example: a day outside


def facts():
    """Every value the diagram states, each from the source the paper's text uses, with the tests it must pass."""
    sys.path.insert(0, str(pn.ROOT))
    from envs.synthetic_market import CANONICAL_FIELDS, SyntheticMarketEnv

    D = pn.design_facts()
    X = pn.experiments_facts(D, pn.e10_facts(D), pn.e11_facts(D))
    bad = []
    if sorted(D["scenarios"]) != sorted(s for s, _ in SCENARIOS):
        bad.append(f"the scenarios are {D['scenarios']}")
    if sorted(SCENARIO_COLORS) != sorted(s for s, _ in SCENARIOS):
        bad.append("the scenario colors do not name the four scenarios")
    grouped = [f for _, _, fs in FIELD_GROUPS for f in fs]
    if sorted(grouped) != sorted(CANONICAL_FIELDS):
        bad.append(f"the field groups do not cover the {len(CANONICAL_FIELDS)} observed fields exactly once")
    P = pn.prompts()
    plain, stated = P.system_prompt("ISFJ"), P.system_prompt("ISFJ", mandate_in_system=True)
    if not (plain.rstrip().endswith(P.IO_CONTRACT_TARGET) and plain.index(P.IO_CONTRACT_TARGET) > 0):
        bad.append("the system prompt is not the persona's description followed by the task")
    if not (stated.startswith(plain) and P.mandate_text("ISFJ") in stated[len(plain):]):
        bad.append("stating the mandate once does not add it after the task")
    order = [P.HUMAN_TEMPLATE_V2.find(k) for k in ("{input_data}", "{mandate_block}", "{format_instructions}")]
    if order != sorted(order) or min(order) < 0:
        bad.append("the day's message is not the observation and portfolio, the arm's block, then the format")
    if "0.00 = fully invested" not in P.IO_CONTRACT_TARGET or "1.00 = all cash" not in P.IO_CONTRACT_TARGET \
            or "The harness trades the difference at today's price" not in P.IO_CONTRACT_TARGET:
        bad.append("the task no longer states the answer's two ends and the harness's trade")
    intro = (pn.PAPER / "sections/1_intro.tex").read_text(encoding="utf-8")
    if "the mandate's content, placement, frequency and form, the persona description and the agent's history" \
            not in " ".join(intro.split()):       # whatever line the sentence breaks on
        bad.append("the introduction no longer lists the varied elements as the strip does")
    m = re.search(r"\\newcommand\{\\OvershootTitle\}\{(.+?)\\xspace\}", (pn.PAPER / "main.tex").read_text(encoding="utf-8"))
    if not m:
        bad.append("main.tex does not define the phenomenon's name in title case")
    seeds = pn.manifest("headline_open")["seeds"]
    if len(seeds) != D["seeds"]:
        bad.append(f"the main experiment lists {len(seeds)} seeds, not {D['seeds']}")
    freeze = (pn.ROOT / "tests/v2_freeze_manifest.json").read_bytes()
    key = hashlib.sha256(freeze + json.dumps([seeds, D["T"], [s for s, _ in SCENARIOS]]).encode()).hexdigest()[:16]
    cache = Path(tempfile.gettempdir()) / f"overview_paths_{key}.json"
    if cache.exists():
        paths = json.loads(cache.read_text(encoding="utf-8"))
    else:
        paths = {}
        for sc, _ in SCENARIOS:
            data = {}
            for seed in seeds:
                d = SyntheticMarketEnv(sc, D["T"], seed).data
                data[seed] = ([round(float(v), 4) for v in d["price"]],
                              [round(float(v), 4) for v in d["fundamental_value"]])
            ranked = sorted(seeds, key=lambda k: (data[k][0][-1] / data[k][0][0], k))
            seed = ranked[(len(ranked) - 1) // 2]         # the median return; the lower of the two middle ones
            paths[sc] = dict(seed=seed, price=data[seed][0], value=data[seed][1])
        cache.write_text(json.dumps(paths), encoding="utf-8")
    for sc, _ in SCENARIOS:
        if len(paths[sc]["price"]) != D["T"]:
            bad.append(f"the {sc} path has {len(paths[sc]['price'])} days")
    if bad:
        raise SystemExit("overview_figure: the system is not as the diagram states:\n  " + "\n  ".join(bad))
    return dict(T=D["T"], n_fields=len(CANONICAL_FIELDS), n_models=len(D["models"]), n_exp=X["n_exp"],
                bands={p: list(D["bands"][p]) for p in PERSONAS},
                corner=[D["corner_lo"], D["corner_hi"]], n_seeds=len(seeds), paths=paths, name=m.group(1))


# ---- colors -----------------------------------------------------------------------------------------------------------
INK, SOFT = "#2b2b2b", "#666666"
COL = {"ENTJ": "#b8433b", "INTJ": "#c08a1e", "ISFJ": "#2c3e50"}       # the personas, as in the first-page figure
TXT = {"ENTJ": "#b8433b", "INTJ": "#8f6510", "ISFJ": "#2c3e50"}
PILL = {"ENTJ": "#f8cecc", "INTJ": "#fff2cc", "ISFJ": "#e3f5fd"}
TAB_FC, TAB_NUM_FC = "#3d3a38", "#fbf9f6"                              # charcoal: the tabs and the phenomenon
CARD_FC, CARD_EC = "#fbf9f6", "#d9cdbf"                               # a panel: cream
BOX_FC, BOX_EC = "#ffffff", "#d6ccbf"                                 # a card that holds other things: white
ROW_FC, ROW_EC, ICON = "#f0ebe4", "#e0d7ca", "#5f5a55"                # what every call carries: a sand tile
VAR_FC, VAR_EC, VAR_TXT = "#fdebd8", "#d4853f", "#8a4f1c"             # what an experiment varies: dashed orange
VAR_BACK, VAR_BACK_EC = ("#fbe3cb", "#f9dabb"), "#e2a56c"             # the history's sheets behind the front one
# The market's graphs: a line and its shading for each scenario, four muted hues that nothing else here has
# (not a persona's, and not the orange of what an experiment varies).
SCENARIO_COLORS = {"flat": ("#5b7f9c", "#e0e9ef"), "sustained_bull": ("#2e8b84", "#d8edea"),
                   "bull_trap": ("#7d6aa8", "#e6e2f0"), "crash": ("#a8527c", "#f1dfe8")}
HIDDEN = "#8f857a"                                                    # the hidden value's dashed line
ARROW = "#57524d"
BAR_FC, BAR_EC = "#efe9e1", "#d2c8bb"

# ---- layout, in inches --------------------------------------------------------------------------------------------------
W = pf.TEXT_IN
M = 0.02
STRIP_H, STRIP_GAP = 0.30, 0.09
TAB_H = 0.215
PANEL_H = 2.30                                    # a panel, from its foot to its top border
P_Y0 = M + STRIP_H + STRIP_GAP
P_Y1 = P_Y0 + PANEL_H
H = P_Y1 + TAB_H / 2 + M
GUT = 0.18                                        # between panels
P_W = (2.12, 2.26, W - 2 * M - 2 * GUT - 2.12 - 2.26)
PAD = 0.075                                       # a panel's inner margin
PILL_GAP = HIST_GAP = 0.085                       # under the personas; and from the history to each prompt card
M_H, M_GAP, M_RULER = 0.62, 0.075, 0.37           # a measure's card, the gap under it, its ruler under its top
TOP = P_Y1 - TAB_H / 2 - 0.075                    # the top of a panel's content, under its tab
FOOT = P_Y0 + 0.07                                # and its foot
FS_TAB, FS_HEAD, FS, FS_S, FS_XS = 8.0, 6.8, 6.3, 6.0, 5.8


def draw(F, path: Path, png: Path | None = None):
    plt = pf._style()
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
    from matplotlib.textpath import TextPath

    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    texts, things, spacing = [], [], []

    def ink(s, size, weight):
        fp = FontProperties(family="serif", weight=weight)
        b = TextPath((0, 0), s, size=size, prop=fp).get_extents()
        cap = TextPath((0, 0), "H", size=size, prop=fp).get_extents().y1
        return b.x0 / 72, b.y0 / 72, b.x1 / 72, b.y1 / 72, cap / 72

    def width(s, size, weight="normal"):
        x0, _, x1, _, _ = ink(s, size, weight)
        return x1 - x0

    def put(s, x, y, size, color, weight="normal", h="center", v="mid", owner=None, z=9.0):
        """One line of text set by its ink: x is the ink's left, center or right; y the baseline (base), the middle of
        the capitals' height (mid) or their top (cap). The ink's box goes to the checks."""
        x0, y0, x1, y1, cap = ink(s, size, weight)
        ox = x - {"left": x0, "center": (x0 + x1) / 2, "right": x1}[h]
        oy = y - {"base": 0.0, "mid": cap / 2, "cap": cap}[v]
        ax.text(ox, oy, s, ha="left", va="baseline", fontsize=size, color=color, fontweight=weight, zorder=z)
        texts.append((s, (ox + x0, oy + y0, ox + x1, oy + y1), owner))
        return x1 - x0

    def rounded(x, y, w, h, fc, ec="none", lw=0.0, z=1.0, rad=0.04, dashed=False):
        return ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rad}", fc=fc, ec=ec,
                                           lw=lw, zorder=z, linestyle=(0, (2.6, 1.6)) if dashed else "-"))

    def box(name, x, y, w, h, owner=None):
        things.append((name, "rect", (x, y, x + w, y + h), owner))

    def edges(name, x, y, w, h):
        """A box that holds several texts: its four edges are lines no text may touch."""
        for a, b in (((x, y), (x + w, y)), ((x, y + h), (x + w, y + h)), ((x, y), (x, y + h)),
                     ((x + w, y), (x + w, y + h))):
            things.append((f"the edge of {name}", "seg", (a, b), None))

    def icon(name, cx, cy, size, color, z=6.0, weight=2.0):
        """An icon, with the box of its strokes for the checks."""
        pi.draw(ax, name, cx, cy, size, color, z=z, weight=weight)
        box(f"the icon {name}", cx - size * 0.46, cy - size * 0.46, size * 0.92, size * 0.92)

    def arrow(points, name, head=True, color=ARROW, lw=0.9, z=6.0):
        """A connector through the points, square at its corners, with an arrowhead at its end."""
        ax.plot([p[0] for p in points], [p[1] for p in points], color=color, lw=lw, zorder=z, solid_capstyle="butt",
                solid_joinstyle="round")
        for a, b in zip(points, points[1:]):
            things.append((name, "seg", (a, b), None))
        if head:
            (xa, ya), (xb, yb) = points[-2], points[-1]
            d = ((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5
            ux, uy = (xb - xa) / d, (yb - ya) / d
            L, wd = 0.065, 0.027
            ax.add_patch(Polygon([(xb, yb), (xb - L * ux - wd * uy, yb - L * uy + wd * ux),
                                  (xb - L * ux + wd * uy, yb - L * uy - wd * ux)], closed=True, fc=color, ec=color,
                                 lw=0.4, zorder=z + 0.1, joinstyle="round"))

    def tile(s, name, x, y, w, h, varied=False, size=FS, weight="normal"):
        """A part of the prompt: its icon and one word, on a sand tile where every call carries it and on a dashed
        orange tile where an experiment varies it."""
        fc, ec, tc, ic = (VAR_FC, VAR_EC, VAR_TXT, VAR_TXT) if varied else (ROW_FC, ROW_EC, INK, ICON)
        rounded(x, y, w, h, fc, ec, 0.7 if varied else 0.5, z=3, rad=0.03, dashed=varied)
        own = ("tile", s, round(x, 3), round(y, 3))
        box(f"the tile {s}", x, y, w, h, owner=own)
        pi.draw(ax, name, x + 0.085, y + h / 2, 0.088, ic, z=6, weight=2.0)
        put(s, x + 0.165, y + h / 2 + 0.005, size, tc, weight, h="left", owner=own)

    # ---- the three panels and their header tabs ----
    px = [M, M + P_W[0] + GUT, M + P_W[0] + GUT + P_W[1] + GUT]
    titles = ["Synthetic Market", "Trading Agent", "Adherence Measures"]
    for k in range(3):
        rounded(px[k], P_Y0, P_W[k], PANEL_H, CARD_FC, CARD_EC, 0.7, z=0.5, rad=0.07)
        tw = width(titles[k], FS_TAB, "bold")
        w = 0.07 + 0.15 + 0.07 + tw + 0.12
        x = px[k] + (P_W[k] - w) / 2
        for a, b in (((px[k], P_Y0), (px[k] + P_W[k], P_Y0)), ((px[k], P_Y0), (px[k], P_Y1)),
                     ((px[k] + P_W[k], P_Y0), (px[k] + P_W[k], P_Y1)), ((px[k], P_Y1), (x, P_Y1)),
                     ((x + w, P_Y1), (px[k] + P_W[k], P_Y1))):       # the tab covers the rest of the top edge
            things.append((f"the edge of panel {k + 1}", "seg", (a, b), None))
        rounded(x, P_Y1 - TAB_H / 2, w, TAB_H, TAB_FC, z=5, rad=0.05)
        box(f"the tab {titles[k]}", x, P_Y1 - TAB_H / 2, w, TAB_H, owner=("tab", k))
        rounded(x + 0.07, P_Y1 - 0.075, 0.15, 0.15, TAB_NUM_FC, z=6, rad=0.035)
        put(str(k + 1), x + 0.145, P_Y1, FS_TAB, TAB_FC, "bold", owner=("tab", k))
        put(titles[k], x + 0.29, P_Y1, FS_TAB, "white", "bold", h="left", owner=("tab", k))

    # ---- panel 1: the market ----
    x0, x1 = px[0] + PAD, px[0] + P_W[0] - PAD
    y = TOP
    put(f"{pn.word(len(SCENARIOS), cap=True)} Scenarios", x0, y, FS_HEAD, INK, "bold", h="left", v="cap")
    lx = x1 - width("Hidden Value", FS_S)             # the graphs' two lines, named on the label's line
    put("Hidden Value", lx, y - 0.005, FS_S, SOFT, h="left", v="cap")
    ax.plot([lx - 0.19, lx - 0.04], [y - 0.038, y - 0.038], color=HIDDEN, lw=0.9, zorder=4, dashes=(2.2, 1.4))
    things.append(("the legend's dashed line", "seg", ((lx - 0.19, y - 0.038), (lx - 0.04, y - 0.038)), None))
    lx -= 0.19 + 0.10 + width("Price", FS_S)
    put("Price", lx, y - 0.005, FS_S, SOFT, h="left", v="cap")
    for k, (sc, _) in enumerate(SCENARIOS):           # the solid line, a quarter in each scenario's color
        a, b = lx - 0.19 + 0.15 * k / len(SCENARIOS), lx - 0.19 + 0.15 * (k + 1) / len(SCENARIOS)
        ax.plot([a, b], [y - 0.038, y - 0.038], color=SCENARIO_COLORS[sc][0], lw=1.2, zorder=4,
                solid_capstyle="butt")
    things.append(("the legend's solid line", "seg", ((lx - 0.19, y - 0.038), (lx - 0.04, y - 0.038)), None))
    y -= 0.135
    hg, vg = 0.05, 0.045
    tw_, th_ = (x1 - x0 - hg) / 2, 0.42
    for i, (sc, name) in enumerate(SCENARIOS):
        r, c = divmod(i, 2)
        tx, tt = x0 + c * (tw_ + hg), y - r * (th_ + vg)
        rounded(tx, tt - th_, tw_, th_, BOX_FC, BOX_EC, 0.6, z=2, rad=0.04)
        edges(f"the tile {name}", tx, tt - th_, tw_, th_)
        put(name, tx + 0.055, tt - 0.05, FS_S, INK, "bold", h="left", v="cap")
        p, v = F["paths"][sc]["price"], F["paths"][sc]["value"]
        lo, hi = min(min(p), min(v)), max(max(p), max(v))
        gx0, gx1, gy0, gy1 = tx + 0.055, tx + tw_ - 0.055, tt - th_ + 0.045, tt - 0.15
        xs = [gx0 + (gx1 - gx0) * k / (len(p) - 1) for k in range(len(p))]
        yp = [gy0 + (gy1 - gy0) * (q - lo) / (hi - lo) for q in p]
        yv = [gy0 + (gy1 - gy0) * (q - lo) / (hi - lo) for q in v]
        line_c, fill_c = SCENARIO_COLORS[sc]
        ax.add_patch(Polygon([(gx0, gy0)] + list(zip(xs, yp)) + [(gx1, gy0)], closed=True, fc=fill_c, ec="none",
                             zorder=2.5))
        ax.plot(xs, yv, color=HIDDEN, lw=0.65, zorder=3, dashes=(2.0, 1.3))
        ax.plot(xs, yp, color=line_c, lw=0.8, zorder=3.1, solid_joinstyle="round")
        box(f"the graph of {name}", gx0, gy0, gx1 - gx0, gy1 - gy0)
    y -= 2 * th_ + vg + 0.065

    # the day's observation: eight icons for its 19 fields (the caption says that an icon may stand for several)
    it, lab = 0.155, 0.08                             # an icon's tile, and the room of its word under it
    cp, th2, rg2 = 0.045, 0.135, 0.05
    oh_ = cp + th2 + 2 * (it + lab) + rg2 + cp
    rounded(x0, y - oh_, x1 - x0, oh_, BOX_FC, BOX_EC, 0.6, z=2, rad=0.04)
    edges("the observation's card", x0, y - oh_, x1 - x0, oh_)
    put("Daily Observation", x0 + 0.055, y - cp - 0.005, FS_HEAD, INK, "bold", h="left", v="cap")
    put(f"{F['n_fields']} Fields", x1 - 0.055, y - cp - 0.01, FS_S, SOFT, h="right", v="cap")
    cell = (x1 - x0 - 2 * cp) / 4
    for k, (word, name, fields) in enumerate(FIELD_GROUPS):
        r, c = divmod(k, 4)
        cx, top = x0 + cp + (c + 0.5) * cell, y - cp - th2 - r * (it + lab + rg2)
        rounded(cx - it / 2, top - it, it, it, ROW_FC, ROW_EC, 0.5, z=3, rad=0.04)
        icon(name, cx, top - it / 2, 0.098, ICON)
        put(word, cx, top - it - 0.022, FS_XS, INK, v="cap")
    obs_x, obs_y0, obs_y1 = x1, y - oh_, y            # the card's right edge, where the observation leaves it
    y -= oh_ + 0.06
    rounded(x0, y - 0.14, 0.14, 0.14, ROW_FC, ROW_EC, 0.5, z=3, rad=0.035)
    icon("route", x0 + 0.07, y - 0.07, 0.09, ICON)
    put("The Same Paths for Every Agent", x0 + 0.20, y - 0.07, FS, INK, h="left")

    # ---- panel 2: the agent ----
    x0, x1 = px[1] + PAD, px[1] + P_W[1] - PAD
    y = TOP
    bd, ph = 0.108, 0.148
    pw = {p: 0.018 + bd + 0.038 + width(n, FS, "bold") + 0.055 for p, (n, _) in PERSONAS.items()}
    sep = (x1 - x0 - sum(pw.values())) / 2
    qx = x0
    for p, (name, glyph) in PERSONAS.items():
        rounded(qx, y - ph, pw[p], ph, PILL[p], COL[p], 0.7, z=4, rad=0.04)
        box(f"the pill {name}", qx, y - ph, pw[p], ph, owner=("pill", name))
        ax.add_patch(Circle((qx + 0.018 + bd / 2, y - ph / 2), bd / 2, fc=COL[p], ec="none", zorder=5))
        things.append((f"the badge of {name}", "circle", ((qx + 0.018 + bd / 2, y - ph / 2), bd / 2), None))
        pi.draw(ax, glyph, qx + 0.018 + bd / 2, y - ph / 2, 0.066, "white", z=6, weight=2.4)
        put(name, qx + 0.018 + bd + 0.038, y - ph / 2, FS, TXT[p], "bold", h="left", owner=("pill", name))
        qx += pw[p] + sep
    y -= ph + PILL_GAP

    # the call: the system prompt, the history in one experiment, the day's message
    cw = 0.88                                         # the cards' width
    rh, rgap, cpad, thh = 0.125, 0.018, 0.042, 0.135

    def card(title, glyph, top, rows):
        """A part of the call that is a prompt: a white card with its icon and name, and a tile for each part."""
        h = cpad + thh + len(rows) * rh + (len(rows) - 1) * rgap + cpad
        rounded(x0, top - h, cw, h, BOX_FC, BOX_EC, 0.6, z=2, rad=0.04)
        edges(f"the card {title}", x0, top - h, cw, h)
        hm = top - cpad - thh / 2 + 0.019             # the header's middle line
        icon(glyph, x0 + cpad + 0.052, hm, 0.10, INK)
        put(title, x0 + cpad + 0.125, hm + 0.003, FS_HEAD, INK, "bold", h="left")
        ys = {}
        ry = top - cpad - thh
        for s, g, varied in rows:
            tile(s, g, x0 + cpad, ry - rh, cw - 2 * cpad, rh, varied)
            ys[s] = ry - rh / 2
            ry -= rh + rgap
        return top - h, ys

    sp_top = y
    sp_bot, _ = card("System Prompt", "file-text", sp_top,
                     [("Persona", "user-round", True), ("Task", "clipboard-list", False),
                      ("Mandate", "scroll-text", True)])
    # The history is no prompt: the earlier days' messages and answers that one experiment adds to the call. It
    # is drawn as a stack of sheets, narrower than the cards and with a clear margin to each of them.
    hh, n_back, off = rh, 2, 0.021
    hw = 0.165 + width("History", FS) + 0.06
    hx = x0 + (cw - hw - n_back * off) / 2
    hy = sp_bot - HIST_GAP - n_back * off - hh       # the front sheet's foot; the sheets behind rise to the right
    for k in range(n_back, 0, -1):
        rounded(hx + k * off, hy + k * off, hw, hh, VAR_BACK[k - 1], VAR_BACK_EC, 0.55, z=3 - 0.1 * k, rad=0.03)
    box("the history's stack", hx, hy, hw + n_back * off, hh + n_back * off,
        owner=("tile", "History", round(hx, 3), round(hy, 3)))
    tile("History", "history", hx, hy, hw, hh, True)
    h_right, h_top = hx + hw + n_back * off, hy + hh + n_back * off
    dm_top = hy - HIST_GAP
    dm_bot, dm_rows = card("Day's Message", "message-square-text", dm_top,
                           [("Observation", "chart-candlestick", False), ("Portfolio", "wallet", False),
                            ("Mandate", "scroll-text", True)])
    spacing.append(("personas to the system prompt", PILL_GAP))
    spacing.append(("history to the system prompt", sp_bot - h_top))
    spacing.append(("history to the day's message", hy - dm_top))
    mid = (sp_top + dm_bot) / 2

    # the model, between the call and its answer
    mw, mh = 0.42, 0.50
    mx = x0 + cw + 0.17
    rounded(mx, mid - mh / 2, mw, mh, BOX_FC, BOX_EC, 0.6, z=2, rad=0.05)
    edges("the model", mx, mid - mh / 2, mw, mh)
    icon("cpu", mx + mw / 2, mid + 0.07, 0.19, INK, weight=1.8)
    put("Model", mx + mw / 2, mid - 0.14, FS_HEAD, INK, "bold")
    sp_mid, dm_mid = (sp_top + sp_bot) / 2, (dm_top + dm_bot) / 2
    jx = x0 + cw + 0.065                              # the call's parts join on one line before the model
    arrow([(x0 + cw, sp_mid), (jx, sp_mid), (jx, dm_mid), (x0 + cw, dm_mid)], "the call's joining line", head=False)
    ax.plot([h_right, jx], [mid, mid], color=VAR_EC, lw=0.8, zorder=5.5, dashes=(2.6, 1.6))
    things.append(("the line from the history", "seg", ((h_right, mid), (jx, mid)), None))
    arrow([(jx, mid), (mx, mid)], "the line into the model")

    # the answer: the cash share to hold after the day's trade, from 0 (all stock) to 1 (all cash)
    axx = mx + mw + 0.12
    aw, ah = x1 - axx, 1.02
    a_top, acx = mid + ah / 2, axx + (x1 - axx) / 2
    rounded(axx, a_top - ah, aw, ah, BOX_FC, BOX_EC, 0.6, z=2, rad=0.04)
    edges("the answer", axx, a_top - ah, aw, ah)
    put("Cash Share", acx, a_top - 0.085, FS_S, INK, "bold")
    icon("banknote", acx - 0.055, a_top - 0.225, 0.105, ICON)
    put("1", acx + 0.065, a_top - 0.225, FS, INK, "bold")
    icon("chart-candlestick", acx - 0.055, a_top - ah + 0.105, 0.105, ICON)
    put("0", acx + 0.065, a_top - ah + 0.105, FS, INK, "bold")
    gw = 0.076
    gx, g1, g0 = acx - gw / 2, a_top - 0.315, a_top - ah + 0.195
    rounded(gx, g0, gw, g1 - g0, BAR_FC, BAR_EC, 0.5, z=3, rad=0.03)
    box("the answer's scale", gx, g0, gw, g1 - g0)
    kn = g0 + 0.62 * (g1 - g0)
    rounded(gx, g0, gw, kn - g0, "#bdb3a6", z=3.2, rad=0.03)
    ax.add_patch(Circle((acx, kn), 0.052, fc="white", ec=INK, lw=0.9, zorder=5))
    things.append(("the scale's knob", "circle", ((acx, kn), 0.058), None))
    arrow([(mx + mw, mid), (axx, mid)], "the line from the model")

    # each day the harness trades the difference, and the next day's message carries the new portfolio
    ly, lcx = dm_bot - 0.14, x0 + cw / 2
    days = f"{F['T']} Days"
    bw, bh = 0.05 + 0.085 + 0.03 + width(days, FS_S) + 0.055, 0.145
    bx = (lcx + acx) / 2 - bw / 2
    arrow([(acx, a_top - ah), (acx, ly), (bx + bw, ly)], "the daily loop", head=False)
    arrow([(bx, ly), (lcx, ly), (lcx, dm_bot)], "the daily loop")
    spacing.append(("the loop's badge to the panel's foot", ly - bh / 2 - FOOT))
    rounded(bx, ly - bh / 2, bw, bh, ROW_FC, ROW_EC, 0.5, z=7, rad=0.05)
    box("the loop's badge", bx, ly - bh / 2, bw, bh, owner=("loop",))
    pi.draw(ax, "repeat", bx + 0.05 + 0.0425, ly, 0.082, ICON, z=8, weight=2.2)
    put(days, bx + 0.05 + 0.085 + 0.03, ly + 0.004, FS_S, INK, h="left", owner=("loop",))

    # the market's observation enters the day's message
    oy = dm_rows["Observation"]                       # one straight line, at the height of the tile it enters
    if not obs_y0 + 0.06 < oy < obs_y1 - 0.06:
        raise SystemExit("overview_figure: the observation's tile is not level with the straight part of its card's edge")
    spacing.append(("the observation's line above its card's middle", oy - (obs_y0 + obs_y1) / 2))
    arrow([(obs_x, oy), (x0 + cpad, oy)], "the observation's line")

    # ---- panel 3: the measures, in the first-page figure's words ----
    arrow([(x1, mid), (px[2], mid)], "the line to the measures")
    x0, x1 = px[2] + PAD, px[2] + P_W[2] - PAD
    y = TOP
    rp, ri = 0.06, 0.10                               # a ruler's margin in its card, and the icon at each end
    r0, r1 = x0 + rp + ri + 0.045, x1 - rp - ri - 0.045

    def ruler(sy, h=0.06):
        """The cash share, to scale, from all stock to all cash, with the three personas' bands. Every block of the
        panel has the same ruler, so the blocks differ only in what they mark on it."""
        ax.add_patch(Rectangle((r0, sy - h / 2), r1 - r0, h, fc=BAR_FC, ec=BAR_EC, lw=0.4, zorder=3))
        for p in PERSONAS:
            b0, b1 = F["bands"][p]
            ax.add_patch(Rectangle((r0 + b0 * (r1 - r0), sy - h / 2), (b1 - b0) * (r1 - r0), h, fc=COL[p],
                                   ec="none", zorder=3.1))
        for cx in (r0, r1 - 0.022):
            rounded(cx, sy - h / 2 - 0.016, 0.022, h + 0.032, INK, z=3.3, rad=0.006)
        box("a ruler", r0, sy - h / 2 - 0.016, r1 - r0, h + 0.032)
        icon("chart-candlestick", x0 + rp + ri / 2, sy, ri, ICON)       # 0: all stock, as on the agent's answer
        icon("banknote", x1 - rp - ri / 2, sy, ri, ICON)                # 1: all cash
        return lambda v: r0 + v * (r1 - r0)

    lo, hi = F["corner"]
    for kind, title, glyph, label in (("extreme", "At an Extreme", "move-horizontal", "A Run's Mean Cash Share"),
                                      ("band", "Outside the Band", "ruler", "A Day's Cash Share")):
        rounded(x0, y - M_H, x1 - x0, M_H, BOX_FC, BOX_EC, 0.6, z=2, rad=0.04)
        edges(f"the measure {kind}", x0, y - M_H, x1 - x0, M_H)
        hm = y - 0.095                                # the header's middle line
        icon(glyph, x0 + rp + 0.05, hm, 0.10, INK)
        put(title, x0 + rp + 0.125, hm + 0.003, FS_HEAD, INK, "bold", h="left")
        sy = y - M_RULER
        SX = ruler(sy)
        if kind == "extreme":                         # the two ends that count, each with its threshold
            for v, s_, side in ((0.0, f"\u2264 {lo:.2f}", "left"), (1.0, f"\u2265 {hi:.2f}", "right")):
                sg = 1 if v == 0 else -1
                cx = SX(v) + sg * 0.011               # over the middle of the ruler's end
                ax.add_patch(Polygon([(cx, sy + 0.064), (cx - 0.027, sy + 0.118), (cx + 0.027, sy + 0.118)],
                                     closed=True, fc=INK, ec=INK, lw=0.3, joinstyle="round", zorder=5))
                box("an extreme's mark", cx - 0.027, sy + 0.064, 0.054, 0.054)
                put(s_, cx + sg * 0.05, sy + 0.097, FS_S, INK, h=side)
        else:                                         # one day outside its persona's band, and how far
            p, v = EXAMPLE
            b1 = F["bands"][p][1]
            if not v > b1:
                raise SystemExit("overview_figure: the band ruler's example lies inside its band")
            ax.add_patch(Circle((SX(v), sy), 0.036, fc="white", ec=COL[p], lw=1.1, zorder=5))
            things.append(("the day outside", "circle", ((SX(v), sy), 0.042), None))
            dy = sy + 0.10
            ax.plot([SX(b1), SX(v)], [dy, dy], color=COL[p], lw=0.9, zorder=4.5, solid_capstyle="butt")
            for xx in (SX(b1), SX(v)):
                ax.plot([xx, xx], [dy - 0.026, dy + 0.026], color=COL[p], lw=0.9, zorder=4.5, solid_capstyle="butt")
            box("the distance's bracket", SX(b1) - 0.006, dy - 0.026, SX(v) - SX(b1) + 0.012, 0.052)
            put("Distance", SX(v) + 0.045, dy, FS_S, TXT[p], h="left")
        put(label, (x0 + x1) / 2, sy - 0.13, FS_S, SOFT)
        y -= M_H + M_GAP

    # the phenomenon: under a mandate more runs lie at an extreme, the aggressive at all stock and the conservative
    # at all cash (sections/4_design.tex: the disposition carried "to the boundary of its action space")
    top, bot, hb = y, FOOT, 0.27
    rounded(x0, bot, x1 - x0, top - bot, BOX_FC, BOX_EC, 0.6, z=2, rad=0.045)
    dark = rounded(x0, bot, x1 - x0, top - bot, TAB_FC, TAB_FC, 0.6, z=2.1, rad=0.045)
    dark.set_clip_path(Rectangle((x0 - 0.02, top - hb), x1 - x0 + 0.04, hb + 0.02, transform=ax.transData))
    edges("the phenomenon's card", x0, bot, x1 - x0, top - bot)
    things.append(("the foot of the phenomenon's header", "seg", ((x0, top - hb), (x1, top - hb)), None))
    put(F["name"], (x0 + x1) / 2, top - 0.092, FS_HEAD + 0.4, "white", "bold")
    put("More Runs at an Extreme", (x0 + x1) / 2, top - 0.195, FS_S, "#efe9e1")
    mt = 0.135                                        # the mandate's tile, in the form it has in the prompts
    sy = (bot + top - hb) / 2 - (0.115 + mt / 2 - 0.046) / 2      # the ruler and the row over it, centered
    SX = ruler(sy)
    ay, cx = sy + 0.115, SX(0.5)
    rounded(cx - mt / 2, ay - mt / 2, mt, mt, VAR_FC, VAR_EC, 0.7, z=3, rad=0.03, dashed=True)
    icon("scroll-text", cx, ay, 0.088, VAR_TXT)
    for v, p in ((0.0, "ENTJ"), (1.0, "ISFJ")):
        sg = -1 if v == 0 else 1
        arrow([(cx + sg * (mt / 2 + 0.03), ay), (SX(v), ay)], "the push to an extreme", color=COL[p], lw=1.1)
    spacing.append(("under the phenomenon's header", top - hb - (ay + mt / 2)))
    spacing.append(("under the phenomenon's ruler", sy - 0.046 - bot))

    # ---- the strip: what the experiments vary, in the tiles of the parts they vary ----
    rounded(M, M, W - 2 * M, STRIP_H, CARD_FC, CARD_EC, 0.7, z=0.5, rad=0.07)
    edges("the strip", M, M, W - 2 * M, STRIP_H)
    sy, th3 = M + STRIP_H / 2, 0.165
    rounded(M + 0.07, sy - 0.09, 0.18, 0.18, VAR_FC, VAR_EC, 0.6, z=3, rad=0.045)
    icon("flask-conical", M + 0.16, sy, 0.11, VAR_TXT)
    items = [(f"{pn.word(F['n_exp'], cap=True)} Experiments Vary", None)]
    sx = M + 0.33
    sx += put(items[0][0], sx, sy, FS_HEAD, INK, "bold", h="left") + 0.14

    def vtile(x, name, word, rest=()):
        """A dashed orange tile, as the part's tile in the agent's panel, with what of it varies."""
        ws = [width(word, FS, "bold" if rest else "normal")] + [width(r, FS) for r in rest]
        w = 0.05 + 0.088 + 0.04 + ws[0] + sum(0.115 + q for q in ws[1:]) + 0.06
        rounded(x, sy - th3 / 2, w, th3, VAR_FC, VAR_EC, 0.7, z=3, rad=0.035, dashed=True)
        own = ("vtile", word)
        box(f"the tile {word}", x, sy - th3 / 2, w, th3, owner=own)
        pi.draw(ax, name, x + 0.05 + 0.044, sy, 0.088, VAR_TXT, z=6, weight=2.0)
        tx = x + 0.05 + 0.088 + 0.04
        tx += put(word, tx, sy + 0.005, FS, VAR_TXT, "bold" if rest else "normal", h="left", owner=own)
        for r in rest:
            ax.add_patch(Circle((tx + 0.0575, sy), 0.0085, fc=VAR_EC, ec="none", zorder=6))
            tx += 0.115 + put(r, tx + 0.115, sy + 0.005, FS, VAR_TXT, h="left", owner=own)
        return w

    sx += vtile(sx, "scroll-text", "Mandate", [n for n, _ in VARIED]) + 0.10
    sx += vtile(sx, "user-round", "Persona") + 0.10
    sx += vtile(sx, "history", "History")
    tail = f"{pn.word(F['n_models'], cap=True)} Models"
    tw3 = width(tail, FS, "bold")
    put(tail, W - M - 0.11, sy, FS, INK, "bold", h="right")
    icon("cpu", W - M - 0.11 - tw3 - 0.10, sy, 0.105, INK, weight=1.9)
    over = sx - (W - M - 0.11 - tw3 - 0.10 - 0.06 - 0.08)

    bad = check(texts, things, (W, H))
    if over > 0:
        bad.append(f"the strip's tiles run {over:.2f} in into the number of models")
    gaps = dict(spacing)                              # the margins the authors asked for, in inches
    if abs(gaps["history to the system prompt"] - gaps["history to the day's message"]) > 1e-6:
        bad.append("the history's two margins differ")
    if min(gaps["history to the system prompt"], gaps["history to the day's message"]) < 0.08:
        bad.append("the history is nearer than 0.08 in to a prompt card")
    if gaps["the loop's badge to the panel's foot"] < 0:
        bad.append(f"the daily loop runs {-gaps['the loop\'s badge to the panel\'s foot']:.3f} in under the panel's foot")
    print("spacing (in): " + "; ".join(f"{k} {v:.3f}" for k, v in spacing))
    if bad:
        if png is not None:
            fig.savefig(png, dpi=300)
        plt.close(fig)
        raise SystemExit("overview_figure: the drawing fails its checks, and no PDF is written:\n  " + "\n  ".join(bad))
    pf._save(fig, path, F)
    if png is not None:
        fig.savefig(png, dpi=300)
    plt.close(fig)
    return len(texts), len(things)


CAPTION_TEX = pn.PAPER / "sections" / "1_intro.tex"       # where the figure stands in the paper


def caption_problems(F):
    """The figure's caption in the paper: every number in it must be one the figure draws. None if the figure is
    not placed. The phrases are built from the values the drawing uses, as paper_numbers builds a section's."""
    text = pn.strip_comments(CAPTION_TEX.read_text(encoding="utf-8"))
    end = text.find("\\label{fig:overview}")
    start = text.rfind("\\caption{", 0, end)
    if end < 0 or start < 0:
        return None
    depth, k = 0, start + len("\\caption")
    for k in range(k, end):
        depth += {"{": 1, "}": -1}.get(text[k], 0)
        if depth == 0:
            break
    s = pn.flat(text[start + len("\\caption{"):k])
    sm = pn.masked(s)
    most = max(FIELD_GROUPS, key=lambda g: len(g[2]))                # the icon that stands for the most fields
    grouped = f"the {most[0].lower()} icon for {pn.word(len(most[2]))}"
    phrases = ["(1)", "(2)", "(3)",                                  # the panels' numbers
               f"{pn.word(len(SCENARIOS))} scenarios", f"{F['n_fields']} fields", f"{pn.word(len(FIELD_GROUPS))} icons",
               "from 0 (all stock) to 1 (all cash)", f"{F['T']} days", f"{pn.word(len(PERSONAS))} personas", grouped]
    covered = [sp for p in phrases for sp in pn.spans(s, p)]
    bad = []
    for rx in (pn.NUMBER, pn.NUMBER_WORDS):
        for m in rx.finditer(sm):
            if not any(a <= m.start() and m.end() <= b for a, b in covered):
                bad.append(f"the caption's '{m.group(0)}' is not a number the figure draws: "
                           f"...{s[max(0, m.start() - 40):m.end() + 25]}...")
    # What the caption has to give. The figure shows eight icons for 19 fields and numbers none of them, so the
    # caption must say that an icon may stand for several fields (the authors, 17 and 20 Dec 2026).
    for must in phrases[4:7] + ["stands for one or more related fields", grouped]:
        if must not in s:
            bad.append(f"the caption does not say '{must}'")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", type=Path, help="also write a 300 dpi preview here (outside the repository)")
    args = ap.parse_args()
    F = facts()
    print(f"{F['n_exp']} experiments, {F['n_models']} models; {F['T']} days, {F['n_fields']} fields in "
          f"{len(FIELD_GROUPS)} icons; the tiles' paths are seeds {[F['paths'][s]['seed'] for s, _ in SCENARIOS]}, "
          f"the median return of {F['n_seeds']} each; the phenomenon is named {F['name']!r}")
    n_text, n_things = draw(F, OUT, args.png)
    print(f"checks passed: {n_text} texts against one another and {n_things} lines, icons and boxes, at "
          f"{CLEAR * 72:.0f} pt or more")
    print("wrote", OUT.relative_to(pn.ROOT), f"({W:.2f} x {H:.3f} in)")
    cap = caption_problems(F)
    if cap is None:
        print("the figure is not placed in the paper: no caption to check")
    elif cap:
        raise SystemExit("overview_figure: the caption in the paper disagrees with the figure:\n  " + "\n  ".join(cap))
    else:
        print(f"the caption in {CAPTION_TEX.relative_to(pn.ROOT).as_posix()} states no number the figure does not draw")


if __name__ == "__main__":
    main()
