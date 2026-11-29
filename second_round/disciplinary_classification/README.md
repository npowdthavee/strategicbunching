# Alternative H4 disciplinary classification: reproducible sensitivity

This package reproduces **Appendix Table A1** of the revised *Scientometrics* manuscript, comparing three field-group definitions for 174,790 matched Thai Scopus publications (2016–2025).

- **Original preregistered**: first retained subject-query label after deduplication. Group A: SOCI/ECON/BUSI/PSYC (13,001 papers). Group B: MEDI/PHYS/ENGI/CHEM (55,001 papers).
- **Journal broad area, exclusive**: SCImago `Areas` identifies only Group A (20,163) or only Group B (91,537). Journals covering both groups (5,097 papers), and those outside both groups, do not enter this comparison. Independent of Scopus retrieval order **and** of the numerical running variable.
- **Journal best-category area**: inferred broad area of the granular category with the **highest reconstructed percentile** for each journal-year. Group A: 17,585; Group B: 65,687. Four of 310 granular categories cannot be inferred from single-area journal observations, and tied assignments spanning both H4 groups are ambiguous. This rule uses the same category that determines the running variable, so its results require particular caution.

Every column uses the **unchanged v2 running variable and estimator**: quartile-labelled SCImago ranking universe, fourth-order polynomial fitted in [60,90] excluding [70,80), and excess calculated in [75,80). The code checks exact numerical agreement with the baseline `bunching_tools.fit_counts` least-squares fit on multiple independent synthetic histograms. It uses an algebraically equivalent precomputed least-squares projection during bootstrap draws.

## Reproduce from local inputs (no Scopus API)

Install `pip install -r second_round/requirements.txt` from the repository root. Obtain the original dated handover ZIP with licensed `raw_data/papers_thailand.csv` and `raw_data/scimagojr 2016.csv` through `scimagojr 2025.csv` (not provided publicly). Restore the handover:

```bash
python second_round/restore_sources.py /path/to/Scientometrics_New_Thread_Handover.zip
python second_round/disciplinary_classification/h4_sensitivity.py \
  --data-dir second_round/_work/Scientometrics_New_Thread_Handover/raw_data \
  --module-dir . \
  --out second_round/_work/h4_sensitivity_results \
  --bootstrap 2000 --seed 20261129
python -m unittest discover -s second_round/disciplinary_classification -p 'test_h4_sensitivity.py' -v
```

Alternatively open `second_round/disciplinary_classification/H4_Alternative_Disciplinary_Classification.ipynb` with the repository root as the notebook working directory; it executes the same script and inspects results. Run `RECOMPUTE=False` to inspect the saved aggregate results without licensed inputs (the notebook setup still requires the original data path; for inspection only, open the CSV files directly).

The original baseline `bunching_tools.py` is unchanged and its Git blob SHA remains `a12e8cd991601c5b7eb607206672589cfa912591`. Exact input SHA256 checksums and file lengths are in `input_sha256.json`.

## Saved results and uncertainty

| Classification | A excess | B excess | A − B (pp) | Paper 95% CI for difference | Journal 95% CI for difference |
|---|---:|---:|---:|---|---|
| Original query | 24.0% | 37.2% | −13.2 | [−32.7, 9.6] | [−74.5, 82.6] |
| Exclusive broad area | 50.4% | 36.0% | +14.5 | [0.3, 30.7] | [−79.6, 188.8] |
| Best-category area | 107.6% | 19.1% | +88.4 | [65.0, 116.2] | [−37.1, 302.6] |

The results CSVs include group-specific confidence intervals and paired bootstrap intervals for the change in the difference when reclassified. **All 2,000 draws were valid** in each reported interval. In the paired paper-bootstrap for the reclassification change, the same Scopus paper contributes a shared multiplicity to every group in which it appears. In the journal bootstrap, the same sampled journal contributes to both comparison groups, resampled across all years.

**Interpretation:** The two alternatives yield different populations from the registered H4 test, and point estimates are therefore not directly comparable as effects on a fixed population. The best-category assignment is mechanically linked to the rank used for density estimation. Crucially, the journal-cluster 95% confidence intervals for all three *between-group* contrasts include zero. This does not identify H4's mechanism, reform effects, or discipline-specific researcher targeting.

`results_h4/metadata.json` records run parameters, category coverage and sample counts. Raw publication-level records and category-year SCImago ranks are not committed.
