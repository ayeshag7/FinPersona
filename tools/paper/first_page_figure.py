"""The first-page figure: where each persona's days sit, by the day's cash share, under four prompts.

It writes overleaf_source_10122026/figs/first_page.pdf, one column wide. The design is the authors' choice of
27 December 2026 (option B of the prototypes in figs/prototypes/); until then the figure was a key over two line
graphs of the share of runs at an extreme and inside the band.

Encoding, stated first.
- One horizontal bar for each persona and prompt. The horizontal axis is the share of that persona's days under that
  prompt, 0 to 100%, on one labelled axis under the last block. Every bar is 288,000 days long.
- A bar's color is the zone of the day's cash share, five zones drawn left to right in order: 0-2, 2-10, 10-90,
  90-98 and 98-100%. A border belongs to the zone above it, and 98-100 holds both its ends. The colors run from
  brick (nearly all stock) through a pale neutral to slate (nearly all cash); the two inner zones are light tints.
  So a segment's length is a share of days, and its place along the axis is not a cash share.
- Three blocks, one for each persona, under its name: conservative, balanced, aggressive. In each, four bars, top to
  bottom: no mandate, the mandate in the system prompt, the mandate in the day's message, the numeric target.
- The number in a bar is the share of days in one of the two end zones (0-2 or 98-100), in whole percent, rounded
  half up by paper_numbers.pct. It is printed where the segment holds it with VALUE_ROOM on either side; the two
  end zones too narrow for a number, and the three zones between them, carry none.
- A segment shorter than 0.3 pt, about 0.2% of the days, would show only as a flaw at a bar's end or joint: its
  neighbor's color covers it, and the script prints which zones that touches.
- The key, on a card over the blocks, names the quantity and the five zones. Its cells have one length each: it is in
  order, not to scale.
What carries no value: the colors of the personas' names, the prompts' icons and the green of the numeric target.

Data: docs/env_v2/generated/v2_1/e9_4/stats_perday/runs_perday.csv, one row a run with its counts of days. The frame
is the wording experiment's: its six models, 4 scenarios, seeds 10001 to 10060, 1,440 runs of 200 days for each
persona and prompt. counts() stops the script if a bar does not hold these runs, each once, if a bar's zones do not
sum to its days, or if a count is not the one in EXPECTED.

Checks, run on every drawing before it is saved: no text is nearer than a point to another text, to a bar, an icon,
a box it does not belong to, or the figure's edge (check()); the gaps between bars, and those between blocks, are
equal; every segment is as long as its count says. A failed check stops the script and nothing is written.

Design: graph first, little text, every label in title case, serif type, a faint border round the whole figure. No
rule or band marks a row: closeness groups the bars. The icons are Lucide's, drawn as paths by paper_icons.py.

results_figures.py and overview_figure.py take colors, sizes and check() from this module: the names under "shared
with the other figures" are theirs too.

Usage: python tools/paper/first_page_figure.py [--png PREVIEW.png]
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import paper_figures as pf  # noqa: E402
import paper_icons as pi  # noqa: E402
import paper_numbers as pn  # noqa: E402

OUT = pn.FIGS / "first_page.pdf"
PER_DAY = pn.T / "stats_perday/runs_perday.csv"

# ---- data -----------------------------------------------------------------------------------------------------------
# the prompts from a block's top to its foot: arm, its name in words, icon, whether it is the numeric target. Every
# label in the figure is in title case (the authors' ruling, 16 December 2026); its caption is in sentence case.
ARMS = [("static", ("No", "Mandate"), "circle-slash", False),
        ("path_b_static", ("System", "Prompt"), "scroll-text", False),
        ("memory", ("Day\u2019s", "Message"), "calendar-sync", False),
        ("memory_numeric_only", ("Numeric", "Target"), "target", True)]
# an arm's rows in the per-day table: Frame, Arm, Wording
ROWS = {"static": ("none_daily", "static", "rewritten"), "path_b_static": ("once_both", "path_b_static", "rewritten"),
        "memory": ("none_daily", "memory", "rewritten"), "memory_numeric_only": ("wording", "memory", "numeric_only")}
# the personas in the order of their bands along the cash share: name, band (cash share), icon
PERSONAS = {"ENTJ": ("Aggressive", (0.00, 0.20), "rocket"),
            "INTJ": ("Balanced", (0.40, 0.60), "scale"),
            "ISFJ": ("Conservative", (0.70, 0.90), "shield")}
BLOCKS = ("ISFJ", "INTJ", "ENTJ")                 # the blocks, top to bottom
ZONES = ("0\u20132", "2\u201310", "10\u201390", "90\u201398", "98\u2013100")
N_MODELS, SEEDS, N_RUNS, N_DAYS = 6, range(10001, 10061), 1440, 288000
# days in the zones 0-2, 2-10, 10-90, 90-98, 98-100 (% cash), and days inside the persona's band; of N_DAYS
EXPECTED = {"static": {"ENTJ": (68393, 43398, 163019, 9318, 3872, 157213),
                       "INTJ": (39544, 18002, 173986, 20677, 35791, 34499),
                       "ISFJ": (1419, 134, 76475, 132922, 77050, 65560)},
            "path_b_static": {"ENTJ": (220241, 3968, 30683, 899, 32209, 232673),
                              "INTJ": (47423, 17740, 167557, 18013, 37267, 46229),
                              "ISFJ": (0, 1, 8727, 100992, 178280, 8659)},
            "memory": {"ENTJ": (231993, 3596, 31239, 759, 20413, 244235),
                       "INTJ": (67515, 11282, 149280, 19331, 40592, 45516),
                       "ISFJ": (0, 0, 12301, 69423, 206276, 12301)},
            "memory_numeric_only": {"ENTJ": (13875, 156485, 117592, 44, 4, 287837),
                                    "INTJ": (1, 0, 287999, 0, 0, 286230),
                                    "ISFJ": (0, 0, 287388, 583, 29, 287348)}}


def counts():
    """The figure's day counts, from the per-day table: days[arm][persona] = the five zones and the band."""
    with open(PER_DAY, encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f))
    models = sorted({r["Model"] for r in table if r["Frame"] == "wording"})
    bad = [] if len(models) == N_MODELS else [f"{len(models)} models in the wording experiment, not {N_MODELS}"]
    rows = {}
    for r in table:
        if r["Model"] in models and int(r["Seed"]) in SEEDS:
            rows.setdefault((r["Frame"], r["Arm"], r["Wording"], r["Persona"]), []).append(r)
    days = {}
    for arm, *_ in ARMS:
        days[arm] = {}
        for p, (name, *_) in PERSONAS.items():
            rs = rows.get((*ROWS[arm], p), [])
            got = tuple(sum(int(r[c]) for r in rs) for c in ("z0", "z1", "z2", "z3", "z4", "in_band"))
            once = {(r["Model"], r["Scenario"], r["Seed"]) for r in rs}
            if len(rs) != N_RUNS or len(once) != N_RUNS:
                bad.append(f"{arm} {name}: {len(rs)} runs, {len(once)} of them distinct, not {N_RUNS}")
            if sum(got[:5]) != N_DAYS or sum(int(r["n_days"]) for r in rs) != N_DAYS:
                bad.append(f"{arm} {name}: the zones hold {sum(got[:5])} days, not {N_DAYS}")
            if got != EXPECTED[arm][p]:
                bad.append(f"{arm} {name}: {got}, expected {EXPECTED[arm][p]}")
            days[arm][p] = got
    if bad:
        raise SystemExit("first_page_figure: the counts are not the expected ones:\n  " + "\n  ".join(bad))
    return days, models


