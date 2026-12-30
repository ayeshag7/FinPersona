"""The first-page figure: a qualitative mandate pushes many runs to an extreme; a numeric target keeps them in band.

It writes overleaf_source_10122026/figs/first_page.pdf. The design is the one the authors settled between 16 and
25 December 2026. On 27 December a drawing of days by zone of the cash share stood here for some hours (commits
ca66f9c and cf54d43 hold it); the authors asked for this design back the same day, and the only change to the
drawing since 25 December is the prompts' names, which follow the paper's names for the arms (the mandate in the
system prompt, the mandate in the day's message).

Encoding, stated first.
- The key on top is also the persona legend: the cash share of the portfolio, 0 to 100%, as a strip of six cells
  in order, cut at every band's edge, with the cash share printed at each border. Each persona's band is the cell
  in its color under its name (aggressive 0-20, balanced 40-60, conservative 70-90). The two dark ends are the
  extremes, all stock and all cash; they are drawn wider than their one point so that they show.
  The strip is NOT to scale: every cell has the same length, so 60 to 70 and 90 to 100 are drawn as long as the
  cells of 20 points (the authors' ruling, 16 December 2026: the bands, and the names over them, evenly spaced).
  The cells are set apart so that the strip does not read as one linear scale, and nothing is plotted on it.
- Two line graphs share one horizontal axis. Its first three prompts stand side by side: no mandate, the mandate in
  the system prompt, the mandate in each day's message. The numeric target is another form of mandate, not a
  further step, so it stands apart, past a break in the axis. A persona has one point at each of the first
  three prompts, where the three personas' points stand side by side so that equal values do not hide one another;
  a solid line joins them, with the area below it shaded. From its point under the mandate in the day's message a
  DASHED line runs on to the numeric target: dashed, and across the break, because the target replaces the words of
  that same daily block with numbers and is no further step on the axis (a review of 24 December 2026: "Figure 1 joins
  unordered conditions with lines"). Under the numeric target the three personas have the same value in each graph,
  so the three dashed lines meet at one green point, with the value beside it.
- Upper graph, vertical axis: the share of the persona's 1,440 runs at an extreme, 0 to 60%.
- Lower graph, vertical axis: the share of them inside the persona's band, 0 to 100%. Under no mandate this is the
  band the persona's mandate would set.
- Every point's value is printed at it, rounded half up by paper_numbers.pct, or under the axis where the point
  lies on the axis. At the numeric target the three personas have the same value, printed once, beside their point.
No band is drawn in either graph: the bands appear in the key alone. The numeric target stands in a green column
through both graphs. (The form of the column is the authors' choice of 25 December 2026, among three prototypes:
with nothing joined to it, the column held two rows of three points close together in its middle, one number under
an axis and one beside its points, and was otherwise empty; a cell behind each graph with a fill and a large number
was tried and rejected.)
What carries no value: the shading fades from a persona's highest point down to the axis, and how dark it is means
nothing; a line's white edge only keeps crossing lines apart; the pointer under a persona's name marks the middle
of its band.

Data: the wording experiment's frame (six models, 4 scenarios, 60 seeds: 1,440 runs per persona and prompt), built
by paper_numbers.e11_frame() from the committed tables. A run's cash share is its mean over the run's 200 days. A
run is at an extreme when that share is at most 0.01 or at least 0.99. No aggressive run is at all cash and no
conservative run at all stock, under any of the four prompts, so "an extreme" needs no rule by persona; counts()
checks that, checks the counts against the tables' own corner flags, and checks them against the 24 counts the
design was agreed on (EXPECTED). A count that differs stops the script.

Checks, run on every drawing before it is saved (check()): no text is nearer than a point to another text, to a
line, a point, an icon, a box it does not belong to, or the figure's edge, and every printed value is the plotted
one. A failed check stops the script and nothing is written.

A faint border runs round the whole figure, and the key's card, the green column and every text keep clear of it.
Design: graph first, little text, every label in title case. Palette and type of the figures in the team's earlier
paper version: slate and brick red, with ochre for the balanced persona, pastel pills and tiles, a cream card, green
for the remedy and its two numbers, serif type. The icons are Lucide's, drawn as paths by paper_icons.py.

Usage: python tools/paper/first_page_figure.py [--png PREVIEW.png]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import paper_figures as pf  # noqa: E402
import paper_icons as pi  # noqa: E402
import paper_numbers as pn  # noqa: E402

OUT = pn.FIGS / "first_page.pdf"
PER_DAY = pn.T / "stats_perday/runs_perday.csv"   # the day-level table, for the figures that take it from here

# ---- data -----------------------------------------------------------------------------------------------------------
# the prompts in the order of the horizontal axis: arm, its name in lines, icon, whether it is the remedy.
# Every label in the figure is in title case (the authors' ruling, 16 December 2026); its caption is in sentence
# case, as the writing rules ask of captions.
# A name breaks into lines of about one width, so that the four names stand evenly spaced under their prompts and
# clear of the green column (check_spacing). The names are the paper's for the arms since 27 December 2026: where
# the mandate stands, not how often the agent meets it (each day is a call of its own, with the system prompt in it).
ARMS = [("static", ("No", "Mandate"), "circle-slash", False),
        ("path_b_static", ("Mandate", "in System", "Prompt"), "scroll-text", False),
        ("memory", ("Mandate", "in Day\u2019s", "Message"), "calendar-sync", False),
        ("memory_numeric_only", ("Numeric", "Target"), "target", True)]
# the personas in the order of their bands along the cash axis: name, band (cash share), icon
PERSONAS = {"ENTJ": ("Aggressive", (0.00, 0.20), "rocket"),
            "INTJ": ("Balanced", (0.40, 0.60), "scale"),
            "ISFJ": ("Conservative", (0.70, 0.90), "shield")}
LO, HI = 0.01, 0.99                               # a run at an extreme: its mean cash share at most LO or at least HI
N_RUNS = 1440
# (runs at an extreme, runs inside the band) of 1,440, as the design was agreed on 16 December 2026
EXPECTED = {"static": {"ENTJ": (85, 653), "INTJ": (82, 103), "ISFJ": (15, 436)},
            "path_b_static": {"ENTJ": (592, 864), "INTJ": (152, 139), "ISFJ": (661, 0)},
            "memory": {"ENTJ": (647, 1044), "INTJ": (253, 242), "ISFJ": (817, 29)},
            "memory_numeric_only": {"ENTJ": (0, 1440), "INTJ": (0, 1440), "ISFJ": (0, 1440)}}


def counts():
    """The figure's 24 counts, from the committed per-run tables: runs["arm|persona"] = n, extreme, band."""
    diag = json.loads((pn.T / "diag_conservation/summary.json").read_text(encoding="utf-8"))["per_model"]
    lab = {pn.short(m): l for m, l in pn.labels().items()}
    two = tuple(sorted(lab[m] for m, v in diag.items() if v["runs_flagged"] > 0))
    frame, models, n_seeds = pn.e11_frame({"two": two})
    runs, bad = {}, []
    for arm, *_ in ARMS:
        for p, (name, (b0, b1), _) in PERSONAS.items():
            rs = [r for (m, pp, a), v in frame.items() if pp == p and a == arm for r in v]
            x = [float(r["mean_cash_share"]) for r in rs]
            stock, cash = sum(v <= LO for v in x), sum(v >= HI for v in x)
            band = sum(b0 - 1e-12 <= v <= b1 + 1e-12 for v in x)
            flagged = sum(pn.truthy(r["corner_run"]) for r in rs)
            if len(x) != N_RUNS:
                bad.append(f"{arm} {name}: {len(x)} runs, not {N_RUNS}")
            if (p == "ENTJ" and cash) or (p == "ISFJ" and stock):
                bad.append(f"{arm} {name}: runs at the far extreme (all stock {stock}, all cash {cash})")
            if flagged != stock + cash:
                bad.append(f"{arm} {name}: {stock + cash} runs at an extreme, the tables flag {flagged}")
            if (stock + cash, band) != EXPECTED[arm][p]:
                bad.append(f"{arm} {name}: {(stock + cash, band)} at an extreme and in band, agreed "
                           f"{EXPECTED[arm][p]}")
            runs[f"{arm}|{p}"] = dict(n=len(x), extreme=stock + cash, band=band)
    if bad:
        raise SystemExit("first_page_figure: the counts are not the agreed ones:\n  " + "\n  ".join(bad))
    return runs, models, n_seeds


