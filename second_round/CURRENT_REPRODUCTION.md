# Current manuscript reproduction guide

This guide supersedes historical figure numbering and the earlier Thailand-only audit instructions. See [the exhibit manifest](EXHIBIT_MANIFEST.csv) for the current manuscript and appendix numbering. The baseline notebook and analytical functions remain unchanged.

## Inputs and environment

Obtain the original dated Scopus publication CSVs (`papers_thailand.csv`, `papers_singapore.csv`, `papers_malaysia.csv`) and SCImago annual CSVs (`scimagojr 2015.csv` through `scimagojr 2025.csv`). Both regional raw CSVs were subsequently recovered and used in the final three-country audit. These licensed inputs are not distributed here. The original Thai and regional queries are documented by the data retrieval code. A new API download or later SCImago snapshot need not reproduce the same samples. Compare file checksums with [INPUT_MANIFEST.csv](INPUT_MANIFEST.csv) if using the original snapshots. Keep raw and derived record-level files outside the repository.

Install dependencies from the repository root:

```bash
python -m pip install -r second_round/requirements.txt
```

## Baseline results

Open the root `analysis_notebook.ipynb` with the repository helper `bunching_tools.py` (paper-primary-v4). Set `MODULE_DIR` and `DATA_DIR` in its configuration cell to the repository and local input folders, respectively. Keep the three-country list, years 2016–2025, quartile-label universe, and 500 bootstrap replications. Use a local working directory for outputs. The baseline notebook preserves historical output filenames; consult the exhibit manifest rather than identifying exhibits by old numbers.

The separate historical reconciliation stage can use substantial memory. On memory-constrained machines, set `RUN_RECONCILIATION = False` and run the three-country audit separately in a fresh Python process (below). This does not change the baseline statistical specification.

## Second-round extensions (Tables A2, A4–A6; Figures A2–A3)

```bash
python second_round/run_second_round_extensions.py --data-dir /local/inputs --out /local/new_extension_run
```

This new launcher stages original scripts and the helper in a new local output folder, rebuilds the journal-year panel from raw Thai data, then executes both transition definitions, period comparisons, the journal exclusions (2,000 bootstrap replications, 2,000 comparison sets, seed 20261119), worldwide-volume (2,000 replications, seed 20261118), and registered-fit sensitivity. It uses an archived aggregate focal-five reference row for the original exclusion validation instead of the full historical results ZIP. No private handover archive is required. The original extension programs and archived comparisons remain available.

## Appendix Table A1 and Figure A6

```bash
python second_round/reproduce_appendix_A1_A6.py --data-dir /local/inputs --out /local/appendix_run
```

See [APPENDIX_A1_A6.md](APPENDIX_A1_A6.md). The historical official-boundary notebook filename is Figure A7; the current manuscript calls that exhibit Figure A6.

## Three-country data-processing audit (Appendix A8, Tables A7–A9)

```bash
python second_round/three_country_version_audit.py --data-root /local/inputs --rank-dir /local/inputs --out /local/version_audit
```

Uses the baseline helper and archived aggregate reference by default. All 18 endpoint sample sizes and coefficients must match. The seven-stage bridge is a point-estimate comparison, not an uncertainty analysis. Its numerical files support Tables A7–A9; the displayed tables are transcriptions, not automatically typeset. The record-level percentile comparison and matching logs must remain local.

## Registered-fit sensitivity

The extension launcher runs this automatically; it can also be invoked independently using the generated journal-year panel:

```bash
python second_round/registered_fit_sensitivity.py --panel /local/new_extension_run/quartile_transition_analysis/results/journal_year_panel.csv.gz --rank-dir /local/inputs --out /local/registered_fit.csv
```

This examines the fifth-order full-distribution fit under the reconstructed running variable and exploratory alternative SCImago assignments. It is **not** an exact reproduction of the preregistered primary ASJC variable. The global positivity criterion suppresses the journal interval when fewer than 90% of draws are valid. Do not substitute window-only diagnostic intervals for that suppressed interval.

## Validation and scope

Fresh local reruns with the original inputs reproduced the archived baseline numerical exhibits, disciplinary estimates and intervals, transition estimates, exclusion draws, worldwide-volume draws and registered-fit results. All 18 historical endpoints were independently reproduced in the three-country audit. The new command-line launchers and portable path changes have not yet been independently executed end-to-end from a clean checkout. The final typeset manuscript figure layouts are not all automatically assembled; numerical outputs and panel sources are mapped in the manifest. Tables A10–A12 are documentary, not generated statistical results.

The author-affiliation API attempt did not yield usable author lists. There is no domestic-only or first-/corresponding-author analysis. All country, temporal and journal diagnostics remain descriptive. No new API retrieval is needed for the statistical runs.

Historical source integrity can be checked with `python second_round/verify_source_hashes.py`. Historical documentation and older source outputs remain provenance, not the definitive instructions for this revision. 
