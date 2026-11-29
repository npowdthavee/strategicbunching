# V2 quartile crossings: 2016–2019 versus 2020–2025

## Finding

In this common shorter-window analysis, the upward-crossing association becomes more positive in 2020–2025 than in 2016–2019. The later-minus-earlier difference is positive with a 95% interval excluding zero for both raw counts and log(1 + count), under both matching rules. Downward-crossing period differences are less robust across outcomes and matching rules. This does not establish an effect of the 2019 reform, and is not a new test of the registered hypothesis about changes in the bunching coefficient.

## Why this is a separate analysis

The original transition analysis needs three prior years and two follow-up years, leaving no useful set of events wholly within 2016–2019. Simply splitting those events at 2019 would also assign follow-up publications from 2020 onward to the earlier group. Here every event uses the same three-year window: −1, 0, +1, all within its assigned period. Earlier crossings occur in 2017–2018; later crossings in 2021–2024. Crossings in 2019–2020 are omitted because these windows would straddle the period boundary. The primary outcome change is year +1 minus year −1; year-zero results are supplemental. These estimates therefore must not be directly compared numerically with the earlier mean(+1,+2) estimates.

## Matching and inference

- V2 reconstruction is unchanged: category-entry universe carrying official quartile labels, average ranks for ties, maximum category percentile. Reconstructed Q2 is [50,75); Q1 begins at 75. Every journal must have valid ranks in all three years. A crossing need not be an official-label change.
- Treated journals move from the original band at −1 to the new band at 0 and +1. Five controls per event remain in the original band throughout. All are journals and share at least one prior-year category. Controls can be reused across events and periods.
- Both treated and control journals have at least one Thai article in year −1 and positive worldwide volume/SJR. Follow-up zero counts are retained. Matching uses log(1 + prior Thai articles), log(1 + prior worldwide documents) and log prior SJR. Root-mean-square standardised distance must be ≤2. A closer-SJR comparison also requires a pairwise prior log-SJR gap ≤0.25 standard deviations.
- Unlike the original longer-window analysis, matching cannot use a common three-year prior publication mean or trend. There is no pre-trend test within this short window. Selection on a positive baseline count and regression to the mean are additional concerns, even with baseline matching.
- Separate period slopes are estimated jointly in an event-fixed-effect weighted regression. Treated weight is 1; each control has weight 1/5. Journal-cluster sandwich covariance allows the same journal to appear in both periods and makes the post-minus-pre test account for their covariance. Thus a difference is tested directly, not inferred by comparing separate significance levels. Intervals use t critical values, G−1 degrees of freedom and G/(G−1) finite-cluster correction. They condition on the selected matches and have no multiple-testing adjustment.
- Events receive equal weight within each period. The journal/event composition differs between periods. These are not changes in the response of a fixed cohort of journals. A longer later period provides more events but no longer follow-up per event.

## Raw article counts: initial matching

| Direction | Comparison | Estimate | 95% CI | p | Earlier events | Later events |
|---|---|---:|---|---:|---:|---:|
| upgrade | 2016-2019 | -0.166 | [-0.398, 0.066] | 0.1602 | 154 | 490 |
| upgrade | 2020-2025 | 0.620 | [0.344, 0.896] | 1.081e-05 | 154 | 490 |
| upgrade | post_minus_pre | 0.786 | [0.428, 1.144] | 1.727e-05 | 154 | 490 |
| downgrade | 2016-2019 | 0.390 | [0.069, 0.711] | 0.01741 | 173 | 433 |
| downgrade | 2020-2025 | -0.193 | [-0.491, 0.106] | 0.2061 | 173 | 433 |
| downgrade | post_minus_pre | -0.582 | [-1.017, -0.147] | 0.0087 | 173 | 433 |

Upward crossings have no clear positive count association in the earlier period, but a positive association in the later period. The change between periods is +0.786 articles per journal (95% CI 0.428 to 1.144). Downward crossings have a positive count association earlier and an imprecise negative association later; the change is −0.582 (−1.017 to −0.147). These are changes relative to matched controls, not simply the observed change in a journal's own publications.

## Raw counts: closer SJR matching

| Direction | Comparison | Estimate | 95% CI | p | Earlier events | Later events |
|---|---|---:|---|---:|---:|---:|
| upgrade | 2016-2019 | -0.356 | [-0.740, 0.028] | 0.06897 | 82 | 268 |
| upgrade | 2020-2025 | 0.552 | [0.236, 0.868] | 0.0006266 | 82 | 268 |
| upgrade | post_minus_pre | 0.908 | [0.406, 1.410] | 0.0004007 | 82 | 268 |
| downgrade | 2016-2019 | 0.198 | [-0.254, 0.650] | 0.3896 | 110 | 348 |
| downgrade | 2020-2025 | -0.216 | [-0.552, 0.120] | 0.2076 | 110 | 348 |
| downgrade | post_minus_pre | -0.414 | [-0.979, 0.151] | 0.1505 | 110 | 348 |

The upward period difference persists (+0.908; 0.406 to 1.410), whereas the downward period difference includes zero (−0.414; −0.979 to 0.151). The latter should not be described as a robust intensification of the count response to downgrading.

## Primary log(1 + count) outcome

Initial matching:

| Direction | Comparison | Estimate | 95% CI | p | Earlier events | Later events |
|---|---|---:|---|---:|---:|---:|
| upgrade | 2016-2019 | -0.109 | [-0.179, -0.039] | 0.002215 | 154 | 490 |
| upgrade | 2020-2025 | 0.037 | [-0.009, 0.084] | 0.1123 | 154 | 490 |
| upgrade | post_minus_pre | 0.147 | [0.064, 0.230] | 0.0005545 | 154 | 490 |
| downgrade | 2016-2019 | 0.057 | [-0.018, 0.132] | 0.1373 | 173 | 433 |
| downgrade | 2020-2025 | -0.055 | [-0.105, -0.006] | 0.02876 | 173 | 433 |
| downgrade | post_minus_pre | -0.112 | [-0.202, -0.023] | 0.01419 | 173 | 433 |