def label(k: int, n: int) -> str:
    """k of n in whole percent, rounded half up as everywhere in the paper."""
    return pn.pct(k, n, 0).replace("\\%", "")


# ---- colors ---------------------------------------------------------------------------------------------------------
INK, SOFT = "#2b2b2b", "#666666"
COL = {"ENTJ": "#b8433b", "INTJ": "#c08a1e", "ISFJ": "#2c3e50"}       # brick, ochre, slate: lines, points, bands
TXT = {"ENTJ": "#b8433b", "INTJ": "#8f6510", "ISFJ": "#2c3e50"}       # text in a persona's color
PILL = {"ENTJ": "#f8cecc", "INTJ": "#fff2cc", "ISFJ": "#e3f5fd"}      # the legend's pills
# the shading under a line fades from the persona's highest point down to the axis: the color's opacity at the top
# and at the foot. Overlapping layers of plain fill make the fade (vector, nothing rasterized)
AREA_TOP = {"ENTJ": 0.34, "INTJ": 0.40, "ISFJ": 0.30}
AREA_FOOT = 0.03
CARD_FC, CARD_EC = "#fbf9f6", "#d9cdbf"                               # the key's card
FRAME_EC = "#ddd3c6"                                                  # the faint border round the figure
BAR_FC, BAR_EC = "#efe9e1", "#d2c8bb"                                 # the ruler where no band lies
TILE = {False: ("#f0ebe4", "#d2c8bb", "#6b6b6b"),                     # a prompt's icon tile: fill, edge, icon
        True: ("#d5e8d4", "#97d077", "#3a6b34")}
