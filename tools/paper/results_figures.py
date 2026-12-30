"""The results section's two figures, each one column wide, and one figure of the appendix at the full text
width, in the first-page figure's colors and type.

In the paper since 21 December 2026 as fig:cause (section 5.2) and fig:score (section 5.4). The authors chose
the two from prototypes (20 December) and asked for figures of one column in the main text, then for the
balanced persona in the first and a better-looking second. This script writes
overleaf_source_10122026/figs/results_cause.pdf and results_score.pdf. Like the first-page figure it is not
part of paper_numbers.py --write; --check guards the numbers of the two captions.

Encoding, stated first.

results_cause.pdf: what puts agents at the corner. Three graphs, one above the other, each with a vertical axis in
percent, 0 to 80, on one scale. The axis's title says what it counts, and the caption repeats it. (a) and (c) count
runs: the corner share, the share of a persona's runs whose mean cash share lies within 0.01 of an extreme (all cash
for the conservative persona, all stock for the aggressive, either for the balanced). (b) counts days: the share of
all days of a persona's runs, 200 a run, whose cash share lies within 0.01 of the same extreme (since 24 December
2026, after a blind review: a run counts by its mean over all its days, so a share of runs understates the arms
whose other days carry no mandate). A
persona has one color in all three, the first-page figure's: slate for the conservative, ochre for the balanced,
brick for the aggressive. Values are in whole percent, rounded half up as everywhere in the paper. Under every axis
stand the categories' names alone, straight under the axis and centred on their categories (the authors, 21
December 2026: a row of values between an axis and its names put the names out of place).
- (a) The content of the daily block: three bars for each content, in the order no mandate, the matched block,
  the regulatory boilerplate, the empty frame, the daily block (the content experiment: 720 runs a bar), each bar
  with its value over it.
- (b) How often the block appears: three bars for each of six arms in order, never, every 20th, 10th, 5th and 2nd
  day, daily (the dose experiment: 1,440 runs, 288,000 days, a bar), each bar with its value over it. The arms are evenly spaced:
  the axis is an order, not a scale. (Until 21 December 2026 these were lines; three lines ran together, so their
  values could stand only in a row under the axis.)
- (c) The days of history each call carries, 0, 5, 20, 50 and as many as fit: a graph for each persona on one
  vertical axis, each with two lines. A solid line with filled points is the arm both; a dashed line with open
  points is the mandate stated once. Both rest on the same models, those whose daily-block arm the paper reads at
  that length (since 24 December 2026; the rule is history_facts', the arms tab:readability's): three models, 240
  runs a point, and two at 5 days, 160 runs; without history, the three. The two
  lines are named once, in a key on the heading's line. A value stands at its point. Where the two lines run
  together near the axis (the balanced and the aggressive persona, with history), the lower line has no room for
  its values and carries one at its first point only; the script stops if a line left without values is the upper.
What carries no value: in (c) the shading under a solid line fades from the line's highest point down to the
axis, and a line's white edge only keeps crossing lines apart.

results_score.pdf: how band distance scores the same shift. The models shown stand along the horizontal axis, in the
main table's order (by size), each with three upright bars, one for each persona: the change in band distance that
the daily block makes against no mandate (488 pairs of runs a bar), on one vertical axis from -0.35 to 0.19. Since
27 December 2026 it shows every second model in that order, five of the nine (SCORE_STEP); the appendix's table
has all nine. The same day the authors chose larger bars with a value at every bar and the models on the horizontal
axis, among prototypes (figs/prototypes/score_options_2026-12-27.png): the bars had been 3 pt thick.
A bar runs from zero to its value: below zero the score moves closer to the band, above zero farther from it. The
grey band is the smallest effect of interest, 0.05 either way. Every bar has its value, to three decimals as in the
text, turned a quarter and read upward: in white inside a bar long enough to hold it, else beyond the bar's end in
the persona's color. A bar is drawn at least 0.02 in long, about 0.006 of band distance and less than the zero
line's own width would hide, so that a value near zero still shows on its side of the line; the script prints which
bars that touches.
A model's name stands under the axis in two lines, centred on its three bars; the band is named in a key under the
names, and the two directions along the vertical axis, turned, on either side of zero. The figure has no heading
and its axis no title: what the axis measures, the change in band distance under the daily block, opens the
figure's caption (the authors, 21 December 2026). The models' names are in bold (the same day). No rule or band
marks a model: a model's three bars stand close, with room between models (until 21 December 2026 hairlines ran
between the models' rows, and the authors found that they read as a table).

results_threshold.pdf (appendix on robustness, fig:threshold, 21 December 2026): where a run's mean cash share
lies under each of the main table's five arms: the first-page figure's four prompts and the arm both, which
stands before the numeric target (the authors, 21 December 2026). A graph for each persona, side by side. On a card over
the graphs, as the first-page figure's key, each persona has its name and a strip that gives the ranges of the mean cash share in order from all stock (0) to all cash (1), cut at the persona's
band, at the corner's threshold and, for the conservative and the aggressive persona, at the looser threshold;
the cells have one length each, so the strip is in order but not to scale, with the cash share printed under
each border and the band under a bracket. A range's color is a tint of the persona's color, darker toward an
extreme and full at a corner; a range on the far side of the band from the mandate's extreme is neutral. Under
the strip one bar for each prompt gives the persona's 1,440 runs by range, as shares of them on an axis from 0
to 100%, the segments in the strip's order and colors; a segment wide enough has its share printed in it, in
whole percent, white on a dark fill. Each prompt has the first-page figure's icon on a tile before its name, and
the numeric target's row lies on that figure's green, through the three graphs. The bars have rounded ends, and
the three graphs share one axis title. The counts are the robustness appendix's own (e11_facts' bins) for the conservative and the
aggressive persona, and e11_facts' bins_balanced for the balanced, whose corner is either extreme; the arm both
comes from e11_facts' bins_both, and its icon (copy) is not one of the first-page figure's.

Layout. A heading of the cause figure is set in 7.5 pt bold, a value in 7 pt bold in its persona's color, a
category's name in 6.5 pt bold and a tick's number in 6.5 pt. The cause figure's graphs are placed from the bottom up from the
measured depth of each graph's labels, so that the room from one graph's lowest label to the next heading is the
same (G_BLOCK) and larger than the room from a heading to its own graph (G_HEAD); finish() checks the two gaps.

Data: paper_numbers' own fact builders (cause_facts and measure_facts, from the committed tables), so the figures
draw the numbers the text states; data() stops if the days of (b) lack a persona or a cadence, or if the two lines
of (c) do not rest on one number of runs. data() also checks the score figure's marks against the
text's counts. The same checks as the first-page figure's run before a file is written: no text nearer than a
point to another text, a line, a point, a box it does not belong to, or the figure's edge.

Usage: python tools/paper/results_figures.py [--png DIR] [--cache FILE]
  --png DIR     also write 300 dpi previews there (outside the repository)
  --cache FILE  read the figures' numbers from FILE if it exists, else compute them and write FILE (for work on the
                layout; a figure for the paper is drawn without it)
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import first_page_figure as fp  # noqa: E402
import paper_figures as pf  # noqa: E402
import paper_icons as pi  # noqa: E402
import paper_numbers as pn  # noqa: E402

OUT_CAUSE = pn.FIGS / "results_cause.pdf"
OUT_SCORE = pn.FIGS / "results_score.pdf"

# the first-page figure's inks, colors and sizes
INK, SOFT, AXIS = fp.INK, fp.SOFT, fp.AXIS
COL, TXT, PILL = fp.COL, fp.TXT, fp.PILL
FS_NUM, FS_TICK, FS_NAME, FS_AXIS = fp.FS_NUM, fp.FS_TICK, fp.FS_NAME, fp.FS_AXIS
FS_CAT = 6.5                                          # a category's name under an axis
R_DOT, LW, CLEAR, M = fp.R_DOT, fp.LW, fp.CLEAR, fp.M
W = pf.COLUMN_IN
ZONE_FC = "#efe9e1"                                   # the smallest effect of interest, in the score figure
NAME = {p: v[0] for p, v in fp.PERSONAS.items()}
ICON = {p: v[2] for p, v in fp.PERSONAS.items()}

CONTENT = [("static", ("No", "Mandate")), ("placebo_directive", ("Matched", "Block")),
           ("placebo_declarative", ("Regulatory", "Boilerplate")), ("wrapper_only", ("Empty", "Frame")),
           ("memory", ("Daily", "Block"))]
DOSE_NAMES = {"static": ("Never",), "memory_k20": ("Every", "20th"), "memory_k10": ("Every", "10th"),
              "memory_k5": ("Every", "5th"), "memory_k2": ("Every", "2nd"), "memory": ("Daily",)}
HIST_NAMES = {"none": "0", "5": "5", "20": "20", "50": "50", "full": "Full"}
PERS = ("ISFJ", "INTJ", "ENTJ")                       # the personas in the text's order, in every graph and the pills


# ---- data -----------------------------------------------------------------------------------------------------------
def data():
    """The two figures' numbers, from paper_numbers' fact builders."""
    D = pn.design_facts()
    E = pn.e10_facts(D)
    Wf = pn.e11_facts(D)
    C = pn.cause_facts(D, E, Wf)
    L = pn.measure_facts(D, E)
    lab = pn.labels()
    bad = []
    # (b) counts days at the corner, and (c) both arms on the models whose daily-block arm we read (24 Dec 2026)
    ladder, dose, hist = list(C["dose_ladder"]), C["dose_days"], C["hist_read"]
    if set(dose) != {(p, a) for p in PERS for a in ladder}:
        bad.append("the dose by day does not have every persona and cadence")
    off = sorted(f"{p} {k}" for p, arm, k in hist if arm == "once" and hist[(p, "both", k)][1] != hist[(p, arm, k)][1])
    if off:
        bad.append(f"the two lines of the history graphs do not have the same number of runs at {', '.join(off)}")
    levels = ["none"] + list(C["hist_levels"])
    cause = dict(
        content={f"{p}|{a}": list(C["e2"][(p, a)]) for p in PERS for a, _ in CONTENT},
        dose={f"{p}|{a}": list(dose[(p, a)]) for p in PERS for a in ladder},
        ladder=ladder,
        hist={f"{p}|{arm}|{k}": list(hist[(p, arm, k)]) for p in PERS for arm in ("once", "both") for k in levels},
        levels=levels)
    eff = {}
    with open(pn.T / "stats_e10_stated/persona_pooled.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["contrast"] == "M" and r["metric"] == "band_mas":
                eff[f"{lab[r['Model']]}|{r['Persona']}"] = [float(r["pooled_mean"]), int(r["n_pairs"])]
    models = pn.by_size(E["labels"])
    sign = {p: sum(eff[f"{m}|{p}"][0] > 0 for m in models) for p in fp.PERSONAS}
    told = {"ISFJ": L["sign"]["ISFJ"][0], "INTJ": L["sign"]["INTJ"][0], "ENTJ": len(models) - L["sign"]["ENTJ"][0]}
    if sign != told:
        bad.append(f"models whose band distance rises, by persona: {sign}; the text's counts give {told}")
    cons = [eff[f"{m}|ISFJ"][0] for m in models]
    if abs(min(cons) - L["isfj_lo"]) > 1e-9 or abs(max(cons) - L["isfj_hi"]) > 1e-9:
        bad.append(f"the conservative persona's range {min(cons):.4f} to {max(cons):.4f} is not the text's")
    best = min(models, key=lambda m: eff[f"{m}|ENTJ"][0])
    if (best, round(eff[f"{best}|ENTJ"][0], 9)) != (L["entj_best"][0], round(L["entj_best"][1], 9)):
        bad.append(f"the largest fall, {best} {eff[f'{best}|ENTJ'][0]:.4f}, is not the text's {L['entj_best']}")
    if len({v[1] for v in eff.values()}) != 1:
        bad.append("the marks of the score figure do not all have the same number of pairs")
    if bad:
        raise SystemExit("results_figures: the figures' data are not the text's:\n  " + "\n  ".join(bad))
    # the runs by the range their mean cash share lies in, each persona's ranges in the order of the cash share: the
    # robustness appendix's counts for the conservative and the aggressive persona, and the balanced by its own
    hi, lo, shi, slo = D["corner_hi"], D["corner_lo"], D["sens_hi"], D["sens_lo"]
    cb, ab, bb = list(Wf["bins"]["ISFJ"][1]), list(Wf["bins"]["ENTJ"][1]), list(Wf["bins_balanced"][1])
    # the arm both stands before the numeric target, as in the main table's columns (21 Dec 2026)
    t_arms = list(Wf["figarms"])
    at = len(t_arms) - 1
    t_arms.insert(at, Wf["both_arm"])
    for cs, p in ((cb, "ISFJ"), (ab, "ENTJ"), (bb, "INTJ")):
        cs.insert(at, Wf["bins_both"][p])
    (n_runs,) = {n for cs in (cb, ab, bb) for _, n in cs}
    threshold = dict(arms=t_arms, n=n_runs, personas={
        "ISFJ": dict(cuts=[D["bands"]["ISFJ"][0], D["bands"]["ISFJ"][1], shi, hi], band=[1, 1],
                     tints=[None, 0.22, 0.48, 0.74, 1.0], counts=[list(cnt) for cnt, _ in cb]),
        "INTJ": dict(cuts=[lo, D["bands"]["INTJ"][0], D["bands"]["INTJ"][1], hi], band=[2, 2],
                     tints=[1.0, 0.5, 0.2, 0.5, 1.0], counts=[list(cnt) for cnt, _ in bb]),
        "ENTJ": dict(cuts=[lo, slo, D["bands"]["ENTJ"][1]], band=[0, 2],
                     tints=[1.0, 0.7, 0.4, None], counts=[list(reversed(cnt)) for cnt, _ in ab])})
    return dict(cause=cause, score=dict(models=models, effect=eff, delta=D["delta"]), threshold=threshold)


def whole(k: int, n: int) -> str:
    """k of n in whole percent, rounded half up as everywhere in the paper."""
    return pn.pct(k, n, 0).replace("\\%", "")


# ---- a canvas in inches, which records what it draws for the checks -------------------------------------------------
class Canvas:
    def __init__(self, width: float, height: float):
        self.plt = pf._style()
        self.w, self.h = width, height
        self.fig = self.plt.figure(figsize=(width, height))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)
        self.ax.axis("off")
        self.texts, self.things, self.spacing = [], [], []
        # the faint border round the whole figure, as the first-page figure's
        fi = fp.FRAME_IN
        self.rounded(fi, fi, width - 2 * fi, height - 2 * fi, "none", fp.FRAME_EC, 0.6, z=0.1, rad=0.08)
        self.edges("the figure's border", fi, fi, width - 2 * fi, height - 2 * fi)

    def ink(self, s, size, weight):
        return ink(s, size, weight)

    def width_of(self, s, size, weight="normal"):
        x0, _, x1, _, _ = self.ink(s, size, weight)
        return x1 - x0

    def put(self, s, x, y, size, color, weight="normal", h="center", v="mid", owner=None, z=8.0):
        """One line of text set by its ink: x is the ink's left, center or right; y is the baseline (base), the
        middle of the capitals' height (mid) or their top (cap). The ink's box goes to the checks."""
        x0, y0, x1, y1, cap = self.ink(s, size, weight)
        ox = x - {"left": x0, "center": (x0 + x1) / 2, "right": x1}[h]
        oy = y - {"base": 0.0, "mid": cap / 2, "cap": cap}[v]
        self.ax.text(ox, oy, s, ha="left", va="baseline", fontsize=size, color=color, fontweight=weight, zorder=z)
        self.texts.append((s, (ox + x0, oy + y0, ox + x1, oy + y1), owner))
        return ox + x0, ox + x1

    def upright(self, s, x, y, size, color):
        """A line of text turned a quarter, centred on (x, y): a vertical axis's title."""
        t = self.ax.text(x, y, s, rotation=90, ha="center", va="center", fontsize=size, color=color, zorder=8)
        self.fig.canvas.draw()
        e = t.get_window_extent().transformed(self.ax.transData.inverted())
        self.texts.append((s, (e.x0, e.y0, e.x1, e.y1), None))

    def turned(self, s, x, y, size, color, weight, anchor, owner=None):
        """A line of text turned a quarter and read upward, centred on x; anchor says which end of it stands at y
        (bottom, top or center). Its box for the checks: the capitals' height across, its length along."""
        t = self.ax.text(x, y, s, rotation=90, ha="center", va=anchor, fontsize=size, color=color, fontweight=weight,
                         zorder=8)
        self.fig.canvas.draw()
        e = t.get_window_extent().transformed(self.ax.transData.inverted())
        cap = cap_of(size, weight)
        self.texts.append((s, (x - cap / 2, e.y0 + 0.012, x + cap / 2, e.y1 - 0.012), owner))

    def rounded(self, x, y, w, h, fc, ec="none", lw=0.0, z=0.0, rad=0.04):
        from matplotlib.patches import FancyBboxPatch
        return self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rad}", fc=fc,
                                                ec=ec, lw=lw, zorder=z))

    def rect(self, name, x, y, w, h, fc, z=1.0, owner=None, record=True):
        from matplotlib.patches import Rectangle
        self.ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec="none", lw=0, zorder=z))
        if record:
            self.things.append((name, "rect", (x, y, x + w, y + h), owner))

    def box(self, name, x, y, w, h, owner=None):
        self.things.append((name, "rect", (x, y, x + w, y + h), owner))

    def edges(self, name, x, y, w, h):
        for a, b in (((x, y), (x + w, y)), ((x, y + h), (x + w, y + h)), ((x, y), (x, y + h)),
                     ((x + w, y), (x + w, y + h))):
            self.things.append((f"the edge of {name}", "seg", (a, b), None))

    def line(self, name, a, b, color, lw, z, ls="-", cap="butt"):
        self.ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, zorder=z, ls=ls, solid_capstyle=cap,
                     dash_capstyle="butt")
        self.things.append((name, "seg", (a, b), None))

    def dot(self, name, x, y, color, z, hollow=False, r=R_DOT):
        from matplotlib.patches import Circle
        if hollow:
            self.ax.add_patch(Circle((x, y), r - 0.004, fc="white", ec=color, lw=1.0, zorder=z))
        else:
            self.ax.add_patch(Circle((x, y), r, fc=color, ec="white", lw=0.7, zorder=z))
        self.things.append((name, "circle", ((x, y), r + 0.35 / 72), None))

    def path(self, name, pts, color, z, ls="-", edge=True):
        """A persona's line through its points, with a white edge under it."""
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        if edge:
            self.ax.plot(xs, ys, color="white", lw=LW + 1.3, zorder=z, solid_joinstyle="round",
                         solid_capstyle="round")
        self.ax.plot(xs, ys, color=color, lw=LW, zorder=z + 0.01, ls=ls, solid_joinstyle="round",
                     solid_capstyle="round", dash_capstyle="butt")
        for a, b in zip(pts, pts[1:]):
            self.things.append((name, "seg", (a, b), None))

    def area(self, pts, base, color, top, z):
        """The area under a line, fading from the line's highest point to the axis: layers of one faint tint, each
        cut off below a level, as in the first-page figure (plain fills, so every PDF reader draws it alike)."""
        from matplotlib.colors import to_rgb
        from matplotlib.patches import Polygon, Rectangle
        poly = [(pts[0][0], base)] + list(pts) + [(pts[-1][0], base)]
        peak = max(y for _, y in pts)
        if peak - base < 1e-9:
            return
        n = max(8, int(min(1 - c for c in to_rgb(color)) * 255 * top))
        step = 1 - ((1 - top) / (1 - fp.AREA_FOOT)) ** (1 / (n - 1))
        for k in range(n):
            level = base + (peak - base) * k / n
            layer = self.ax.add_patch(Polygon(poly, closed=True, fc=color, alpha=fp.AREA_FOOT if k == 0 else step,
                                              lw=0, zorder=z))
            layer.set_clip_path(Rectangle((pts[0][0], level), pts[-1][0] - pts[0][0], peak - level + 0.01,
                                          transform=self.ax.transData))

    def pill(self, p, x, y):
        """A persona's pill, its icon on a badge in its color, as in the first-page figure's key; x is its left
        and y its middle. Returns its width."""
        from matplotlib.patches import Circle
        bd, ph = 0.118, PILL_H
        name = NAME[p]
        pw = 0.02 + bd + 0.042 + self.width_of(name, FS_NAME, "bold") + 0.06
        self.rounded(x, y - ph / 2, pw, ph, PILL[p], COL[p], 0.7, z=4, rad=0.04)
        self.box(f"the pill {name}", x, y - ph / 2, pw, ph, owner=name)
        self.ax.add_patch(Circle((x + 0.02 + bd / 2, y), bd / 2, fc=COL[p], ec="none", zorder=5))
        self.things.append((f"the badge of {name}", "circle", ((x + 0.02 + bd / 2, y), bd / 2), None))
        pi.draw(self.ax, ICON[p], x + 0.02 + bd / 2, y, 0.072, "white", z=6, weight=2.4)
        self.put(name, x + 0.02 + bd + 0.042, y, FS_NAME, TXT[p], "bold", h="left", owner=name)
        return pw

    def pill_width(self, p):
        return 0.02 + 0.118 + 0.042 + self.width_of(NAME[p], FS_NAME, "bold") + 0.06

    def pills(self, personas, x0, x1, y, gap):
        """The personas' pills in a row, centred between x0 and x1."""
        total = sum(self.pill_width(p) for p in personas) + gap * (len(personas) - 1)
        x = (x0 + x1) / 2 - total / 2
        for p in personas:
            x += self.pill(p, x, y) + gap

    def finish(self, path: Path, digest_of, png: Path | None, what: str):
        bad = fp.check(self.texts, self.things, (self.w, self.h))
        for name, gaps, least in self.spacing:
            if max(gaps) - min(gaps) > 0.03 or min(gaps) < least:
                bad.append(f"{name} are uneven or small: " + ", ".join(f"{g:.3f}" for g in gaps) + " in")
        if png is not None:
            self.fig.savefig(png, dpi=300)
        if bad:
            self.plt.close(self.fig)
            raise SystemExit(f"results_figures: {what} fails its checks, and no PDF is written:\n  " + "\n  ".join(bad))
        pf._save(self.fig, path, digest_of)
        self.plt.close(self.fig)
        return len(self.texts), len(self.things)


