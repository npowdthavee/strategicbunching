# SCImago disciplinary-classification feasibility audit

## Purpose and scope

This audit evaluates the feasibility of a query-order-independent classification for Reviewer 1 Comment 4 (R1.4), without making additional Scopus API requests or changing the original H4 results. It uses the Thai raw Scopus publication file (2016–2025), the annual SCImago files (2016–2025) and the **unmodified** baseline v2 `bunching_tools.py` from `Scientometrics_New_Thread_Handover.zip`.

The reference v2 matching and ranking code returns **174,790 matched Thai publications**, as expected. The original H4 analysis selects 68,002 publications by their retained Scopus `subject_code`: Group A = SOCI, ECON, BUSI and PSYC (13,001 publications); Group B = MEDI, PHYS, ENGI and CHEM (55,001). All counts below are from that reproduced v2 sample. No new H4 bunching coefficients or bootstrap intervals have been estimated.

## What SCImago can identify

Each source-year record reports semicolon-separated broad **Areas** and granular **Categories**, together with SJR scores. This permits a journal-year classification that does not depend on the order of the original Scopus queries. The broad H4 mappings are:

- A: Social Sciences; Economics, Econometrics and Finance; Business, Management and Accounting; Psychology.
- B: Medicine; Physics and Astronomy; Engineering; Chemistry.

SCImago categories classify journals and other sources, not necessarily the content or affiliations of each article. A paper in a multidisciplinary outlet may inherit a source classification that is not the paper's own subject. The alternative is consequently a **journal-based sensitivity analysis**, not a recovery of complete publication-level ASJC subject membership.

## Overlap of broad source areas

| Universe | Papers | Only A | Only B | Both A and B | Neither |
|---|---:|---:|---:|---:|---:|
| All v2-matched Thai publications | 174,790 | 20,163 | 91,537 | 5,097 (2.9%) | 57,993 |
| Original H4 query sample | 68,002 | 11,447 | 52,676 | 3,647 (5.4%) | 232 |
| Original H4 query sample, 75–80 | 6,384 | 721 | 5,416 | 234 (3.7%) | 13 |

Only **21/68,002** original H4 papers have an exclusive SCImago broad-area assignment to the opposite H4 group. The main ambiguity is the 3,647 original-H4 papers in outlets spanning **both** groups. These group-overlap figures are publication-weighted, not counts of unique journals.

Across the 174,790 matched papers, the underlying sources cover **14,079 distinct journal/source identities**, observed at **48,693 source-year combinations**. Of those source-year combinations, 1,957 (4.0%) have Areas containing both H4 groups, and 692 distinct matched source identities fall in both groups in at least one observed year. Also, 36,449/48,693 (74.9%) of matched source-years have more than one granular category. In publication-weighted terms, 121,188/174,790 (69.3%) of papers are in sources with multiple granular categories, while 94,184/174,790 (53.9%) are in sources with more than one broad Area (not necessarily spanning both H4 groups).

## Is the best-category running variable aligned with the H4 field?

The v2 running variable is the **maximum category-specific reconstructed percentile** over granular SCImago Categories for the matched source-year. We inferred a granular Category → broad Area crosswalk using sources assigned to one and only one SCImago Area. This yields **306 uniquely mapped category labels out of 310** observed; none has conflicting assignments among single-area sources. Four rare labels lack single-area evidence. For each matched source-year, we identified the category or tied categories that achieved the maximum percentile, then classified the inferred broad area of that maximum.

| Best-category Area versus original H4 query group | Papers | Share of original H4 sample |
|---|---:|---:|
| Same H4 group | 54,495 | 80.1% |
| Opposite H4 group | 1,983 | 2.9% |
| Outside both H4 groups | 11,520 | 16.9% |
| Tied or mapping not established | 4 | <0.1% |
| Total | 68,002 | 100.0% |

Thus, **13,503/68,002 (19.9%)** of original-H4 publications receive their running-variable value from a category outside their assigned H4 group. The discrepancy is concentrated enough to merit a substantive sensitivity check. Within the 75–80 measurement window, **1,994/6,384 (31.2%)** have their highest-percentile category outside their assigned group (131 in the opposite group and 1,863 outside both groups).

This is *not* a direct measurement of error in the original article's subject code, nor proof of a change to the H4 effect estimate. It quantifies a mismatch between the retained article-query group and the source category determining the running variable. There are four ambiguous/unmapped category assignments in the original H4 sample, and no such cases in the 75–80 window.

## Original query overlap is not recoverable

The raw Thai CSV contains 186,115 rows and 183,419 unique Scopus IDs. Some 2,686 publication IDs repeat, but **no duplicated ID has multiple distinct retained `subject_code` values**. The raw file therefore does not recover all Scopus subject queries in which each publication might have appeared. SCImago broad-area overlap should not be reported as overlap of the original Scopus retrieval queries.

## Recommendation for R1.4

A journal-based alternative is technically feasible, entirely offline. The strongest **query-order-independent** sensitivity analysis would assign every matched Thai paper to **A, B or neither according to the SCImago broad area of the granular category generating its highest reconstructed percentile**. This classification uses the same source-year ranking position as the main estimator, and does not use the first Scopus subject-query label. Using the current crosswalk gives A = 17,585, B = 65,687, neither = 91,513 and five ambiguous/tied assignments (full Thai sample). The resulting populations differ from the original registered groups and must be labelled a **non-preregistered journal-based sensitivity**; they cannot substitute for the original H4 test.

A complementary fixed-original-H4-sample check could remove/relabel the 3,647 papers in journals belonging to both broad H4 areas and flag the 21 exclusive opposite-group assignments. That addresses overlapping journal categories but **does not** eliminate the fundamental query-order dependence of original sample selection. Similarly, restricting the original H4 sample to the 54,495 publications whose best category aligns with their H4 group would clarify the running-variable mismatch, but would remain conditional on original query-group membership.

The recommended next exercise is a **small, separate H4 sensitivity run** using the best-category-area alternative and journal-cluster bootstrap for the between-group difference. It should compare the sign and magnitude with the original -13.2 percentage-point difference, not be framed as a search for significance. If the estimates change appreciably, H4 should remain a clearly qualified exploratory result or be placed in the Appendix. No further API retrieval is required.

## Reproducibility and limitations

Run `python assess_scimago_overlap.py` from this directory after extracting the handover's `raw_data/papers_thailand.csv`, `raw_data/scimagojr 2016.csv`–`2025.csv` and `baseline_v2_code/bunching_tools.py` under this audit directory's `input/` subdirectories. Run `python validate_audit.py` to reconcile the principal totals. The baseline module and raw data were never modified. CSV and JSON results are in `results/`. All requested source classifications are based on 2016–2025; no Singapore or Malaysian raw publication records were used.
