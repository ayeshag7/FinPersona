"""The paper's figures, drawn from data that tools/paper/paper_numbers.py computes from the committed tables.

Not run on its own: `python tools/paper/paper_numbers.py --write` calls `draw()` and `--check` calls `digest()`.
`draw_overview()`, the diagram of one run, takes no data and is called by hand.

Every figure is a PDF exactly one column or the full text wide, so that LaTeX places it at scale 1 and its text is
the size set here, with embedded TrueType fonts and nothing rasterized. The SHA-256 of the data it was drawn from is
written into the PDF's /Subject field, so `--check` can tell a figure drawn from other data from a current one
without redrawing it.

Color. A persona has one hue in every figure, blue for the conservative and orange for the aggressive; the
distribution figure's bins take an ordinal ramp of the panel persona's hue, darker nearer the corner. Every ramp
below passed the dataviz skill's validator (`validate_palette.js --mode light`, with `--ordinal` for a ramp); a ramp
of another length must pass it before it is added. Orange is under 3:1 on white, so a persona is never told by hue
alone: panel titles, legends and the fixed order of a bar pair carry it too, and every figure must read when printed
in greyscale. Text is set in the two inks, never in a series color.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

COLUMN_IN = 3.03          # one ACL column, 77 mm
TEXT_IN = 6.3             # the ACL text width, 160 mm
FONT_PT = 8               # titles and axis labels
SMALL_PT = 7.5            # tick labels, legends, the numbers set beside marks, the diagram's text
PAD_IN = 1.5 / 72         # the margin round every figure

INK = "#191919"           # titles, category labels, numbers beside marks
INK_SOFT = "#666666"      # numeric tick labels, axis labels, the diagram's notes and arrows
GRID = "#e7e7e7"
BASELINE = "#c2c2c2"
SURFACE = "#ffffff"

PERSONA = {"conservative": "#257de0", "aggressive": "#f47230"}
RAMPS = {                 # ordinal, light (far from the corner) to dark (the corner)
    ("conservative", 5): ("#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"),
    ("conservative", 4): ("#84b9f3", "#338ced", "#1b64be", "#0e3d7e"),
    ("aggressive", 4): ("#ff996c", "#f47230", "#b54800", "#782d00"),
}
HATCH = "//////"          # the persona's band, drawn in the surface color
GAP_PT = 0.6              # the surface gap between stacked segments
DOT_S = 9                 # a single model's dot, in points squared


def digest(data) -> str:
    """The SHA-256 of the figure's data, as canonical JSON."""
    text = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return "data sha256 " + hashlib.sha256(text.encode("utf-8")).hexdigest()


def stored_digest(pdf: Path) -> str | None:
    """The /Subject field of a PDF this module wrote, or None."""
    if not pdf.exists():
        return None
    m = re.search(rb"/Subject \((data sha256 [0-9a-f]{64})\)", pdf.read_bytes())
    return m.group(1).decode("ascii") if m else None


def _style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcdefaults()
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Nimbus Roman", "Times", "DejaVu Serif"],
        "font.size": FONT_PT,
        "axes.titlesize": FONT_PT,
        "axes.titlepad": 3,
        "axes.titlecolor": INK,
        "axes.labelsize": FONT_PT,
        "axes.labelcolor": INK_SOFT,
        "axes.labelpad": 2,
        "axes.edgecolor": BASELINE,
        "axes.linewidth": 0.6,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.color": INK,
        "xtick.labelsize": SMALL_PT,
        "ytick.labelsize": SMALL_PT,
        "xtick.labelcolor": INK_SOFT,
        "ytick.labelcolor": INK_SOFT,
        "xtick.color": BASELINE,
        "ytick.color": BASELINE,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.major.pad": 2,
        "ytick.major.pad": 2,
        "grid.color": GRID,
        "grid.linewidth": 0.5,
        "grid.linestyle": "-",
        "legend.fontsize": SMALL_PT,
        "legend.frameon": False,
        "legend.labelcolor": INK,
        "legend.handlelength": 1.0,
        "legend.handleheight": 0.8,
        "legend.handletextpad": 0.3,
        "legend.columnspacing": 0.8,
        "legend.borderaxespad": 0,
        "legend.borderpad": 0,
        "hatch.linewidth": 0.6,
        "pdf.fonttype": 42,
        # a $k$ in a label is set in STIX, which matches the Times of the text; the default DejaVu does not
        "mathtext.fontset": "stix",
    })
    return plt


