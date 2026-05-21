# Publication Bunching at SCImago Q1/Q2 Thresholds: Evidence from Southeast Asia

This repository contains the data pipeline and analysis code for a study of **strategic publication bunching** around SCImago journal quality thresholds in Thailand, Malaysia, and Singapore (2016–2025). Using a Chetty et al. (2011)-style bunching estimator, the project tests whether researchers affiliated with Thai institutions concentrate publications in journals just above the Q1/Q2 boundary — consistent with incentive schemes that reward Q1 publications — and whether this concentration intensified after 2019.

> **Data availability:** Raw publication data are not included in this repository due to Elsevier's terms of use for Scopus data. The collection script (`scopus_datapull.py`) and full instructions for reproducing the dataset from scratch are provided below. SCImago Journal Rankings files are freely available and download instructions are included.

---

## Repository Structure

```
.
├── scopus_datapull.py          # Scopus API data collection script
└── analysis_notebook.ipynb     # Main analysis notebook (Deepnote/Jupyter)
```

Once you have collected the data (see Replication Instructions below), place the following files in the same directory before running the notebook:

```
├── papers_thailand.csv         # from scopus_datapull.py
├── papers_malaysia.csv         # from scopus_datapull.py
├── papers_singapore.csv        # from scopus_datapull.py
├── scimagojr 2015.csv          # from SCImago (see Step 3)
├── scimago_2016.csv
├── ...
└── scimago_2025.csv
```

---

## Data Sources

### Scopus publication records

