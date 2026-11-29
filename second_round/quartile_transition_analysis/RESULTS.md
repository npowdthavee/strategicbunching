# Results using the paper’s v2 percentile definition

This report supersedes the preceding official-label results for the author-requested analysis. The earlier analysis is preserved in ../quartile_transition_official_labels/ and must not be described as using v2’s reconstructed boundary.

## Definition and design

The frozen v2 code ranks annual SJR scores within eligible categories, averages tied ranks and assigns each journal its highest category-specific percentile. Only category entries carrying official Q1–Q4 labels enter that ranking universe. The outcome journal sample is restricted to journals, but the percentile universe is unchanged from v2. Reconstructed Q2 is 50 ≤ p < 75 and Q1 is p ≥ 75. These exactly reproduce v2’s running_var and reconstructed_q for all 174,790 matched Thai articles.

The existing matching rules are unchanged: transitions in 2019–2023 must persist across three prior and three subsequent/current years, with five comparable journals remaining in the original reconstructed quartile throughout. Every participating journal must have a valid percentile in all six years. The primary sample averages at least one Thai article per year in the prior three years. The contrast is mean annual publication outcome in years +1/+2 minus year −1, net of controls. Confidence intervals cluster by journal and condition on the matches. See README.md for details and limitations.

## Main matches

| Transition | Outcome | Events | Estimate | 95% CI | p |
|---|---|---:|---:|---|---:|
| upgrade | log1p_thai | 111 | 0.270 | [0.178, 0.362] | 1.461e-08 |
| upgrade | thai_articles | 111 | 1.278 | [0.802, 1.755] | 2.102e-07 |
| upgrade | thai_per_1000_world | 107 | 2.155 | [-0.872, 5.182] | 0.1624 |
| downgrade | log1p_thai | 142 | -0.135 | [-0.212, -0.059] | 0.0005529 |
| downgrade | thai_articles | 142 | -1.034 | [-1.476, -0.592] | 5.443e-06 |
| downgrade | thai_per_1000_world | 142 | -1.471 | [-3.198, 0.256] | 0.09492 |

There are 111 upward crossings and 142 downward crossings. The count contrasts are +1.28 and −1.03 Thai articles per journal per year relative to stable-quartile controls. These are equally weighted journal-event comparisons, not estimates of the national aggregate response. Coefficients for log(1 + count) are not exact percentage changes in counts.

Of the upward crossings, 108 coincide with an official Q2-to-Q1 change; of the downward crossings, 138 coincide with an official Q1-to-Q2 change. The remaining seven events retain the official Q2 label while crossing the reconstructed boundary. Therefore these estimates concern the v2 percentile threshold; they cannot all be interpreted as responses to an announced change in quartile eligibility. The event-level evidence is in definition_audit.csv.

## Closer prior-SJR matching

The stricter matching rule was introduced after observing SJR imbalance in the earlier official-label run and is carried over unchanged here. It restricts each control to within 0.25 standard deviations of the treated journal’s prior log SJR. It also changes which events are retained, so differences from the main estimates are not adjustments holding the sample fixed.

| Transition | Outcome | Events | Estimate | 95% CI | p |
|---|---|---:|---:|---|---:|
| upgrade | log1p_thai | 38 | 0.144 | [-0.021, 0.308] | 0.08728 |
| upgrade | thai_articles | 38 | 0.718 | [0.039, 1.397] | 0.03821 |
| upgrade | thai_per_1000_world | 37 | 1.459 | [-5.618, 8.537] | 0.6845 |
| downgrade | log1p_thai | 99 | -0.136 | [-0.227, -0.045] | 0.003554 |
| downgrade | thai_articles | 99 | -1.516 | [-2.652, -0.381] | 0.009018 |
| downgrade | thai_per_1000_world | 99 | -0.792 | [-2.854, 1.271] | 0.4508 |

Under closer SJR matching, the raw-count upgrade contrast remains positive (0.718; 95% CI 0.039 to 1.397), but the primary log(1 + count) interval includes zero (0.144; −0.021 to 0.308). The downgrade remains negative under both outcomes. Neither direction has a worldwide-relative interval excluding zero under the main or closer-SJR matches. The upgrade conclusion therefore depends partly on outcome scale and should not be presented as uniformly conclusive. These statements do not generalise to every activity-screen sensitivity below.

## Activity-screen sensitivities

Including journals with zero prior Thai articles:

| Transition | Outcome | Events | Estimate | 95% CI | p |
|---|---|---:|---:|---|---:|
| upgrade | log1p_thai | 683 | 0.036 | [0.013, 0.060] | 0.002154 |
| upgrade | thai_articles | 683 | 0.231 | [0.141, 0.321] | 5.597e-07 |
| upgrade | thai_per_1000_world | 650 | -0.523 | [-1.273, 0.228] | 0.1724 |
| downgrade | log1p_thai | 671 | -0.077 | [-0.100, -0.054] | 5.38e-11 |
| downgrade | thai_articles | 671 | -0.323 | [-0.445, -0.201] | 2.363e-07 |
| downgrade | thai_per_1000_world | 654 | -1.345 | [-2.015, -0.674] | 8.637e-05 |

Requiring at least five prior Thai articles per year:

| Transition | Outcome | Events | Estimate | 95% CI | p |
|---|---|---:|---:|---|---:|
| upgrade | log1p_thai | 5 | 0.815 | [0.461, 1.169] | 6.85e-05 |
| upgrade | thai_articles | 5 | 7.200 | [4.056, 10.344] | 7.28e-05 |
| upgrade | thai_per_1000_world | 5 | 12.760 | [5.469, 20.051] | 0.001324 |
| downgrade | log1p_thai | 21 | -0.270 | [-0.460, -0.080] | 0.005854 |
| downgrade | thai_articles | 21 | -2.633 | [-4.434, -0.833] | 0.004639 |
| downgrade | thai_per_1000_world | 21 | -2.809 | [-9.229, 3.612] | 0.3869 |

Small treated-event samples in the higher-activity screen make conventional confidence intervals less reliable. These are exploratory comparisons with no multiplicity adjustment. Do not select only the most statistically significant specification for the manuscript.

## Interpretation

The new analysis follows the same reconstructed boundary used in the v2 bunching analysis. It is a complementary within-journal comparison, not a validation of the bunching estimator or an identified causal effect of incentives. Some reconstructed crossings occur without official reclassification; ranking-year labels do not establish when authors observed a ranking or submitted their manuscripts. Journal capacity, prestige, scope, acceptance practices and research composition may change at the same time. Controls can also be affected by redirected submissions.

Thai counts require at least one Thai affiliation; a Thai-affiliated first-author restriction has not yet been implemented. The worldwide-relative outcome divides Thai article counts by worldwide Total Docs. and is not a fully harmonised national share because document types differ. It could remove a response shared across countries and must be interpreted alongside counts. The uncertainty calculations account for journal reuse but not rematching uncertainty or common publisher/field shocks.

## Validation

Fourteen synthetic tests pass, including exact 25/50/75 boundaries, missing percentile handling, missing years, reversals, zeros and comparison of cluster inference with a full dummy regression. A real-data check verifies that all 174,790 matched publication percentiles and reconstructed quartiles agree with the frozen v2 module. Every retained treated/control trajectory satisfies the v2 band and persistence rules. A nullable missing-percentile case was caught during integration testing and excluded before the final run; its dedicated regression test is retained. The input and baseline v1/v2 code files are unchanged.

## Sustainability eligibility

Sustainability is not a retained treated event. For 2020, 1 of the required five controls met the caliper.