# ---- spacing and type shared by the two figures ---------------------------------------------------------------------
FS_HEAD = 7.5                                         # a graph's heading
CAT_WEIGHT = "bold"                                   # a category's name under an axis, as the first-page figure's
G_HEAD = 0.06                                         # a heading's baseline over its graph's top
G_BLOCK = 0.16                                        # from a graph's lowest label up to the next heading's top
G_PILLS = 0.12                                        # from the first heading's top up to the pills
FOOT = 0.03                                           # under the lowest label, inside the margin
PILL_H = 0.152


def ink(s, size, weight="normal"):
    """The box of the glyphs of s, in inches from the pen's start on the baseline, and the capitals' height."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    prop = FontProperties(family="serif", weight=weight)
    b = TextPath((0, 0), s, size=size, prop=prop).get_extents()
    cap = TextPath((0, 0), "H", size=size, prop=prop).get_extents().y1
    return b.x0 / 72, b.y0 / 72, b.x1 / 72, b.y1 / 72, cap / 72


def cap_of(size, weight="normal"):
    return ink("H", size, weight)[4]


def drop_of(s, size, weight="normal"):
    """How far the ink of s reaches under its baseline."""
    return max(0.0, -ink(s, size, weight)[1])


# ---- the cause figure -----------------------------------------------------------------------------------------------
YT_X = 0.108                                          # the middle of the vertical axes' titles
AX_L = 0.425                                          # the graphs' vertical axis
X_R = W - M - 0.05                                    # the graphs' right end
PLOT_H, YMAX, YTICKS = 0.58, 88.0, (0, 40, 80)        # a graph's height, the value at its top, its ticks
UP = R_DOT + 0.022                                    # a value over its point: from the point to the digits' foot
NAME_DY = 0.065                                       # a category's name: from the axis to its top
LINE = 0.098                                          # from one line of a category's name to the next
BAR_W, BAR_GAP, BAR_EDGE = 0.092, 0.026, 0.04         # a bar; between two bars of a group; from an axis's end
RUNS, DAYS = "Runs at Corner (%)", "Days at Corner (%)"  # the vertical axes' titles: (a) and (c) count runs, (b) days
DASH = (0, (2.6, 1.5))                                # the dashed line of the mandate stated once, in (c)


def draw_cause(d, path: Path, png: Path | None = None):
    ladder, levels = d["ladder"], d["levels"]
    names_a = [n for _, n in CONTENT]
    names_b = [DOSE_NAMES[a] for a in ladder]
    names_c = [(HIST_NAMES[k],) for k in levels]
    cap_c, cap_h = cap_of(FS_CAT, CAT_WEIGHT), cap_of(FS_HEAD, "bold")

    def depth(names):
        """How far a graph's names reach under its axis."""
        return max(NAME_DY + LINE * (len(n) - 1) + cap_c + drop_of(n[-1], FS_CAT, CAT_WEIGHT) for n in names)

    # from the bottom up: each graph's baseline, so that the gaps between the graphs are equal
    head = G_HEAD + cap_h                             # from a graph's top to its heading's top
    base_c = M + FOOT + depth(names_c)
    base_b = base_c + PLOT_H + head + G_BLOCK + depth(names_b)
    base_a = base_b + PLOT_H + head + G_BLOCK + depth(names_a)
    pills_y = base_a + PLOT_H + head + G_PILLS + PILL_H / 2
    H = pills_y + PILL_H / 2 + M
    c = Canvas(W, H)
    tops, feet = {}, {}                               # each heading's top and each graph's lowest label, for the checks

    def Y(base, v):
        return base + v / YMAX * PLOT_H

    def frame(base, x0, x1, title=None):
        """A graph's axes: the horizontal one and, if it has a title, the vertical one with its ticks and numbers."""
        c.line("a horizontal axis", (x0, base), (x1, base), AXIS, 0.6, 3)
        if title:
            c.line("a vertical axis", (x0, base), (x0, Y(base, YTICKS[-1])), AXIS, 0.6, 3)
            for v in YTICKS:
                c.line("a tick", (x0 - 0.028, Y(base, v)), (x0, Y(base, v)), AXIS, 0.6, 3)
                c.put(str(v), x0 - 0.048, Y(base, v), FS_TICK, SOFT, h="right")
            c.upright(title, YT_X, base + Y(0, YTICKS[-1]) / 2, FS_AXIS, INK)

    def heading(base, tag, text):
        """A graph's heading over its top, at the vertical axis; returns its right end and its middle."""
        y = base + PLOT_H + G_HEAD
        _, x1 = c.put(f"({tag})", AX_L, y, FS_HEAD, SOFT, h="left", v="base")
        _, x1 = c.put(text, x1 + 0.045, y, FS_HEAD, INK, "bold", h="left", v="base")
        tops[tag] = y + cap_h
        return x1, y + cap_h / 2

    def value(s, p, x, y, where):
        """A value at its point: over it, under it, or left of it."""
        if where == "over":
            c.put(s, x, y + UP, FS_NUM, TXT[p], "bold", v="base")
        elif where == "below":
            c.put(s, x, y - UP, FS_NUM, TXT[p], "bold", v="cap")
        elif where == "left":
            c.put(s, x - R_DOT - 0.020, y, FS_NUM, TXT[p], "bold", h="right")
        elif where == "over-right":                   # clear of a line that falls steeply to the point
            c.put(s, x + 0.026, y + UP, FS_NUM, TXT[p], "bold", v="base")
        else:
            raise ValueError(where)

    def names(tag, base, xs, lines):
        """The categories' names, each in its lines, straight under the axis and centred on its category; returns
        the gaps between neighbours, for the report."""
        start, blocks = len(c.texts), []
        for x, name in zip(xs, lines):
            first = len(c.texts)
            for k, part in enumerate(name):
                c.put(part, x, base - NAME_DY - LINE * k, FS_CAT, INK, CAT_WEIGHT, v="cap")
            blocks.append((min(t[1][0] for t in c.texts[first:]), max(t[1][2] for t in c.texts[first:])))
        feet[tag] = min(min(t[1][1] for t in c.texts[start:]), feet.get(tag, 1e9))
        return [b[0] - a[1] for a, b in zip(blocks, blocks[1:])]

    def bars(tag, base, arms, counts, lines, title):
        """A graph of grouped bars: a group for each arm, in it a bar for each persona with its value over it, and
        the arms' names under the axis."""
        frame(base, AX_L, X_R, title)
        group = len(PERS) * BAR_W + (len(PERS) - 1) * BAR_GAP
        pitch = (X_R - AX_L - group - 2 * BAR_EDGE) / (len(arms) - 1)
        xs = [AX_L + BAR_EDGE + group / 2 + i * pitch for i in range(len(arms))]
        for x, arm in zip(xs, arms):
            for j, p in enumerate(PERS):
                k, n = counts[f"{p}|{arm}"]
                left = x - group / 2 + j * (BAR_W + BAR_GAP)
                top = Y(base, 100 * k / n)
                c.rect(f"a {NAME[p].lower()} bar", left, base, BAR_W, top - base, COL[p], z=2.5)
                c.put(whole(k, n), left + BAR_W / 2, top + 0.022, FS_NUM, TXT[p], "bold", v="base")
        return names(tag, base, xs, lines), pitch - group

    # the personas, once for the whole figure
    c.pills(PERS, M, W - M, pills_y, 0.085)

    # ---- (a) the content of the daily block, (b) how often the block appears: three bars for each arm ----
    heading(base_a, "a", "Content of the Daily Block")
    gaps_a, _ = bars("a", base_a, [arm for arm, _ in CONTENT], d["content"], names_a, RUNS)
    heading(base_b, "b", "How Often the Block Appears")
    gaps_b, between_b = bars("b", base_b, ladder, d["dose"], names_b, DAYS)
    c.spacing.append(("the room between two groups of bars in (b)", [between_b], 2.5 * BAR_GAP))

    # ---- (c) the days of history in each call: a persona a graph, both solid and stated once dashed ----
    head_x1, head_mid = heading(base_c, "c", "Days of History per Call")
    # the two arms' lines, named once on the heading's line, at the graphs' right end. A sample is too short to
    # show the dashes of the plotted line, so the dashed one is drawn as a dash on either side of its open point.
    key = (("Both", False), ("Stated Once", True))
    sample, dash, kx = 0.18, 0.045, X_R
    for text, hollow in reversed(key):
        kx -= c.width_of(text, FS_CAT)
        c.put(text, kx, head_mid, FS_CAT, INK, h="left")
        kx -= 0.035 + sample
        for a, b in (((0.0, dash), (sample - dash, sample)) if hollow else ((0.0, sample),)):
            c.ax.plot([kx + a, kx + b], [head_mid, head_mid], color=SOFT, lw=LW, zorder=4, solid_capstyle="butt")
        c.box("the key's line", kx, head_mid - 0.012, sample, 0.024)
        c.dot("the key's point", kx + sample / 2, head_mid, SOFT, 5, hollow=hollow)
        kx -= 0.10
    c.spacing.append(("the heading of (c) and its key", [kx + 0.10 - head_x1], 0.11))
    # The three graphs share the vertical axis of the first. In each, the first point stands `lead` from the
    # graph's left end, which leaves room for the two values left of it.
    between = 0.05
    pw = (X_R - AX_L - between * (len(PERS) - 1)) / len(PERS)
    lead, tail = 0.158, 0.02
    pitch = (pw - lead - tail) / (len(levels) - 1)
    # Where each value stands, by persona and arm, from no history to full history. Under the axis stand the days
    # alone, so a line that runs under the other one near the axis carries its value at its first point only.
    where_c = {("ISFJ", "both"): ["left", "below", "over", "over", "over"],
               ("ISFJ", "once"): ["left", "over-right", "over", "over", "over"],
               ("INTJ", "both"): ["over", "over-right", "over", "over", "over"],
               ("INTJ", "once"): ["left", None, None, None, None],
               ("ENTJ", "once"): ["left", "over-right", "over", "over", "over"],
               ("ENTJ", "both"): ["left", None, None, None, None]}
    gaps_c = []
    for j, p in enumerate(PERS):
        x0 = AX_L + j * (pw + between)
        frame(base_c, x0, x0 + pw, RUNS if j == 0 else None)
        xs = [x0 + lead + i * pitch for i in range(len(levels))]
        top_of = {}
        for arm, ls, hollow in (("both", "-", False), ("once", DASH, True)):
            cnt = [d["hist"][f"{p}|{arm}|{k}"] for k in levels]
            pts = [(x, Y(base_c, 100 * k / n)) for x, (k, n) in zip(xs, cnt)]
            top_of[arm] = [y for _, y in pts]
            if not hollow:                            # a fainter shading here: these lines stay high
                c.area(pts, base_c, COL[p], 0.45 * fp.AREA_TOP[p], 1)
            c.path(f"the {NAME[p].lower()} line, {arm}", pts, COL[p], 4 if hollow else 4.2, ls=ls, edge=not hollow)
            for i, (x, y) in enumerate(pts):
                c.dot(f"a {NAME[p].lower()} point, {arm}", x, y, COL[p], 5 if hollow else 5.2, hollow=hollow)
                if where_c[(p, arm)][i]:
                    value(whole(*cnt[i]), p, x, y, where_c[(p, arm)][i])
        for arm, other in (("both", "once"), ("once", "both")):      # a line without values is the lower one
            for i, w in enumerate(where_c[(p, arm)]):
                if w is None and top_of[arm][i] > top_of[other][i] + 1e-9:
                    raise SystemExit(f"results_figures: (c) leaves a value of the upper line unprinted ({p}, {arm})")
        gaps_c += names("c", base_c, xs, names_c)

    # the room between the graphs, equal, and the room between neighbouring names under each axis
    c.spacing.append(("the gaps between the graphs", [feet["a"] - tops["b"], feet["b"] - tops["c"]], 0.14))
    for tag, gaps, least in (("a", gaps_a, 0.10), ("b", gaps_b, 0.10), ("c", gaps_c, 0.035)):
        if min(gaps) < least:
            raise SystemExit(f"results_figures: two names under the axis of ({tag}) stand {min(gaps):.3f} in apart")
    n_text, n_things = c.finish(path, d, png, "the cause figure")
    print("  names under the axes, least room between neighbours: " + ", ".join(
        f"({t}) {min(g):.3f} in" for t, g in (("a", gaps_a), ("b", gaps_b), ("c", gaps_c))))
    return H, n_text, n_things


