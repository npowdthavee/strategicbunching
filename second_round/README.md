# Second-round Scientometrics reproducibility

This directory documents analyses added for the second revise-and-resubmit. It is separate from the baseline v2 notebook in the repository root. The baseline analytical notebook and module remain unchanged. Notebook author metadata was anonymised without changing its code.

## Status and data availability

The baseline `analysis_notebook.ipynb` and `bunching_tools.py` in the main repository exactly match the handover's `baseline_v2_code/` copies (Git blob SHAs `bb152285846544594270fc7ec951f7c3f1dd65e3` and `a12e8cd991601c5b7eb607206672589cfa912591`).

The original second-round source scripts, notebooks, tests, methods notes and selected small results are mirrored here, with documented metadata and documentation updates. Run `python second_round/verify_source_hashes.py` to check their 108 source hashes against `source_hashes.json`. The accompanying handover ZIP is not public: it supplies the raw Thai Scopus records, 2015–2025 SCImago files and larger saved intermediate panels needed for the exact reruns. The notebooks in `second_round/notebooks/` are convenient launchers and validators, while the original analytical scripts are readable in the matching directories. Public source-code availability does not imply public availability of the underlying licensed data.

The Singapore and Malaysia raw publication CSVs were subsequently recovered and used in the three-country audit. The final matched counts are Thailand 174,790, Singapore 170,179 and Malaysia 255,055. The three-country audit reproduced all 18 original and revised country-period endpoints. These licensed CSVs are not published here; obtain the dated local inputs separately.

## Final exhibit numbering and newer entry points

Use [FINAL_EXHIBITS.md](FINAL_EXHIBITS.md) for the current manuscript mapping and local-input commands. [APPENDIX_A1_A6.md](APPENDIX_A1_A6.md) documents Table A1 and Figure A6; [COMPARE_V1_V2.md](COMPARE_V1_V2.md) documents the three-country audit. Historical notebook output filenames are not final manuscript numbers.

## Setup

Use Python 3.10+ with numpy, pandas, scipy and matplotlib installed. Start from the repository root and place the handover ZIP in a local (ignored) folder. **Do not commit raw publication data or API keys.**

```bash
python -m pip install -r second_round/requirements.txt
python second_round/restore_sources.py /path/to/Scientometrics_New_Thread_Handover.zip
```

This extracts sources to `second_round/_work/Scientometrics_New_Thread_Handover/`. The extraction directory is ignored by Git. The source directory structure is kept intact because several modules use the location of adjacent files and saved intermediate panels.

## Analysis map

| Location inside the restored handover | Purpose and exact execution |
|---|---|
| `baseline_v1_recovered/original_matching_notebook.ipynb`, `run_v1_v2_comparison.py` | Original processing versus v2 audit; run `python run_v1_v2_comparison.py` inside the extracted handover root. The recovered notebook is provenance, not a promise of exact original numerical reproduction. |
| `worldwide_volume_benchmark/` | R1.2: expected Thai counts based on worldwide journal volume, with year and broad-area calibration; `python worldwide_volume_benchmark/check_worldwide_volume.py --bootstrap 2000 --seed 20261118`. |
| `journal_exclusion_comparison/` | R1.3: removal of the five boundary journals versus overall-volume-matched and largest-volume alternatives; `python journal_exclusion_comparison/compare_exclusions.py --bootstrap 2000 --comparison-sets 2000 --seed 20261119`. |
| `quartile_transition_analysis/` | Within-journal transitions, pre/post comparisons, confidence intervals and validation; read its README before running scripts. |
| `quartile_transition_official_labels/` | Transition check using official labels; this is different from reconstructed best-category percentile. |
| `author_affiliation_retrieval/` | Attempted Scopus author retrieval, with a 25-publication pilot and offline tests; **no completed author-level retrieval**. Do not run the full API process or imply domestic-only papers can be classified from this result. |

## Tests and saved results

From the extracted handover root:

```bash
python -m unittest discover -s worldwide_volume_benchmark -p 'test_*.py' -v
python worldwide_volume_benchmark/validate_saved_results.py
python -m unittest discover -s journal_exclusion_comparison -p 'test_*.py' -v
python journal_exclusion_comparison/validate_results.py
python -m unittest discover -s quartile_transition_analysis -p 'test_*.py' -v
python -m unittest discover -s quartile_transition_official_labels -p 'test_*.py' -v
python -m unittest discover -s author_affiliation_retrieval -p 'test_*.py' -v
```

Tests use available saved files where appropriate and are not equivalent to rerunning all high-cost bootstrap analyses. Use the named analysis scripts with their recorded seeds and repetition counts for full re-estimation. Existing validation reports describe earlier executions, not a new rerun on GitHub.

The journal-exclusion matching uses **total Thai publication volume**, not window contribution. The supplementary requirement that at least half of Thai publications fall inside the fitting range was introduced after inspecting the original matches; see `journal_exclusion_comparison/DESIGN.md`. Paired journal-bootstrap intervals for differences in reductions include zero. The worldwide-volume benchmark is separate from the polynomial bunching estimator and uses worldwide document totals, which are not harmonised article counts.

## Disciplinary classification audit (R1.4)

This audit was created after the 19 November handover and is supplied in **SCImago_Disciplinary_Classification_Audit.zip**, a separate local ZIP.

```bash
python second_round/restore_sources.py /path/to/Scientometrics_New_Thread_Handover.zip --audit /path/to/SCImago_Disciplinary_Classification_Audit.zip
cd second_round/_work/disciplinary_audit
python validate_audit.py
# Optional full reproduction (computationally intensive):
python assess_scimago_overlap.py
```

The script expects an `input/` directory with `raw_data/` and `baseline_v2_code/`; the restore command creates a symlink where supported. The original classification feasibility audit **does not** by itself rerun H4; the new re-estimation notebook and script described below do. It measures journal-area overlap and the mismatch between the assigned subject-query group and the best-category running variable.

## Notebook launchers and source integrity

The notebooks under `second_round/notebooks/` provide executable entry points for the restored analyses and their tests. They run the handover versions of the scripts to keep the original input paths and frozen results, while the source scripts are also present in this repository for inspection. Execute the notebooks only after the setup above.

```bash
python second_round/verify_source_hashes.py
```

This checks the source copies against the 108-file Git blob manifest, including the recovered v1 and author-API notebooks. It does not rerun the empirical analyses. Saved validation logs and compact results are included, while large panels and bootstrap-draw files remain in the local handover ZIP.

## Newly completed H4 classification re-estimation (29 November 2026)

In addition to the original diagnostic audit, the complete [H4 re-estimation source, notebook, tests and results](disciplinary_classification/README.md) is available. The notebook is `second_round/disciplinary_classification/H4_Alternative_Disciplinary_Classification.ipynb`. It runs the original registered subject-query comparison and two alternative journal-based classifications with 2,000 paper and journal-bootstrap replications, plus paired intervals for the changes caused by reassignment. This corresponds to **Appendix Table A1**. Source and saved output are publicly accessible; raw Scopus and annual SCImago inputs remain local. Five H4 unit tests passed.

The alternative point estimates differ markedly, but their journal-bootstrap between-group confidence intervals all include zero. The newer best-category reassignment is explicitly tied to the category generating the running variable, so the result is sensitivity evidence, not a confirmatory substitute for the preregistered H4 test.

## Interpretive limits

The primary Thai v2 sample has 174,790 matched publications. The reference estimator fits a fourth-order polynomial on 60–90, excludes 70–80 **from the fit**, and measures excess in [75,80). Journal-bootstrap uncertainty is much wider than paper-bootstrap uncertainty. The country and period comparisons are descriptive. The supplementary journal-transition and worldwide-volume exercises do not identify the causal effect of the 2019 reform or researchers' motives. A dedicated fifth-order full-range polynomial sensitivity using the revised running variable is now available in `registered_fit_sensitivity.py`. It does not reproduce the unobserved registered primary-ASJC classification.