def _layout(fig, wspace=0.02, hspace=0.02):
    """Constrained layout with a thin margin, so the page is exactly the figure size."""
    fig.get_layout_engine().set(w_pad=PAD_IN, h_pad=PAD_IN, wspace=wspace, hspace=hspace)


def _save(fig, path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    # no tight bounding box: the page keeps the figure's width, so LaTeX does not rescale the text
    fig.savefig(path, format="pdf",
                metadata={"Subject": digest(data), "Creator": None, "Producer": None, "CreationDate": None})


def _persona(name: str) -> str:
    """The persona a panel title or series name belongs to: its first word."""
    key = re.split(r"[\s:,]", name.strip(), maxsplit=1)[0].lower()
    if key not in PERSONA:
        raise ValueError(f"no persona color for {name!r}: the title or name must start with "
                         f"{' or '.join(sorted(PERSONA))}")
    return key


def _ramp(name: str, k: int):
    key = (_persona(name), k)
    if key not in RAMPS:
        raise ValueError(f"no ordinal ramp of {k} steps for the {key[0]} persona: validate one with the dataviz "
                         f"skill's validate_palette.js --ordinal and add it to RAMPS")
    return RAMPS[key]


def _one_engine(titles):
    """Titles that stand in one row, all laid out by the same engine. A title with $...$ is set by mathtext, whose
    baseline sits 0.44 pt above a plain title's, so when one title of the row has math the others take an empty math
    group, and the row's baselines line up."""
    if not any("$" in t for t in titles):
        return list(titles)
    return [t if "$" in t else t + r"$\mathregular{}$" for t in titles]


def _value_axis(ax, axis: str, ticks):
    """The one axis treatment: hairline gridlines at the value ticks, the zero line as a baseline, no other spine and
    no tick marks; the category labels in the main ink."""
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    if axis == "y":
        ax.set_yticks(ticks)
        ax.yaxis.grid(True)
        ax.spines["bottom"].set_visible(True)
        ax.tick_params(axis="x", labelcolor=INK)
        lines = ax.get_ygridlines()
    else:
        ax.set_xticks(ticks)
        ax.xaxis.grid(True)
        ax.spines["left"].set_visible(True)
        ax.tick_params(axis="y", labelcolor=INK)
        lines = ax.get_xgridlines()
    for line in lines:
        line.set_clip_on(False)            # the gridline at the axis's end is drawn whole


def draw_corners(data, path: Path):
    """Figure 1: the corner share under the four arms, one panel per directional persona.

    data = {"arms": [label, ...], "models": [name, ...],
            "panels": [{"title": str, "pooled": [pct, ...], "by_model": {name: [pct, ...]}}, ...]}
    A bar in the panel persona's hue pools the models; an ink dot with a white ring is one model.
    """
    plt = _style()
    arms, models, panels = data["arms"], data["models"], data["panels"]
    fig, axes = plt.subplots(1, len(panels), figsize=(COLUMN_IN, 1.75), sharey=True, layout="constrained")
    _layout(fig, wspace=0.03)
    n = len(models)
    offsets = [(-0.21 + 0.42 * i / (n - 1)) if n > 1 else 0.0 for i in range(n)]
    for ax, panel, title in zip(axes, panels, _one_engine([p["title"] for p in panels])):
        xs = range(len(arms))
        ax.bar(xs, panel["pooled"], width=0.62, color=PERSONA[_persona(panel["title"])], edgecolor="none",
               zorder=2)
        for i, m in enumerate(models):
            ax.scatter([x + offsets[i] for x in xs], panel["by_model"][m], s=DOT_S, color=INK, edgecolor=SURFACE,
                       linewidth=0.5, zorder=3, clip_on=False)
        _value_axis(ax, "y", [0, 25, 50, 75, 100])
        ax.set_xticks(list(xs))
        # the pooled value sits under the arm's name, where no dot can cover it
        ax.set_xticklabels([f"{a}\n{v:.1f}" for a, v in zip(arms, panel["pooled"])])
        ax.set_xlim(-0.5, len(arms) - 0.5)
        ax.set_ylim(0, 104)
        ax.set_title(title)
    axes[0].set_ylabel("Corner share (%)")
    _save(fig, path, data)
    plt.close(fig)


def draw_distribution(data, path: Path):
    """Figure 2: the run-mean cash share in bins, by arm, one panel per directional persona.

    data = {"arms": [label, ...],
            "panels": [{"title": str, "bins": [label, ...], "band_bins": [int, ...],
                        "shares": [[pct per bin] per arm], "corner": [pct per arm]}, ...]}
    Bins run from far from the corner to the corner, which is the last bin, and take the panel persona's ramp from
    light to dark; the bins inside the band are hatched. A segment at 0 draws nothing.
    """
    from matplotlib.patches import Patch
    from matplotlib.transforms import blended_transform_factory
    plt = _style()
    arms, panels = data["arms"], data["panels"]
    fig, axes = plt.subplots(len(panels), 1, figsize=(COLUMN_IN, 2.32), layout="constrained")
    _layout(fig, hspace=0.06)
    for ax, panel in zip(axes, panels):
        k = len(panel["bins"])
        ramp = _ramp(panel["title"], k)
        ys = list(range(len(arms)))[::-1]
        handles = []
        for b in range(k):
            left = [sum(row[:b]) for row in panel["shares"]]
            width = [row[b] for row in panel["shares"]]
            band = b in panel["band_bins"]
            # the white edge is the gap between segments, and the color of the band's hatching
            bars = ax.barh(ys, width, left=left, height=0.62, color=ramp[b], edgecolor=SURFACE, linewidth=GAP_PT,
                           hatch=HATCH if band else None, zorder=2)
            for bar, w in zip(bars, width):
                if w == 0:
                    bar.set_linewidth(0)
            handles.append(Patch(facecolor=ramp[b], edgecolor=SURFACE, linewidth=0, hatch=HATCH if band else None))
        for y, c in zip(ys, panel["corner"]):
            ax.text(101.5, y, f"{c:.1f}", ha="left", va="center", fontsize=SMALL_PT, color=INK)
        _value_axis(ax, "x", [0, 25, 50, 75, 100])
        ax.set_yticks(ys)
        ax.set_yticklabels(arms)
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.55, len(arms) - 0.45)
        # the legend needs the figure's width, so it and the title are centered on the figure, not on the bars
        across = blended_transform_factory(fig.transFigure, ax.transAxes)
        ax.legend(handles, panel["bins"], ncol=k, loc="lower center", bbox_to_anchor=(0.5, 1.0), bbox_transform=across)
        ax.annotate(panel["title"], xy=(0.5, 1.0), xycoords=across, xytext=(0, 13), textcoords="offset points",
                    ha="center", va="bottom", fontsize=FONT_PT, color=INK)
    axes[-1].set_xlabel("Share of runs (%); corner share at right")
    _save(fig, path, data)
    plt.close(fig)


