# Full revised-manuscript analysis plan

> Historical development plan: proposed placements, analysis lists and testing statements below record earlier development stages. They do not define the final manuscript structure or imply that every generated analysis is reported. The official-boundary check is now Appendix Figure A7; see the current README for execution instructions.

## Purpose and scope

The main notebook is now the complete analytical entry point for rewriting the paper. It runs the main estimates, timing checks, composition checks, reconciliation and exhibit generation. The companion notebooks are optional standalone reruns of Sections 02 and 03. This package prepares the evidence for rewriting; it does not contain a completed rewritten manuscript or verified revised empirical findings.

The revised contribution is a descriptive comparative analysis of local publication concentration around reconstructed journal-quartile boundaries. The 2019 split is a historical period comparison. Singapore is a benchmark, not a causal control. Malaysia is exploratory because retrieval may be capped. No new Scopus pull or university affiliation collection is required for this scope.

## Proposed manuscript structure

1. **Introduction:** state the descriptive question, why thresholds matter, and the comparative contribution. Do not begin with a claim that the reform caused distortion.
2. **Institutional background:** explain quartile-linked evaluation with verified documentary examples; distinguish current examples from historical exposure. State that university schedules, implementation dates and actual marginal rewards are unobserved. Improve the Malaysia documentation in the writing stage.
3. **Data and measurement:** country search samples, deduplication, retrieval limitations, reconstructed granular-category ranks, best-category maximisation, matching audits, and official-quartile agreement. Use the compact quartile-percentage Table 1 and place sample accounting in the supplement.
4. **Estimator and inference:** define fitted window, excluded region, measured excess window, b, percentage excess, and paper-bootstrap intervals. Explain smoothness, journal-level discreteness, publisher/field composition and the limited control authors have over realised rank. State changes from the original analysis and identify additions developed during revision; the study was preregistered, with implementation changes and additional analyses documented in Appendix A1.
5. **Results:** Thailand pooled concentration; country-period comparisons; descriptive changes; annual and lagged-ranking profiles. Present effect sizes and intervals before interpretations.
6. **Robustness and exploratory results:** specification/placebo grid, journal influence and supply, stable journals, publishers, field standardisation, Q2 boundary, upper tail and Malaysia. Main-text versus supplementary placement must not depend on significance.
7. **Discussion:** competing mechanisms, data limitations, measurement uncertainty and external validity. Retire the fiscal-inefficiency calculation. Continuous incentives are an untested policy possibility, not a demonstrated improvement.

## Original exhibit coverage and proposed placement

Filenames under `outputs/manuscript` preserve original numbers for traceability; renumber only when assembling the revised manuscript. PDFs are vector graphics; most also have PNG previews and source CSVs.

| Original item | New output | Proposed treatment |
|---|---|---|
| Figure 1: reward schedule | fig01_conceptual_reward_tiers | Optional background/supplement; arbitrary units explicitly illustrative, no historical reward claims |
| Table 1 | table01_quartile_percentages.csv | Main text; Q1–Q4 percentages only, using supplied official labels |
| Figure 2: pooled Thailand | fig02_thailand_pooled | Main text |
| Figure 3: Thailand periods | fig03_thailand_periods | Supplement; avoid repetition with Figure 4 |
| Figure 4: Thailand/Singapore periods | fig04_thailand_singapore | Main text; descriptive benchmark |
| Figure 5: DiD coefficient | fig05_descriptive_changes | Main text; renamed descriptive changes, joint paper bootstrap |
| Figure 6: original field groups | fig06_original_field_groups | Supplement; preserve original grouping, explain first-query limitation |
| Figure 7: upper tail | fig07_upper_tail | Main or supplement; percentile ≥95 among percentile ≥75, not top 5% within Q1 |
| Figure 8: Q2/Q3 | fig08_thailand_q2 | Supplement; potentially rewarded threshold, not a placebo |
| Figure 9: Malaysia periods | fig09_malaysia | Exploratory supplement |
| Figure A1: full distribution | figA01_running_variable | Supplement; publication shares facilitate comparison |
| Figure A2: specification grid | figA02_specification_grid | Supplement; all grid points retained, invalid points disclosed |
| Figure A3: annual/lagged ranks | figA03_annual_rank_timing | Main annual-profile candidate / supplement; now all countries, common sample |
| Appendix B: expenditure | No replacement estimate | Retire; no observed policy exposure, actual spending or welfare counterfactual |

New tables `table02_main_estimates.csv` and `table03_descriptive_changes.csv` provide compact numerical results. Added figures cover placebo thresholds, influential-journal exclusions, journal supply, publisher exclusions and field standardisation. `all_analysis_outputs.csv` indexes all CSV results, including analyses without a separate plot. `figure_captions.md` provides captions and measurement notes. `exhibit_manifest.csv` reports produced and skipped exhibits; partial-country runs cannot generate every comparison.

## Referee-by-referee plan

