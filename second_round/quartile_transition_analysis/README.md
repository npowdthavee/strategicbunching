# Within-journal v2 percentile-quartile changes and Thai publication counts

Corrected to the paper’s v2 running-variable definition at the author’s request, 18 November 2026. The earlier official-label analysis is retained separately in ../quartile_transition_official_labels/. This is a matched observational comparison, not an identified causal effect or a preregistered test. It does not alter the paper's bunching estimates.

## Run

From the extracted handover root:

```
python -m pip install numpy pandas scipy matplotlib
python quartile_transition_analysis/analyse_quartile_transitions.py --rebuild-panel
python -m unittest discover -s quartile_transition_analysis -p test_analysis.py -v
```

Python 3.10+. No API key or author-affiliation retrieval is needed. The complete raw Thai and SCImago inputs and v2 matching code are in the handover. Omitting `--rebuild-panel` reuses the included journal-year panel. Rebuild after changing any input or matching code. Runtime can be several minutes. Results are written under `results/`. Optional `--min-pre` and `--controls` replace the primary settings; use a separate copy of this directory to preserve saved results. The sensitivity runs always use minimum prior means 0 and 5.

## Design (matching rules retained from the earlier official-label run)

- Thailand only, using the final v2 matches (174,790 of 183,419 unique articles). These involve at least one Thai affiliation, not necessarily a Thai-affiliated first author. The data do not identify who selected the journal.
- Use exactly the fixed v2 module’s `load_rankings(..., rank_universe="quartile_labels")` and `pct_average` running variable. Annual SJR scores are ranked within eligible subject categories with average ranks for ties; each journal receives its highest category-specific percentile. The ranking universe comprises category entries with official Q1–Q4 labels, rather than only journals receiving Thai publications. The source universe is not changed to journal-only; only the subsequent event sample is restricted to journals.
- Reconstructed quartiles are Q4 for p<25; Q3 for 25≤p<50; Q2 for 50≤p<75; Q1 for p≥75. These reproduce `match_rankings(...).reconstructed_q` in v2 exactly. Missing percentiles remain missing, not Q4. Every matched publication’s percentile and classification is checked against the journal-year panel.
- An upgrade means crossing from the v2 [50,75) band into [75,100], and a downgrade the reverse. It need not coincide with a change in an official SCImago label or the classification an institution uses. The official best-quartile label is retained in a separate column for auditing. This tests movement across the paper’s reconstructed boundary, not necessarily an announced change in institutional eligibility.
- Event years 2019–2023 have three prior publication years and three years from the transition onward, within 2016–2025. Every journal must have a nonmissing reconstructed percentile in all six years. A journal must have the original quartile in years −3, −2, −1 and the new quartile in years 0, +1, +2. This deliberately excludes reversals, gaps and short-lived changes. Conditioning on persistence limits generalisation to these sustained transitions; this is not a method for all repeated switches.
- Controls remain in the original quartile for all six years. Each event gets five controls sharing at least one SCImago category in year −1. Categories come from the journal metadata, not the paper's retrieval query. Controls can be reused across events.
- Both treated and control journals must average at least one matched Thai article per year during the three prior years. No eligibility restriction uses post-event publication counts. All observed zero-count years remain zero. Missing ranking years remain missing and exclude the window.
- Match on log(1 + mean prior Thai articles), log(1 + mean prior worldwide documents), log prior SJR, and the annualised change in log(1 + Thai articles) between years −3 and −1. Standardise within event year/direction across eligible treated and control journals; use root-mean-square standardised distance. Require five controls at distance <=2. Matching uses no post-event publication outcome. Ties break by source ID.
- Primary outcome: log(1 + Thai article count). Primary contrast: mean outcome in years +1 and +2 minus year −1, less the equivalent change in matched controls. Events receive equal weight; this describes the typical eligible event, not the aggregate national publication change. A log(1 + count) coefficient is **not** an exact percentage change in article counts.
- Also report raw article counts, Thai articles per 10,000 articles in the national input sample, and Thai articles per 1,000 worldwide journal documents. The last is a descriptive rate, **not a harmonised national share**: SCImago Total Docs. includes document types other than the articles in the Thai sample. Exclude an entire matched event from that outcome if any participating journal-year has zero/negative worldwide documents or Thai articles exceeding worldwide documents. Other outcomes keep the event. Denominator adjustment changes the question and could absorb international responses to quartile changes; it is not simply a neutral control for capacity.
- Annual differences at −3, −2, 0, +1, +2 all use −1 as baseline. Earlier differences diagnose remaining pre-trends; matching explicitly uses part of the pre-period, so apparent balance is not independent proof of parallel trends. The plot's −1 point is zero by definition.
- Inference: weighted event-fixed-effect regression on within-journal changes, with treated weight 1 and each control weight 1/5. The coefficient equals the mean matched contrast. The sandwich covariance clusters by original journal ID, including reuse across events or roles, with G/(G−1) correction and t critical values with G−1 degrees of freedom. Intervals condition on the chosen matches and do not account for uncertainty from rematching, the complete matching pipeline, or common publisher/field shocks. P values are exploratory and unadjusted for multiple outcomes/horizons/specifications.
- Sensitivities: lower/higher prior-activity screens (0 or 5 mean Thai articles); drop Sustainability's treated event; drop any event using Sustainability in either role. The first uses all eligible journals including those with zero prior Thai output. Threshold 5 restricts to larger Thai publication outlets. Sparse directions in these sensitivities should not be emphasised.

