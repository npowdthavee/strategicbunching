# Comparison exclusions for similarly large journals

This package responds to the referee's request to compare removal of the five leading boundary journals with removal of other large journals. Read DESIGN.md for the selection rules, including the disclosed additional fitting-range diagnostic, and RESULTS.md for interpretation.

## Run from the unpacked handover root

Requires Python 3, numpy, pandas, scipy and matplotlib. No API key or new collection is required.

```bash
python journal_exclusion_comparison/compare_exclusions.py --bootstrap 2000 --comparison-sets 2000 --seed 20261119
python -m unittest discover -s journal_exclusion_comparison -p 'test_*.py' -v
python journal_exclusion_comparison/validate_results.py
```

In Deepnote, prefix a command with `!`. Keep the full handover directory structure. The script reads the validated v2 journal-year panel under quartile_transition_analysis/results/ and uses the frozen baseline_v2_code/bunching_tools.py estimator for reference checks. Use --bundle to specify another handover root. The default validation script checks the bundled default run; changing replication counts or sample requires adjusting its expected coverage checks.

## Estimator and comparisons

The full reference sample includes 174,790 matched Thai articles and 14,079 represented source IDs. All source histories remain in the reference sample; only the exclusion candidate lists are restricted to journals. The v2 percentiles are fixed. Removing a source removes its entire observed 2016-2025 history, then refits the polynomial. Selection uses source IDs, not ambiguous title strings.

Primary size means total Thai articles across the entire percentile distribution. One-to-one matches minimise absolute log-volume differences, exclude all focal journals, require five distinct counterparts, and impose a half-to-double volume caliper. Fitting-range presence means articles in bins 60-89, not membership of the 75-80 measurement window. The supplementary worldwide-largest list requires positive worldwide volume in all ten years among journals with Thai articles; worldwide totals cover additional document types and are not an article-harmonised size measure.

Both largest-volume lists may overlap with the focal list; overlap is reported. Missing or insufficient matches are reported rather than silently relaxing the caliper. Zero or negative fitted counts invalidate a fit under the same rules as the baseline estimator. No negative benchmark is clipped or replaced with zero.

## Inference

The fixed-list intervals use a joint nonparametric source-cluster bootstrap: sample all represented source IDs with replacement, keep complete histories together, and apply that same source multiplicity to every exclusion specification. Refit each benchmark in every draw. Calculate reductions from the baseline and additional focal-versus-comparator reductions within each replication. Source rankings and selected lists stay fixed; selection and rematching uncertainty are not captured. A specification or contrast requires at least 90% valid draws for interval reporting. All default-run draws are valid. This joint bootstrap uses the full original source universe even for excluded subsets, enabling paired contrasts; remaining source counts can vary between draws.

The random matching diagnostic creates two sets of 2,000 comparisons, using random assignment costs within the allowed volume pairs. It is deliberately separated from sampling inference. The resulting empirical ranges are not confidence intervals and the fraction below the focal estimate is not a p-value. Random costs generate a reproducible, non-uniform distribution over feasible matches. All draws, including repeated sets and failed fits if any, are retained.

## Outputs

- results/fixed_exclusion_estimates.csv: estimates, counts removed, overlap, 95% intervals and paired reductions from baseline.
- results/focal_vs_comparison_ci.csv: direct additional focal reduction versus each comparator and paired 95% intervals.
- results/selected_sets.json and selected_journals.csv: exact identities and volumes.
- results/matched_pairs.csv and selection_status.csv: deterministic pairs, ratios and feasibility.
- results/comparison_set_estimates.csv and comparison_set_pairs.csv.gz: every generated comparison set and pair.
- results/joint_journal_bootstrap_draws.csv.gz: saved sampling draws for all fixed specifications.
- results/journal_catalog.csv: selection universe and count diagnostics; window counts are recorded for audit, not used in matching.
- results/summary.json: seeds, counts, comparison-pool summaries and input hashes.
- results/journal_exclusion_comparison.pdf and .png: fixed-set estimates with intervals, plus the separate comparison-set distribution.
- VALIDATION.txt: tests and independent real-data checks.

Figure note: All estimates use pooled Thai publications from 2016-2025, fixed v2 reconstructed best-category percentiles, one-point bins, a fourth-order polynomial fitted over 60-90 excluding 70-80, and excess measured at 75 <= p < 80. Each named exclusion removes full source histories before refitting. Left-panel bars are 95% percentile intervals from 2,000 joint source-cluster bootstrap replications, conditional on fixed exclusion lists. Right-panel distributions describe generated size-compliant comparison sets from the two stated fitting-range pools; these distributions are not sampling confidence intervals. Selection rules and identities are documented in the accompanying tables.
