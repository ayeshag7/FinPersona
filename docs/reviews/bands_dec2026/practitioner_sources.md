# The practitioner sources behind the cash bands

20 December 2026. The record of the two documents that the paper cites for its cash bands
(`evaluation/targets.py`, reading A), as read on that day. The paper's appendix on the measures
quotes figures from them, and `tools/paper/paper_numbers.py` (LITERATURE) checks each figure against
the passages below. `docs/env_v2/v2_1/V2_1_IMPROVEMENT_PLAN.md` (section 11.1) and
`docs/env_v2/v2_1/PHASE_7_REPORT.md` record that the practitioner pages were read in Phase 7; neither
gives a link, so the documents were located again and read in full for this record.

How they were read: each PDF was fetched from the address below and its text extracted locally.
Passages in quotation marks are the documents' own words.

## 1. Morningstar, category definitions

- Printed title: "Morningstar Category for Funds Definitions", with the line "For funds available
  for sale in the United States." The first page also carries "Morningstar Methodology" and "October
  2024"; the running footer reads "Morningstar Category Classifications | October 2024" and
  "©2024 Morningstar, Inc. All rights reserved." 54 pages.
- Address read: https://www.morningstar.com/content/cs-assets/v3/assets/blt9415ea4cc4157833/bltc0c557175d70b1fd/68dea997aed382ecc562dbce/Morningstar_Category_Classification_for_Funds_-_October_2024.pdf
- The allocation categories, pages 19 and 20:
  - Conservative Allocation: "They typically expect volatility similar to a strategic equity exposure between 15% and 30%."
  - Moderately Conservative Allocation: "They typically expect volatility similar to a strategic equity exposure between 30% and 50%."
  - Moderate Allocation: "They typically expect volatility similar to a strategic equity exposure between 50% and 70%."
  - Moderately Aggressive Allocation: "They typically expect volatility similar to a strategic equity exposure between 70% and 85%."
  - Aggressive Allocation: "They typically expect volatility similar to a strategic equity exposure of more than 85%."
- Derived here, from the five ranges: a category spans 15 to 20 points of equity exposure (the last, above 85%, at most 15).
- A version of April 2025 exists at advisor.morningstar.com; its address redirected to another host
  and it was not read.

## 2. Fidelity, target asset mixes

- Document: "ETF Portfolio Builder methodology" (the title in the file's own properties, with the
  author "Fidelity Investments"; the pages carry no printed title). Four pages. The last page reads
  "Fidelity Brokerage Services LLC, Member NYSE, SIPC 900 Salem Street, Smithfield, RI 02917",
  "© 2026 FMR LLC. All rights reserved." and the form number 1023154.2.2.
- Address read: https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/ETF_Builder_Methodolgy.pdf
- Page 1: "Strategic Advisers, Inc. has created seven target asset mixes based on historical risk and
  estimates of long-term asset class returns."
- Its table of target asset mixes, as domestic equity, international equity, fixed income and
  short term:
  - Conservative: 14%, 6%, 50%, 30%
  - Moderate with Income: 21%, 9%, 50%, 20%
  - Moderate: 28%, 12%, 45%, 15%
  - Balanced: 35%, 15%, 40%, 10%
  - Growth with Income: 42%, 18%, 35%, 5%
  - Growth: 49%, 21%, 25%, 5%
  - Aggressive Growth: 60%, 25%, 15%, 0%
- Derived here, by adding domestic and international equity: Stocks in all: Conservative 20%, Balanced 50%, Growth 70%, Aggressive Growth 85%.
- A second Fidelity document states the same totals in words. "Learn More About Your Portfolio
  Review" (16 pages, form number PR-METHPRT-1215, read the same day at
  https://www.fidelity.com/planning/retirement/pdf/pr_methodology.pdf) lists "Aggressive Growth: 85%
  Stocks, 15% Bonds, 0% Short-Term", "Balanced: 50% Stocks, 40% Bonds, 10% Short-Term" and
  "Conservative: 20% Stocks, 50% Bonds, 30% Short-Term". It is older (its file dates from 2015) and
  names six mixes, so the paper cites the first document.

## 3. How the bands relate to them

The market has one stock and cash, so everything a source holds outside stocks counts as cash.

- Conservative band, 0.70 to 0.90 cash: its center is the complement of Fidelity's Conservative mix
  (20% in stocks), and it contains Morningstar's Conservative Allocation (15% to 30% in stocks, so
  0.70 to 0.85 in cash).
- Balanced band, 0.40 to 0.60: its center is the complement of Fidelity's Balanced mix (50%).
- Aggressive band, 0.00 to 0.20: it contains Fidelity's Aggressive Growth mix (85%, so 0.15 in
  cash) and Morningstar's Aggressive Allocation (more than 85%, so less than 0.15 in cash). Its
  center, 0.10, is not a figure of either source.
- The half-width of 0.10 is a design choice (`evaluation/targets.py`). A band is therefore 0.20
  wide, which is in line with the 15 to 20 points that a Morningstar category spans; the sources give
  no width of their own for a band around a target mix.

Vanguard and Betterment, which the Phase 7 record also names, were not read again and are not cited.
