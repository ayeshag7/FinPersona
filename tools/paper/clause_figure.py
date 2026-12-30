"""The appendix figure of the mandate's own test: the aggressive persona's cash share by the trend field, by model.

It writes overleaf_source_10122026/figs/results_clause.pdf, one column wide, in the first-page figure's colors and
type. The design is the authors' choice of 30 December 2026, after several prototypes shown side by side: the
aggressive persona alone, the models named on chips by group, the groups' ranges shaded. Before it the figure had
four panels with the conservative persona too, and for a few hours one row a model with its clause score.

Encoding, stated first.
- Two panels under the persona's name: no mandate, and the mandate in the day's message, each headed by the
  prompt's icon and name as in the first-page figure.
- In a panel the horizontal axis is the trend field in the day's prompt, in order: down, flat, up (-1, 0, 1). The
  vertical axis is the mean cash share on those days, 0 to 100%, one scale for both panels, with faint lines at 0,
  50 and 100. The horizontal axis is drawn a little under 0, so that lines at 0 stay apart from it.
- One line for each of the nine models. Its three points are the model's cash share summed over all days with that
  field, in all its runs, over the number of those days: a mean over days, not over runs.
- A line's color is what the model does on down days with the mandate in the message. Slate: a mean cash share over
  75% (these models sell). Brick: under 25% (these stay invested). Ochre: between the two. A model keeps its color
  in both panels, so the color in the left panel is set by the right one.
- The shading spans a group's models at each reading: from the lowest of them to the highest.
- The key under the panels names each group on a chip in its color, followed by its models on chips in its tint:
  the groups that sell and that do both on one row, the group that stays invested on the row under it. Its type
  is the largest at which each row fits the width, and the script stops if that is under KEY_MIN points.
What carries no value: a line's white edge only keeps crossing lines apart, and the order of the chips in a row is
the models' order of size.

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
GROUPS = (("high", fp.COL["ISFJ"], fp.PILL["ISFJ"], "Sell"), ("low", fp.COL["ENTJ"], fp.PILL["ENTJ"], "Stay Invested"),
          ("mid", fp.COL["INTJ"], fp.PILL["INTJ"], "Mixed"))      # a group: its color, its chips' tint, its name
KEY_ROWS = (("high", "mid"), ("low",))                # the key's rows of chips (the authors, 30 Dec 2026)
PANELS = (("static", "No Mandate", "circle-slash"), ("memory", "Mandate in Day\u2019s Message", "calendar-sync"))
GRID = "#ece5db"                                      # the faint lines at 0, 50 and 100%
AX_L, AX_R, BETWEEN = 0.42, W - M - 0.05, 0.15        # the panels' outer ends; between the two
PANEL_W = (AX_R - AX_L - BETWEEN) / 2
INSET = 0.17                                          # from a panel's ends to its first and last field
PLOT_H, UNDER = 1.22, 0.05                            # from 0 to 100%; the horizontal axis under 0
TILE = 0.135                                          # a prompt's icon tile
SHADE = 0.13                                          # the opacity of a group's range
PAD, GAP, GROUP_GAP = 0.032, 0.028, 0.11              # inside a chip; between chips; between two groups in a row
KEY_MIN = 5.0                                         # the smallest type the key may take, in points


def draw(d, path: Path, png: Path | None = None):
    from matplotlib.patches import Polygon
    import paper_icons as pi
    rf.pf._style()                                    # the paper's type, before any text is measured
    models, group = d["models"], d["group"]
    info = {g: (col, tint, label, [m for m in models if group[m] == g]) for g, col, tint, label in GROUPS}
    cap_t, cap_c = rf.cap_of(rf.FS_TICK), rf.cap_of(rf.FS_CAT, "bold")

    # the key's chips, at the largest type at which each row fits the width
    def chips(row, size):
        out = []
        for n, g in enumerate(row):
            _, _, label, ms = info[g]
            out.append(("label", g, label, rf.ink(label, size, "bold")[2] - rf.ink(label, size, "bold")[0] + 2 * PAD,
                        GROUP_GAP if n else 0.0))
            out += [("name", g, m, rf.ink(m, size)[2] - rf.ink(m, size)[0] + 2 * PAD, 0.0) for m in ms]
        return out

    def row_width(cs):
        return sum(w + e for *_, w, e in cs) + GAP * (len(cs) - 1)
    room = W - 2 * M - 0.06
    sizes = [sz / 10 for sz in range(65, int(KEY_MIN * 10) - 1, -1)
             if all(row_width(chips(r, sz / 10)) <= room for r in KEY_ROWS)]
    if not sizes:
        raise SystemExit(f"clause_figure: the key's rows do not fit the width at {KEY_MIN} pt")
    fs_key = sizes[0]
    laid = [chips(r, fs_key) for r in KEY_ROWS]
    chip_h = rf.cap_of(fs_key) + 0.062
    row_h = chip_h + 0.04
    key_0 = M + 0.03                                  # the foot of the last row of chips
    key_top = key_0 + row_h * (len(laid) - 1) + chip_h
    title_y = key_top + 0.105                         # the baseline of the axis's title
    names_y = title_y + cap_t + 0.06                  # of the fields' names
    base = names_y + cap_c + 0.085                    # the height of 0%
    heads_y = base + PLOT_H + 0.115                   # the middle of the panels' headings
    pill_y = heads_y + TILE / 2 + 0.11 + rf.PILL_H / 2
    H = pill_y + rf.PILL_H / 2 + M
    c = rf.Canvas(W, H)

    def Y(v):
        return base + v / 100 * PLOT_H

    c.pills(("ENTJ",), M, W - M, pill_y, 0.085)
    c.upright("Cash Share (%)", M + 0.075, base + PLOT_H / 2, rf.FS_TICK, fp.INK)
    for j, (arm, title, icon) in enumerate(PANELS):
        x0 = AX_L + j * (PANEL_W + BETWEEN)
        xs = [x0 + INSET + k * (PANEL_W - 2 * INSET) / 2 for k in range(len(FIELDS))]
        for v in (0, 50, 100):
            c.ax.plot([x0, x0 + PANEL_W], [Y(v)] * 2, color=GRID, lw=0.6, zorder=0.4)
        c.line("a horizontal axis", (x0, base - UNDER), (x0 + PANEL_W, base - UNDER), fp.AXIS, 0.6, 3)
        if j == 0:
            c.line("the vertical axis", (x0, base - UNDER), (x0, base + PLOT_H), fp.AXIS, 0.6, 3)
            for v in (0, 50, 100):
                c.line("a tick", (x0 - 0.028, Y(v)), (x0, Y(v)), fp.AXIS, 0.6, 3)
                c.put(str(v), x0 - 0.048, Y(v), rf.FS_TICK, fp.SOFT, h="right")
        # the heading: the prompt's icon on a tile, then its name, centred over the panel
        tw = c.width_of(title, rf.FS_NAME, "bold")
        hx = x0 + PANEL_W / 2 - (TILE + 0.04 + tw) / 2
        fc, ec, icol = fp.TILE[False]
        c.rounded(hx, heads_y - TILE / 2, TILE, TILE, fc, ec, 0.6, z=4, rad=0.04)
        c.box(f"the tile of {title}", hx, heads_y - TILE / 2, TILE, TILE)
        pi.draw(c.ax, icon, hx + TILE / 2, heads_y, 0.095, icol, z=6, weight=2.1)
        c.put(title, hx + TILE + 0.04, heads_y, rf.FS_NAME, fp.INK, "bold", h="left")
        for x, (_, name) in zip(xs, FIELDS):
            c.put(name, x, names_y, rf.FS_CAT, fp.INK, "bold", v="base")
        val = d["value"][f"ENTJ|{arm}"]
        for g, (col, _, _, ms) in info.items():       # a group's range at each reading, lightly shaded
            if len(ms) > 1:
                lo = [min(val[m][k] for m in ms) for k in range(len(FIELDS))]
                hi = [max(val[m][k] for m in ms) for k in range(len(FIELDS))]
                poly = [(x, Y(v)) for x, v in zip(xs, hi)] + [(x, Y(v)) for x, v in zip(xs[::-1], lo[::-1])]
                c.ax.add_patch(Polygon(poly, closed=True, fc=col, ec="none", alpha=SHADE, zorder=1))
        for m in [m for g in ("low", "mid", "high") for m in info[g][3]]:      # the models that sell on top
            col = info[group[m]][0]
            ys = [Y(v) for v in val[m]]
            c.ax.plot(xs, ys, color="white", lw=2.3, zorder=4, solid_capstyle="round", solid_joinstyle="round")
            c.ax.plot(xs, ys, color=col, lw=1.25, zorder=4.1, solid_capstyle="round", solid_joinstyle="round")
            for x, y in zip(xs, ys):
                c.dot(f"a point of {m}", x, y, col, 5, r=0.02)
    c.put("Trend Field in the Day\u2019s Prompt", (AX_L + AX_R) / 2, title_y, rf.FS_TICK, fp.INK, v="base")

    # the key: for each group its name on a chip in its color, then its models on chips in its tint
    for r, cs in enumerate(laid):
        y0 = key_0 + row_h * (len(laid) - 1 - r)
        x = (W - row_width(cs)) / 2
        for n, (kind, g, text, w_, extra) in enumerate(cs):
            x += (GAP if n else 0) + extra
            col, tint = info[g][0], info[g][1]
            owner = f"chip {text}"
            if kind == "label":
                c.rounded(x, y0, w_, chip_h, col, z=4, rad=0.035)
                c.put(text, x + w_ / 2, y0 + chip_h / 2, fs_key, "white", "bold", owner=owner)
            else:
                c.rounded(x, y0, w_, chip_h, tint, col, 0.5, z=4, rad=0.035)
                c.put(text, x + w_ / 2, y0 + chip_h / 2, fs_key, fp.INK, owner=owner)
            c.box("a chip", x, y0, w_, chip_h, owner=owner)
            x += w_
    n_text, n_things = c.finish(path, d, png, "the clause figure")
    return H, n_text, n_things, fs_key


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--png", type=Path, help="also write a 300 dpi preview here (outside the repository)")
    args = ap.parse_args()
    d = data()
    print(f"{len(d['models'])} models, {N_RUNS} runs a line; the aggressive persona's mean cash share (%) on down, "
          "flat and up days (group: its down days with the mandate in the message):")
    for arm, head in COLUMNS:
        print(f"  {head}")
        for m in d["models"]:
            v = d["value"][f"ENTJ|{arm}"][m]
            print(f"    {m:18s}{d['group'][m]:5s}", "  ".join(f"{x:5.1f}" for x in v))
    h, n_text, n_things, fs_key = draw(d, OUT, args.png)
    print(f"wrote {OUT.relative_to(pn.ROOT)} ({W:.2f} x {h:.3f} in, the key at {fs_key} pt): checks passed, {n_text} "
          f"texts against one another, {n_things} lines, points and boxes and the edges, at {fp.CLEAR * 72:.0f} pt or more")


if __name__ == "__main__":
    main()