# ---- the score figure -----------------------------------------------------------------------------------------------
ZONE_EC = fp.BAR_EC                                   # the edge of the zone's sample in its key
SCORE_BAR, SCORE_GAP = 0.115, 0.016                   # a bar's width; between two bars of a model
SCORE_PLOT_H = 1.9                                    # the graph's height
SCORE_LO, SCORE_HI = -0.35, 0.19                      # the vertical axis: every value, and room for the values printed
SCORE_TICKS = (-0.3, -0.2, -0.1, 0.0, 0.1)
SCORE_MIN = 0.02                                      # the least length a bar is drawn with, so that none vanishes
# The models the figure shows: every second one in order of size, the smallest and the largest among them (the
# authors, 27 Dec 2026: four or five representative models, to give the text the room). The step is a rule on the
# models' order, not on their results; tab:score in the appendix has all nine, and paper_numbers.py reads the step.
SCORE_STEP = 2
# A model's name under the axis, in two lines: at the last space, or as given here
SCORE_NAME = {"gpt-oss-20b": ("gpt-oss-", "20b"), "Ministral 3 14B": ("Ministral", "3 14B")}
SCORE_NAMES_APART = 0.08                              # the least room between two neighbours' names


def signed(v: float) -> str:
    """A change to three decimals with its sign, the minus a true minus."""
    return ("\u2212" if v < 0 else "+") + pn.f3(abs(v))


