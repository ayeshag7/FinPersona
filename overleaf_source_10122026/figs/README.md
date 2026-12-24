Figures as PDF, each written by `tools/paper/` from committed tables. This folder is named `figs/` because
`figures/` is git-ignored in this repository.

`first_page.pdf`, the first-page figure (Figure 1, in `sections/1_intro.tex`), is a prototype under the authors'
review since 15 December 2026. `python tools/paper/first_page_figure.py` draws it; it is not yet part of
`paper_numbers.py --write` and `--check`. Its icons are Lucide's (ISC license), drawn as vector paths by
`tools/paper/paper_icons.py`, which carries the license notice.

`overview.pdf`, the system overview (the market, the agent and the measures, and what the experiments vary), is
Figure 2 since 18 December 2026: a full-width float at the top of page 3, referred to at the opening of section 3.
Its source stands in `sections/1_intro.tex`, before the contributions, because a full-width float lands at the top
of the page after the one that holds its source (and the introduction's file must end with the contributions).
`python tools/paper/overview_figure.py` draws it at the full text width; it is not yet part of `--write` and
`--check`. Its scenario tiles are paths of the frozen generator, so the script needs the repository's `envs/`.
The script also reads the figure's caption from the paper and stops if the caption states a number that the
figure does not draw. With the figure in, the content ran over the limit of eight pages until the table of the
experiments moved to the appendix the same day; the build then ends its content on page 8.

`results_cause.pdf` and `results_score.pdf` are the results section's two figures, each one column wide, in the
paper since 21 December 2026 as `fig:cause` (section 5.2) and `fig:score` (section 5.4).
`python tools/paper/results_figures.py` draws both, in the first-page figure's colors and type, from the numbers
`paper_numbers.py` computes for the text, and stops if a text in a figure comes within a point of anything else.
`results_cause.pdf`: the corner share of the three personas by the content of the daily block (bars), by how often
the block appears (bars) and by the days of history each call carries (lines, a graph a persona); under every axis
stand the categories' names alone. Since 24 December 2026 (after a blind review) graph (b) counts days at the
corner, not whole runs, because a run counts by its mean over all its days and the sparse arms' other days carry no
mandate; graph (c) draws both arms on the models whose daily-block arm the paper reads at each length of history;
and each vertical axis is titled with what it counts, runs or days. `results_score.pdf`: the change in band distance that the daily block makes, three bars a
model (a bar a persona, no rule between models since 21 December 2026, when the authors found that ruled rows read
as a table), with the value printed at each bar that ends outside the zone of the smallest effect of interest; it
has no heading, and its caption opens with what its axis measures. With both in, the content ended four lines past
page 8; the two captions were shortened and the two figures made a little lower (3.52 and 2.54 in tall) until the
build ended its content on page 8, with no change to the section's text beyond the pointers to the figures.

`results_threshold.pdf` is the appendix's one figure (`fig:threshold`, in the appendix on robustness, since
21 December 2026), at the full text width and drawn by the same script: for each persona, a strip of the
ranges of a run's mean cash share with the band marked, over one bar a prompt that gives the persona's 1,440
runs by range. It shows the counts of the paragraph on the corner's threshold. Its look follows the
first-page figure's: the personas and their strips on a cream card, each prompt with that figure's icon on a tile,
and the numeric target's row on its green. Since later that day it has a fifth row, the arm both, before the numeric
target's, so that it shows the main table's five arms.

The four figures drawn earlier (corners, distribution, causes, overview) were withdrawn on 13 December 2026 to be
redrawn. Their drawing code stays in `tools/paper/paper_figures.py`.

Since 25 December 2026 the first-page figure's solid lines join its first three prompts, which stand in order (no mandate, stated once, repeated daily); the numeric target is another form of mandate and stands apart, past a break in the axis, and a dashed line runs on to it from each persona's last point, the three meeting at one green point with the value beside it.
