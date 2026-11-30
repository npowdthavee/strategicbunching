# Publication Concentration near Journal Quartile Boundaries: Evidence from Thailand

This repository contains the revised descriptive analysis of publication concentration near journal-quartile boundaries, with Thailand as the primary sample and Singapore and Malaysia as descriptive comparisons. Period and country comparisons do not identify causal effects of publication incentives.

## Current revision: reproduction entry points

See [the final exhibit map](second_round/FINAL_EXHIBITS.md), [Table A1 and Figure A6 instructions](second_round/APPENDIX_A1_A6.md), [the three-country V1–V2 audit](second_round/COMPARE_V1_V2.md), and [the second-round setup guide](second_round/README.md). The older Thailand-only audit is retained for provenance. No manuscript copies or licensed raw records are included in the current tree.

## New H4 disciplinary-classification sensitivity (29 November 2026)

The additional [H4 sensitivity notebook, reproducible Python script, and 2,000-bootstrap results](second_round/disciplinary_classification/README.md) compare the original preregistered Scopus query groups with two journal-based classifications independent of Scopus retrieval order: exclusive SCImago broad areas and the area associated with each journal's best reconstructed percentile. Both substantially change point estimates, but **journal-level 95% confidence intervals for all three between-group differences include zero**. The results appear as **Appendix Table A1** in the revised manuscript. This is an exploratory classification analysis, not evidence of discipline-specific incentive responses.

## Second-round R&R analyses (November 2026)

The additional analyses addressing the second-round **Scientometrics** referees are in [`second_round/`](second_round/README.md). They include original v1/v2 reconciliation, worldwide journal-volume benchmarks, matched journal-exclusion comparisons, within-journal quartile-transition analyses, and an independent SCImago disciplinary-classification audit. The attempted author-affiliation retrieval notebook is retained for transparency but **did not retrieve usable author lists**.

The original v2 notebook and `bunching_tools.py` remain unchanged; their Git hashes match the dated handover. The added source files, offline tests and compact result tables are accompanied by [a 108-file integrity manifest](second_round/source_hashes.json) and [a verifier](second_round/verify_source_hashes.py). The raw Scopus CSVs for all three countries, annual ranking files, and large saved intermediate panels are **not** committed to this public repository. See the second-round guide for input preparation, exact commands, stored validation results and the local input requirements for all three countries.

The new analyses are descriptive. In particular, journal-level bootstrap intervals are substantially wider than paper-level intervals, and neither the worldwide-volume check nor the transitions identifies responses to Thailand's 2019 reform. Historical planning and figure-numbering references below may predate the second-round revision. The current exhibit map in the second-round guide takes precedence.

## Repository files

| File | Purpose |
|---|---|
| `analysis_notebook.ipynb` | Complete revised analysis pipeline |
| `bunching_tools.py` | Shared preparation, estimation and figure functions (`paper-primary-v4`) |
| `02_timing_and_specification_checks.ipynb` | Optional standalone timing and specification rerun |
| `03_journal_composition_checks.ipynb` | Optional standalone composition rerun |
| `Appendix_Figure_A7_Official_Q1_Boundary.ipynb` | Separate official-boundary robustness check; run independently |
| `requirements.txt` | Analysis environment dependencies |
| `VALIDATION_REPORT.md` | Validation scope recorded during development |
| `BOUNDARY_UPDATE.md` | Development notes on boundary and inference updates |
| `MANUSCRIPT_ANALYSIS_PLAN.md` | Earlier planning document; not the final manuscript or exhibit numbering |
| `scopus_datapull.py` | Original collection script, retained for provenance |

Raw publication records and annual ranking CSVs are not included. Use your existing input data; updating the analysis does not require another Scopus collection run. The study was preregistered, with implementation changes and additional exploratory checks documented in the manuscript's Appendix A9. Historical output filenames and development plans do not necessarily match final manuscript numbering or the subset of analyses reported.

Install the analysis environment with `pip install -r requirements.txt`. The retained collection script is separate from this workflow and may require additional dependencies and Scopus credentials.

## Appendix Figure A6: official Q1 boundary check (historical notebook filename A7)

Run `Appendix_Figure_A7_Official_Q1_Boundary.ipynb` separately after setting `DATA_DIR`, `RANK_DIR` and `OUT`. It needs `papers_thailand.csv` and annual SCImago files for 2016–2025. The helper module is embedded, so no separate module import is needed for this notebook.

The notebook compares the reference reconstruction, midpoint ranks, and midpoint ranks translated so that the identifiable official Q1 transition is at 75. It uses a common sample, audits ambiguous transitions and inconsistent classifications, and exports exclusion counts. It does not rescale ranks separately within quartiles or replace the main running variable. Both paper and journal bootstrap intervals are produced (1,000 replications by default), including one- and five-point windows. The official-boundary check is exploratory.

