# Worldwide journal-volume benchmark

This descriptive check addresses Reviewer 1's request to compare Thai publication counts near the reconstructed Q1 boundary with counts expected from worldwide journal output. It uses existing files; no API key or additional retrieval is required. It does not replace the paper's polynomial bunching estimator.

## Run

From the unpacked handover directory, with Python 3 and numpy, pandas, scipy and matplotlib installed:

```bash
python worldwide_volume_benchmark/check_worldwide_volume.py --bootstrap 2000 --seed 20261118
python -m unittest discover -s worldwide_volume_benchmark -p 'test_*.py' -v
```

In a Deepnote code cell, prefix either command with `!`. Keep the handover directory structure intact. Alternatively pass `--bundle /absolute/path/to/Scientometrics_New_Thread_Handover`. Outputs go into this script's `results/` directory.

The script reads the verified v2 journal-year panel in `quartile_transition_analysis/results/journal_year_panel.csv.gz` and broad subject areas from `raw_data/scimagojr YEAR.csv`. The panel is included; rebuilding it from raw Thai records is documented in the transition-analysis directory. Input hashes are recorded in `results/input_sha256.json`.

## What is calculated

The running variable remains the v2 reconstructed best-category percentile, using the labelled-category ranking universe. Filtering for this diagnostic does not rerank journals. The boundary window includes 75 and excludes 80. Narrower and neighbouring bands are also reported.

For the year-adjusted benchmark, expected Thai articles in a journal-year equal its worldwide document count multiplied by the annual ratio of Thai articles to worldwide documents across eligible journals. Expected counts sum to the observed Thai total each year. Journals with zero Thai articles are retained: restricting the worldwide universe to outlets already used by Thai authors would distort the comparison.

The year-and-area benchmark allows that ratio to vary across SCImago broad areas. A journal assigned to k distinct areas contributes 1/k of its Thai and worldwide counts to each area. Its expected count is the sum of its fractional worldwide counts multiplied by the corresponding area-year ratios. This avoids duplicating articles and conserves the annual total. It is an approximate adjustment for journal subject mix, not article-level field classification or the retrieval-order field label.

The two main benchmarks calibrate ratios across the full eligible distribution, including the target window. Two local sensitivities calibrate ratios only over [60,70) and [80,90], omitting the region containing the target. These use constant Thai/worldwide ratios within year or area-year, not the polynomial fit used in the paper. Unsupported area-year ratios are missing, not zero; output tables report uncovered observations.

Only journals with a v2 percentile and positive worldwide volume are included. Rows where Thai articles exceed worldwide documents are excluded as inconsistent counts. The sequential exclusion audit is in coverage.csv and excluded_journal_years.csv.gz. Thai records are articles; SCImago Total Docs. (year) includes other document types. Therefore these ratios are not harmonised article shares.

## Outputs and interpretation

- `window_comparisons.csv`: observed and expected counts, differences, ratios, percentage differences, and coverage by benchmark, period and band.
- `journal_year_expected_counts.csv.gz`: reproducible journal-year calculations.
- `*_calibration.csv`: annual or area-year calibration totals and ratios.
- `bin_comparisons.csv`: one-percentile-bin counts.
- `worldwide_volume_benchmark.pdf` and `.png`: pooled observed and expected distributions.
- `coverage.csv`, `excluded_journal_years.csv.gz`, `input_sha256.json`: audit trail.

The default run now produces 95% journal-cluster bootstrap percentile confidence intervals and a direct post-minus-pre interval. Set `--bootstrap 0` for point estimates only; do not interpret previously saved CI files as belonging to a new point-only run. Excess over this benchmark does not establish incentive targeting. Preferences, article-type composition, publication opportunities and other journal differences remain possible explanations. This is not an estimate of publications that would occur without incentives, and it must not be substituted for the registered temporal test. See RESULTS.md for the completed run.


## Confidence intervals added 18 November 2026

The default is 2,000 replications with seed 20261118. Each replication draws J journals with replacement from all J eligible worldwide source IDs, including outlets with zero Thai articles. All eligible observed years of a journal receive the same bootstrap multiplicity. The v2 percentiles, area assignments, eligibility rules and observed years are held fixed. Thai and worldwide totals, annual/area ratios, and observed and expected window counts are recalculated using those same journal weights in every replication. Both full-distribution and local benchmarks are recalibrated.

For each benchmark, period and measurement window, the interval comprises the 2.5th and 97.5th percentiles of the bootstrap estimates. Period differences are calculated as the 2020–2025 percentage excess minus the 2016–2019 percentage excess within each shared replication; their units are percentage points. The two period intervals are not combined as if independent.

This resampling scheme treats journals as the independent clusters and assesses uncertainty under repeated sampling of journal trajectories from the eligible universe. Worldwide journal volumes are resampled along with Thai counts; this is not an interval conditional on a fixed worldwide distribution. It does not imply that the observed database totals are themselves uncertain or that journals were randomly sampled during collection. Dependence across different journals, ranking reconstruction error, missing-data bias, field misclassification and document-type mismatch are not captured. Intervals are pointwise, without adjustment for multiple benchmarks or windows. They are not causal confidence intervals.

Draws with a zero expected count or missing calibration support for a target area are invalid for that ratio. Valid replication counts are reported for each interval; the code withholds an interval if fewer than 95% of replications are valid. The saved draw table allows the intervals and within-replication period differences to be independently reproduced.

Additional outputs:

- `window_comparisons_ci.csv`: point estimates and percentile intervals for counts, count differences, ratios and percentage differences.
- `period_differences_ci.csv`: direct post-minus-pre percentage-point contrasts and intervals.
- `journal_bootstrap_draws.csv.gz`: all replicate observed counts, expected counts and percentage differences.
- `bootstrap_metadata.json`: seed, replication count, number of sampled journals and inferential assumptions.
- `worldwide_volume_confidence_intervals.pdf` / `.png`: 75–80 estimates and intervals for all four benchmarks and three periods. The original distribution PDF remains a plot of point estimates.

The bootstrap calculations are in `journal_bootstrap.py`, called automatically by `check_worldwide_volume.py`. Unit tests compare the sparse weighted implementation against explicitly duplicated journal records, verify common weights across periods and check undefined-calibration handling.

To independently reconstruct all reported percentage and period-difference intervals from the saved draws, run `python worldwide_volume_benchmark/validate_saved_results.py`.