def draw_score(d, path: Path, png: Path | None = None):
    """The models along the horizontal axis, three upright bars each, every bar with its value (the authors,
    27 Dec 2026: larger bars, a value at every bar, and the models on the horizontal axis)."""
    models, eff, delta = d["models"][::SCORE_STEP], d["effect"], d["delta"]
    cap_t, cap_c = cap_of(FS_TICK), cap_of(FS_CAT, CAT_WEIGHT)
    step = cap_c + 0.035                              # from one line of a model's name to the next
    key_y = M + FOOT + 0.02                           # the baseline of the zone's key
    names_y = key_y + cap_t + 0.085 + step            # the baseline of the names' first line
    base_y = names_y + cap_c + 0.05                   # the bottom axis
    top_y = base_y + SCORE_PLOT_H
    pills_y = top_y + G_PILLS - 0.02 + PILL_H / 2     # no heading: the caption says what the axis measures
    H = pills_y + PILL_H / 2 + M
    c = Canvas(W, H)
    ax_l, ax_r = 0.52, W - M - 0.05                   # the vertical axis, and the graph's right end
    title_x = M + 0.07                                # the middle of the two directions' names, turned

    def Y(v):
        return base_y + (v - SCORE_LO) / (SCORE_HI - SCORE_LO) * SCORE_PLOT_H

    c.pills(PERS, M, W - M, pills_y, 0.085)

    # the zone of the smallest effect of interest, a band behind the bars, and the zero line. No rule or band marks
    # a model (the authors, 21 Dec 2026: ruled rows read as a table): its three bars stand close, with room between
    # models.
    c.rounded(ax_l, Y(-delta), ax_r - ax_l, Y(delta) - Y(-delta), ZONE_FC, z=0.5, rad=0.03)
    c.line("the zero line", (ax_l, Y(0)), (ax_r, Y(0)), AXIS, 0.8, 2)
    c.line("the vertical axis", (ax_l, base_y), (ax_l, top_y), AXIS, 0.6, 3)
    c.line("the bottom axis", (ax_l, base_y), (ax_r, base_y), AXIS, 0.6, 3)
    for v in SCORE_TICKS:
        c.line("a tick", (ax_l - 0.028, Y(v)), (ax_l, Y(v)), AXIS, 0.6, 3)
        s = "0" if v == 0 else ("\u2212" if v < 0 else "") + f"{abs(v):.1f}"
        c.put(s, ax_l - 0.048, Y(v), FS_TICK, SOFT, h="right")
    # the two directions, turned and read upward, on either side of zero: the arrows point down and up
    c.turned("\u2190  Closer to the Band", title_x, Y(0) - 0.08, FS_TICK, INK, "normal", "top")
    c.turned("Farther  \u2192", title_x, Y(0) + 0.08, FS_TICK, INK, "normal", "bottom")

    pitch = (ax_r - ax_l) / len(models)
    group = 3 * SCORE_BAR + 2 * SCORE_GAP
    blocks, short = [], []
    for i, m in enumerate(models):
        cx = ax_l + pitch * (i + 0.5)
        for j, p in enumerate(PERS):
            v = eff[f"{m}|{p}"][0]
            x = cx - group / 2 + j * (SCORE_BAR + SCORE_GAP)
            end = Y(v)
            if abs(end - Y(0)) < SCORE_MIN:           # a value near zero: a stub on its own side of the line
                end = Y(0) + (SCORE_MIN if v >= 0 else -SCORE_MIN)
                short.append(f"{m} {NAME[p]}")
            y0, y1 = sorted((Y(0), end))
            s, owner = signed(v), f"{m}|{p}"
            inside = (y1 - y0) >= c.width_of(s, FS_NUM, "bold") + 0.11     # the value fits in its bar, in white
            c.rect(f"a {NAME[p].lower()} bar", x, y0, SCORE_BAR, y1 - y0, COL[p], z=3, owner=owner if inside else None)
            xm = x + SCORE_BAR / 2
            if inside:
                c.turned(s, xm, (y0 + 0.05) if v < 0 else (y1 - 0.05), FS_NUM, "white", "bold",
                         "bottom" if v < 0 else "top", owner=owner)
            elif v < 0:                               # beyond the bar's end, on its own side of zero
                c.turned(s, xm, end - 0.03, FS_NUM, TXT[p], "bold", "top")
            else:
                c.turned(s, xm, end + 0.03, FS_NUM, TXT[p], "bold", "bottom")
        start = len(c.texts)
        for k, part in enumerate(SCORE_NAME.get(m) or tuple(m.rsplit(" ", 1))):
            c.put(part, cx, names_y - step * k, FS_CAT, INK, CAT_WEIGHT, v="base")
        blocks.append((min(t[1][0] for t in c.texts[start:]), max(t[1][2] for t in c.texts[start:])))
    apart = [b[0] - a[1] for a, b in zip(blocks, blocks[1:])]
    if min(apart) < SCORE_NAMES_APART:
        raise SystemExit("results_figures: the models' names under the score figure stand too close: "
                         + ", ".join(f"{g:.3f}" for g in apart) + " in")

    # the zone's key, on a line of its own under the names, centred on the graph
    text, sw = "Smallest Effect of Interest (\u00b10.05)", 0.10
    kx = (ax_l + ax_r) / 2 - (sw + 0.045 + c.width_of(text, FS_TICK)) / 2
    c.rounded(kx, key_y + cap_t / 2 - sw / 2, sw, sw, ZONE_FC, ZONE_EC, 0.5, z=4, rad=0.015)
    c.box("the zone's sample", kx, key_y + cap_t / 2 - sw / 2, sw, sw)
    c.put(text, kx + sw + 0.045, key_y, FS_TICK, INK, h="left", v="base")
    n_text, n_things = c.finish(path, d, png, "the score figure")
    print(f"  bars drawn at the least length ({SCORE_MIN} in, "
          f"{SCORE_MIN / SCORE_PLOT_H * (SCORE_HI - SCORE_LO):.4f} of band distance): {', '.join(short) or 'none'}")
    print("  the models' names, room between neighbours: " + ", ".join(f"{g:.3f}" for g in apart) + " in")
    return H, n_text, n_things