Outputs are written to `outputs/official_boundary_robustness`, including `Appendix_Figure_A7_official_boundary.pdf`, a PNG, a separate caption text file, `boundary_estimates.csv`, `window_official_labels.csv`, category/journal audits and sample coverage. The PDF is figure-only. Inspect sample retention and both bootstrap intervals before interpreting the result.

## What to upload

For a complete 2016–2025 run, upload:

1. `analysis_notebook.ipynb` from this package.
2. **The updated `bunching_tools.py` from this package. Replace the old copy.**
3. `papers_thailand.csv`, `papers_singapore.csv`, `papers_malaysia.csv`.
4. Annual SCImago CSVs for 2015–2025, named `scimagojr YYYY.csv` or `scimago_YYYY.csv`.

That is 16 essential files. The ranking year 2015 supports lagged 2016 matching. The data files are not included in this repository. Do not rerun the Scopus collection script. No credentials are required.

Install dependencies if needed: `%pip install numpy pandas matplotlib`.

## Run order

Restart Python after replacing the module. Open `analysis_notebook.ipynb` and run it from top to bottom. It is now the complete pipeline, including timing checks, composition checks, reconciliation, and figures/tables. You do **not** need to run notebooks 02 and 03 afterward. They remain optional standalone reruns and use the same shared module and configurations.

Keep the module and data together. The setup locates the module in the working directory or `/datasets/_deepnote_work`; set `MODULE_DIR` only if discovery is ambiguous, and change `DATA_DIR` if CSVs are elsewhere. Use the same `ANALYSIS_YEARS`, `COUNTRIES_TO_RUN`, `BOOTSTRAPS` and specification across runs. Default bootstraps: 500. A reduced-bootstrap run is for troubleshooting, not final inference.

If both ranking filenames exist, the notebook retains `scimagojr YYYY.csv` and backs up `scimago_YYYY.csv`, recording file hashes. Non-identical files must be reviewed to ensure the intended ranking version was selected. Originals are never overwritten.

## Outputs

- `outputs/main`: sample audits, matching decisions, ranking validation, main estimates, paper-bootstrap primary estimates and separately labelled journal robustness, descriptive changes, field groups, Q2 and upper tail.
- `outputs/timing`: annual/lagged estimates, alternative periods, specification/placebo/tie grids.
- `outputs/composition`: journal influence, stable journals, journal supply, publisher and field-composition checks.
- `outputs/reconciliation`: original-code benchmark and sequential correction bridge; comparison with printed manuscript coefficients.
- `outputs/manuscript`: counterparts of original Figures 1–9/A1–A3, compact tables, added diagnostic figures, captions, exhibit manifest and numerical-output index.

The last cell creates `revision_results.zip` containing generated outputs (excluding input backups), ready to upload for review.

Read `MANUSCRIPT_ANALYSIS_PLAN.md` for exhibit locations, reviewer-point mapping and remaining writing/data limitations. Appendix B's fiscal calculation is deliberately retired. No results should be called reform effects or welfare losses.

## Matching and measurement

The module excludes ISSN 20971605 in ranking year 2021, preserving both ranking records. Print/electronic conflicts use a unique exact recorded-title match (case/outer whitespace ignored); unresolved cases remain unmatched. Candidate choices and impact counts are exported. Other ambiguous ISSNs stop execution. These are transparent matching rules, not external verification of all metadata.

The primary percentile is reconstructed from source-category records with an official Q1-Q4 label, ranked by published SJR score within each granular category and year, then maximised across categories. Quartile-bearing book series are retained. The official labels do not mechanically reposition any observation. Descriptive quartile shares use the supplied official labels directly. Check official-quartile agreement near the boundary before interpretation. `b` is not a percentage; the main five-bin percentage excess is 20 × b. Primary confidence intervals use paper resampling; journal resampling is supplementary robustness; ranking measurement uncertainty and policy exposure uncertainty are not identified.

## Limitations

University schedules/affiliations, submission dates and complete collaboration metadata are absent. Malaysia may be capped. Publisher exclusions do not identify open-access effects. No new API data are needed for the agreed descriptive scope, but these limitations remain.

`VALIDATION_REPORT.md` records the scope of earlier development tests; it is not a certification that every final empirical output has been rerun for this repository update. Publishing this package does not itself rerun the analysis.

## Recovering after a Python restart

A restart clears variables but normally leaves exported files in the project filesystem. A `NameError` for `RUN_RECONCILIATION` after a restart means the setup has not been rerun; defining that flag alone will not restore the analysis data.

