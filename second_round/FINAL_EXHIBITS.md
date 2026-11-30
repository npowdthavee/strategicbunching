# Final manuscript exhibit map

The final numbering below supersedes historical notebook filenames and development notes. The original estimators are retained. No manuscript PDFs or licensed raw data are distributed here.

## Local inputs and execution

Install the dependencies from the repository root:

```bash
python -m pip install -r second_round/requirements.txt
```

Use the original dated publication CSVs (`papers_thailand.csv`, `papers_singapore.csv`, `papers_malaysia.csv`) and SCImago CSVs for 2015–2025. Use `scimagojr YYYY.csv` filenames consistently for the extension scripts. Raw files are obtained separately, subject to their access and redistribution terms. Do not upload the raw files, matching logs or record-level outputs to GitHub.

- Baseline: run `analysis_notebook.ipynb` with `bunching_tools.py` (paper-primary-v4), all three countries, 2016–2025 and the original 500 bootstrap replications. The 2015 ranking file is needed for lagged checks.
- Table A1 and Figure A6: follow [APPENDIX_A1_A6.md](APPENDIX_A1_A6.md).
- Tables A7–A9: follow [COMPARE_V1_V2.md](COMPARE_V1_V2.md), using `three_country_version_audit.py`, not the older Thailand-only launcher.

## Exhibit-to-output mapping

Baseline outputs are relative to the notebook's output directory. Extension outputs are relative to their designated result folders. Composite figures and manuscript-formatted tables may require editorial assembly; numerical output files are the authoritative sources.

| Final exhibit | Program | Numerical output |
|---|---|---|
| Table 1 | Baseline notebook | `manuscript/table01_quartile_percentages.csv` |
| Figure 1 | Baseline notebook | `manuscript/fig02_thailand_pooled_data.csv` |
| Figure 2 | Baseline notebook | `manuscript/fig03_thailand_periods_data.csv` |
| Figure 3 | Baseline notebook | `manuscript/fig04_thailand_singapore_data.csv`; `manuscript/fig09_malaysia_data.csv` |
| Figure 4 | Baseline notebook | `manuscript/fig06_original_field_groups_data.csv` |
| Figure 5 | Baseline notebook | `uncertainty/journal_uncertainty_summary.csv`; `uncertainty/journal_influence_top10.csv` |
| Figure 6 | Baseline notebook | `manuscript/fig08_thailand_q2_data.csv` |
| Figure A1 | Baseline notebook | `timing/annual_lagged_common_sample.csv` |
| Table A1 | `reproduce_appendix_A1_A6.py --only A1` | `Table_A1.csv`; `h4_estimates.csv`; `h4_contrasts.csv` |
| Table A2 | `journal_exclusion_comparison/compare_exclusions.py` | `fixed_exclusion_estimates.csv`; `focal_vs_comparison_ci.csv` |
| Figure A2 | Same exclusions script | `comparison_set_estimates.csv` |
| Table A3 | Baseline notebook | `uncertainty/journal_influence_top10.csv` |
| Table A4 | `worldwide_volume_benchmark/check_worldwide_volume.py` and `journal_bootstrap.py` | `window_comparisons_ci.csv` |
| Figure A3 | Same volume benchmark | `window_comparisons_ci.csv` |
| Table A5 | `quartile_transition_analysis/analyse_quartile_transitions.py` | `estimates.csv`; `strict_sjr_estimates.csv` |
| Table A6 | `quartile_transition_analysis/compare_periods.py` | `period_estimates.csv` |
| Figure A4 | Baseline notebook | `timing/specification_grid.csv` |
| Figure A5 | Baseline notebook | `timing/rank_definition_estimates.csv` |
| Figure A6 | `reproduce_appendix_A1_A6.py --only A6` | `Figure_A6.png`; `Figure_A6.pdf`; `boundary_estimates.csv` |
| Figure A7 | Baseline notebook | `timing/placebo_cutoffs.csv` |
| Table A7 | `three_country_version_audit.py` | `coefficient_bridge.csv`; input audit counts |
| Table A8 | Same three-country audit | `coefficient_bridge.csv` |
| Table A9 | Same three-country audit | `coefficient_bridge.csv`; pre-period window movement from `publication_percentile_comparison.csv.gz` (keep local) |
| Tables A10–A12 | Documentary comparison with preregistration | Not statistical outputs |
| Section 4.6 registered-fit sensitivity | `registered_fit_sensitivity.py` | User-specified output CSV |

## Extension execution

The transition, volume and exclusion scripts retain their original local-bundle layout. A private bundle can be constructed from the original CSVs and repository code. At minimum it needs `raw_data/`, `baseline_v2_code/bunching_tools.py`, and `quartile_transition_analysis/results/`. Run the transition script with `--bundle /path/to/bundle --rebuild-panel --out /path/to/bundle/quartile_transition_analysis/results` (create the output directory first). This creates the source-year panel needed by the volume and registered-fit scripts. The period comparison script locates that panel relative to its own file, so run a local copy in the bundle's `quartile_transition_analysis/` directory. See the [setup guide](README.md) for the original archived execution layout.

The exclusion script additionally checks its focal-five estimate against the archived baseline `composition/journal_exclusions.csv` inside `saved_v2_results.zip` in the bundle root. Supply that original archive, or a ZIP containing the same baseline-generated file in that location. This check is intentional; do not disable it.

Use 2,000 bootstrap draws and seed 20261118 for the worldwide benchmark; for exclusions use 2,000 bootstrap draws, 2,000 comparison sets and seed 20261119.

For the registered-fit sensitivity:

```bash
python second_round/registered_fit_sensitivity.py \
  --panel /path/to/bundle/quartile_transition_analysis/results/journal_year_panel.csv.gz \
  --rank-dir /path/to/bundle/raw_data \
  --out /path/to/private/registered_specification.csv
```

The fifth-order full-range fit retains the reconstructed running variable; it cannot recreate the registered primary ASJC field. The journal interval is suppressed for that specification because fewer than 90% of draws meet the strict positivity condition.

## Verification scope

The local numerical audit checked 14 input hashes, 39 baseline output CSVs, and the extension outputs for journal transitions, matched exclusions, worldwide volume, registered-fit sensitivity and alternative disciplinary classification. The earlier three-country reconciliation reproduced all 18 original/revised endpoint estimates. The baseline notebook reached a memory limit at the legacy reconciliation stage in that audit; baseline numerical exhibits were generated separately. Exact end-to-end execution of every public entry point in a fresh checkout, and pixel-identical assembly of every final figure, have not been established. The code and results do not imply causal identification.