| Referee point | Analysis/output | Manuscript response or remaining limitation |
|---|---|---|
| R1: unreadable figures | Vector PDFs, labelled panels and explicit orange-window legend | Use concise captions; stop repeating interpretation in captions |
| R1: Table 1 excessive columns | table01_quartile_percentages | Move counts and matching audits to supplement |
| R1: field division lacks rationale | Original field-group estimates and joint contrast; fractional-field and common-weight checks | List actual ASJC codes; avoid claiming all life/exact sciences or humanities are covered |
| R1: incentives predate 2019 | Alternative periods and annual profiles | Reframe as period change; historical policy exposure remains absent |
| R1: COVID and publication lag | Transition exclusion and 2023-onward comparison; same/lagged rank common sample | These do not identify submission timing or isolate COVID effects |
| R1: OA/publisher expansion | Publisher exclusions, metadata coverage, influential-journal checks | Publisher exclusions are not an OA-status analysis; no mechanism claim |
| R1: international collaboration | No new analysis from retained data | Affiliation metadata not retained; cannot classify domestic/international papers |
| R1: Singapore counterfactual / parallel trends | Descriptive difference in changes; annual and field-composition diagnostics | No parallel-trends identification test claimed; justify benchmark independently |
| R1: Singapore prestige interpretation | Correct upper-tail plot and definition | Remove erroneous sentence linking top-tail share to Q1-boundary bunching; mechanisms are hypotheses |
| R1: Malaysia cap | Separate exploratory results and sample audit | Saved counts cannot certify completeness; do not claim cap corrected |
| R1: Malaysia institutional support | No invented policy measures | Obtain specific documentary citations during writing; not solved by these notebooks |
| R1: motivations / editorial selection / Goodhart / welfare | Sensitivity analyses establish descriptive robustness only | Discuss competing mechanisms; do not infer quality loss or inefficient allocation |
| R1: smoothness assumptions | Full distribution, polynomial/window/bin/exclusion grids and placebo cutoffs | Explain assumptions and joint influence of discrete journal locations |
| R1: event-study suggestion | Annual descriptive profiles with intervals | Avoid causal event-study terminology |
| R1: institution-level analysis | Not estimable from retained data | Explicit limitation, consistent with agreed scope |
| R1: alternative percentile measures | Lagged rankings and average/min/max tie conventions | Alternative reconstructions, not observed decision-time ranks |
| R1: expenditure and continuous rewards | Retire Appendix B | No monetary or welfare calculation; continuous rewards remain untested |
| R1: repetition and rhetoric | Exhibit consolidation and proposed structure above | Complete in manuscript rewrite after results reviewed |
| R2.1: unsupported causal chain | Corrected estimates, ranking validation, stable-journal/supply checks | Descriptive contribution; no claim of reform-induced optimisation or superior incentives |
| R2.1: absent marginal reward changes / exposure | No new collection required under descriptive scope | Explicitly acknowledge missing schedules and policy coverage; no lower-bound claim |
| R2.2: May 2019 / publication lag | Annual, transition-period and later-period checks; lagged ranks | No submission dates; alternative windows do not establish treatment timing |
| R2.3: circular Singapore selection | Full distribution, compact Table 1, common-field-weight sensitivity | Benchmark justification and institutional discussion must be independent of estimated bunching |
| R2.4: authors cannot directly choose realised rank | Matching audits, official-quartile agreement, lagged/common-sample and composition checks | Estimator describes density; does not identify an elasticity or deliberate manipulation |
| R2.5: descriptive repositioning | Full revised main pipeline and named exhibits | Remove causal fiscal language throughout title, abstract, results and discussion |

## Reconciliation and substantive corrections

`original_to_revised_bridge.csv` runs six stages: original supplied-code logic (ranking loader through 2024); duplicate removal; requested ranking years including 2025 where configured; journal-only ranking universe; primary definition plus revised matching; numerical fit guards. The fifth stage now changes both the definition and matching; it must not be interpreted as a matching-only effect. Steps are sequential, so attribution is order-dependent. Original code uses print ISSN first and electronic ISSN as fallback, with first-row resolution of duplicate category identifiers; revised matching corroborates conflicts using exact recorded titles and explicitly excludes the known ambiguous 2021 identifier.

The original estimator retained signed b and B. Its separate excess-paper-count summary truncated deficits to zero. Earlier chat wording suggesting the entire estimator truncated negative bunching was incorrect. The revised package retains signed quantities throughout.

The original manuscript calls the running variable an official percentile, but the supplied notebook reconstructs it from SJR scores. Both old and revised reconstructions can differ from official quartile labels. Inspect disagreement near 75 before using institutional-threshold language. A substantial disagreement may require a revised measurement strategy; the notebook cannot guarantee this issue is resolved.

For the main five-bin window, percentage excess is 20 × b: b = 0.626 corresponds to 12.52%, not 62.6%. This is an arithmetic interpretation of a printed coefficient, not a new empirical result. The reported benchmark coefficients are transcribed into `manuscript_numeric_reconciliation.csv`; agreement is evaluated to three printed decimal places. Agreement is not guaranteed because the supplied notebook and paper may differ.

## Before rewriting numerical claims