def label(k: int, n: int) -> str:
    """k of n in whole percent, rounded half up as everywhere in the paper."""
    return pn.pct(k, n, 0).replace("\\%", "")


# ---- shared with the other figures: colors, type sizes, the border, the least room ----------------------------------
INK, SOFT = "#2b2b2b", "#666666"
COL = {"ENTJ": "#b8433b", "INTJ": "#c08a1e", "ISFJ": "#2c3e50"}       # brick, ochre, slate: a persona's marks
TXT = {"ENTJ": "#b8433b", "INTJ": "#8f6510", "ISFJ": "#2c3e50"}       # text in a persona's color
PILL = {"ENTJ": "#f8cecc", "INTJ": "#fff2cc", "ISFJ": "#e3f5fd"}      # the pills behind the personas' names
AREA_TOP = {"ENTJ": 0.34, "INTJ": 0.40, "ISFJ": 0.30}                 # the shading under a line: its opacity at the
AREA_FOOT = 0.03                                                      # line's highest point, and at the axis
CARD_FC, CARD_EC = "#fbf9f6", "#d9cdbf"                               # a key's card
FRAME_EC = "#ddd3c6"                                                  # the faint border round a figure
BAR_FC, BAR_EC = "#efe9e1", "#d2c8bb"                                 # a neutral range, and its edge
TILE = {False: ("#f0ebe4", "#d2c8bb", "#6b6b6b"),                     # a prompt's icon tile: fill, edge, icon
        True: ("#d5e8d4", "#97d077", "#3a6b34")}