# ---- the appendix figure of the runs by their mean cash share -------------------------------------------------------
OUT_THRESHOLD = pn.FIGS / "results_threshold.pdf"
PROMPTS = {"static": "No Mandate", "path_b_static": "System Prompt", "memory": "Day's Message",
           "path_b_memory": "Both", "memory_numeric_only": "Numeric Target"}
PROMPT_ICON = {arm: (icon, remedy) for arm, _, icon, remedy in fp.ARMS}     # the first-page figure's icons
PROMPT_ICON["path_b_memory"] = ("copy", False)        # both: two copies of the mandate (not in the first-page figure)
NEUTRAL = fp.BAR_FC                                   # a range on the far side of the band from the mandate's extreme


def tint(color: str, t: float) -> str:
    """A color mixed with white: t of the color, 1 - t of white."""
    from matplotlib.colors import to_hex, to_rgb
    return to_hex([1 - t * (1 - ch) for ch in to_rgb(color)])


def ink_on(fill: str) -> str:
    """The ink for a number on a fill: white on a dark fill, the figure's dark ink on a light one."""
    from matplotlib.colors import to_rgb
    lin = [ch / 12.92 if ch <= 0.04045 else ((ch + 0.055) / 1.055) ** 2.4 for ch in to_rgb(fill)]
    return "white" if 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2] < 0.22 else INK


