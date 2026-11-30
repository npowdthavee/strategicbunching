# Comparing v1 and v2 without losing the original evidence

The private audit package contains the actual raw files used in the fresh audit, not only processed results. The public repository contains code and selected aggregate outputs only. The same Thai raw publication CSV supplies both versions. The differences arise from code, ranking population, coverage of ranking years, duplicate handling and reporting units; separate synthetic v1 and v2 raw datasets should not be created.

## Private local inputs

- `raw_data/papers_thailand.csv`: 186,115 rows, 183,419 unique publication IDs.
- `raw_data/scimagojr 2015.csv` through `raw_data/scimagojr 2025.csv`: all eleven annual ranking files. These contain the sources needed to reconstruct both all-scored-source and quartile-labelled populations.
- All input files are copied byte-for-byte. Their SHA-256 values agree with the earlier coefficient-audit manifest. The source manifest records their identities and packaged locations.

The Singapore and Malaysia raw publication CSVs were subsequently recovered. The latest seven-stage audit uses all three original CSVs and reproduces the 18 archived country-period endpoints. The older Thailand-only comparison below is retained for provenance.

## Current three-country audit (Appendix A8)

From the repository root, with local publication and ranking files (use `scimagojr YYYY.csv` filenames):

```bash
python second_round/three_country_version_audit.py \
  --data-root /path/to/publication_csvs \
  --rank-dir /path/to/ranking_csvs \
  --out /path/to/private/audit_results
```

The script writes `coefficient_bridge.csv`, `endpoint_validation.csv`, `ranking_universe_counts.csv` and private record-level matching outputs. Keep the latter local. This is the current seven-stage point-estimate reconciliation underlying Appendix Tables A7–A9, not a bootstrap analysis.

## Code versions

`baseline_v1_recovered/original_matching_notebook.ipynb` is the recovered original notebook. It documents the all-scored-source ranking construction, original matching and missing-2025 loading loop. **Its estimator defaults to a fifth-order full-distribution polynomial**, whereas the original manuscript's reported reference results use the fourth-order fit over 60–90. Do not treat the notebook as an exact end-to-end reproduction of all original reported figures.

`baseline_v2_code/analysis_notebook.ipynb` and `baseline_v2_code/bunching_tools.py` are the available final revised baseline, identified as `paper-primary-v4`. The shared module preserves `legacy_bunching_estimator`, whose local fourth-order specification reproduces the original reported Thai reference coefficients when combined with the original matching and ranking rules. The comparison script deliberately uses that reference specification.

Keep these baseline files unchanged. Save new second-R&R analysis code and outputs in separate folders. Do not overwrite the originals when adding an analysis or changing a parameter.

## Saved comparisons

| File under `comparison_results/` | Meaning |
|---|---|
| `v1_reported_reference_estimates.csv` | Original-reference results for all three countries from the saved reconciliation output; includes b and correctly rescaled percentage excess. |
| `v2_saved_primary_estimates.csv` | Saved final primary estimates and paper-bootstrap output for all three countries. |
| `saved_three_country_version_bridge.csv` | Existing multi-stage reconciliation through the final primary definition, for all countries. |
| `thailand_fresh_seven_stage_bridge.csv` | Fresh Thai comparison isolating duplicates, 2025 coverage, matched-sample restriction, matching, ranking population and numerical fitting. |
| `saved_three_country_preperiod_common_sample.csv` | Saved pre-period ranking-population comparison on fixed samples common to three ranking definitions. These are not the full primary samples. |
| `thailand_preperiod_independent_estimates.csv` | Separately implemented Thai rank and least-squares verification on the fixed sample. |
| `preperiod_distribution_comparison.pdf` | Side-by-side distributions on the same 47,684 pre-period publications. |

Additional record-level files and matching audits remain inside `V1_V2_Referee_Audit.zip`. Full saved v2 outputs remain in `saved_v2_results.zip`.

## Rerun the Thai reference comparison

From an extracted copy of this package, run:

```bash
python run_v1_v2_comparison.py
```

This calls the existing audited script with explicit paths to the bundled raw inputs and v2 module. It writes to `new_comparison_runs/thailand_reference/` and leaves packaged inputs and baseline results untouched. Dependencies are numpy, pandas and matplotlib. No Scopus request, credential or internet connection is required.

This reruns point estimates, not bootstrap confidence intervals. A new uncertainty analysis requires the appropriate bootstrap configuration. The wrapper itself only supplies paths; the underlying comparison script is the same one used in the completed audit.

## Expected Thai checks

| Quantity | Original reported reference | Final v2 primary |
|---|---:|---:|
| Pooled matched observations | 149,402 rows | 174,790 unique publications |
| Pooled b | 0.626198224 | 0.791022069 |
| Pooled percentage excess | 12.523964% | 15.820441% |
| Pre-period b | −0.138119272 | 0.730521997 |
| Pre-period percentage excess | −2.762385% | 14.610440% |
| Post-period b | 0.923895636 | 0.806877948 |
| Post-period percentage excess | 18.477913% | 16.137559% |

The original lookup did not include 2025 rankings, so its nominal 2020–2025 sample contains usable publications only through 2024. On the final fixed sample, the earlier ranking definition gives −3.230152% pre-period excess rather than −2.762385%; the difference reflects the removal of duplicates and other sample restrictions before isolating the ranking change.

Always distinguish original-sample reproduction, a fixed-sample definition comparison, and final v2 results. Also distinguish b from percentage excess: with five one-point bins, percentage excess is 20 × b. Preserve the published code and result provenance instead of silently replacing historical values.
