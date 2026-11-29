# Second-round Scientometrics reproducibility

This directory documents analyses added for the second revise-and-resubmit. It is separate from the baseline v2 notebook in the repository root. **No existing analysis notebook or module has been overwritten.**

## Status and data availability

The baseline \`analysis_notebook.ipynb\` and \`bunching_tools.py\` in the main repository exactly match the handover's \`baseline_v2_code/\` copies (Git blob SHAs \`bb152285846544594270fc7ec951f7c3f1dd65e3\` and \`a12e8cd991601c5b7eb607206672589cfa912591\`).

The accompanying handover archive is **not in the public repository**; it contains the original Thai Scopus records and annual SCImago datasets, as well as the new scripts, saved analyses, tests and reports. Reproducibility currently requires access to that archive. The new notebooks in this branch are launchers and validators, **not substitutes for the original analytical source scripts**. Do not describe this branch alone as a complete public-code or raw-data release.

The user has not supplied the raw Singaporean or Malaysian publication CSVs. Their existing estimates can be examined in saved reports but cannot be freshly reproduced from this handover.

## Setup

Use Python 3.10+ with numpy, pandas, scipy and matplotlib installed. Start from the repository root and place the handover ZIP in a local (ignored) folder. **Do not commit raw publication data or API keys.**

\`\`\`bash
python -m pip install -r second_round/requirements.txt
python second_round/restore_sources.py /path/to/Scientometrics_New_Thread_Handover.zip
\`\`\`

This extracts sources to \`second_round/_work/Scientometrics_New_Thread_Handover/\`. The extraction directory is ignored by Git. The source directory structure is kept intact because several modules use the location of adjacent files and saved intermediate panels.

## Analysis map

| Location inside the restored handover | Purpose and exact execution |
|---|---|
| \`baseline_v1_recovered/original_matching_notebook.ipynb\`, \`run_v1_v2_comparison.py\` | Original processing versus v2 audit; run \`python run_v1_v2_comparison.py\` inside the extracted handover root. The recovered notebook is provenance, not a promise of exact original numerical reproduction. |
| \`worldwide_volume_benchmark/\` | R1.2: expected Thai counts based on worldwide journal volume, with year and broad-area calibration; \`python worldwide_volume_benchmark/check_worldwide_volume.py --bootstrap 2000 --seed 20261118\`. |
| \`journal_exclusion_comparison/\` | R1.3: removal of the five boundary journals versus overall-volume-matched and largest-volume alternatives; \`python journal_exclusion_comparison/compare_exclusions.py --bootstrap 2000 --comparison-sets 2000 --seed 20261119\`. |
| \`quartile_transition_analysis/\` | Within-journal transitions, pre/post comparisons, confidence intervals and validation; read its README before running scripts. |
| \`quartile_transition_official_labels/\` | Transition check using official labels; this is different from reconstructed best-category percentile. |
| \`author_affiliation_retrieval/\` | Attempted Scopus author retrieval, with a 25-publication pilot and offline tests; **no completed author-level retrieval**. Do not run the full API process or imply domestic-only papers can be classified from this result. |

## Tests and saved results

From the extracted handover root:

\`\`\`bash
python -m unittest discover -s worldwide_volume_benchmark -p 'test_*.py' -v
python worldwide_volume_benchmark/validate_saved_results.py
python -m unittest discover -s journal_exclusion_comparison -p 'test_*.py' -v
python journal_exclusion_comparison/validate_results.py
python -m unittest discover -s quartile_transition_analysis -p 'test_*.py' -v
python -m unittest discover -s quartile_transition_official_labels -p 'test_*.py' -v
python -m unittest discover -s author_affiliation_retrieval -p 'test_*.py' -v
\`\`\`

Tests use available saved files where appropriate and are not equivalent to rerunning all high-cost bootstrap analyses. Use the named analysis scripts with their recorded seeds and repetition counts for full re-estimation. Existing validation reports describe earlier executions, not a new rerun on GitHub.

The journal-exclusion matching uses **total Thai publication volume**, not window contribution. The supplementary requirement that at least half of Thai publications fall inside the fitting range was introduced after inspecting the original matches; see \`journal_exclusion_comparison/DESIGN.md\`. Paired journal-bootstrap intervals for differences in reductions include zero. The worldwide-volume benchmark is separate from the polynomial bunching estimator and uses worldwide document totals, which are not harmonised article counts.

## Disciplinary classification audit (R1.4)

This audit was created after the 19 November handover and is supplied in **SCImago_Disciplinary_Classification_Audit.zip**, a separate local ZIP.

\`\`\`bash
python second_round/restore_sources.py /path/to/Scientometrics_New_Thread_Handover.zip --audit /path/to/SCImago_Disciplinary_Classification_Audit.zip
cd second_round/_work/disciplinary_audit
python validate_audit.py
# Optional full reproduction (computationally intensive):
python assess_scimago_overlap.py
\`\`\`

The script expects an \`input/\` directory with \`raw_data/\` and \`baseline_v2_code/\`; the restore command creates a symlink where supported. This audit **does not** rerun H4 using the alternative classification. It measures journal-area overlap and the mismatch between the assigned subject-query group and the best-category running variable.

## Notebook launchers

The notebooks under \`second_round/notebooks/\` provide executable entry points for the restored analyses and their tests. They intentionally reference the handover's unmodified code rather than duplicating code that could diverge across copies. Execute them only after the setup above.

## Interpretive limits

The primary Thai v2 sample has 174,790 matched publications. The reference estimator fits a fourth-order polynomial on 60–90, excludes 70–80 **from the fit**, and measures excess in [75,80). Journal-bootstrap uncertainty is much wider than paper-bootstrap uncertainty. The country and period comparisons are descriptive. The supplementary journal-transition and worldwide-volume exercises do not identify the causal effect of the 2019 reform or researchers' motives. The original registered specification still requires a dedicated sensitivity analysis.
