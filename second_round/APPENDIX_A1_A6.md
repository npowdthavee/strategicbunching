# Reproducing Appendix Table A1 and Figure A6

The final manuscript numbering differs from the historical filename of the official-boundary notebook. Both original generating programs are preserved; the entry point below runs them rather than introducing a new estimator.

From the repository root, install the second-round dependencies:

```bash
python -m pip install -r second_round/requirements.txt
python second_round/reproduce_appendix_A1_A6.py \
  --data-dir /path/to/local/inputs \
  --out /path/to/local/appendix_results
```

The input folder must contain the original `papers_thailand.csv` and one SCImago CSV for each year 2016–2025 (either `scimagojr YYYY.csv` or `scimago_YYYY.csv`). These files are not redistributed by this entry point. No API credentials or network calls are needed. Use the original dated inputs; different snapshots need not reproduce the paper.

To regenerate one exhibit, add `--only A1` or `--only A6`.

| Current exhibit | Original generating program | Main outputs under the output directory |
|---|---|---|
| Table A1 (disciplinary classification) | `second_round/disciplinary_classification/h4_sensitivity.py` | `table_A1/Table_A1.csv`, `h4_estimates.csv`, `h4_contrasts.csv` |
| Figure A6 (official Q1 boundary alignment) | `Appendix_Figure_A7_Official_Q1_Boundary.ipynb` | `figure_A6/Figure_A6.png`, `Figure_A6.pdf`, `Figure_A6_caption.txt`, `boundary_estimates.csv` |

Table A1 uses 2,000 bootstrap replications and seed 20261129, with the original joint paper and journal resampling procedures. The entry point checks the full-precision group estimates and contrasts, including bootstrap bounds, against the archived CSVs before writing the formatted table. Figure A6 runs the original frozen notebook with 1,000 replications, seed 42, and both resampling modes. Its common sample contains 134,171 of 174,790 matched Thai publications. The entry point checks the sample and all three five-point excess estimates (14.3%, 13.4%, 13.7% when rounded to one decimal place).

An independent numerical check using the original local inputs and baseline helper reproduced the six Table A1 group point estimates and the three between-group contrasts, and the Figure A6 common sample and three panel estimates with paper and journal bootstrap intervals. The exact command-line entry point has not yet been independently executed end-to-end in a clean checkout. Validation failures should be investigated, not suppressed; numerical libraries and input snapshots can affect reproducibility.

Keep the output folder local: matching diagnostics and journal-level audit files may contain licensed data. Only share aggregate outputs that can lawfully be redistributed.
