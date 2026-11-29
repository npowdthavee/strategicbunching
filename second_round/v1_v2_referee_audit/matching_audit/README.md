# Thailand matching audit from version 1 to version 2

Audit performed on 17 November 2026. This is a new run of the matching and point-estimate calculations, not a new bootstrap run. It reproduces the original Thai matched-row count and coefficients and the revised Thai unique matched-publication count and coefficients.

## Main result

149,402 original matched rows minus 1,948 duplicate matched rows equals 147,454 unique matched publications. Adding annual rankings for 2025 adds 27,360 unique publications, giving 174,814. Applying the revised eligibility and matching rules removes 24 publications and adds none, giving 174,790. Net change: 25,388.

The original notebook loads `range(2015, 2025)`, which ends in 2024. Its contemporaneous ISSN-year lookup cannot match any 2025 paper. The revised loader includes all requested analysis years, 2016 through 2025. This correction to year coverage is the source of the larger usable sample. No new Scopus publications were collected for this audit.

## Duplicates and rates

The Thai input has 186,115 rows but 183,419 unique publication IDs. The original code prints a unique-ID summary but subsequently matches and analyses the undeduplicated rows. There are 2,696 duplicate rows in the whole input; 1,948 were in the original matched sample. The revised code deduplicates within country before matching.

The original published rate, 80.274%, divides 149,402 matched rows by 186,115 raw rows. Using unique papers consistently, the original usable share is 147,454 / 183,419 = 80.392%; the revised share is 174,790 / 183,419 = 95.296%. For 2016–2024 alone, the rates are 147,454 / 155,488 = 94.833% and 147,430 / 155,488 = 94.818%. They are essentially unchanged over those common years.

## The 24 exclusions

These records have usable SJR scores but their matched sources lack an official Q1–Q4 label in the relevant year: seven papers in WIT Transactions on Ecology and the Environment (one in 2017 and six in 2018), one in AMIA Annual Symposium proceedings (2018), and sixteen in Materials Today: Proceedings (2023). The revised eligible pool requires an official Q1–Q4 label and a usable reconstructed percentile.

Both original and revised matching use print and electronic ISSNs. The revised Thai audit contains 19 conflicting-identifier decisions: 17 resolved to the print candidate and two to the electronic candidate by exact journal-title corroboration. These are not thousands of newly recovered matches. There are no gains beyond adding 2025 in the membership comparison. No hyphen/lowercase-x normalisation changes are required for the supplied Thai ISSNs.

## Scope and interpretation

The baseline uses the original ranking and lookup logic retained in the revised module. The recovered May notebook independently confirms the year loop, ISSN fallback and absence of deduplication. Reproduced original b values are 0.626198 pooled, −0.138119 for 2016–2019, and 0.923896 for 2020–2025. Revised values are 0.791022, 0.730522 and 0.806878, respectively.

This sample-size reconciliation does not by itself explain all changes in coefficients. In particular, adding 2025 cannot explain a change in the 2016–2019 coefficient. Ranking-universe and percentile-construction changes require a separate decomposition. The archived early reconciliation terminates at a journal-only specification with 174,496 Thai publications; that intermediate endpoint must not be confused with the final quartile-label-eligible specification with 174,790.

## Files and rerun

`sample_size_bridge.csv` contains the exact sample bridge. `unique_publication_membership.csv` gives membership flags for every unique Thai paper. The duplicate and exclusion CSVs identify affected records. `matching_by_year.csv` shows annual coverage. `input_sha256.json` identifies the audited inputs.

To rerun with Python, numpy, pandas and matplotlib installed:

    python audit_matching.py --data-root /path/to/data --out /path/to/audit_output

The data root must contain `papers_thailand.csv` and a `Scimagojr` subdirectory containing `scimagojr 2016.csv` through `scimagojr 2025.csv`. Raw Scopus and SCImago data are not bundled. The source module and recovered original notebook are included as audit snapshots. This package does not change the working analysis or GitHub repository.
