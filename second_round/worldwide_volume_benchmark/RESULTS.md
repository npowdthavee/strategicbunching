# Results of the worldwide-volume check

Run and checked on 18 November 2026 using the bundled v2 data. Fourteen unit tests passed. All saved percentage intervals and period-difference intervals were independently reconstructed from the bootstrap draws; all 2,000 replications are valid for every reported interval. Annual expected totals conserve Thai totals in both full-range benchmarks; exclusions reconcile to the 174,790 matched Thai articles; the target-window count was independently summed. See VALIDATION.txt.

## Coverage

The benchmark retains 173,243 Thai articles in 246,580 journal-years, including 198,289 journal-years with zero Thai articles. Relative to the matched sample, 302 articles are in non-journal sources, 1,223 have no positive worldwide volume, and 22 have Thai counts exceeding the recorded worldwide total. These mutually exclusive filters exclude 1,547 articles in total, including 93 in the 75–80 window. Rows lacking a v2 percentile contain no matched Thai articles. The restricted window contains 16,015 articles: 3,262 in 2016–2019 and 12,753 in 2020–2025.

## Percentage difference from the worldwide-volume benchmark

Estimates with 95% journal-cluster bootstrap percentile intervals in brackets; 2,000 replications, seed 20261118. All eligible years of each sampled source stay together, and all calibration ratios are recalculated in each replication. The sampling universe contains 32,458 distinct eligible worldwide journals, including zero-Thai outlets.

| Benchmark | 2016–2025 | 2016–2019 | 2020–2025 |
|---|---:|---:|---:|
| Year | 14.5% [3.0, 25.9] | 0.8% [-12.1, 14.8] | 18.6% [6.0, 31.6] |
| Year + broad area | 17.6% [6.5, 27.5] | 3.3% [-9.3, 16.4] | 22.0% [9.6, 33.0] |
| Local: year | 8.8% [-2.1, 21.7] | -2.7% [-15.0, 11.2] | 12.3% [-1.2, 27.8] |
| Local: year + broad area | 14.2% [3.4, 25.5] | -0.2% [-12.8, 13.7] | 18.6% [5.7, 31.9] |

The full-distribution year benchmark predicts 13,985.1 Thai articles in the pooled target window, compared with 16,015 observed. Adding broad-area composition predicts 13,614.5. All four pooled point estimates are positive. The 95% intervals exclude zero for both full-distribution benchmarks and the local year-and-area benchmark; the local year-only interval includes zero. These are pointwise intervals without multiplicity adjustment.

For context, pooled full-distribution differences in the 70–75 and 80–85 bands are 4.1% and 1.9% with year adjustment, or 8.2% and 1.3% with year-and-area adjustment. The 75–80 difference is larger than these two adjacent-band differences. This does not establish that it is unique among all percentile bands.

## What this adds

Worldwide journal output alone, under these allocation benchmarks, does not reproduce the full observed Thai count in the target window. The check directly informs the referee's journal-volume concern. It does not rule out capacity, scope, speed, field preferences or other publication opportunities. Broad areas are journal classifications, and worldwide document types differ from the Thai article-only sample.

The pre-period difference is small, while the later-period point estimate is larger. This is a different benchmark on a restricted sample, not a revised result for the preregistered temporal bunching hypothesis. The reference polynomial estimates remain approximately 14.6% before and 16.1% after 2019, with no statistically distinguishable increase. The direct period differences below now have bootstrap inference. Three intervals exclude zero, while the local year-only interval includes zero. They concern this worldwide-volume benchmark and do not establish an effect of the reform or change the result of the reference polynomial test of the registered temporal hypothesis.

Suggested response text, to use only after incorporation in the manuscript:

> I have added a descriptive benchmark that allocates annual Thai publication totals across journals in proportion to their worldwide output. I also allow these ratios to vary across broad subject areas and report a local calibration excluding the threshold region. Thai counts in the five-point window exceed the pooled benchmarks, although the magnitudes depend on calibration. I report journal-cluster bootstrap intervals, including intervals for period differences calculated within each replication, as well as coverage exclusions and the mismatch between the article-only Thai sample and SCImago's worldwide document totals. These comparisons assess whether the observed concentration can be reproduced by these journal-volume benchmarks; they do not identify an incentive effect.

## Direct period differences

Each replication computes the later-minus-earlier difference in percentage excess using the same resampled journals for both periods.

| Benchmark | Post-minus-pre difference (percentage points) | 95% CI |
|---|---:|---:|
| Year | 17.8 | [1.4, 33.5] |
| Year + broad area | 18.7 | [2.6, 33.2] |
| Local: year | 15.0 | [-3.1, 32.3] |
| Local: year + broad area | 18.8 | [1.6, 34.8] |

The intervals describe variation under resampling journal trajectories, not sampling error in a random survey of publications. Both Thai and worldwide counts are resampled; ranking definitions and coverage rules remain fixed. Cross-journal dependence, document-type mismatch and unobserved incentive exposure are not resolved. See README.md for full assumptions.