To resume outputs already generated by this exact primary-definition version, set `START_FRESH_RUN = False` in the configuration cell, rerun that cell, then the `d, ranks, category_ranks, raw = prepare(...)` cell. If the earlier analytical CSVs remain in `outputs/main`, `outputs/timing` and `outputs/composition`, you can then run reconciliation, manuscript exhibits and the final archive cell without repeating the intervening bootstrap analyses. If outputs are incomplete, rerun the missing sections.

The reconciliation reader now processes one ranking year at a time, reads only needed columns and releases intermediate stage data. Completed stages are checkpointed to `original_to_revised_bridge_partial.csv` and `bridge_sample_coverage_partial.csv`. These are partial results until the final files are produced. This reduces peak memory; a screenshot alone cannot establish why a kernel restarted.

## Primary definition and ranking sensitivities

Use `RANK_UNIVERSE = "quartile_labels"` (the default) for the primary paper. The continuous/fine-scale running variable remains a reconstructed percentile. Sources with an SJR score but no quartile label are excluded from the primary ranking denominator. Source-category records carrying Q1-Q4 labels, including eligible book series, are retained.

The full main notebook and notebook 02 automatically compare the primary definition with `all_scored_sources` and `journal_only`. These alternatives change the ranking denominator; all modes restrict the matching pool to sources with official Q1-Q4 labels and a usable reconstructed percentile. The sensitivity tables use papers matched under all three definitions, the same estimator and the same paper-bootstrap procedure. They therefore isolate rank construction from changes in paper coverage as far as possible. The separate original-code reconciliation retains the exact earlier sample and lookup logic.

New outputs under `outputs/timing`: `rank_definition_estimates.csv`, `rank_definition_changes.csv`, `rank_definition_quartile_agreement.csv`, `rank_definition_available_coverage.csv` and `rank_definition_common_sample.csv`. `figA09_rank_definitions.pdf` in `outputs/manuscript` plots the common-sample sensitivity estimates. Other robustness analyses and figures use the primary definition.

The setup records the definition and code version. By default (`START_FRESH_RUN = True`), running the first setup cell archives previous outputs under `output_archives/` and begins a fresh output tree, preventing old journal-only results from being included in the new report. Run from the top after replacing both the notebook and module. Do not mix outputs from the earlier definition with this run.

Near-boundary agreement is high but imperfect; inspect residual mismatches. The arithmetic does not guarantee a post-2019 increase or statistically significant bunching. In the Thai data checked independently, primary point estimates are b = 0.731 earlier and 0.807 later. Journal-bootstrap uncertainty is substantial. These findings, rather than the original narrative, should guide interpretation.

For the first run after this update, keep `START_FRESH_RUN = True` and run the entire notebook. Earlier journal-only outputs cannot be reused for primary figures. A later interrupted run of the same version may be resumed with `START_FRESH_RUN = False`; the code checks saved definition/version before preserving existing outputs.

## Boundary-targeting update (boundary-targeting-v2)

Replace BOTH the main notebook and `bunching_tools.py`, restart Python, and run from the top. The package includes compatible versions of optional notebooks 02/03. No new input data are required. Fresh runs archive previous outputs; outputs from the previous code version cannot be resumed as this version.

The substantive question is concentration immediately inside a potentially rewarded quartile; a post-2019 increase is a separate descriptive question. The original five-point estimates remain the reference, with an automatic numerical equality check. New post-review exploratory diagnostics appear after the Q2/upper-tail cell and before timing checks. No window is selected from its significance.

`outputs/boundary` contains:

- `boundary_width_estimates.csv`: Q1 and Q2, every country/period, widths 1/2/3/5, primary paper-bootstrap intervals; journal intervals are in the separately named robustness file. One degree-4 benchmark is fitted over cutoff +/-15, excluding +/-5; each draw uses that same fitted curve for all widths.
- `boundary_width_changes.csv`: later-minus-earlier and Thailand change minus Singapore change, using shared paper draws; differences in percentage excess are percentage points, not causal effects.
- `boundary_density_bins.csv`: observed/fitted counts, shares of ALL matched country-period publications and bin-specific relative excess.
- `boundary_q1_normalised`, `boundary_q2_normalised` (PNG/PDF): publication shares, common axes across panels.
- `boundary_q1_relative`, `boundary_q2_relative` (PNG/PDF): observed/fitted minus one, common axes.
- `boundary_q1_width_profile`, `boundary_q2_width_profile` (PNG/PDF): point estimates for all widths. Intervals are in the estimates table; pointwise intervals are not multiplicity-adjusted.
- `boundary_adjacent_counts.csv`: raw above/below counts and ratios, which are shape diagnostics, not a causal discontinuity estimator.
- `boundary_supply_comparison.csv`: publication shares versus the available eligible journal-year distribution. Journal counts do not measure capacity or country-specific outlet accessibility.
- `boundary_composition_sensitivity.csv`, `boundary_leading_journals.csv`: full grid of point estimates excluding pooled top-five boundary journals or MDPI/Frontiers. Selection uses pooled five-point counts for each cutoff. Restrictions change the population and refit the benchmark; no inferential intervals are attached.
- `five_point_reference_check.csv`: verifies that the new five-point Q1 estimate equals the original reference on the same sample.
- `boundary_analysis_notes.md`: captions and interpretation limits.