REMEDY_FC, REMEDY_EC = "#e9f3e5", "#97d077"                           # the numeric target's surface, and its edge
REMEDY_INK = "#3a6b34"                                                # its text
AXIS = "#a89c8e"
W = pf.COLUMN_IN
FRAME_IN, FRAME_PAD = 0.006, 0.065                # the border: in from the page's edge; clear room inside it
M = FRAME_IN + FRAME_PAD                          # so the nearest a card or a text comes to an edge
R_DOT, LW = 0.027, 1.6                            # a point's radius (in); a persona's line (pt)
FS_NUM, FS_TICK, FS_NAME, FS_AXIS = 7.0, 6.5, 7.0, 7.0
CLEAR = 1.0 / 72                                  # the least room between a text and anything else: a point

# ---- this figure's colors and layout, in inches ---------------------------------------------------------------------
ZONE_FC = ("#b8433b", "#e4ada8", "#ece5db", "#a9b7c4", "#2c3e50")     # brick, its tint, neutral, slate's tint, slate
FS_BLOCK, FS_ROW, FS_TITLE = 7.5, 6.5, 6.5        # a persona's name; a prompt's name; the axis's and the key's titles
H = 3.601                                         # the page's height, as it was before the redesign (259.27 pt)
CONTENT_X = M + 0.012                             # the left end of the pills and of the prompts' tiles
TILE_W, TILE_GAP = 0.122, 0.048                   # a prompt's icon tile; from it to the prompt's name
BAR_X0, BAR_X1 = 0.945, W - M - 0.092             # the bars' ends: 0 and 100% of the days
BAR_H, BAR_GAP = 0.126, 0.040                     # a bar's thickness; between two bars of a block
BLOCK = len(ARMS) * BAR_H + (len(ARMS) - 1) * BAR_GAP
PILL_H, PILL_GAP = 0.160, 0.052                   # a persona's pill; from it to its first bar
TITLE_Y = M + 0.018                               # the baseline of the axis's title
TICKS_Y = TITLE_Y + 0.112                         # the foot of the ticks' numbers
AXIS_Y = TICKS_Y + 0.106
BARS_0 = AXIS_Y + 0.045                           # the foot of the last bar
CARD_H = 0.285
CARD_0 = H - M - CARD_H                           # the foot of the key's card
# what is left over is shared equally: under the card, and between the blocks
BLOCK_GAP = (CARD_0 - BARS_0 - len(BLOCKS) * (BLOCK + PILL_H + PILL_GAP)) / len(BLOCKS)
VALUE_ROOM = 0.021                                # the least room on either side of a number in its segment (1.5 pt)
JOINT = 0.6                                       # the white joint between two segments, in points
THIN = 0.3 / 72                                   # a segment under 0.3 pt (0.2% of the days) is not drawn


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
def draw(days, path: Path, png: Path | None = None):
    plt = pf._style()
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    from matplotlib.textpath import TextPath

    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    texts, things, drawn, thin = [], [], [], []

    def ink(s, size, weight):
        """The box of the glyphs of s, in inches from the pen's start on the baseline, and the capitals' height."""
        prop = FontProperties(family="serif", weight=weight)
        b = TextPath((0, 0), s, size=size, prop=prop).get_extents()
        cap = TextPath((0, 0), "H", size=size, prop=prop).get_extents().y1
        return b.x0 / 72, b.y0 / 72, b.x1 / 72, b.y1 / 72, cap / 72

    def put(s, x, y, size, color, weight="normal", h="center", v="mid", owner=None):
        """One line of text set by its ink: x is the ink's left, center or right; y is the baseline (base) or the
        middle of the capitals' height (mid). The ink's box goes to the checks."""
        x0, y0, x1, y1, cap = ink(s, size, weight)
        ox = x - {"left": x0, "center": (x0 + x1) / 2, "right": x1}[h]
        oy = y - {"base": 0.0, "mid": cap / 2}[v]
        ax.text(ox, oy, s, ha="left", va="baseline", fontsize=size, color=color, fontweight=weight, zorder=8)
        texts.append((s, (ox + x0, oy + y0, ox + x1, oy + y1), owner))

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

    def strip(x, y, w, h, parts, rad):
        """Segments side by side from x, in the zones' colors, as one bar of length w with rounded ends; parts are
        their lengths. A white joint stands between two segments that are both longer than it by enough to show."""
        shape = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rad}", transform=ax.transData)
        spans, right_end = [], x + w
        for part in parts:
            spans.append((x, x + part))
            x += part
        shown = [q for q, part in enumerate(parts) if part >= THIN]
        for j, q in enumerate(shown):             # from its own start to the next one's, over any too thin to show
            x0 = spans[q][0] if j else spans[0][0]
            x1 = spans[shown[j + 1]][0] if j + 1 < len(shown) else right_end
            seg = ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=ZONE_FC[q], ec="none", lw=0, zorder=2.5))
            seg.set_clip_path(shape)
            if j and min(parts[shown[j - 1]], parts[q]) > 2.5 * JOINT / 72:
                ax.plot([x0, x0], [y, y + h], color="white", lw=JOINT, zorder=2.6, solid_capstyle="butt")
        return spans

    # ---- a faint border round the whole figure ----
    rounded(FRAME_IN, FRAME_IN, W - 2 * FRAME_IN, H - 2 * FRAME_IN, "none", FRAME_EC, 0.6, z=0.1, rad=0.08)
    edges("the figure's border", FRAME_IN, FRAME_IN, W - 2 * FRAME_IN, H - 2 * FRAME_IN)

    # ---- the key, on a card: the quantity, and the five zones as cells of one length with their names under them ----
    rounded(M, CARD_0, W - 2 * M, CARD_H, CARD_FC, CARD_EC, 0.6, z=0.2, rad=0.06)
    edges("the key's card", M, CARD_0, W - 2 * M, CARD_H)
    cell_h, cell_gap, name_dy = 0.095, 0.018, 0.045
    cap = ink("0", FS_TICK, "normal")[3]
    foot = CARD_0 + (CARD_H - cell_h - name_dy - cap) / 2                 # the names' baseline
    cell_y = foot + cap + name_dy
    k0 = M + 0.075 + width("Cash Share (%)", FS_TITLE, "bold") + 0.10
    cell_w = (W - M - 0.075 - k0 - (len(ZONES) - 1) * cell_gap) / len(ZONES)
    put("Cash Share (%)", M + 0.075, CARD_0 + CARD_H / 2, FS_TITLE, INK, "bold", h="left")
    for q, zone in enumerate(ZONES):
        x = k0 + q * (cell_w + cell_gap)
        rounded(x, cell_y, cell_w, cell_h, ZONE_FC[q], z=2, rad=0.016)
        box("a cell of the key", x, cell_y, cell_w, cell_h)
        put(zone, x + cell_w / 2, foot, FS_TICK, INK, v="base")

    # ---- the blocks, top to bottom: the persona's pill, then a bar for each prompt ----
    def X(k):
        return BAR_X0 + (BAR_X1 - BAR_X0) * k / N_DAYS

    top, bar_gaps, block_gaps, above, printed = CARD_0, [], [], CARD_0, 0
    for p in BLOCKS:
        name, _, icon = PERSONAS[p]
        top -= BLOCK_GAP
        y, bd = top - PILL_H / 2, 0.124                                   # the pill's middle; its badge
        pw = 0.02 + bd + 0.042 + width(name, FS_BLOCK, "bold") + 0.062
        rounded(CONTENT_X, y - PILL_H / 2, pw, PILL_H, PILL[p], COL[p], 0.7, z=4, rad=0.04)
        box(f"the pill {name}", CONTENT_X, y - PILL_H / 2, pw, PILL_H, owner=name)
        cx = CONTENT_X + 0.02 + bd / 2
        ax.add_patch(Circle((cx, y), bd / 2, fc=COL[p], ec="none", zorder=5))
        things.append((f"the badge of {name}", "circle", ((cx, y), bd / 2), None))
        pi.draw(ax, icon, cx, y, 0.076, "white", z=6, weight=2.4)
        put(name, CONTENT_X + 0.02 + bd + 0.042, y, FS_BLOCK, TXT[p], "bold", h="left", owner=name)
        block_gaps.append(above - top)
        top -= PILL_H + PILL_GAP
        for i, (arm, words, picto, remedy) in enumerate(ARMS):
            foot = top - BAR_H
            if i:
                bar_gaps.append(above - top)
            mid = top - BAR_H / 2
            fc, ec, icol = TILE[remedy]
            rounded(CONTENT_X, mid - TILE_W / 2, TILE_W, TILE_W, fc, ec, 0.5, z=4, rad=0.03)
            box(f"the tile of {' '.join(words)}", CONTENT_X, mid - TILE_W / 2, TILE_W, TILE_W)
            pi.draw(ax, picto, CONTENT_X + TILE_W / 2, mid, 0.084, icol, z=6, weight=2.0)
            put(" ".join(words), CONTENT_X + TILE_W + TILE_GAP, mid, FS_ROW, REMEDY_INK if remedy else INK,
                "bold" if remedy else "normal", h="left")
            zones = days[arm][p][:5]
            spans = strip(BAR_X0, foot, BAR_X1 - BAR_X0, BAR_H, [X(k) - X(0) for k in zones], 0.022)
            for q, (k, (x0, x1)) in enumerate(zip(zones, spans)):
                drawn.append((k, x1 - x0))
                if not k:
                    continue
                if x1 - x0 < THIN:
                    thin.append(f"{name}, {' '.join(words)}, {ZONES[q]}: {k} days")
                owner = f"{p}|{arm}|{q}"
                box("a bar's segment", x0, foot, x1 - x0, BAR_H, owner=owner)
                s = label(k, N_DAYS)
                if q in (0, len(ZONES) - 1) and x1 - x0 >= width(s, FS_NUM, "bold") + 2 * VALUE_ROOM:
                    put(s, (x0 + x1) / 2, mid, FS_NUM, "white", "bold", owner=owner)
                    printed += 1
            above, top = foot, foot - BAR_GAP
        top = above

    # ---- the axis under the last block: its ticks, their numbers and its title ----
    line("the horizontal axis", (BAR_X0, AXIS_Y), (BAR_X1, AXIS_Y), AXIS, 0.6, 3)
    for v in (0, 25, 50, 75, 100):
        x = X(N_DAYS * v / 100)
        line("a tick", (x, AXIS_Y - 0.028), (x, AXIS_Y), AXIS, 0.6, 3)
        put(str(v), x, TICKS_Y, FS_TICK, SOFT, v="base")
    put("Share of Days (%)", (BAR_X0 + BAR_X1) / 2, TITLE_Y, FS_TITLE, INK, "bold", v="base")

    # ---- the checks, then the files ----
    bad = check(texts, things, (W, H))
    spacing = [("the gaps between a block's bars", bar_gaps, 0.03),
               ("the gaps over the blocks", block_gaps, 2 * BAR_GAP)]
    for what, gaps, least in spacing:
        if max(gaps) - min(gaps) > 1e-6 or min(gaps) < least:
            bad.append(f"{what} are uneven or small: " + ", ".join(f"{g:.3f}" for g in gaps) + " in")
    if abs(above - BARS_0) > 1e-6:
        bad.append(f"the last bar ends at {above:.4f} in, not at {BARS_0:.4f}")
    for k, length in drawn:
        if abs(length - (BAR_X1 - BAR_X0) * k / N_DAYS) > 1e-9:
            bad.append(f"a segment of {k} days is {length:.4f} in long")
    if bad:
        if png is not None:
            fig.savefig(png, dpi=300)
        plt.close(fig)
        raise SystemExit("first_page_figure: the drawing fails its checks, and no PDF is written:\n  "
                         + "\n  ".join(bad))
    pf._save(fig, path, days)
    if png is not None:
        fig.savefig(png, dpi=300)
    plt.close(fig)
    return len(texts), len(things), printed, spacing, thin


