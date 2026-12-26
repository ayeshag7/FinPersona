"""The appendix figure of the mandate's own test: cash share by the trend field of the day's prompt, model by model.

It writes overleaf_source_10122026/figs/results_clause.pdf, one column wide, in the first-page figure's colors and
type (the authors' choice of 27 December 2026: option C of the prototypes in figs/prototypes/).

Encoding, stated first.
- Four panels. The rows are personas, the aggressive over the conservative, each under its name. The columns are
  prompts: no mandate, and the mandate in the day's message.
- In a panel the horizontal axis is the trend field in the day's prompt, in order: down, flat, up (-1, 0, 1). The
  vertical axis is the mean cash share on those days, 0 to 100%, one scale for all four panels. The horizontal axis
  is drawn a little under 0, so that lines at 0 stay apart from it.
- One line for each of the nine models. Its three points are the model's cash share summed over all days with that
  field, in all its runs, over the number of those days: a mean over days, not over runs.
- A line's color, aggressive row: what the model does on down days with the mandate in the message. Slate: a mean
  cash share over 75% (these models sell). Brick: under 25% (these stay invested). Ochre: between the two. A model
  keeps its color in both columns, so the color in the left panel is set by the right one. The two larger groups are
  named at their lines in the right panel. Conservative row: every line is slate, which carries no group there.
What carries no value: in the aggressive row a line's white edge only keeps crossing lines apart.

Data: docs/env_v2/generated/v2_1/e9_4/stats_perday/runs_perday.csv, frame none_daily: nine models, 4 scenarios, 122
seeds, 488 runs of 200 days for each model, persona and prompt. The script stops, writing nothing, if a line does
not rest on these runs, each once, if the days by field do not sum to the runs' days, or if the groups do not have
the sizes in EXPECTED_GROUPS. The same checks as the first-page figure's run on the drawing before it is saved: no
text nearer than a point to another text, a line, a point, a box it does not belong to, or the figure's edge.

Usage: python tools/paper/clause_figure.py [--png PREVIEW.png]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import first_page_figure as fp  # noqa: E402
import paper_numbers as pn  # noqa: E402
import results_figures as rf  # noqa: E402

OUT = pn.FIGS / "results_clause.pdf"

# ---- data -----------------------------------------------------------------------------------------------------------
ROWS = ("ENTJ", "ISFJ")                               # the personas, top to bottom
COLUMNS = (("static", "No Mandate"), ("memory", "Mandate in Message"))
FIELDS = (("dn", "Down"), ("fl", "Flat"), ("up", "Up"))
N_MODELS, N_RUNS, N_DAYS = 9, 488, 200
LOW, HIGH = 25.0, 75.0                                # the groups' limits: mean cash share (%) on down days
EXPECTED_GROUPS = (5, 3, 1)                           # aggressive, mandate in the message: under LOW, over HIGH, between


def data():
    """value["persona|arm"][model] = the mean cash share (%) on down, flat and up days; group[model] = low, high or
    mid; days[...] = the days behind each value."""
    names = {pn.short(m): name for m, name in pn.labels().items()}
    runs = {}
    with open(fp.PER_DAY, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["Frame"] == "none_daily" and r["Persona"] in ROWS:
                runs.setdefault((r["Persona"], r["Arm"], names[r["Model"]]), []).append(r)
    models = pn.by_size({m for _, _, m in runs})
    bad = [] if len(models) == N_MODELS else [f"{len(models)} models, not {N_MODELS}"]
    value, days = {}, {}
    for p in ROWS:
        for arm, _ in COLUMNS:
            key = f"{p}|{arm}"
            value[key], days[key] = {}, {}
            for m in models:
                rs = runs.get((p, arm, m), [])
                n = [sum(int(r[f"n_{k}"]) for r in rs) for k, _ in FIELDS]
                if len(rs) != N_RUNS or len({(r["Scenario"], r["Seed"]) for r in rs}) != N_RUNS:
                    bad.append(f"{key} {m}: {len(rs)} runs, not {N_RUNS} distinct ones")
                if sum(n) != N_RUNS * N_DAYS or min(n) == 0:
                    bad.append(f"{key} {m}: the days by trend field are {n}")
                    continue
                value[key][m] = [100 * sum(float(r[f"cash_{k}"]) for r in rs) / d for (k, _), d in zip(FIELDS, n)]
                days[key][m] = n
    if bad:
        raise SystemExit("clause_figure: the data are not the expected runs:\n  " + "\n  ".join(bad))
    down = {m: v[0] for m, v in value["ENTJ|memory"].items()}
    group = {m: "low" if v < LOW else "high" if v > HIGH else "mid" for m, v in down.items()}
    sizes = tuple(sum(g == k for g in group.values()) for k in ("low", "high", "mid"))
    if sizes != EXPECTED_GROUPS:
        raise SystemExit(f"clause_figure: {sizes} models under {LOW:.0f}%, over {HIGH:.0f}% and between on down days, "
                         f"expected {EXPECTED_GROUPS}: {down}")
    return dict(models=models, value=value, days=days, group=group)


# ---- layout, in inches ----------------------------------------------------------------------------------------------
W, M = rf.W, fp.M
FS_COLUMN, FS_LABEL, FS_TITLE = 7.5, 6.5, 6.5         # a column's heading; names and direct labels; the axes' titles
GROUP_COL = {"low": fp.COL["ENTJ"], "high": fp.COL["ISFJ"], "mid": fp.COL["INTJ"]}
LINE_W, DOT = 0.95, 0.0165                            # a model's line (pt) and its points' radius
YT_X = 0.115                                          # the middle of the vertical axes' titles
AX_L, AX_R = 0.405, W - M - 0.035                     # the panels' outer ends
BETWEEN = 0.13                                        # between the two columns
PANEL_W = (AX_R - AX_L - BETWEEN) / 2
INSET = 0.155                                         # from a panel's ends to its first and last field
PLOT_H, UNDER = 0.90, 0.055                           # from 0 to 100%; the horizontal axis under 0
NAME_DY = 0.055                                       # from an axis to the tops of the fields' names
TITLE_GAP = 0.055                                     # from the fields' names down to the axis's title
ROW_GAP = 0.125                                       # from the upper row's names to the lower row's pill
PILL_GAP = 0.085                                      # from a pill to the height of 100%
HEAD_GAP = 0.085                                      # from the columns' headings to the upper pill


def draw(d, path: Path, png: Path | None = None):
    from matplotlib.patches import Circle
    cap, cap_h = rf.cap_of(FS_LABEL), rf.cap_of(FS_COLUMN, "bold")
    drop = max(rf.drop_of(name, FS_LABEL) for _, name in FIELDS)
    title_y = M + 0.02 + rf.drop_of("y", FS_TITLE, "bold")                # the baseline of the axis's title
    zero = {}                                         # the height of 0% in each row, from the bottom up
    zero["ISFJ"] = title_y + rf.cap_of(FS_TITLE, "bold") + TITLE_GAP + drop + cap + NAME_DY + UNDER
    row = PLOT_H + PILL_GAP + rf.PILL_H + ROW_GAP + drop + cap + NAME_DY + UNDER
    zero["ENTJ"] = zero["ISFJ"] + row
    pills_0 = zero["ENTJ"] + PLOT_H + PILL_GAP        # the foot of the upper pill
    heads_y = pills_0 + rf.PILL_H + HEAD_GAP
    H = heads_y + cap_h + 0.02 + M
    c = rf.Canvas(W, H)
    step = (PANEL_W - 2 * INSET) / (len(FIELDS) - 1)
    left = [AX_L + j * (PANEL_W + BETWEEN) for j in range(len(COLUMNS))]
    middle = (AX_L + AX_R) / 2

    for x0, (_, head) in zip(left, COLUMNS):
        c.put(head, x0 + PANEL_W / 2, heads_y, FS_COLUMN, fp.INK, "bold", v="base")
    for p in ROWS:
        base = zero[p] - UNDER
        c.pill(p, middle - c.pill_width(p) / 2, zero[p] + PLOT_H + PILL_GAP + rf.PILL_H / 2)

        def Y(v):
            return zero[p] + PLOT_H * v / 100

        c.line("a vertical axis", (AX_L, base), (AX_L, Y(100)), fp.AXIS, 0.6, 3)
        for v in (0, 50, 100):
            c.line("a tick", (AX_L - 0.028, Y(v)), (AX_L, Y(v)), fp.AXIS, 0.6, 3)
            c.put(str(v), AX_L - 0.048, Y(v), fp.FS_TICK, fp.SOFT, h="right")
        t = c.ax.text(YT_X, Y(50), "Cash Share (%)", rotation=90, ha="center", va="center", fontsize=FS_TITLE,
                      fontweight="bold", color=fp.INK, zorder=8)
        c.fig.canvas.draw()
        e = t.get_window_extent().transformed(c.ax.transData.inverted())
        c.texts.append((f"Cash Share (%), {p}", (e.x0, e.y0, e.x1, e.y1), None))

        for x0, (arm, _) in zip(left, COLUMNS):
            c.line("a horizontal axis", (x0, base), (x0 + PANEL_W, base), fp.AXIS, 0.6, 3)
            xs = [x0 + INSET + k * step for k in range(len(FIELDS))]
            for x, (_, name) in zip(xs, FIELDS):
                c.line("a tick", (x, base - 0.022), (x, base), fp.AXIS, 0.6, 3)
                c.put(name, x, base - NAME_DY, FS_LABEL, fp.INK, v="cap")
            order = sorted(d["models"], key=lambda m: ("low", "high", "mid").index(d["group"][m]))
            for i, m in enumerate(order):
                color = GROUP_COL[d["group"][m]] if p == "ENTJ" else fp.COL["ISFJ"]
                pts = [(x, Y(v)) for x, v in zip(xs, d["value"][f"{p}|{arm}"][m])]
                px, py = [x for x, _ in pts], [y for _, y in pts]
                z = 4 + 0.05 * i                      # every line under every point, so that no point is cut
                if p == "ENTJ":                       # a white edge would hide the lines that run close together below
                    c.ax.plot(px, py, color="white", lw=LINE_W + 0.6, zorder=z, solid_joinstyle="round",
                              solid_capstyle="round")
                c.ax.plot(px, py, color=color, lw=LINE_W, zorder=z + 0.01, solid_joinstyle="round",
                          solid_capstyle="round")
                for a, b in zip(pts, pts[1:]):
                    c.things.append((f"the line of {m}", "seg", (a, b), None))
                for x, y in pts:
                    c.ax.add_patch(Circle((x, y), DOT, fc=color, ec="white", lw=0.35, zorder=z + 1))
                    c.things.append((f"a point of {m}", "circle", ((x, y), DOT + 0.18 / 72), None))
            if (p, arm) == ("ENTJ", "memory"):        # the two groups' names, at their lines
                low, high, _ = EXPECTED_GROUPS
                c.put(f"{high} Models Sell", x0 + PANEL_W, Y(100), FS_LABEL, GROUP_COL["high"], "bold", h="right")
                for k, words in enumerate((f"{low} Stay", "Invested")):
                    c.put(words, x0 + 0.035, Y(36) - 0.098 * k, FS_LABEL, GROUP_COL["low"], "bold", h="left")
    c.put("Trend Field in the Day\u2019s Prompt", middle, title_y, FS_TITLE, fp.INK, "bold", v="base")
    n_text, n_things = c.finish(path, d, png, "the figure of the mandate's own test")
    return H, n_text, n_things


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", type=Path, help="also write a 300 dpi preview here (outside the repository)")
    args = ap.parse_args()
    d = data()
    print(f"{len(d['models'])} models, {N_RUNS} runs a line; mean cash share (%) on down, flat and up days "
          "(group: the aggressive persona's down days, mandate in the message):")
    for p in ROWS:
        for arm, head in COLUMNS:
            print(f"  {fp.PERSONAS[p][0]}, {head}")
            for m in d["models"]:
                v = d["value"][f"{p}|{arm}"][m]
                print(f"    {m:18s}{d['group'][m]:5s}", "  ".join(f"{x:5.1f}" for x in v))
    h, n_text, n_things = draw(d, OUT, args.png)
    print(f"wrote {OUT.relative_to(pn.ROOT)} ({W:.2f} x {h:.3f} in): checks passed, {n_text} texts against one another, "
          f"{n_things} lines, points and boxes and the edges, at {fp.CLEAR * 72:.0f} pt or more")


if __name__ == "__main__":
    main()
