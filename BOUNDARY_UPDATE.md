# Boundary-targeting update

Code/notebook compatibility: `paper-primary-v4`.

Replace `analysis_notebook.ipynb` and `bunching_tools.py` together, restart the kernel, and run all cells. Existing inputs are sufficient. The two optional notebooks are included with matching version guards; their analyses are already integrated in the main notebook.

This revision distinguishes four questions: a boundary spike, total excess across a window, a change between periods, and a causal response to incentives. It measures concentration at Q1 and Q2 over 1/2/3/5 points with one fixed benchmark, keeps the original five-point reference, adds comparable plots and supply/composition diagnostics, and keeps both paper and journal uncertainty. New tests are post-review exploratory; no significance-based selection or causal conclusion is automated.

The original quartile-label ranking, matching fixes, retained manuscript figures and original-code reconciliation remain. No new Scopus retrieval or residual bootstrap is added. The final `revision_results.zip` contains all new results for review.

Version `paper-primary-v4` additionally integrates Q1 journal-influence and uncertainty diagnostics for each country/period. It produces figures and tables explaining which journals drive the interval width, distinguishes observed boundary shares from approximate variance shares, and checks against the existing interval. The fixed-benchmark-share comparison is diagnostic only. Replace both files again and restart before a full run; the package contains matching optional companion notebooks.


## Paper-primary update (paper-primary-v4)

All primary intervals now use paper resampling: pooled and period results, fields, Q2, annual and lagged profiles, alternative periods, ranking-definition checks, stable-journal samples, placebos, and boundary-width levels and changes. Point-only diagnostics remain point-only. Point estimates and ranking/matching rules are unchanged.

Joint paper comparisons resample unique Scopus IDs within observed group-membership strata. A paper shared by countries has the same multiplicity in each country; disjoint periods are resampled separately. Group sizes and observed overlap counts are fixed. This is conditional inference assuming independent papers within strata; it does not account for all journal, author or university dependence. The benchmark is refitted in each draw.

Supplementary journal outputs are `outputs/main/journal_bootstrap_robustness.csv`, `outputs/main/descriptive_changes_journal_robustness.csv`, and `outputs/boundary/boundary_width_estimates_journal_robustness.csv` / `boundary_width_changes_journal_robustness.csv`. The uncertainty decomposition under `outputs/uncertainty` and its figures are supplementary. Discuss their implications briefly in the manuscript, including any substantive difference in uncertainty. Primary boundary tables contain paper results only.

Replace both the notebook and module, restart the kernel, then run the main notebook top to bottom. Notebooks 02/03 are optional standalone reruns. The version guard prevents mixing older modules. Fresh-run archiving preserves older outputs. Default repetitions remain 500; increase BOOTSTRAPS consistently for a final precision check if desired. Journal single-group width profiles now use the same ID ordering as the reference journal bootstrap, eliminating purely simulation-order differences between those outputs.