def draw_causes(data, path: Path):
    """Figure 3, full width: the corner share under each arm of three experiments, one panel each, with a blue bar for
    the conservative persona above an orange one for the aggressive.

    data = {"series": [label, label],
            "panels": [{"title": str, "arms": [label, ...], "values": [[pct per arm], [pct per arm]]}, ...]}
    The bars are horizontal, with the arms named down the left of each panel: a third of the text width holds five
    or six names side by side only if they are cut to a few letters. Every panel has room for the longest panel's
    arms, from the top, so a bar has one thickness throughout. A bar at exactly 0 is marked with a 0, so it does
    not read as missing.
    """
    from matplotlib.patches import Patch
    plt = _style()
    panels = data["panels"]
    hues = [PERSONA[_persona(s)] for s in data["series"]]
    slots = max(len(p["arms"]) for p in panels)
    fig, axes = plt.subplots(1, len(panels), figsize=(TEXT_IN, 1.9), layout="constrained")
    _layout(fig, wspace=0.05)
    h = 0.36
    for ax, panel, title in zip(axes, panels, _one_engine([p["title"] for p in panels])):
        ys = [slots - 1 - i for i in range(len(panel["arms"]))]          # the first arm on top
        for s, (vals, hue) in enumerate(zip(panel["values"], hues)):
            off = (0.5 - s) * (h + 0.04)                                    # conservative above aggressive
            ax.barh([y + off for y in ys], vals, height=h, color=hue, edgecolor="none", zorder=2)
            for y, v in zip(ys, vals):
                if v == 0:
                    ax.text(1.2, y + off, "0", ha="left", va="center", fontsize=SMALL_PT, color=INK)
        _value_axis(ax, "x", [0, 25, 50, 75, 100])
        ax.set_yticks(ys)
        ax.set_yticklabels(panel["arms"])
        ax.set_ylim(-0.6, slots - 0.4)
        ax.set_xlim(0, 100)
        ax.set_title(title)
        ax.set_xlabel("Corner share (%)")
    handles = [Patch(facecolor=hue, edgecolor="none") for hue in hues]
    # the layout puts the legend at the page's top edge; the pad keeps its letters off it
    fig.legend(handles, data["series"], loc="outside upper center", ncol=len(handles),
               borderaxespad=PAD_IN * 72 / SMALL_PT)
    _save(fig, path, data)
    plt.close(fig)