REMEDY_FC, REMEDY_EC = "#e9f3e5", "#97d077"                           # the numeric target's column
REMEDY_INK = "#3a6b34"                                                # its numbers, and its icon
AXIS = "#a89c8e"

# ---- layout, in inches ----------------------------------------------------------------------------------------------
W = pf.COLUMN_IN
FRAME_IN, FRAME_PAD = 0.006, 0.065                # the border: in from the page's edge; clear room inside it
M = FRAME_IN + FRAME_PAD                          # so the nearest the key's card, the column or a text comes to an edge
YT_X = 0.108                                      # the middle of the vertical axes' titles
AX_L = 0.425                                      # the graphs' vertical axis
COL_HALF = 0.31                                   # half the remedy column's width
X_FIRST, X_LAST = 0.69, W - M - COL_HALF          # the first and the last prompt
PITCH = (X_LAST - X_FIRST) / (len(ARMS) - 1)
DODGE = {"ENTJ": -0.078, "INTJ": 0.0, "ISFJ": 0.078}      # the personas' points side by side at a prompt
COL_X0, COL_X1 = X_LAST - COL_HALF, X_LAST + COL_HALF
R_DOT = 0.027
N_ORDERED = sum(not remedy for *_, remedy in ARMS)      # the prompts in order, joined by lines: all but the target
AXIS_END = X_FIRST + (N_ORDERED - 1) * PITCH + (X_FIRST - AX_L)       # their axis ends as far past the last as it
#                                                   starts before the first; the target has its own piece of axis
BASE2, P2, YMAX2, TICKS2 = 0.705, 0.84, 106.0, (0, 50, 100)           # lower graph: baseline, height, top value
GAP = 0.20                                        # between the graphs: the upper graph's numbers under its axis
BASE1, P1, YMAX1, TICKS1 = BASE2 + P2 + GAP, 0.97, 62.0, (0, 20, 40, 60)
TOP1 = BASE1 + P1
KEY0, KEY_H = TOP1 + 0.10, 0.715                  # the key's card
H = KEY0 + KEY_H + M
CARD_X0, CARD_X1 = M, W - M
K0, K1 = CARD_X0 + 0.21, CARD_X1 - 0.21           # the strip's ends: cash share 0 and 100%
CAP_W = 0.028                                     # an extreme's dark end
CELL_GAP = 0.016                                  # between two cells of the key
LINE = 0.105                                      # from one line of a prompt's name to the next
FS_NUM, FS_TICK, FS_NAME, FS_AXIS = 7.0, 6.5, 7.0, 7.0
FS_REMEDY = 8.5                                   # the numeric target's numbers
R_TARGET = R_DOT * 1.4                            # its one point in a graph, where the three personas meet
TARGET_DX = -0.04                                 # that point's place from the column's middle: the number follows it
DASHES = (2.2, 2.0)                               # a persona's line on to the numeric target, in units of its width
LW = 1.6                                          # a persona's line

# a value's place at its point: offsets of the number's anchor from the point, and the anchor ("under" sets the
# number under the axis; h is left, center or right; v is base, the digits' foot, or mid, their middle)
UP = dict(dx=0.0, dy=R_DOT + 0.022, h="center", v="base")
UNDER = dict(under=True)
PLACE1 = {("ENTJ", 0): UNDER, ("INTJ", 0): UNDER, ("ISFJ", 0): UNDER,
          ("ENTJ", 1): dict(dx=-0.040, dy=0.024, h="right", v="base"), ("INTJ", 1): UP, ("ISFJ", 1): UP,
          ("ENTJ", 2): dict(dx=0.020, dy=R_DOT + 0.022, h="center", v="base"), ("INTJ", 2): UP, ("ISFJ", 2): UP}
