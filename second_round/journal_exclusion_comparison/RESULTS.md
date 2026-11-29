# Similarly large journal exclusions: results

19 November 2026. New exploratory check for Reviewer 1's third substantive paragraph (R1.3 in the tracker), also relevant to Reviewer 2's Comments 4-5. The initial rules were written in DESIGN.md before examining these exclusion estimates. A subsequent diagnostic restricting comparison journals to at least half their Thai output in the fitting range is explicitly disclosed there. This exercise was not preregistered.

## Main finding

Removing five other journals closely matched on overall Thai publication volume leaves the pooled excess at 13.42%-13.87%, compared with -0.73% after removing the original five boundary journals. The additional comparison restricted to journals with at least half their Thai output in the fitting range leaves 13.05%. These point estimates show that the original decline is not reproduced simply by removing a similarly sized set of Thai publication outlets under these rules. The paired journal-bootstrap intervals for the additional decline relative to each comparator nevertheless include zero. Do not describe the original five as statistically proven to be more influential than every comparison set, or infer the cause of their prominence.

## Reference and exclusion estimates

Every exclusion removes all 2016-2025 articles from the named journals and refits the fourth-order polynomial using the original v2 ranks, one-point bins, 60-90 range, 70-80 fitting exclusion and 75 <= p < 80 measurement window. The unexcluded estimate exactly reproduces 15.820441%; the focal exclusion exactly reproduces the archived -0.734280%.

| Exclusion | Thai articles removed | Window articles removed | Excess after exclusion | 95% journal CI |
|---|---:|---:|---:|---:|
| No exclusions | 0 | 0 | 15.82% | [-7.04, 47.55] |
| Original five boundary journals | 3,259 | 2,613 | -0.73% | [-17.68, 22.43] |
| Five largest by total Thai volume | 10,058 | 1,072 | 11.28% | [-5.68, 33.95] |
| Five volume matches, any rank | 3,233 | 347 | 13.42% | [-9.37, 45.36] |
| Five volume matches, present in 60-90 | 3,225 | 347 | 13.87% | [-9.31, 45.40] |
| Five volume matches, at least half in 60-90 | 3,039 | 629 | 13.05% | [-10.27, 45.28] |
| Five largest by worldwide volume | 7,653 | 1,072 | 11.24% | [-5.71, 33.90] |

The original five account for 3,259 articles overall, including 2,613 in the measurement window. The globally matched five account for 3,233 articles overall, but only 347 in that window; the fitting-range matches account for 3,225 and 347. Those two deterministic matching sets have individual overall volumes within about 4.2% of their paired focal journal. The stricter fitting-range-presence set removes 3,039 articles, including 629 in the window. It does not force identical field mix, annual trajectories or percentile positions.

These intervals use a new 2,000-replication joint source-cluster bootstrap (seed 20261120), with selected lists and ranks fixed. The unexcluded point estimate is unchanged; its interval differs from the previously reported manuscript interval because this is a fresh bootstrap run. Retain the original manuscript interval unless deliberately updating all corresponding inference consistently. All 2,000 fits are valid for each fixed specification and contrast. No multiplicity adjustment is applied.

## Comparing reductions directly

Positive values below mean that removing the focal five reduces excess more than removing the comparator. Differences are calculated within the same bootstrap replication, not by comparing separate interval significance.

| Comparator | Additional reduction from focal exclusions (pp) | 95% paired journal CI |
|---|---:|---:|
| Five largest by total Thai volume | 12.01 | [-2.96, 29.94] |
| Five volume matches, any rank | 14.16 | [-0.37, 33.90] |
| Five volume matches, present in 60-90 | 14.60 | [-0.13, 34.70] |
| Five volume matches, at least half in 60-90 | 13.79 | [-1.01, 33.86] |
| Five largest by worldwide volume | 11.97 | [-3.08, 29.91] |

All these paired intervals include zero. The focal reduction relative to the unexcluded fit is 16.55 percentage points [2.43, 36.04], conditional on fixing the already selected five outlets. This is distinct from demonstrating that its reduction exceeds that from a particular comparison set. Focal selection originally used boundary-window contributions; the uncertainty calculation does not repeat that selection and does not correct selection bias.

## Which journals were removed?

