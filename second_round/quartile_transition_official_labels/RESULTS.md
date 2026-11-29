# Findings: official quartile transitions and Thai publications

## Main conclusion

The initial matched comparison shows higher Thai publication counts following sustained Q2-to-Q1 upgrades and lower counts following Q1-to-Q2 downgrades. However, the upgrade association weakens with closer matching on prior SJR, and neither direction has a 95% interval excluding zero when outcomes are expressed relative to worldwide journal output. These results add evidence about within-journal changes, but do not distinguish incentive responses from changing publication opportunities or establish that classification caused the changes.

## Initial comparison

The analysis retains 111 upgrade events and 146 downgrade events, each with five matched stable-quartile controls. Events are annual ranking changes during 2019–2023. The contrast compares average annual outcomes in years +1 and +2 with year −1, net of the same change in controls. Counts are annual articles per journal, not the total over the two-year post-period. The average pre-event year has 3.04 Thai articles in upgraded journals and 2.66 in their controls; corresponding downgrade values are 3.38 and 3.15.

| Transition | Outcome | Events | Estimate | 95% CI | p |
|---|---|---:|---:|---|---:|
| upgrade | log1p_thai | 111 | 0.271 | [0.180, 0.363] | 1.039e-08 |
| upgrade | thai_articles | 111 | 1.323 | [0.837, 1.810] | 1.478e-07 |
| upgrade | thai_per_1000_world | 107 | 2.186 | [-0.764, 5.137] | 0.146 |
| downgrade | log1p_thai | 146 | -0.121 | [-0.198, -0.043] | 0.002271 |
| downgrade | thai_articles | 146 | -1.001 | [-1.451, -0.552] | 1.464e-05 |
| downgrade | thai_per_1000_world | 146 | -1.473 | [-3.131, 0.185] | 0.08155 |

The primary log(1 + article count) estimates are 0.271 for upgrades and −0.121 for downgrades. They should not be reported as exact 27.1% and −12.1% changes in publication counts. Raw-count contrasts are +1.32 and −1.00 articles per journal per year, respectively. These equal-event-weighted estimates describe the eligible journals; they do not estimate the total national publication response.

Annual log estimates show little upgrade difference in ranking year zero, then positive differences in years +1 and +2. Downgrades show a positive difference in year zero, little difference in year +1 and a negative difference in year +2. That timing is compatible with delayed changes, but ranking years are not verified announcement dates and publication lags are unobserved. The earlier-period upgrade difference at −3 is −0.071 (95% CI −0.143 to 0.001), so pre-trend concerns should not be dismissed. Passing individual pre-period tests would not establish parallel trends.

## Closer matching on prior SJR

The initial matches still differed in prior SJR by about +0.38 standard deviations for upgrades and −0.35 for downgrades. A diagnostic added after inspecting balance requires each control to be within 0.25 standard deviations of the treated journal's prior log SJR. This reduces the sample to 38 upgrades and 97 downgrades; average SJR gaps fall to +0.023 and −0.052 standard deviations.

| Transition | Outcome | Events | Estimate | 95% CI | p |
|---|---|---:|---:|---|---:|
| upgrade | log1p_thai | 38 | 0.147 | [-0.020, 0.314] | 0.08333 |
| upgrade | thai_articles | 38 | 0.697 | [-0.019, 1.414] | 0.05633 |
| upgrade | thai_per_1000_world | 37 | 1.412 | [-5.746, 8.570] | 0.6975 |
| downgrade | log1p_thai | 97 | -0.120 | [-0.215, -0.024] | 0.01466 |
| downgrade | thai_articles | 97 | -0.905 | [-1.757, -0.053] | 0.03746 |
| downgrade | thai_per_1000_world | 97 | -0.662 | [-2.777, 1.453] | 0.5387 |

The upgrade estimate is smaller and imprecise: +0.70 annual articles, with an interval from −0.02 to 1.41. The downgrade estimate remains negative: −0.91, with an interval from −1.76 to −0.05. On the primary log outcome, the tighter-match upgrade interval also includes zero, whereas the downgrade interval remains below zero. The stricter sample contains different events, so the change cannot be attributed solely to improved adjustment while holding the sample fixed.

Worldwide-relative rates have intervals including zero in both directions under both matching rules. This does not establish that worldwide expansion explains everything: the rates are noisy, include a document-type mismatch, and adjustment could remove responses shared internationally. It does mean the analysis does not provide clear evidence of a disproportionate Thai response once expressed relative to worldwide output.

## Sustainability

Sustainability's 2020 transition passes the sustained-transition rule but has only one control within the initial matching caliper, rather than the required five. It is excluded from the main matched analysis and is not used as a control. Its removal sensitivities therefore reproduce the main estimates. The findings are not driven by this journal; neither do they provide a matched estimate of its response. Its earlier descriptive trajectory remains in the separate handover folder.

## Interpretation for the revision

This is an additional exploratory analysis, not a robustness test that validates the bunching estimator or proves deliberate targeting. It responds to the question whether the same journals receive different numbers of Thai papers when their official classification changes. The downward association is more persistent across the reported matching rules than the upward association. Capacity, changing reputation, acceptance practices, field trends and researcher composition remain possible explanations. Exposure to institutional rewards is not observed, and these publications need only include one Thailand-affiliated author. The proposed first-author restriction is not yet available.

If reported in the manuscript, show the closer-SJR matches alongside the initial estimates, retain the worldwide-relative comparisons, and disclose the event selection and timing limitations. Do not present only the strongest significant estimates. Statistical intervals are conditional on the selected matches, cluster by journal, and are not adjusted for the multiple comparisons examined.

## Validation

Twelve synthetic tests pass, including an independent full-dummy regression check of the coefficient and journal-cluster covariance. The raw-data rebuild reproduces 183,419 unique Thai publications and 174,790 matched publications. All 80 journal-year counts in the earlier eight-journal descriptive check match exactly. No duplicate journal-year IDs are present. An optimized implementation reproduces the original selected events and all initial estimates/confidence intervals to 1e−12 tolerance. These checks establish computational consistency; they do not establish causal identification.

## Sensitivity to prior Thai publication activity

Including journals with zero prior Thai articles expands the sample to 688 upgrades and 667 downgrades. Raw-count contrasts remain positive for upgrades (+0.268; 95% CI 0.171 to 0.364) and negative for downgrades (−0.332; −0.459 to −0.205). The worldwide-relative upgrade estimate becomes negative but its interval includes zero (−0.684; −1.420 to 0.051); the downgrade estimate is negative with an interval below zero (−1.413; −2.088 to −0.738).

Requiring at least five prior Thai articles per year leaves only six upgrade events and 23 downgrade events. Raw-count contrasts are +7.65 and −2.97, respectively. The worldwide-relative upgrade estimate is positive with a nominal interval above zero, whereas the downgrade interval includes zero. With only six treated upgrades, conventional cluster-based inference may be unreliable and these results should be treated as sparse-sample diagnostics.

Thus the direction of the raw-count association persists across these activity screens, but its magnitude and the worldwide-relative evidence depend strongly on the sample. The finding that both worldwide-relative intervals include zero refers specifically to the main and closer-SJR comparisons, not every sensitivity analysis. All sensitivity estimates, including these less stable comparisons, are retained in the CSV.
