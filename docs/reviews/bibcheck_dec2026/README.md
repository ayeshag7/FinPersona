# Published versions of the arXiv-only references, checked 13 December 2026

The paper's bibliography (`overleaf_source_10122026/custom.bib`) cited 39 works as arXiv preprints only. Three
agents checked each for a published version, 13 works each, on the work's own records: the arXiv record
(comments, journal reference, DOI), Crossref, Semantic Scholar by arXiv id, OpenReview's search, the ACL
Anthology's export, and the venue's own pages. A published version counted only when a venue's record shows it.
Every outside request carried a title, an arXiv id, a DOI or a venue name, never a person's name.

- `arxiv_versions.json`: one record per key: the status, the venue if any, the evidence URLs, and how the paper
  cites the work. `tools/paper/paper_build.py` reads it for its bibliography report.
- `agent_1.json` to `agent_3.json`: the agents' full records, with what each URL showed and what could not be
  read.

## Result

| status | works | what the paper does |
|---|---|---|
| published | 3 | FinMem (a 2025 journal article) and Wang et al. (COLM 2026) now cite the published version. Khetan and Balasubramanian stays a preprint on purpose: the 49-page preprint extends the shorter ICAIF 2026 paper and revises some of its results, and the paper's sentence rests on the preprint |
| accepted, no proceedings yet | 1 | Bajrami et al., on a 2026 IEEE conference's programme: cite the proceedings once they are out |
| a workshop version only | 7 | cited as preprints; the workshops checked are non-archival, and the others were not checked for it |
| no venue found | 28 | cited as preprints |

**A fortieth entry, added later the same day.** `safder2026benchmark`, the earlier benchmark that appendix J sets
the study against, was checked after the three agents' run, by its arXiv identifier alone: a title search would
send the project's name to an outside service. arXiv's record has no journal reference or DOI, OpenAlex marks it
unpublished with arXiv its only location, and DBLP's record of it (returned by agent 2's OpenReview search for
another work) is the preprint's. Semantic Scholar answered HTTP 429. Status: no venue found, cited as a preprint.
arXiv's feed lists ten names because it splits one author's name in two; the paper's title page and DBLP give nine.

## Still to do before submission

- FinMem's quoted passage was checked in the preprint's version 2. The journal's own page could not be read, so
  the passage is still to be checked in the journal text.
- Wang et al.'s passage was found in the preprint, not yet in the COLM camera-ready.
- Re-check the preprints near submission: several are under review at ICLR 2027 or in ACL Rolling Review.
- Sources that refused automated requests: DBLP (a bot check, for all 39), IEEE Xplore, ACM's pages and SSRN.
  Semantic Scholar's title search was rate-limited for some works; its lookup by arXiv id answered for all.
- The ARR note's own requirement stands: every entry is checked by hand against the work's record before
  submission.