Closer SJR matching:

| Direction | Comparison | Estimate | 95% CI | p | Earlier events | Later events |
|---|---|---:|---|---:|---:|---:|
| upgrade | 2016-2019 | -0.199 | [-0.292, -0.106] | 3.105e-05 | 82 | 268 |
| upgrade | 2020-2025 | 0.072 | [0.011, 0.134] | 0.02114 | 82 | 268 |
| upgrade | post_minus_pre | 0.271 | [0.161, 0.382] | 1.678e-06 | 82 | 268 |
| downgrade | 2016-2019 | 0.013 | [-0.081, 0.106] | 0.7923 | 110 | 348 |
| downgrade | 2020-2025 | -0.082 | [-0.140, -0.025] | 0.004725 | 110 | 348 |
| downgrade | post_minus_pre | -0.095 | [-0.204, 0.014] | 0.08873 | 110 | 348 |

For upward crossings, the initial later-period log estimate alone includes zero even though the period difference is positive with an interval excluding zero. Closer SJR matching gives a positive later-period log estimate and a positive period difference. The earlier-period log estimate is negative under both matching rules. Thus the result is a shift toward a more positive association, not uniformly positive responses in both periods. For downward crossings, the later-period log estimate is negative under both rules, but its period difference becomes imprecise with closer SJR matching.

## Worldwide-relative outcome

Initial matching:

| Direction | Comparison | Estimate | 95% CI | p | Earlier events | Later events |
|---|---|---:|---|---:|---:|---:|
| upgrade | 2016-2019 | -3.370 | [-5.906, -0.834] | 0.009219 | 147 | 475 |
| upgrade | 2020-2025 | -0.232 | [-1.849, 1.385] | 0.778 | 147 | 475 |
| upgrade | post_minus_pre | 3.138 | [0.116, 6.159] | 0.04182 | 147 | 475 |
| downgrade | 2016-2019 | 0.581 | [-1.947, 3.110] | 0.6522 | 168 | 431 |
| downgrade | 2020-2025 | -4.705 | [-6.555, -2.855] | 6.637e-07 | 168 | 431 |
| downgrade | post_minus_pre | -5.286 | [-8.366, -2.206] | 0.0007767 | 168 | 431 |

Closer SJR matching:

| Direction | Comparison | Estimate | 95% CI | p | Earlier events | Later events |
|---|---|---:|---|---:|---:|---:|
| upgrade | 2016-2019 | -6.354 | [-10.128, -2.580] | 0.0009836 | 75 | 254 |
| upgrade | 2020-2025 | -0.082 | [-2.305, 2.140] | 0.9421 | 75 | 254 |
| upgrade | post_minus_pre | 6.272 | [1.900, 10.644] | 0.004963 | 75 | 254 |
| downgrade | 2016-2019 | 1.487 | [-1.059, 4.034] | 0.2521 | 110 | 345 |
| downgrade | 2020-2025 | -4.458 | [-6.347, -2.570] | 3.954e-06 | 110 | 345 |
| downgrade | post_minus_pre | -5.946 | [-9.135, -2.756] | 0.0002643 | 110 | 345 |

The upward worldwide-relative period difference is positive, but moves from a negative earlier estimate to an approximately zero later estimate. It does not show a positive later-period Thai response above worldwide journal growth. Downward crossings have negative later-period worldwide-relative estimates and negative period differences under both matching rules. SCImago Total Docs. includes document types other than articles, so these are descriptive rates rather than harmonised country shares. Events with invalid worldwide denominators are excluded only from this outcome. National-output-normalised estimates and year-zero estimates are also retained in the CSV.

## Limits and implications for the paper

The shorter window cannot capture the two-year lag that contributed strongly to the pooled transition findings. Ranking-file years are not announcement dates, and submission/acceptance histories remain unobserved. Journals that change bands can also change capacity, scope, prestige and editorial practices. The matching and comparisons do not identify a causal policy effect. Publication counts involve at least one Thai affiliation, not necessarily a Thailand-affiliated first author. The changes can also reflect a different journal mix across the two periods.

This analysis supplements the distributional findings. The period contrast here concerns the association between a journal's percentile crossing and subsequent publication counts; the registered temporal hypothesis concerns Thailand's bunching coefficient. One cannot substitute for the other or restore a causal interpretation of the 2019 reform.

## Run and files

From the handover root:

```
python quartile_transition_analysis/compare_periods.py
python quartile_transition_analysis/plot_periods.py
python -m unittest discover -s quartile_transition_analysis -p test_periods.py -v
```

The code reads the included, validated v2 `results/journal_year_panel.csv.gz`. Rebuild that panel with the parent script if underlying inputs change. Outputs under `period_results/` include both specifications' matched panels, treated events, selection and balance diagnostics, a complete `period_estimates.csv`, settings/input hash, and a two-panel PDF/PNG figure. The figure shows year +1 minus −1 raw-count contrasts and 95% intervals for each period and the direct period difference.

Seven new tests pass, including an independent full-dummy regression check of the joint covariance, known period differences, window containment, missing ranks and reversals. Sixteen real-data event-average contrasts reproduce the joint regression coefficients to tolerance 1e−12. Every matched window lies wholly within its assigned period. Existing raw files and v1/v2 baseline code are unchanged.