Collected via `scopus_datapull.py` using the [Elsevier Scopus Search API](https://dev.elsevier.com/documentation/SCOPUSSearchAPI.wadl). The script queries all journal articles (`DOCTYPE(ar)`) by country affiliation × publication year × subject area across 26 ASJC codes, deduplicates by Scopus paper ID, and saves results incrementally with checkpoint/resume logic.

| Country | Rows (approx.) | Years covered | Subject areas |
|---------|---------------|---------------|---------------|
| Thailand | ~186,000 | 2016–2025 | 26 ASJC codes |
| Malaysia | ~274,000 | 2016–2025 | 26 ASJC codes |
| Singapore | ~176,000 | 2016–2025 | 26 ASJC codes |

Each row is one article–subject-area observation with the following fields:

| Column | Description |
|--------|-------------|
| `scopus_paper_id` | Scopus identifier (e.g. `SCOPUS_ID:85007137567`) |
| `first_author` | Name of the first-listed author |
| `affil_country` | Country of primary affiliation |
| `journal` | Journal/publication name |
| `issn` | Print ISSN (digits only) |
| `eissn` | Electronic ISSN (digits only) |
| `year` | Publication year |
| `subject_code` | 4-letter ASJC subject area code (e.g. `ECON`) |
| `subject_area` | Full subject area label |

> **Note:** The Scopus API caps results at 4,975 records per query cell (country × year × subject). Cells exceeding this limit are flagged in the script output.

### SCImago Journal Rankings

Annual journal-level rankings downloaded directly from [SCImago Journal & Country Rank](https://www.scimagojr.com/journalrank.php). Files use semicolon (`;`) delimiters. Key columns used in analysis: `Issn`, `SJR`, `SJR Best Quartile`, `Categories` (official SCImago subject categories, semicolon-separated). The 2015 file is included for lagged robustness checks.

---

## Running Variable Construction

The running variable is the **official SCImago best-category SJR percentile**: for each paper, we identify its journal's SCImago category percentile for every category the journal belongs to in the matching publication year, then take the highest (best) category percentile. The Q1/Q2 boundary falls at the **75th percentile**; Q2/Q3 at the 50th; Q3/Q4 at the 25th.

> **Pre-registration deviation:** The pre-registered running variable used within-broad-ASJC percentile (26 codes) computed on the three-country sample. Post-registration verification showed only 45.9% agreement with official SCImago quartile assignments, because the sample-based ranking used a biased subset of the global journal distribution rather than SCImago's full global ranking. The official SCImago within-category percentile (310 granular categories) produces the correct Q1/Q2 boundary at the 75th percentile and is used throughout.

---

## Analysis (`analysis_notebook.ipynb`)

The notebook is structured as follows:

1. **Data loading** — merge country-level Scopus files; load all SCImago annual files; parse official SCImago categories; build a lookup index keyed on `(issn, year, category)`.
2. **Running variable** — assign each paper its best-category SJR percentile; verify agreement with official quartile labels (should be ≥95%).
3. **Distribution diagnostics** — histograms of the running variable by country, with quartile boundaries marked.
4. **Main bunching estimates** — Chetty et al. (2011) bunching coefficient (*b*) at the Q1/Q2 cutoff for Thailand and Singapore in two periods: 2016–2019 (pre) and 2020–2025 (post). Bootstrap standard errors (*n* = 500). Main specification: 4th-order polynomial, local fitting window 60–90, exclusion region ±5 percentile points.
5. **Difference-in-changes test** — compares change in *b* from pre to post period between Thailand and Singapore.
6. **Robustness grid** — repeats estimates across polynomial orders (3–7) × fitting windows (55–95, 60–90, 65–85).
7. **Q2/Q3 placebo** — bunching check at the 50th percentile for Thailand (fitting window 35–65).
8. **Excess-paper counts** — translates the bunching coefficient into absolute and percentage excess papers at the Q1/Q2 boundary.
9. **Exploratory Malaysia analysis** — replicates main estimates for Malaysia as an additional comparator country.

### Output files generated by the notebook

| File | Contents |
|------|----------|
| `running_var_distributions.pdf` | Distribution histograms with quartile thresholds |
| `thailand_q1q2_bunching_main.pdf` | Main Thailand bunching panel (pre/post) |
| `singapore_q1q2_bunching_main.pdf` | Main Singapore bunching panel (pre/post) |
| `diff_in_changes_thailand_singapore.pdf` | Difference-in-changes coefficient plot |
| `robustness_poly_window_diff_in_changes.pdf` | Robustness grid plot |
| `additional_thailand_q2q3_bunching.pdf` | Q2/Q3 placebo panels |
| `exploratory_three_country_comparison.pdf` | Bar chart comparing all three countries |
| `robustness_poly_window_thailand_singapore.csv` | Full robustness grid results |
| `additional_thailand_q2q3_results.csv` | Thailand Q2/Q3 estimates |
| `q1q2_excess_paper_counts_thailand_singapore.csv` | Excess paper counts |
| `exploratory_malaysia_q1q2_results.csv` | Malaysia estimates |

---

## Requirements

```
python >= 3.9
pandas
numpy
matplotlib
requests
jupyter  # or run in Deepnote
```

Install dependencies:

```bash
pip install pandas numpy matplotlib requests jupyter
```

---

## Replication Instructions

### Step 1 — Obtain a Scopus API key

Access to the Scopus Search API requires an institutional subscription to Scopus and a developer API key registered at [Elsevier Developer Portal](https://dev.elsevier.com). Most research universities provide access; check with your library if you are unsure.

Once you have a key, set it as an environment variable:

```bash
export SCOPUS_API_KEY="your_key_here"
```

The script reads this via `os.environ["SCOPUS_API_KEY"]`. Do not hard-code the key or commit it to version control.

### Step 2 — Collect Scopus data

```bash
python scopus_datapull.py
```

The script iterates over all combinations of country (Thailand, Malaysia, Singapore) × year (2016–2025) × subject area (26 ASJC codes), pulling up to 4,975 articles per cell. It saves results incrementally to `papers_thailand.csv`, `papers_malaysia.csv`, and `papers_singapore.csv` in the directory specified by `BASE_DIR` in the script (default: current working directory — update this before running).

**Runtime:** Expect several hours for a full run due to API rate limits (0.3 s between requests, with automatic retry on 503/504 errors). The script resumes from partial progress automatically: if an output file already exists, completed cells are skipped.

**Quota:** The Scopus API enforces weekly request quotas. If you hit a quota limit, the script stops gracefully and prints a message; rerun after your quota resets.

### Step 3 — Download SCImago data

Go to [https://www.scimagojr.com/journalrank.php](https://www.scimagojr.com/journalrank.php), select each year from 2015 to 2025 in the year filter, and download the full CSV export (semicolon-delimited). Save files with the naming convention used in the notebook:

```
scimagojr 2015.csv
scimago_2016.csv
scimago_2017.csv
...
scimago_2025.csv
```

Place all files in the same directory as the notebook, or update the file paths in the loading cell.

### Step 4 — Run the analysis notebook

```bash
jupyter notebook analysis_notebook.ipynb
```

Or open `analysis_notebook.ipynb` in [Deepnote](https://deepnote.com). Run cells in order; all figures and result CSVs are saved to the working directory.

---

## Citation

If you use this code, please cite the associated paper (details to be added upon publication).

---

## License

Code in this repository is released under the [MIT License](LICENSE). SCImago data are provided under the [Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported License](https://creativecommons.org/licenses/by-nc-sa/3.0/). Scopus data are subject to [Elsevier's text and data mining terms](https://www.elsevier.com/legal/tdm/elsevier-tdm-terms-and-conditions); users must obtain their own API access and comply with those terms independently.