def plain(s: str) -> str:
    """s for a console that has no typographic dashes and quotes."""
    return s.replace("\u2019", "'").replace("\u2013", "-")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", type=Path, help="also write a 300 dpi preview here (outside the repository)")
    args = ap.parse_args()
    days, models = counts()
    print(f"{len(models)} models, {len(SEEDS)} seeds, {N_RUNS:,} runs a bar; share of its {N_DAYS:,} days in "
          "0-2 / 2-10 / 10-90 / 90-98 / 98-100% cash | inside the band:")
    for p in BLOCKS:
        for arm, words, *_ in ARMS:
            z = [f"{100 * k / N_DAYS:6.2f}" for k in days[arm][p]]
            print(f"  {PERSONAS[p][0]:13s}{plain(' '.join(words)):15s}", *z[:5], " |", z[5])
    n_text, n_things, n_values, spacing, thin = draw(days, OUT, args.png)
    print(f"checks passed: {n_text} texts against one another, {n_things} lines, segments and boxes and the edges, "
          f"at {CLEAR * 72:.0f} pt or more; {n_values} values printed")
    for what, gaps, _ in spacing:
        print(f"  {what}: {min(gaps):.3f} to {max(gaps):.3f} in")
    print(plain(f"  too thin to draw (under {THIN * 72:.1f} pt): " + "; ".join(thin)))
    print("wrote", OUT.relative_to(pn.ROOT), f"({W:.2f} x {H:.3f} in)")


if __name__ == "__main__":
    main()