**Original five boundary journals:** Sustainability (Switzerland); ACS Omega; Molecules; Journal of High Energy Physics; Energies.

**Five largest by total Thai volume:** Scientific Reports; Journal of the Medical Association of Thailand; PLOS ONE; Sustainability (Switzerland); IEEE Access.

**Five volume matches, any rank:** IEEE Access; Polymers; Engineering Journal; International Journal of Agricultural Technology; Southeast Asian Journal of Tropical Medicine and Public Health.

**Five volume matches, present in 60-90:** IEEE Access; Polymers; Agriculture and Natural Resources; Asian Pacific Journal of Cancer Prevention; Mathematics.

**Five volume matches, at least half in 60-90:** IEEE Access; Foods; RSC Advances; Polymers; Mathematics.

**Five largest by worldwide volume:** Scientific Reports; PLOS ONE; IEEE Access; International Journal of Molecular Sciences; Sustainability (Switzerland).

Both five-largest lists include Sustainability. This overlap is intentional: selecting journals by overall volume without using boundary contribution can still pick a focal journal. The volume-matched lists exclude all five focal journals and contain five distinct controls.

The first broad matching list contains three journals with no Thai articles in the fitting range. The second requires some presence in the fitting-range bins but can still include journals with much of their output elsewhere. After inspecting this, a third diagnostic required at least 50% of Thai output to lie in those bins. This addition retains the original analyses and reports the change in eligibility explicitly.

## Generated comparison sets

A further diagnostic generates 2,000 sets per pool, each containing five distinct nonfocal journals matched one-to-one within a factor of two of the focal journal's total Thai volume. Random assignment costs choose feasible matchings; set selection does not use the excess estimate or the 75-80 count. Seed 20261119. The matching algorithm does not sample uniformly from every possible five-journal set.

- any_fit: 2,000 valid draws, 1,991 distinct sets; median remaining excess 15.86%, with empirical 2.5th-97.5th percentiles 11.78% to 21.23%. No generated set leaves excess at or below the focal estimate.
- mostly_fit: 2,000 valid draws, 1,919 distinct sets; median remaining excess 15.88%, with empirical 2.5th-97.5th percentiles 10.88% to 22.34%. No generated set leaves excess at or below the focal estimate.

These ranges describe variation across generated exclusion sets. They are NOT sampling confidence intervals, and the observed zero fraction is NOT a randomisation p-value. They condition on the original observed publication data and this comparison-pool/assignment rule; the wide journal-bootstrap intervals address a different uncertainty. Repeated sets remain in the draws, and all identities and matching ratios are retained.

## What the result means for the response

The original five are influential because of where their publications lie relative to the measurement and fitting regions, not merely because they are among the largest outlets overall. Removing different large journals can change both the observed window count and the fitted benchmark, sometimes raising rather than lowering estimated excess. This exercise strengthens the description of composition sensitivity and directly supplies the comparison requested by Reviewer 1. It does not reveal whether the focal journals attracted Thai papers because of quartile status, capacity, speed, scope, other characteristics, or a combination.

Suggested response after incorporating the analysis into the manuscript:

> I have added comparison exclusions selected by overall journal volume rather than by contribution inside the measurement window. Removing five journals closely matched on total Thai publication volume leaves estimated excess at 13.4%-13.9%, compared with -0.7% after excluding the five boundary journals. A further restriction to comparison journals with at least half their Thai output in the fitting range leaves 13.1%. I report the selected journals, removed counts, refitted estimates and paired journal-bootstrap intervals. The latter include zero for the difference in reductions between the focal and comparison sets. I therefore interpret the exercise as evidence about sensitivity to journal composition, rather than evidence establishing why the concentration arose.

## Validation

Eleven unit tests pass, including comparison of the fast polynomial calculation with the frozen v2 estimator, distinct caliper-compliant matching, selection independence from window-count columns, half-open binning, benchmark refitting, shared bootstrap weights and unstable-interval suppression. Independent real-data validation checks all fixed exclusions directly from journal-year rows, reproduces all confidence intervals from saved draws, checks all generated set restrictions, and reproduces 20 generated-set estimates using the frozen polynomial code. Original raw data and baseline v1/v2 files were not modified.