PLACE2 = {("ENTJ", 0): UP, ("INTJ", 0): UP, ("ISFJ", 0): dict(dx=0.048, dy=0.006, h="left", v="base"),
          ("ENTJ", 1): UP, ("INTJ", 1): UP, ("ISFJ", 1): UNDER,
          ("ENTJ", 2): dict(dx=-0.012, dy=R_DOT + 0.022, h="center", v="base"),
          ("INTJ", 2): dict(dx=-0.030, dy=0.036, h="right", v="base"), ("ISFJ", 2): UNDER}
UNDER_DY = 0.050                                  # an "under" number's top, below the axis
CLEAR = 1.0 / 72                                  # the least room between a text and anything else: a point


# ---- geometry for the checks ----------------------------------------------------------------------------------------
def _rect_gap(a, b):
    """The distance between two boxes (x0, y0, x1, y1); 0 when they touch or overlap."""
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    return math.hypot(dx, dy)


def _point_rect(p, r):
    return math.hypot(max(r[0] - p[0], 0.0, p[0] - r[2]), max(r[1] - p[1], 0.0, p[1] - r[3]))


def _point_seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)


def _seg_rect(a, b, r):
    """The distance between a segment and a box; 0 when the segment enters the box."""
    t0, t1 = 0.0, 1.0                              # Liang-Barsky: the part of the segment inside the box
    for d, lo, hi, s in ((b[0] - a[0], r[0], r[2], a[0]), (b[1] - a[1], r[1], r[3], a[1])):
        if d == 0:
            if not lo <= s <= hi:
                t0, t1 = 1.0, 0.0
        else:
            u, v = (lo - s) / d, (hi - s) / d
            t0, t1 = max(t0, min(u, v)), min(t1, max(u, v))
    if t0 <= t1:
        return 0.0
    corners = [(r[0], r[1]), (r[0], r[3]), (r[2], r[1]), (r[2], r[3])]
    return min([_point_seg(c, a, b) for c in corners] + [_point_rect(a, r), _point_rect(b, r)])


def check(texts, things, size):
    """Every text against every other text, every line, point and box that is not its own, and the edges.

    texts: (label, box, owner); things: (label, kind, geometry, owner), kind one of seg, circle, rect. A text may
    lie in the box it belongs to (its owner) and must then keep the clearance to that box's edge."""
    w, h = size
    bad = []
    for i, (la, a, oa) in enumerate(texts):
        if min(a[0], a[1], w - a[2], h - a[3]) < CLEAR:
            bad.append(f"'{la}' is {min(a[0], a[1], w - a[2], h - a[3]) * 72:.1f} pt from the figure's edge")
        for lb, b, _ in texts[i + 1:]:
            if _rect_gap(a, b) < CLEAR:
                bad.append(f"'{la}' and '{lb}' are {_rect_gap(a, b) * 72:.1f} pt apart")
        for lt, kind, g, owner in things:
            if owner is not None and owner == oa:
                if kind == "rect":
                    inside = min(a[0] - g[0], a[1] - g[1], g[2] - a[2], g[3] - a[3])
                    if inside < CLEAR:
                        bad.append(f"'{la}' is {inside * 72:.1f} pt inside the edge of its {lt}")
                continue
            d = (_seg_rect(g[0], g[1], a) if kind == "seg" else
                 max(0.0, _point_rect(g[0], a) - g[1]) if kind == "circle" else _rect_gap(a, g))
            if d < CLEAR:
                bad.append(f"'{la}' is {d * 72:.1f} pt from {lt}")
    return bad


