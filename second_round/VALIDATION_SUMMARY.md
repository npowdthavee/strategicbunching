# Second-round analysis validation (29 November 2026)

## Integrity and completeness

- Repository baseline `analysis_notebook.ipynb` and `bunching_tools.py` match the handover baseline byte for byte.
- **108** additional original source, test, documentation and compact result files were copied without changing their contents; `source_hashes.json` records each source's Git blob SHA-1 and byte count.
- All 108 source hashes agree with the files committed on the reproducibility branch.
- All six newly authored execution/validation notebooks have valid Jupyter notebook JSON with code and markdown cells.

## Tests executed against the original handover inputs

| Package | Tests | Result |
|---|---:|---|
| Matched journal exclusions | 11 | Passed |
| Worldwide-volume benchmark | 14 | Passed |
| Quartile transition and period comparison | 21 | Passed |
| Official-label transition comparison | 12 | Passed |
| Author-affiliation retrieval (offline only) | 21 | Passed |
| Independent disciplinary classification audit | 15 assertions | Passed |

Independent real-data validation of journal-exclusion fixed estimates, paired journal-bootstrap intervals and comparison-set rules passed. Worldwide-volume saved-results validation passed, reporting unchanged point estimates and 2,000 valid draws per interval. These validate the **saved** outputs supplied with the handover; they do not mean that a full, fresh 2,000-draw computation was run during this repository update.

## Limits

The source code is public; the licensed original Thai Scopus records, SCImago annual files and large saved panels are not published in this repository. The raw Singaporean and Malaysian publication CSVs are unavailable in the handover, so no fresh raw-data reconstruction of those countries is claimed. The API notebook documents an unsuccessful 25-publication author-list pilot; no domestic/international authorship dataset was obtained. The disciplinary audit establishes classification overlap but does not contain re-estimated H4 bunching coefficients. The causal effects of the 2019 reform are not identified.

Run `python second_round/verify_source_hashes.py` from the repository root to check the imported source files. For analytical execution, follow `second_round/README.md`.

## Additional H4 sensitivity validation (29 November 2026)

The unchanged v2 matching procedure reproduced **174,790** Thai publications. The original H4 group point estimates matched the submitted values (24.0% and 37.2%). A projected fourth-order polynomial reproduced the unmodified `fit_counts` benchmark to numerical precision across 20 synthetic histograms. The H4 script generated 2,000 valid paper and 2,000 valid journal draws for each group, between-group contrast and paired classification-change contrast. **Five offline unit tests passed**, including joint membership-preserving paper resampling and joint journal-cluster resampling. Compact results are in `second_round/disciplinary_classification/results_h4/`; the notebook is `second_round/disciplinary_classification/H4_Alternative_Disciplinary_Classification.ipynb`. The manuscript reports these results in Appendix Table A1. The new sensitivity analysis was independently rerun on the Thai handover inputs; it does not imply that the entire baseline analysis or unrelated robustness checks were rerun today.