Inspect the match audits, near-boundary official-quartile agreement, baseline-versus-manuscript reconciliation, invalid fits and bootstrap failure rates. Missing/unstable estimates must be reported or discussed, not silently replaced with a favourable specification. Compare full-sample, stable-journal, publisher and field-composition results before deciding how strongly to describe the pattern. No test establishes a lower bound on a causal policy effect.

Empirical results remain unverified here: only Thailand's raw data, the conflict report and simulated ranking/country fixtures were available for testing. Complete ranking files and Singapore/Malaysia records are required to run the research analysis.

## Accepted primary measurement and sensitivity plan

The agreed primary ranking denominator consists of source-category records carrying an official Q1-Q4 label. Percentiles are reconstructed continuously/finer than quartiles from SJR scores within those categories and years, taking the best category. This retains eligible book series and excludes scored records with no quartile classification. No ranks are shifted to force official-label agreement. Official labels are used directly in descriptive quartile shares and as the denominator for the upper-tail share among Q1 papers.

The earlier all-scored-source construction and journal-only construction are alternative ranking-denominator checks. The new `rank_definition_*` outputs compare all three on a common paper sample with the same estimator and paper bootstrap, including country changes and the Thailand-Singapore difference in changes. The primary main estimates retain all eligible matched papers; common-sample retention is reported separately. `figA09_rank_definitions.pdf` belongs in the supplement. The original-code reconciliation remains distinct because it preserves the original sample/lookup decisions.


The complete three-country revision must be based on a fresh run of this updated package. Earlier outputs from the journal-only default are superseded as primary outputs and remain relevant only as sensitivity results. The code archives old output folders when beginning a new run.

## Boundary-targeting analysis added during revision

The principal descriptive question is whether publications concentrate just inside potentially rewarded quartiles. Preserve the original five-point estimator, add 1/2/3/5-point fixed-benchmark profiles, and distinguish this question from a post-2019 increase. Use normalised common-axis plots in `outputs/boundary` to assess shape across periods and countries. Q1 and Q2 receive the same settings. Do not infer motives or causal reward effects directly from a boundary pattern.

These analyses were developed after inspection of the figures. Report every width and both thresholds and describe them as post-review exploratory; do not promote a specification based on its significance. Benchmark family, fit range and exclusion remain fixed across measurement widths. Paper and journal intervals are alternative conditional inferential perspectives, not competing tests from which to choose the significant result. Interval assessment for the main text remains open; residual bootstrap is not included.

Assess the full picture alongside journal-year supply, pooled top-five and publisher exclusions, existing stable-journal/field checks, rank agreement, timing and placebo diagnostics. Supply is a descriptive count of available journals, not capacity. Removing leading outlets can remove genuine behavioural responses as well as supply influences. Temporal and Thailand-minus-Singapore contrasts are descriptive; institutions' historical reward exposure remains unobserved. The new manifest retains all original exhibit names and adds clearly named boundary outputs for editorial selection after the complete rerun.

## Explain uncertainty concentration in the paper

Add a short main-text paragraph identifying the journals that contribute most to the uncertainty of the Q1 estimate. Show boundary-paper shares separately from variance shares. A supplementary table and the `journal_uncertainty_<country>` figure should document the decomposition and its limits. Do not label journals problematic from these statistics, or interpret variance shares as shares of bunching.

The full journal bootstrap varies both boundary counts and the fitted benchmark. A fixed-benchmark-share diagnostic isolates one source of variation; it is not a substitute for the full inferential interval. The first-order decomposition can be assessed by comparing its standard error with the simulated standard error. Journals with no boundary papers can still drive uncertainty through the benchmark. These additions were developed during revision; the primary inference uses paper bootstrap, with journal bootstrap in the supplement.


## Paper-primary update (paper-primary-v4)

All primary intervals now use paper resampling: pooled and period results, fields, Q2, annual and lagged profiles, alternative periods, ranking-definition checks, stable-journal samples, placebos, and boundary-width levels and changes. Point-only diagnostics remain point-only. Point estimates and ranking/matching rules are unchanged.

Joint paper comparisons resample unique Scopus IDs within observed group-membership strata. A paper shared by countries has the same multiplicity in each country; disjoint periods are resampled separately. Group sizes and observed overlap counts are fixed. This is conditional inference assuming independent papers within strata; it does not account for all journal, author or university dependence. The benchmark is refitted in each draw.

Supplementary journal outputs are `outputs/main/journal_bootstrap_robustness.csv`, `outputs/main/descriptive_changes_journal_robustness.csv`, and `outputs/boundary/boundary_width_estimates_journal_robustness.csv` / `boundary_width_changes_journal_robustness.csv`. The uncertainty decomposition under `outputs/uncertainty` and its figures are supplementary. Discuss their implications briefly in the manuscript, including any substantive difference in uncertainty. Primary boundary tables contain paper results only.

Replace both the notebook and module, restart the kernel, then run the main notebook top to bottom. Notebooks 02/03 are optional standalone reruns. The version guard prevents mixing older modules. Fresh-run archiving preserves older outputs. Default repetitions remain 500; increase BOOTSTRAPS consistently for a final precision check if desired. Journal single-group width profiles now use the same ID ordering as the reference journal bootstrap, eliminating purely simulation-order differences between those outputs.