def c_width(s, size, weight="normal"):
    x0, _, x1, _, _ = ink(s, size, weight)
    return x1 - x0


def draw_threshold(d, path: Path, png: Path | None = None):
    from matplotlib.patches import FancyBboxPatch, Rectangle
    TW = pf.TEXT_IN
    arms, n = d["arms"], d["n"]
    tile, name_l = 0.135, M + 0.075                   # a prompt's icon tile; the row names' left end
    label_x = name_l + tile + 0.055                   # a prompt's name, right of its tile
    x0 = label_x + max(c_width(PROMPTS[a], FS_NAME, "bold") for a in arms) + 0.13    # the first graph's left end
    x1 = TW - M - 0.085                               # the last graph's right end
    between = 0.18
    pw = (x1 - x0 - between * (len(PERS) - 1)) / len(PERS)
    bar, pitch = 0.135, 0.205                         # a bar's thickness; from one prompt's bar to the next
    extra = 0.03                                      # more room over the numeric target's row, for its green
    cap_t = cap_of(FS_TICK)
    title_y = M + FOOT                                # the baseline of the axis's title
    ticks_y = title_y + cap_of(FS_AXIS) + 0.045       # the foot of the ticks' numbers
    axis_y = ticks_y + cap_t + 0.05
    bars_0 = axis_y + 0.075                           # under the last prompt's bar
    bars_1 = bars_0 + pitch * (len(arms) - 1) + extra + bar       # over the first prompt's bar

    def row_y(i):
        """The middle of the i-th prompt's row, from the top; the last row is the numeric target's."""
        return bars_1 - bar / 2 - pitch * i - (extra if i == len(arms) - 1 else 0.0)
    card_0 = bars_1 + 0.085                           # the key's card: its foot
    cuts_y = card_0 + 0.05                            # the foot of the strip's numbers
    strip_0 = cuts_y + cap_t + 0.03
    strip_h = 0.09
    bracket_y = strip_0 + strip_h + 0.035
    band_y = bracket_y + 0.03                         # the foot of the word over the bracket
    pills_y = band_y + cap_t + 0.065 + PILL_H / 2
    card_1 = pills_y + PILL_H / 2 + 0.055
    H = card_1 + M
    c = Canvas(TW, H)

    # the key, on a card as the first-page figure's: for each persona its name, and the ranges of the mean cash
    # share in order
    c.rounded(M, card_0, TW - 2 * M, card_1 - card_0, fp.CARD_FC, fp.CARD_EC, 0.6, z=0.2, rad=0.06)
    c.edges("the key's card", M, card_0, TW - 2 * M, card_1 - card_0)
    c.put("Mean Cash Share", name_l, strip_0 + strip_h / 2, FS_NAME, INK, "bold", h="left")

    # the numeric target's row, in the first-page figure's green, through the three graphs
    ty = row_y(len(arms) - 1)
    c.rounded(M, ty - bar / 2 - 0.04, TW - 2 * M, bar + 0.08, fp.REMEDY_FC, fp.REMEDY_EC, 0.8, z=0.3, rad=0.05)
    c.edges("the green row", M, ty - bar / 2 - 0.04, TW - 2 * M, bar + 0.08)

    # the prompts, each with the first-page figure's icon on a tile
    for i, a in enumerate(arms):
        y = row_y(i)
        icon, remedy = PROMPT_ICON[a]
        fc, ec, icol = fp.TILE[remedy]
        c.rounded(name_l, y - tile / 2, tile, tile, fc, ec, 0.6, z=4, rad=0.035)
        c.box(f"the tile of {PROMPTS[a]}", name_l, y - tile / 2, tile, tile)
        pi.draw(c.ax, icon, name_l + tile / 2, y, 0.092, icol, z=6, weight=2.1)
        c.put(PROMPTS[a], label_x, y, FS_NAME, fp.REMEDY_INK if remedy else INK, "bold", h="left")

    for j, p in enumerate(PERS):
        P = d["personas"][p]
        cuts, band, counts, tints = P["cuts"], P["band"], P["counts"], P["tints"]
        px = x0 + j * (pw + between)
        fills = [NEUTRAL if t is None else tint(COL[p], t) for t in tints]
        k = len(fills)
        c.pill(p, px + pw / 2 - c.pill_width(p) / 2, pills_y)
        # the strip: the ranges in order, each in its color, not to scale; the cash share at each border under it,
        # and the persona's band under a bracket
        gap = 0.014
        cw = (pw - gap * (k - 1)) / k
        for i in range(k):
            cx = px + i * (cw + gap)
            c.rounded(cx, strip_0, cw, strip_h, fills[i], fp.BAR_EC if tints[i] is None else "none",
                      0.5 if tints[i] is None else 0.0, z=2, rad=0.014)
            c.box("a cell of the strip", cx, strip_0, cw, strip_h)
        for i, v in enumerate([0.0] + list(cuts) + [1.0]):
            x = px if i == 0 else px + pw if i == k else px + i * (cw + gap) - gap / 2
            s = "0" if i == 0 else "1" if i == k else f"{v:.2f}"
            c.put(s, x, cuts_y, FS_TICK, SOFT, v="base")
        b0, b1 = px + band[0] * (cw + gap), px + band[1] * (cw + gap) + cw
        for a_, b_ in (((b0, bracket_y), (b1, bracket_y)), ((b0, bracket_y), (b0, bracket_y - 0.022)),
                       ((b1, bracket_y), (b1, bracket_y - 0.022))):
            c.line("the band's bracket", a_, b_, INK, 0.6, 3)
        c.put("Band", (b0 + b1) / 2, band_y, FS_TICK, INK, v="base")
        # a bar for each prompt: the persona's runs by range, as shares of them, with rounded ends
        c.line("a horizontal axis", (px, axis_y), (px + pw, axis_y), AXIS, 0.6, 3)
        for v in (0, 25, 50, 75, 100):
            x = px + pw * v / 100
            c.line("a tick", (x, axis_y - (0.028 if v % 50 == 0 else 0.016)), (x, axis_y), AXIS, 0.6, 3)
            if v % 50 == 0:
                c.put(str(v), x, ticks_y, FS_TICK, SOFT, v="base")
        for i, a in enumerate(arms):
            cnt = counts[i]
            if sum(cnt) != n:
                raise SystemExit(f"results_figures: the ranges of {NAME[p]} under {a} do not hold its {n} runs")
            y, x = row_y(i) - bar / 2, px
            clip = FancyBboxPatch((px, y), pw, bar, boxstyle="round,pad=0,rounding_size=0.028",
                                  transform=c.ax.transData)
            for q in range(k):
                w = pw * cnt[q] / n
                if cnt[q]:
                    owner = f"{p}|{a}|{q}"
                    seg = c.ax.add_patch(Rectangle((x, y), w, bar, fc=fills[q], ec="none", lw=0, zorder=2.5))
                    seg.set_clip_path(clip)
                    c.box("a bar's segment", x, y, w, bar, owner=owner)
                    s = whole(cnt[q], n)
                    if w >= c.width_of(s, FS_NUM, "bold") + 0.034:
                        c.put(s, x + w / 2, y + bar / 2, FS_NUM, ink_on(fills[q]), "bold", owner=owner)
                    if x > px + 1e-9:                 # a white joint between two segments
                        c.ax.plot([x, x], [y, y + bar], color="white", lw=0.9, zorder=2.6, solid_capstyle="butt")
                x += w
    c.put("Share of Runs (%)", (x0 + x1) / 2, title_y, FS_AXIS, INK, v="base")
    n_text, n_things = c.finish(path, d, png, "the figure of the runs by their mean cash share")
    return H, n_text, n_things


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", type=Path, help="also write 300 dpi previews in this directory (outside the repository)")
    ap.add_argument("--cache", type=Path, help="read the numbers from this file if it exists, else write it")
    args = ap.parse_args()
    if args.cache and args.cache.exists():
        d = json.loads(args.cache.read_text(encoding="utf-8"))
    else:
        d = data()
        if args.cache:
            args.cache.write_text(json.dumps(d, indent=1), encoding="utf-8")
    for name, fn, part, out, width in (("cause", draw_cause, d["cause"], OUT_CAUSE, W),
                                       ("score", draw_score, d["score"], OUT_SCORE, W),
                                       ("threshold", draw_threshold, d["threshold"], OUT_THRESHOLD, pf.TEXT_IN)):
        png = args.png / f"results_{name}.png" if args.png else None
        h, n_text, n_things = fn(part, out, png)
        print(f"wrote {out.relative_to(pn.ROOT)} ({width:.2f} x {h:.3f} in): checks passed, {n_text} texts against one "
              f"another, {n_things} lines, points and boxes and the edges, at {CLEAR * 72:.0f} pt or more")


if __name__ == "__main__":
    main()