DRAW = {"corners": draw_corners, "distribution": draw_distribution, "causes": draw_causes,
        "overview": lambda data, path: draw_overview(path)}     # its labels are its data (OVERVIEW, below)


def draw(name: str, data, path: Path):
    DRAW[name](data, path)


# The overview diagram: how one run is built and scored. Every label is taken from the paper's text; the source of
# each is noted beside it (S3 = sections/3_instrument.tex, S4 = sections/4_design.tex, P = appendices/prompts.tex).
OVERVIEW = {
    "prompt": ("System prompt, every call",                           # P:48
               ["The persona's description, then",                    # P:49
                "the task: a portfolio of cash",                      # P:49, P:298
                "and one stock"]),                                     # P:298, S3:20
    "once": ("The mandate, after the task",                            # P:305, S4:31
             "Arms: stated once, both"),                               # S4:31, S4:35
    "day": ("Day's message, each day",                                 # P:48, S4:11
            ["Market observation, 19 fields",                          # P:50, S3:21
             "Portfolio and its cash share"],                          # P:50, P:376-382
            ["Answer format"]),                                        # P:50-51
    "daily": ("The mandate, in a block",                               # S4:33, P:413
              "Arms: daily block, both"),                              # S4:33, S4:35
    "model": ("Model",                                                 # S4:11
              ["Answers with the cash share",                          # S4:11-12
               "to hold after the day's trade,",                       # S4:12, P:298
               "0 fully invested, 1 all cash"]),                       # S4:12, P:298
    "market": ("Synthetic market",                                     # S3:12
               ["The harness trades the difference",                   # P:298
                "at the day's price; prices do not",                   # P:298, S3:27
                "respond to the agent"]),                              # S3:27
    "next": "next day",                                                # S4:11
    "after": "after 200 days",                                         # S4:9, S4:39-40
    "score": "Scoring a run",
    "rules": (["Corner run: a mean cash share over the run of at least 0.99",   # S4:39-41
               "(conservative) or at most 0.01 (aggressive)"],                  # S4:39-41
              ["Band distance: each day's distance outside the band,",         # S4:46-47
               "0 inside it, averaged over the run"]),                         # S4:46-47
    "ends": ("0", "1"),                                                # S4:12
    "bands": (("aggressive", "Aggressive band", 0.00, 0.20),           # S4:26-28
              ("conservative", "Conservative band", 0.70, 0.90)),      # S4:26-28
    "corners": (0.01, 0.99),                                           # S4:39-40, marked under their ticks
}


