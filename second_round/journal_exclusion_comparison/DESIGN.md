# Selection rules fixed before examining exclusion results

19 November 2026. Exploratory response to Reviewer 1's journal-exclusion concern.

Reference: pooled Thai 2016-2025 v2 sample, 174,790 matched articles; fourth-order polynomial in one-point bins over 60-90, excluding 70-80; measurement 75 <= percentile < 80. Hold reconstructed percentiles fixed and refit the benchmark after each exclusion. Exclude a journal's complete observed publication history, not just its window publications. Preserve non-journal sources in the reference sample; comparison candidates must be journals throughout their observed source history.

The focal set is the five already reported outlets: Sustainability, ACS Omega, Molecules, Journal of High Energy Physics and Energies. Fix these identities rather than choosing new leaders after seeing comparisons.

Prespecified-for-this-exercise comparison rules (not study preregistration):
1. Five journals with the largest total matched Thai article counts across the complete 2016-2025 distribution. Boundary location is not used. Allow overlap with focal journals and report it rather than silently excluding leaders.
2. Five nonfocal journals optimally matched one-to-one to focal journals on log total Thai articles across the complete distribution, with each match between one-half and twice the focal volume. Minimise the sum of absolute log count differences. Do not match on excess, its change, or counts in the measurement window.
3. The same rule among nonfocal journals with at least one Thai article in the fitting-range bins (60 <= percentile < 90). This deliberately ensures relevance to the local distribution, but does not select on the 75-80 count or estimated influence.
4. A secondary comparison removing the five journals with the largest recorded worldwide document totals among journals with positive recorded worldwide output in all ten years and at least one Thai article. This uses a different definition of size; report Thai volumes, worldwide coverage and focal overlap. It is not a matched-size estimate.

Selection is deterministic given the counts (source ID resolves ordering). If five caliper-compliant distinct matches cannot be formed, report infeasibility, rather than broadening the rule after seeing results.

For the fitting-range pool, generate 2,000 size-compliant sets using random assignment costs on the eligible focal-candidate pairs, resolving a minimum-cost one-to-one assignment each time. Seed 20261119. This gives a reproducible comparison-set distribution, not uniform draws from all possible sets, a sampling confidence interval, or a randomisation p-value. Report duplicate sets, matching ratios and every exclusion estimate. Never condition acceptance on the resulting excess. Keep invalid fits as missing with their reasons.

For the fixed focal and comparison sets, add 2,000 joint journal-cluster bootstrap replications, seed 20261120, using the same multiplicity for each original source in every exclusion specification. Resample all represented source histories, including sources outside the local fit, hold selected lists and ranks fixed, refit after exclusion, and calculate changes relative to the unexcluded fit and focal-versus-comparator differences within each draw. Report percentile intervals and failed fits. Intervals condition on the chosen lists; they do not account for selection or rematching uncertainty. They are pointwise, without multiplicity adjustment. The original paper's saved 500-replication interval remains unchanged; this new run can have different Monte Carlo endpoints.

Selection on total Thai volume can still correlate with boundary concentration; 'independent of boundary contribution' means that window contribution and estimated effects are not explicit selection criteria. Matching does not equalise field mix or ranking trajectories. Focal selection was originally based on boundary counts, so these comparisons describe composition sensitivity and cannot identify why authors chose these outlets.

## Explicit post-inspection addition

The initial results showed that some total-volume matches had most Thai output outside 60-90. After this inspection, add `matched_fit_dominant`: keep the same overall-volume distance/caliper but require at least half of each candidate's Thai articles to lie in fitting-range bins (60 <= percentile < 90). Also generate 2,000 comparison sets from this restricted pool. Keep all original comparisons and report both pools. This diagnostic was not among the initial fixed rules and is labelled accordingly; it does not match on the 75-80 window or estimated exclusion effect.