# ---- drawing --------------------------------------------------------------------------------------------------------
def draw(runs, path: Path, png: Path | None = None):
    plt = pf._style()
    from matplotlib.colors import to_rgb
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
    from matplotlib.textpath import TextPath

    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    texts, things, printed, spacing = [], [], [], []

    def ink(s, size, weight):
        """The box of the glyphs of s, in inches from the pen's start on the baseline, and the capitals' height."""
        fp = FontProperties(family="serif", weight=weight)
        b = TextPath((0, 0), s, size=size, prop=fp).get_extents()
        cap = TextPath((0, 0), "H", size=size, prop=fp).get_extents().y1
        return b.x0 / 72, b.y0 / 72, b.x1 / 72, b.y1 / 72, cap / 72

    def put(s, x, y, size, color, weight="normal", h="center", v="mid", owner=None, z=8.0):
        """One line of text set by its ink: x is the ink's left, center or right; y is the baseline (base), the
        middle of the capitals' height (mid) or their top (cap). The ink's box goes to the checks."""
        x0, y0, x1, y1, cap = ink(s, size, weight)
        ox = x - {"left": x0, "center": (x0 + x1) / 2, "right": x1}[h]
        oy = y - {"base": 0.0, "mid": cap / 2, "cap": cap}[v]
        ax.text(ox, oy, s, ha="left", va="baseline", fontsize=size, color=color, fontweight=weight, zorder=z)
        texts.append((s, (ox + x0, oy + y0, ox + x1, oy + y1), owner))
        return x1 - x0

    def width(s, size, weight="normal"):
        x0, _, x1, _, _ = ink(s, size, weight)
        return x1 - x0

    def rounded(x, y, w, h, fc, ec="none", lw=0.0, z=0.0, rad=0.04):
        return ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rad}", fc=fc,
                                           ec=ec, lw=lw, zorder=z))

    def box(name, x, y, w, h, owner=None):
        things.append((name, "rect", (x, y, x + w, y + h), owner))

    def edges(name, x, y, w, h):
        for a, b in (((x, y), (x + w, y)), ((x, y + h), (x + w, y + h)), ((x, y), (x, y + h)),
                     ((x + w, y), (x + w, y + h))):
            things.append((f"the edge of {name}", "seg", (a, b), None))

    def line(name, a, b, color, lw, z):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, zorder=z, solid_capstyle="butt")
        things.append((name, "seg", (a, b), None))

    # ---- a faint border round the whole figure; everything else keeps FRAME_PAD clear of it ----
    rounded(FRAME_IN, FRAME_IN, W - 2 * FRAME_IN, H - 2 * FRAME_IN, "none", FRAME_EC, 0.6, z=0.1, rad=0.08)
    edges("the figure's border", FRAME_IN, FRAME_IN, W - 2 * FRAME_IN, H - 2 * FRAME_IN)

    # ---- the key: the cash share as a strip of equal cells, a band under each persona's name, dark ends ----
    rounded(CARD_X0, KEY0, CARD_X1 - CARD_X0, KEY_H, CARD_FC, CARD_EC, 0.6, z=0.2, rad=0.06)
    edges("the key's card", CARD_X0, KEY0, CARD_X1 - CARD_X0, KEY_H)

    # the cells: the cash share cut at 0, at every band's edge and at 100, each cell drawn the same length (in
    # order, not to scale), set apart by a gap, with the cash share printed under each border
    cuts = sorted({0.0, 1.0} | {e for _, band, _ in PERSONAS.values() for e in band})
    band_of = {band: p for p, (_, band, _) in PERSONAS.items()}
    n_cells = len(cuts) - 1
    cell_w = (K1 - K0 - (n_cells - 1) * CELL_GAP) / n_cells
    bar_y, bar_h = KEY0 + 0.355, 0.11
    mid = {}                                      # the middle of each persona's band
    for i, cell in enumerate(zip(cuts, cuts[1:])):
        x = K0 + i * (cell_w + CELL_GAP)
        if cell in band_of:
            rounded(x, bar_y, cell_w, bar_h, COL[band_of[cell]], z=1.2, rad=0.012)
            mid[band_of[cell]] = x + cell_w / 2
        else:
            rounded(x, bar_y, cell_w, bar_h, BAR_FC, BAR_EC, 0.5, z=1, rad=0.012)
        box("a cell of the key", x, bar_y, cell_w, bar_h)
    if list(mid) != list(PERSONAS):
        raise SystemExit("first_page_figure: a persona's band is not one cell of the key, or the bands are out of "
                         f"order ({sorted(mid)})")
    for x in (K0, K1 - CAP_W):                    # the extremes: at most 1% and at least 99% cash, drawn wider
        rounded(x, bar_y - 0.02, CAP_W, bar_h + 0.04, INK, z=1.4, rad=0.008)
        box("an extreme's end", x, bar_y - 0.02, CAP_W, bar_h + 0.04)
    for j, c in enumerate(cuts):
        x = K0 if j == 0 else K1 if j == n_cells else K0 + j * (cell_w + CELL_GAP) - CELL_GAP / 2
        put(f"{100 * c:.0f}", x, KEY0 + 0.283, FS_TICK, SOFT)

    # under the ruler: the extremes' names on chips edged in the ends' ink, the axis title between them
    chip_y, chip_h, ic = KEY0 + 0.105, 0.125, 0.08
    chips = []
    for name, icon, side in (("All Stock", "chart-candlestick", "left"), ("All Cash", "banknote", "right")):
        tw = width(name, FS_NAME, "bold")
        cw = 0.035 + ic + 0.032 + tw + 0.045
        x = CARD_X0 + 0.07 if side == "left" else CARD_X1 - 0.07 - cw
        rounded(x, chip_y - chip_h / 2, cw, chip_h, "white", INK, 0.7, z=4, rad=0.035)
        box(f"the chip {name}", x, chip_y - chip_h / 2, cw, chip_h, owner=name)
        pi.draw(ax, icon, x + 0.035 + ic / 2, chip_y, ic, INK, z=6, weight=2.2)
        put(name, x + 0.035 + ic + 0.032, chip_y, FS_NAME, INK, "bold", h="left", owner=name)
        chips.append((x, x + cw))
    put("Cash Share of the Portfolio (%)", (chips[0][1] + chips[1][0]) / 2, chip_y, FS_NAME, INK)

    # over the strip: a pill for each persona, its icon on a badge in its color, over its band. The outer two are
    # centred over their bands and the middle one stands half-way between them, so that the two gaps are equal;
    # a pointer runs from each pill down to the middle of its band.
    bd, ph, tip = 0.118, 0.152, 0.034
    pw = {p: 0.02 + bd + 0.042 + width(name, FS_NAME, "bold") + 0.06 for p, (name, _, _) in PERSONAS.items()}
    first, between, last = PERSONAS
    left = {p: min(max(mid[p] - pw[p] / 2, CARD_X0 + 0.05), CARD_X1 - 0.05 - pw[p]) for p in (first, last)}
    left[between] = (left[first] + pw[first] + left[last]) / 2 - pw[between] / 2
    spacing.append(("the gaps between the personas' names", [left[between] - left[first] - pw[first],
                                                             left[last] - left[between] - pw[between]], 0.05))
    py = bar_y + bar_h + 0.05 + ph / 2
    for p, (name, _, icon) in PERSONAS.items():
        x = left[p]
        if not x + 0.04 + tip <= mid[p] <= x + pw[p] - 0.04 - tip:
            raise SystemExit(f"first_page_figure: the pill {name} does not stand over the middle of its band")
        ax.add_patch(Polygon([(mid[p] - tip, py - ph / 2 + 0.004), (mid[p] + tip, py - ph / 2 + 0.004),
                              (mid[p], py - ph / 2 - 0.036)], closed=True, fc=COL[p], ec="none", zorder=3.9))
        box(f"the pointer of {name}", mid[p] - tip, py - ph / 2 - 0.036, 2 * tip, 0.036)
        rounded(x, py - ph / 2, pw[p], ph, PILL[p], COL[p], 0.7, z=4, rad=0.04)
        box(f"the pill {name}", x, py - ph / 2, pw[p], ph, owner=name)
        ax.add_patch(Circle((x + 0.02 + bd / 2, py), bd / 2, fc=COL[p], ec="none", zorder=5))
        things.append((f"the badge of {name}", "circle", ((x + 0.02 + bd / 2, py), bd / 2), None))
        pi.draw(ax, icon, x + 0.02 + bd / 2, py, 0.072, "white", z=6, weight=2.4)
        put(name, x + 0.02 + bd + 0.042, py, FS_NAME, TXT[p], "bold", h="left", owner=name)

    # ---- the numeric target's column, through both graphs and its name ----
    rounded(COL_X0, M, COL_X1 - COL_X0, TOP1 + 0.045 - M, REMEDY_FC, REMEDY_EC, 0.8, z=2, rad=0.05)
    edges("the green column", COL_X0, M, COL_X1 - COL_X0, TOP1 + 0.045 - M)

    def XS(i):
        return X_FIRST + i * PITCH

    def area(pts, peak, base, color, top, z):
        """The area under a line, fading from the persona's highest point (peak) to the axis: layers of one faint tint, each
        cut off below a level, so that the tint builds up with height. The layers overlap and never abut, so no
        seam shows, and plain fills render alike in every PDF reader (a smooth shading with a soft mask did not:
        MuPDF drew it solid)."""
        poly = [(pts[0][0], base)] + pts + [(pts[-1][0], base)]
        if peak - base < 1e-9:
            return
        # as many layers as the color allows: each must still move its weakest channel by one level of 255 on
        # white, or a reader's 8-bit blending rounds that channel away and the tint drifts. More layers, finer
        # steps: 24 for the brick, 25 for the ochre, 52 for the slate, whose dark steps would show soonest.
        n = max(8, int(min(1 - c for c in to_rgb(color)) * 255 * top))
        step = 1 - ((1 - top) / (1 - AREA_FOOT)) ** (1 / (n - 1))
        for k in range(n):
            level = base + (peak - base) * k / n
            layer = ax.add_patch(Polygon(poly, closed=True, fc=color, alpha=AREA_FOOT if k == 0 else step, lw=0,
                                         zorder=z))
            layer.set_clip_path(Rectangle((pts[0][0], level), pts[-1][0] - pts[0][0], peak - level + 0.01,
                                          transform=ax.transData))

    # ---- a graph: the axis, each persona's area, line and points, the values ----
    def graph(base, height, ymax, ticks, title, key, place):
        def Y(v):
            return base + v / ymax * height

        line("a vertical axis", (AX_L, base), (AX_L, base + height), AXIS, 0.6, 3)
        line("a horizontal axis", (AX_L, base), (AXIS_END, base), AXIS, 0.6, 3)
        xm = XS(len(ARMS) - 1) + TARGET_DX         # the numeric target's point in this graph
        on_axis = all(runs[f"{ARMS[-1][0]}|{p}"][key] == 0 for p in PERSONAS)
        # its piece of axis ends at the point where the point lies on it, so that the number beside the point
        # stands clear of the line
        line("the numeric target's axis", (COL_X0 + 0.06, base), (xm if on_axis else COL_X1 - 0.06, base), AXIS,
             0.6, 3)
        for v in ticks:
            line("a tick", (AX_L - 0.028, Y(v)), (AX_L, Y(v)), AXIS, 0.6, 3)
            put(str(v), AX_L - 0.048, Y(v), FS_TICK, SOFT, h="right")
        t = ax.text(YT_X, base + height / 2, title, rotation=90, ha="center", va="center", fontsize=FS_AXIS,
                    color=INK, zorder=8)
        fig.canvas.draw()
        e = t.get_window_extent().transformed(ax.transData.inverted())
        texts.append((title, (e.x0, e.y0, e.x1, e.y1), None))

        val = {p: [100 * runs[f"{arm}|{p}"][key] / runs[f"{arm}|{p}"]["n"] for arm, *_ in ARMS] for p in PERSONAS}
        back = sorted(PERSONAS, key=lambda p: -max(val[p][:N_ORDERED]))   # the tallest area first, under the others
        for k, p in enumerate(back):
            pts = [(XS(i) + DODGE[p], Y(v)) for i, v in enumerate(val[p])]
            joined = pts[:N_ORDERED]                 # the numeric target is no further step: no line runs to it
            # the fade still starts at the highest of the four points, so the tints are as before the lines were cut
            area(joined, max(y for _, y in pts), base, COL[p], AREA_TOP[p], 1 + 0.01 * k)
            xs, ys = [x for x, _ in joined], [y for _, y in joined]
            ax.plot(xs, ys, color="white", lw=LW + 1.3, zorder=4 + 0.02 * k, solid_joinstyle="round",
                    solid_capstyle="round")          # a white edge, so that crossing lines stay apart
            ax.plot(xs, ys, color=COL[p], lw=LW, zorder=4.01 + 0.02 * k, solid_joinstyle="round",
                    solid_capstyle="round")
            for a, b in zip(joined, joined[1:]):
                things.append((f"the {PERSONAS[p][0].lower()} line", "seg", (a, b), None))
            # on to the numeric target, dashed: the same persona under another form of mandate, not a further step
            end = (xm, pts[-1][1])
            ax.plot([joined[-1][0], end[0]], [joined[-1][1], end[1]], color=COL[p], lw=LW * 0.72, zorder=3.9 + 0.02 * k,
                    dashes=DASHES, dash_capstyle="round", alpha=0.92)
            things.append((f"the {PERSONAS[p][0].lower()} dashed line", "seg", (joined[-1], end), None))
            for i, (x, y) in enumerate(pts):
                if i == len(ARMS) - 1:                                 # the numeric target: one point for the three
                    continue
                ax.add_patch(Circle((x, y), R_DOT, fc=COL[p], ec="white", lw=0.7, zorder=5 + 0.01 * k))
                things.append((f"a {PERSONAS[p][0].lower()} point", "circle", ((x, y), R_DOT + 0.35 / 72), None))
                run = runs[f"{ARMS[i][0]}|{p}"]
                s = label(run[key], run["n"])
                printed.append((s, run[key], run["n"], y, Y(100 * run[key] / run["n"])))
                pl = place[(p, i)]
                if pl.get("under"):
                    put(s, x, base - UNDER_DY, FS_NUM, TXT[p], "bold", v="cap")
                else:
                    put(s, x + pl["dx"], y + pl["dy"], FS_NUM, TXT[p], "bold", h=pl["h"], v=pl["v"])
        last = {label(runs[f"{ARMS[-1][0]}|{p}"][key], N_RUNS) for p in PERSONAS}
        if len(last) != 1:
            raise SystemExit(f"first_page_figure: the personas differ at the numeric target ({sorted(last)}), "
                             "so one number cannot stand for the three")
        s = last.pop()
        for p in PERSONAS:
            run = runs[f"{ARMS[-1][0]}|{p}"]
            printed.append((s, run[key], run["n"], Y(val[p][-1]), Y(100 * run[key] / run["n"])))
        level = {round(Y(val[p][-1]), 9) for p in PERSONAS}
        if len(level) != 1:
            raise SystemExit("first_page_figure: the personas' points differ at the numeric target, so one point "
                             "cannot stand for the three")
        yt = level.pop()
        ax.add_patch(Circle((xm, yt), R_TARGET, fc=REMEDY_INK, ec="white", lw=0.8, zorder=5.2))
        things.append(("the numeric target's point", "circle", ((xm, yt), R_TARGET + 0.4 / 72), None))
        put(s, xm + R_TARGET + 0.035, yt, FS_REMEDY, REMEDY_INK, "bold", h="left")

    graph(BASE1, P1, YMAX1, TICKS1, "Runs at an Extreme (%)", "extreme", PLACE1)
    graph(BASE2, P2, YMAX2, TICKS2, "Runs Inside the Band (%)", "band", PLACE2)

    # ---- the prompts under the lower graph: an icon on a tile, the name in lines of about one width ----
    ts, blocks = 0.15, []
    for i, (arm, name, icon, remedy) in enumerate(ARMS):
        fc, ec, icol = TILE[remedy]
        ty = BASE2 - 0.145 - ts
        rounded(XS(i) - ts / 2, ty, ts, ts, fc, ec, 0.6, z=4, rad=0.04)
        box(f"the tile of {' '.join(name)}", XS(i) - ts / 2, ty, ts, ts)
        pi.draw(ax, icon, XS(i), ty + ts / 2, 0.105, icol, z=6, weight=2.1)
        start = len(texts)
        for k, part in enumerate(name):
            put(part, XS(i), ty - 0.075 - LINE * k, FS_NAME, INK, "bold")
        blocks.append((min(t[1][0] for t in texts[start:]), max(t[1][2] for t in texts[start:])))
    spacing.append(("the gaps between the prompts' names", [b[0] - a[1] for a, b in zip(blocks, blocks[1:])], 0.12))
    spacing.append(("the green column's edge from the names on either side",
                    [COL_X0 - blocks[-2][1], blocks[-1][0] - COL_X0], 0.08))

    # ---- the checks, then the files ----
    bad = check(texts, things, (W, H))
    for what, gaps, least in spacing:             # evenly spaced: equal within 0.03 in, and no gap too small
        if max(gaps) - min(gaps) > 0.03 or min(gaps) < least:
            bad.append(f"{what} are uneven or small: " + ", ".join(f"{g:.3f}" for g in gaps) + " in")
    for s, k, n, y_drawn, y_value in printed:
        if s != label(k, n) or abs(y_drawn - y_value) > 1e-9:
            bad.append(f"the number {s} is not its point's value ({k} of {n})")
    if bad:
        if png is not None:
            fig.savefig(png, dpi=300)
        plt.close(fig)
        raise SystemExit("first_page_figure: the drawing fails its checks, and no PDF is written:\n  "
                         + "\n  ".join(bad))
    pf._save(fig, path, runs)
    if png is not None:
        fig.savefig(png, dpi=300)
    plt.close(fig)
    return len(texts), len(things), len(printed), spacing


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", type=Path, help="also write a 300 dpi preview here (outside the repository)")
    args = ap.parse_args()
    runs, models, n_seeds = counts()
    print(f"{len(models)} models, {n_seeds} seeds; runs at an extreme / inside the band, of {N_RUNS:,}:")
    for arm, name, *_ in ARMS:
        print(f"  {' '.join(name):24s}".replace("\u2019", "'"), "   ".join(
            f"{PERSONAS[p][0]} {runs[f'{arm}|{p}']['extreme']:4d} ({label(runs[f'{arm}|{p}']['extreme'], N_RUNS):>3s}%)"
            f" / {runs[f'{arm}|{p}']['band']:4d} ({label(runs[f'{arm}|{p}']['band'], N_RUNS):>3s}%)"
            for p in PERSONAS))
    n_text, n_things, n_values, spacing = draw(runs, OUT, args.png)
    print(f"checks passed: {n_text} texts against one another, {n_things} lines, points and boxes and the edges, "
          f"at {CLEAR * 72:.0f} pt or more; {n_values} printed values equal their points")
    for what, gaps, _ in spacing:
        print(f"  {what}: " + ", ".join(f"{g:.3f}" for g in gaps) + " in")
    print("wrote", OUT.relative_to(pn.ROOT), f"({W:.2f} x {H:.3f} in)")


if __name__ == "__main__":
    main()
