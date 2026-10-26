# Validation report: full revised-manuscript package

## Completed checks

- Executed every analytical cell of the full main notebook from a fresh namespace on simulated data: three countries, 400 journals, ranking years 2015–2025 and publication years 2016–2025. The full run used 12 bootstrap draws for workflow validation; delivered defaults remain 500.
- The run generated 17 figure outputs, three manuscript tables, a complete exhibit manifest, captions, reconciliation outputs and 63 CSV files across the analytical directories. All 12 original figure numbers have explicit counterparts. Appendix B is explicitly retired.
- Checked that every code cell in all three notebooks parses. The companion notebooks share the tested preparation module and analytical code embedded in the complete main notebook; they are optional standalone reruns.
- Compared the reconciliation ranking lookup against execution of the supplied original ranking code on simulated input: exact equality. Compared the retained original estimator (including a five-draw bootstrap) against the supplied original estimator: numerical equality.
- Tested the shared matching function against all supplied print/electronic conflict records: all 86 same-year and 87 lagged records resolve through a unique exact title match. An artificial nonmatching title remains unmatched. Source identifiers are preserved in output records. These tests use synthetic rank values and do not estimate empirical bunching.
- Earlier targeted checks verified the known 2021 ambiguous-ISSN exclusion, alternative-identifier rescue, unmatched impact counts, repeated execution and preservation of the ranking universe. Duplicate ranking-file backups are reversible and retain file bytes.
- Earlier estimator checks confirmed polynomial equivalence, b/percentage algebra, signed deficits, missing-input failures, and a zero contrast for identical groups under shared journal draws.
- The real Thai input audit found 186,115 rows, 183,419 unique papers and 2,696 duplicate extra rows, with no conflicting substantive metadata among duplicated IDs.
- Inspected representative country-period, contrast and annual-rank figures. Re-exported preview images through an in-memory buffer after one truncated preview was detected; all PNG exports then passed decoding checks. Vector PDF outputs are supplied by the workflow.

## What is not validated

No complete empirical run or revised findings have been verified here. The historical SCImago files and Singapore/Malaysia CSVs were not supplied in this environment. Simulated test outputs are excluded from the deliverable ZIP. Default 500-draw inference has not been run end to end on the empirical dataset. Exact agreement with printed manuscript coefficients is not guaranteed; the reconciliation table explicitly tests it when the user runs their files.

Official-quartile agreement, common-sample retention, invalid-fit rates, bootstrap stability, matching impact and composition sensitivity must be reviewed using the actual outputs. Tests show that code executes and known cases are handled; they do not establish causal validity, the correctness of all source metadata, data completeness, or robustness of the substantive results.

## Reconciliation memory update (23 October 2026)

The earlier reconciliation implementation could hold all years of exploded ranking data, three lookup dictionaries and multiple full paper-stage copies at once. It now reads only needed columns, processes ranking years separately, releases maps and matched frames between stages, and checkpoints completed stages. The main notebook also releases two no-longer-needed audit tables before reconciliation.

All six stages, including baseline bootstrap results, match the prior validated synthetic outputs within numerical tolerance. A separate stress test of the ranking reader processed 20,000 journals per year, five categories, two ISSNs and 11 years (440,000 lookup keys) with peak process RSS of 241.2 MiB. This measures the reader test process, not the full notebook's total memory requirement. The user's screenshot establishes loss of session variables; it does not prove an out-of-memory event caused the restart.

## Primary-definition update (23 October 2026)

The accepted primary ranking universe now uses source-category records carrying Q1-Q4 labels. The previous journal-only universe is a sensitivity check alongside the all-scored-source denominator. All matching pools require an official Q1-Q4 label and valid reconstructed rank. Descriptive quartile shares use official labels directly; the running variable remains an unadjusted best-category reconstructed percentile.

Validation completed for this update:

- Ran the full main notebook, including the new common-sample sensitivity analysis, manuscript exhibits and output archive, on simulated three-country data using 12 bootstrap draws. Defaults remain 500. The workflow produced the additional `figA09_rank_definitions` and retained the original exhibit counterparts.
- Ran the primary loader and matching on the actual 2015-2025 ranking files and Thai publication data. All three primary period point estimates and matching coverage reproduce the separately calculated empirical results: 174,790 matched papers pooled; b approximately 0.791 pooled, 0.731 earlier and 0.807 later. Book series with quartile labels are retained; primary category records all carry Q1-Q4 labels.
- Compared all three definitions on the common Thai sample against the independent ranking-validation calculations. All nine universe-by-period common-sample point estimates and sample counts matched. These tests use 12 draws for integration; independent primary estimates previously used 500 journal-bootstrap draws.
- Confirmed all notebook code cells parse and checked safe recovery: matching definition/version can resume existing outputs, while an older definition/version is rejected. Fresh runs archive earlier outputs so provisional journal-only figures cannot silently enter the current primary report.
- Inspected the new ranking-definition sensitivity figure generated from simulated inputs. Primary and sensitivity labels and official-quartile table definitions are explicit.

The full empirical Singapore and Malaysia rerun still requires their publication CSVs in the user's project. Their earlier outputs have not been promoted to the new primary definition. This update does not establish a clear temporal increase or significant bunching; substantive interpretation must follow the new outputs and diagnostics.

## Boundary-targeting-v2 validation

The complete integrated notebook executed successfully in a fresh Python namespace using three-country simulated fixtures and 12 bootstrap repetitions for smoke testing. This included the existing timing, composition, ranking-definition and reconciliation sections, the new boundary section, manuscript figures/manifest, and the final results archive. All notebook code cells and the shared module passed syntax checks. The new common-axis figure layout was visually inspected. Synthetic outputs are validation only and are not included as empirical results in this package.

Focused checks established that changing measurement width leaves the fitted counterfactual unchanged, percentage excess uses the fitted window total, the original five-point coefficient algebra is preserved, deficits remain signed, invalid/non-aligned measurement widths stop execution, and identical groups cancel exactly under shared journal draws. The notebook itself asserts equality between the original Q1 five-point point estimates and the new width-five results for every requested country-period.

The new five-point calculation also reproduced the existing earlier/later Thai excess-mass values using the real exported figure-bin counts. This is a check of estimator compatibility, not a rerun of raw-data matching or new full-sample inference. A new empirical run with the user's three country files is still required; no new substantive estimates or significance claims are supplied here. Default empirical bootstrap count remains 500. No residual bootstrap has been added or validated.

## Journal uncertainty validation (boundary-targeting-v3)

The complete integrated main notebook passed another fresh-namespace three-country synthetic smoke run, including the new uncertainty section, manuscript manifest and final archive. Checks passed for the exact polynomial-projection identity, summed observed boundary counts, variance shares summing to 100%, and independent finite-difference derivatives for individual journal weights. The notebook automatically compares diagnostic point estimates and journal intervals with the reference output.

The new diagnostic was also run on actual deduplicated Thai publications with the current quartile-label ranking construction, using 500 bootstrap repetitions for each of the pooled, earlier and later periods. All three original Thai journal-bootstrap intervals reproduced exactly. The pooled approximate SE was 13.877 percentage points versus the simulated SE of 14.124. The pooled figure was visually inspected. These are genuine empirical diagnostics; the synthetic notebook outputs remain validation only. Singapore and Malaysia uncertainty decompositions require the user's full rerun, as their raw publication files are not available here.


## Paper-primary update (paper-primary-v4)

The full integrated main notebook passed a fresh-namespace three-country synthetic run with 12 repetitions, including ranking/matching, all primary analyses, supplementary journal checks, original-code reconciliation, manuscript figures/manifest, and the results ZIP. All three notebook files passed syntax checks. Synthetic results are validation only.

Focused 40-draw tests verified exact cancellation for identical samples; preserved sample sizes for overlapping country groups; matching point estimates, SEs and interval endpoints between the reference and width-five paper analyses; matching joint paper contrasts and width-five contrasts; matching single-group journal reference/profile intervals; and rejection of missing or duplicate paper identities in joint comparisons. Exported bootstrap labels were audited across main, timing, composition and boundary tables: primary outputs use paper methods; journal results are confined to labelled robustness files.

The original point-estimation and ranking/matching code is unchanged. Journal single-group boundary profiles now share the reference's journal ordering, so Monte Carlo endpoints can change relative to the previous profile despite an unchanged estimator. Defaults remain 500 repetitions.

No new full-data empirical run is claimed. The complete Singapore and Malaysia raw files are not available in this workspace. Rerun the delivered notebook on the complete input files to obtain the revised joint-paper comparison intervals; do not reuse old journal-based contrast intervals as primary results.