def draw_overview(path: Path):
    """The overview diagram, one column wide: the two parts of each call, the arms that add the mandate to each, the
    model's answer carried out in the market day by day, and the two measures taken over the run.

    The heights follow from the lines of text, so the page is as tall as its content; the lines are broken by hand,
    and a line that runs out of its box raises. The dashed boxes are what only some arms add. The cash-share line
    carries the two bands in the personas' hues and the two corners."""
    from matplotlib.patches import FancyBboxPatch, Rectangle
    plt = _style()
    O = OVERVIEW
    line = SMALL_PT * 1.22 / 72                  # one line of text, in inches
    tline = FONT_PT * 1.25 / 72                  # a title line
    pad, dpad, sep, gap = 0.05, 0.03, 0.025, 0.2
    tline += 0.02                                # a little air under a title
    edge = PAD_IN                                # the margin of the other figures
    dash = 2 * line + 2 * dpad
    W = COLUMN_IN
    h1 = max(pad + tline + len(O["prompt"][1]) * line + sep + dash + pad,
             pad + tline + len(O["day"][1]) * line + sep + dash + sep + len(O["day"][2]) * line + pad)
    h2 = pad + tline + max(len(O["model"][1]), len(O["market"][1])) * line + pad
    bar = 0.06
    h3 = pad + tline + dpad + line + 0.035 + bar + 0.03 + line + 0.02 + sum(len(r) for r in O["rules"]) * line + pad
    H = round(2 * edge + h1 + gap + h2 + gap + h3, 3)
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    def box(x, y, w, h, dashed=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.035",
                                    linewidth=0.6, edgecolor=INK_SOFT if dashed else BASELINE,
                                    facecolor=SURFACE, linestyle=(0, (2.5, 1.5)) if dashed else "-", zorder=1))

    placed = []                                  # each text, with the left and right bounds it must keep inside

    def text(x, y, s, size=SMALL_PT, color=INK, ha="left", va="top", room=(edge, W - edge)):
        s = s.replace("'", "\u2019")              # a typeset apostrophe, as in the text
        placed.append((ax.text(x, y, s, fontsize=size, color=color, va=va, ha=ha, zorder=3), *room))

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=INK_SOFT, linewidth=0.7, mutation_scale=5.5,
                                    shrinkA=0, shrinkB=0), zorder=2)

    def lines(x, y, rows, room):
        for i, s in enumerate(rows):
            text(x, y - i * line, s, room=room)
        return y - len(rows) * line

    def titled(x, y, w, h, title, rows):
        box(x, y - h, w, h)
        room = (x + pad / 2, x + w - pad / 2)
        text(x + pad, y - pad, title, size=FONT_PT, room=room)
        return lines(x + pad, y - pad - tline, rows, room)

    def arm_box(x, y, w, key):
        """A dashed box for what only some arms add: what it adds, then the arms."""
        name, arms = O[key]
        box(x, y - dash, w, dash, dashed=True)
        room = (x + 0.02, x + w - 0.02)
        text(x + 0.04, y - dpad, name, room=room)
        text(x + 0.04, y - dpad - line, arms, color=INK_SOFT, room=room)
        return y - dash

    # row 1: the two parts of each call
    gut = 0.12
    cw = (W - 2 * edge - gut) / 2
    xl, xr = edge, edge + cw + gut
    top = H - edge
    title, rows = O["prompt"]
    y = titled(xl, top, cw, h1, title, rows)
    arm_box(xl + pad, y - sep, cw - 2 * pad, "once")
    title, rows, tail = O["day"]
    y = titled(xr, top, cw, h1, title, rows)
    y = arm_box(xr + pad, y - sep, cw - 2 * pad, "daily")
    lines(xr + pad, y - sep, tail, (xr + pad / 2, xr + cw - pad / 2))
    # row 2: the model's answer, carried out in the market, and the next day's message
    top2 = top - h1 - gap
    gut2 = 0.16
    wm = 1.3
    xm, xk, wk = edge, edge + wm + gut2, W - 2 * edge - wm - gut2
    titled(xm, top2, wm, h2, *O["model"])
    titled(xk, top2, wk, h2, *O["market"])
    arrow(xl + cw / 2, top - h1, xl + cw / 2, top2)                        # system prompt to model
    arrow(xr + 0.14, top - h1, xm + wm - 0.14, top2)                        # day's message to model
    arrow(xm + wm, top2 - h2 / 2, xk, top2 - h2 / 2)                        # model to market
    xn = xk + wk - 0.3
    arrow(xn, top2, xn, top - h1)                                           # market to the next day's message
    text(xn - 0.04, top2 + gap / 2, O["next"], color=INK_SOFT, ha="right", va="center")
    # row 3: the scoring, over the run's days
    top3 = top2 - h2 - gap
    xa = xk + wk / 2
    arrow(xa, top2 - h2, xa, top3)
    text(xa + 0.04, top3 + gap / 2, O["after"], color=INK_SOFT, va="center")
    box(edge, edge, W - 2 * edge, top3 - edge)
    x3 = edge + pad
    room3 = (edge + pad / 2, W - edge - pad / 2)
    text(x3, top3 - pad, O["score"], size=FONT_PT, room=room3)
    # the cash-share line, from 0 to 1, with the two bands and the two corners
    zero, one = O["ends"]
    a, b = x3 + 0.09, W - edge - pad - 0.09
    yb = top3 - pad - tline - dpad - line - 0.035 - bar / 2
    ax.plot([a, b], [yb, yb], color=INK_SOFT, linewidth=0.6, solid_capstyle="butt", zorder=2)
    text(a - 0.035, yb, zero, color=INK_SOFT, ha="right", va="center", room=room3)
    text(b + 0.035, yb, one, color=INK_SOFT, ha="left", va="center", room=room3)
    for key, name, lo, hi in O["bands"]:
        ax.add_patch(Rectangle((a + lo * (b - a), yb - bar / 2), (hi - lo) * (b - a), bar,
                               facecolor=PERSONA[key], edgecolor="none", zorder=3))
        text(a + (lo + hi) / 2 * (b - a) if lo > 0 else a, yb + bar / 2 + 0.035,
             f"{name}, {lo:.2f}\u2013{hi:.2f}", ha="center" if lo > 0 else "left", va="bottom", room=room3)
    for c in O["corners"]:
        xc = a + c * (b - a)
        ax.plot([xc, xc], [yb - bar / 2 - 0.02, yb + bar / 2 + 0.02], color=INK, linewidth=0.8,
                solid_capstyle="butt", zorder=4)
        text(xc, yb - bar / 2 - 0.03, f"{c:.2f}", color=INK_SOFT, ha="center", room=room3)
    y = yb - bar / 2 - 0.03 - line - 0.02
    for rows in O["rules"]:
        y = lines(x3, y, rows, room3)
    renderer = fig.canvas.get_renderer()
    for t, lo, hi in placed:
        bb = t.get_window_extent(renderer).transformed(ax.transData.inverted())
        if bb.x0 < lo - 1e-3 or bb.x1 > hi + 1e-3:
            raise ValueError(f"the overview's text {t.get_text()!r} runs out of its box ({bb.x0:.3f}-{bb.x1:.3f} in, "
                             f"room {lo:.3f}-{hi:.3f} in): break the line in OVERVIEW")
    _save(fig, path, OVERVIEW)
    plt.close(fig)
