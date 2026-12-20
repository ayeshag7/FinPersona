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

The four figures drawn earlier (corners, distribution, causes, overview) were withdrawn on 13 December 2026 to be
redrawn. Their drawing code stays in `tools/paper/paper_figures.py`.