These outputs are also copied into `outputs/manuscript`, indexed in the exhibit manifest and included in `revision_results.zip`. Existing numbered figures remain available. Historical reward exposure is unobserved; Q2 is an additional potentially rewarded boundary, not a placebo. A spike, total window excess, a temporal change and a causal incentive response are different claims.

The historical baseline pipeline reports paper-bootstrap intervals as primary and journal-bootstrap intervals as supplementary. In the second-round revision, journal-level uncertainty receives greater emphasis because within-journal dependence materially affects precision. The standard residual bootstrap discussed in conversation is not implemented in this update. Official quartile labels and continuous percentile construction are unchanged from quartile-label-primary-v1. Malaysia remains exploratory. No expenditure or welfare estimate is restored.

## Journal uncertainty update (paper-primary-v4)

Replace the notebook and module together. A new section after journal/field composition examines why Q1 paper and journal intervals differ. It runs for all requested countries and periods, preserves the existing estimates, and verifies numerical agreement with the existing journal intervals. Figures show each country's pooled period; tables cover all periods.

Outputs under `outputs/uncertainty` (also copied into the manuscript folder and results archive):

- `journal_uncertainty_summary.csv`: observed/fitted window totals, both bootstrap intervals, component variability, top-journal variance shares, approximate and simulated standard errors, and validity diagnostics.
- `journal_influence_top10.csv` and `journal_influence_all.csv`: boundary-paper shares and approximate variance shares reported separately. Fitted-window contributions are signed algebraic projection terms, not journal-specific counterfactual predictions.
- `journal_bootstrap_components.csv`: draw-level observed and fitted shares, total N and excess, including a fixed-benchmark-share diagnostic.
- `journal_uncertainty_thailand`, `journal_uncertainty_singapore`, `journal_uncertainty_malaysia` (PNG/PDF): journals driving approximate uncertainty and a comparison of interval widths.
- `journal_uncertainty_notes.md`: formula, captions, and interpretation.

The fixed-benchmark-share interval isolates a source of variability and deliberately omits benchmark uncertainty; it is a diagnostic, not an alternative confidence interval for the main claims. High variance influence does not imply poor journal quality, easy acceptance, or a causal response to incentives. Journal concentration may reflect targeting, supply expansion, or both. Existing publisher and journal exclusion checks should be read alongside these diagnostics.


## Paper-primary update (paper-primary-v4)

All primary intervals now use paper resampling: pooled and period results, fields, Q2, annual and lagged profiles, alternative periods, ranking-definition checks, stable-journal samples, placebos, and boundary-width levels and changes. Point-only diagnostics remain point-only. Point estimates and ranking/matching rules are unchanged.

Joint paper comparisons resample unique Scopus IDs within observed group-membership strata. A paper shared by countries has the same multiplicity in each country; disjoint periods are resampled separately. Group sizes and observed overlap counts are fixed. This is conditional inference assuming independent papers within strata; it does not account for all journal, author or university dependence. The benchmark is refitted in each draw.

Supplementary journal outputs are `outputs/main/journal_bootstrap_robustness.csv`, `outputs/main/descriptive_changes_journal_robustness.csv`, and `outputs/boundary/boundary_width_estimates_journal_robustness.csv` / `boundary_width_changes_journal_robustness.csv`. The uncertainty decomposition under `outputs/uncertainty` and its figures are supplementary. Discuss their implications briefly in the manuscript, including any substantive difference in uncertainty. Primary boundary tables contain paper results only.

Replace both the notebook and module, restart the kernel, then run the main notebook top to bottom. Notebooks 02/03 are optional standalone reruns. The version guard prevents mixing older modules. Fresh-run archiving preserves older outputs. Default repetitions remain 500; increase BOOTSTRAPS consistently for a final precision check if desired. Journal single-group width profiles now use the same ID ordering as the reference journal bootstrap, eliminating purely simulation-order differences between those outputs.