## What the timing means

Event zero is the annual file year in which the reconstructed v2 percentile crosses 75, **not a verified announcement or a date when authors learned a new classification**. There may be no official label change at all. Year +1/+2 permits a delay but does not establish the ranking available at submission. Publication delays and changes in journal capacity, citations, scope, open-access policies and acceptance can still explain associations. Comparisons use the same calendar years and overlapping fields, but cannot rule out different trends between switching and stable journals. Changes can also divert submissions from controls, violating a no-spillovers assumption. A null count response does not imply no submission response where acceptance or capacity changes.

## Outputs and validation

- `RESULTS.md`: findings and interpretation, written after examining results.
- `results/journal_year_panel.csv.gz`: underlying journal-year counts, v2 percentiles and reconstructed quartiles, plus separately retained official labels.
- `results/events.csv`: retained treated events.
- `results/event_selection.csv`: eligible events, control availability and retained match counts.
- `results/matched_event_panel.csv.gz`: all treated/control trajectories and weights.
- `results/matching_balance.csv`: event-level standardised pre-match feature gaps after matching.
- `results/estimates.csv`: primary and secondary outcomes and annual diagnostics.
- `results/sensitivity_estimates.csv`: alternative screens and Sustainability exclusions.
- `results/transition_event_plot.pdf` / `.png`: main log(1+count) trajectories and 95% journal-cluster intervals. Dashed line separates the prior year from the ranking year; it is not an announcement date.
- `results/input_sha256.json`: exact source hashes; `input_validation/`: v2 matching audits.
- `test_analysis.py`: synthetic tests of estimators, matching eligibility, missing years, reversals, zero counts and invalid denominators. Cluster covariance is independently checked against a full dummy-variable regression.

Do not use statistical significance alone to call this a causal response to incentives, and do not use an imprecise estimate to claim that classification is irrelevant.

### Additional matching diagnostic

The earlier official-label run retained average SJR differences of approximately 0.38 standard deviations for upgrades and −0.35 for downgrades. A **post hoc diagnostic** therefore imposes an additional pairwise prior-SJR caliper of 0.25 standard deviations while keeping the other rules unchanged. `strict_sjr_estimates.csv`, `strict_sjr_balance.csv` and `strict_sjr_events.csv` document this smaller comparison. It was added in response to imbalance in the earlier official-label run and is retained unchanged for the v2 definition. It was not preregistered. A tighter match cannot by itself establish comparable unobserved trends.

An optional `--out PATH` writes a separate set of outputs. When the specified directory has no cached panel, the code rebuilds it from the bundled raw files. The matching implementation uses vectorised eligibility checks to reduce runtime; its official-label output was compared with the original implementation as part of validation. The v2 run additionally verifies threshold assignment and agreement with the frozen v2 publication pipeline.

`definition_audit.csv` identifies which retained reconstructed crossings also coincide with an official-label change. The missing-quartile test explicitly checks pandas nullable-string values so a missing rank cannot silently pass an all-years persistence test.
