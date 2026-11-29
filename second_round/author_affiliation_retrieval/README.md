# Retrieve affiliations for authors of the existing Scopus publications

This package enriches `papers_thailand.csv` using its existing Scopus publication identifiers. It retrieves affiliations associated with each publication, rather than looking up authors' current institutions or trying to identify people from names.

The notebook is self-contained: upload **Scopus_Affiliation_Retrieval.ipynb** and **papers_thailand.csv** to Deepnote. No additional Python packages are required. An API key and the necessary access permissions are required to retrieve live data; no credentials are included here.

## Run in Deepnote

1. Upload the notebook and the input CSV to the same working folder.
2. Check `INPUT_CSV` in the configuration cell. The default is `papers_thailand.csv`.
3. Leave `SMOKE_TEST = True` for the first run. This selects up to 25 publications spread across the input list and tests STANDARD, COMPLETE and, unless disabled, FULL access.
4. Enter your key at the hidden prompt, or use a Deepnote environment variable called `SCOPUS_API_KEY`. If Elsevier has issued an institution token, put it in `SCOPUS_INST_TOKEN`; an institution token is optional and is not your university password.
5. Run the remaining cells. Inspect `access_diagnostics.json`, the displayed coverage summary and the pilot outputs.
6. Set `SMOKE_TEST = False` and rerun the retrieval cell to process **every unique publication ID in the CSV**. Keep the same output directory: cached results are reused.

Pilot CSVs are written to `scopus_affiliations_output/pilot/`. Full-run CSVs are written to `scopus_affiliations_output/`. Pilot exports never overwrite full-run exports. The shared SQLite cache and access diagnostics are in the parent output folder.

The existing Thai CSV contains 183,419 unique publications, including those that did not match SCImago. This code retrieves metadata for the full input list; restrict the input beforehand if you want only the final analytical sample. It deduplicates by publication ID, not author name. Use the exported `scopus_paper_id` or `eid` to join the results to your analysis. Never join on first-author names.

## What it tries to retrieve

- **STANDARD search:** publication-level institution names and countries, subject to what your access actually returns.
- **COMPLETE search:** the author list, author IDs and author–affiliation identifiers, where available. Author-affiliation links are joined to the paper's affiliation records by affiliation ID.
- **FULL abstract retrieval:** additional author-group affiliations and correspondence information. This is a separate access permission and quota. It uses the article record, not an author's present-day profile. The parser includes secondary affiliations from author groups where supplied.

`ABSTRACT_MODE` controls the last step:

| Value | Behaviour |
|---|---|
| `"incomplete"` (default) | After the search pass, attempt FULL for records whose author metadata are missing, truncated or unverified. |
| `"all"` | Attempt FULL for every publication. Use this if you also want to seek corresponding-author information throughout the sample. It may require many quota-renewal periods. |
| `"none"` | Use search responses only. Skip FULL access tests and requests. |

If COMPLETE is denied but STANDARD works, the program can still retain publication-level country information. **That is not the same as obtaining affiliations for all authors.** The outputs explicitly show which level was retrieved. If FULL is available, the later pass attempts to fill missing author information. The program cannot bypass access restrictions or reconstruct metadata that Scopus does not return.

## Outputs

| File | Contents |
|---|---|
| `paper_affiliations.csv` | One row per selected input paper, with countries, completeness flags, cautious collaboration classification, and first-/corresponding-author indicators where identifiable. |
| `paper_affiliation_details.csv` | One row per paper–institution record, including institutions that could not be linked to a particular author. |
| `authors.csv` | One row per identifiable paper–author, with author ID, name, sequence if returned, countries and link-completeness flags. Anonymous/ambiguous entries are flagged; they are not guessed from names. |
| `author_affiliations.csv` | One row per retrieved paper–author–affiliation link. Multiple affiliations are retained. This is the main file for your request. |
| `correspondence.csv` | Correspondence names, institutions and countries explicitly returned in FULL records. Corresponding authors are not inferred from author order. |
| `papers_needing_review.csv` | Papers with absent, incomplete, conflicting or otherwise unverified metadata. |
| `coverage_summary.json` | Coverage counts and whether requests finished or were interrupted. Finishing the request loop does not mean every author was returned. |
| `api_access_log.csv` | Request outcomes, error codes and available quota information; no credentials. This can document the actual access restrictions for the referee response. |
| `access_diagnostics.json` | Results of the initial access probes. Stored in the main output folder. |
| `retrieval_cache.sqlite` | Resume cache, retained author/affiliation payloads and request log. Keep this file and the output folder for resuming. |
| `run_manifest.json` | Input-file hash, software version and settings, without API credentials. |

On quota exhaustion or interruption, successful records stay in the cache and the program exports what it has retrieved. Rerun after access is restored or the quota renews. Do not delete the cache. If interrupting from the notebook, interrupt the kernel rather than forcibly terminating the whole machine; if the process is killed, rerunning rebuilds the exports from committed cached records.

`RETRY_MISSING = True` retries IDs previously returned as not found. Successful cached records are not automatically refreshed. Access-denied responses are not treated as successful empty metadata. Each rerun retests access, allowing an institution token or changed entitlement to unlock a previously unavailable view.

## Interpretation and missing data

The old `affil_country` column is a retrieval-country label. It is **not** used to classify collaboration or to assign countries to authors. Requests use only existing publication IDs, without a Thai-country filter, so they do not deliberately limit the response to Thai affiliations.

`affiliation_pattern_reported` describes the countries actually returned. `Thailand_only_in_returned_metadata` is not proof that all affiliations were supplied. The separate `collaboration_class_conservative` field is:

- `international_affiliations_observed` when Thai and non-Thai affiliations are observed. This can remain identifiable even if other metadata are missing.
- `thai_only_complete_returned_metadata` only when the reported author count matches the identifiable author list, all author-affiliation links resolve to countries, all affiliation countries are present, and no parsing/completeness conflict is detected.
- `unknown` otherwise.

These are checks on returned metadata, not a guarantee that Scopus contains every real-world affiliation. In STANDARD-only mode, Thai-only records remain `unknown` under the conservative classification because author coverage cannot be verified. Do not replace unknowns with domestic-only.

A single author with both Thai and overseas affiliations produces a multinational affiliation record but does not by itself establish international **coauthorship**. The separate indicator `distinct_Thai_and_foreign_affiliated_coauthors_observed` checks whether different returned authors provide the Thai and foreign affiliations. A False value can also reflect incomplete metadata; inspect the completeness flags before interpreting it.

First authors are identified only through an explicit sequence of 1 or a unique exact match to Scopus's first-author/creator name. If neither works, the first-author indicator stays blank. Corresponding-author country is based only on explicitly returned correspondence metadata. Blank means unknown, not False. The default incomplete-only FULL pass does not seek correspondence for every otherwise-complete paper; use `ABSTRACT_MODE = "all"` for that purpose. First-author position does not identify all co-first authors or establish who selected the journal.

Affiliations are from the currently retrievable record of the historical publication. Scopus may have updated metadata since the original collection. Records that no longer show Thailand, missing IDs, identifier changes, author-count discrepancies and unlinked affiliations are retained as review cases rather than silently reassigned.

## Requests and quota

Searches use batches of at most 25 known EIDs and handle pagination within each batch. This avoids national-query offset limits. The full Thai input needs roughly 7,337 search requests at a batch size of 25, plus access probes and retries. FULL requests are individual requests and can be much more numerous. Actual entitlements, quotas and returned fields vary by account.

Credentials are sent only as HTTPS headers to Elsevier's API. They are not placed in URLs, printed or written to the cache or notebooks. Do not paste a key into a notebook code cell. If Deepnote runs outside your institution's recognised network, a VPN on your own laptop does not automatically change the cloud server's access; an Elsevier-issued institution token or an institutional execution environment may be needed.

## Command-line alternative

Use Python 3.10 or newer:

```bash
python scopus_affiliations.py --input papers_thailand.csv
```

That runs a pilot and prompts invisibly for the key unless `SCOPUS_API_KEY` is set. For all publications:

```bash
python scopus_affiliations.py --input papers_thailand.csv --all
```

To seek FULL records and correspondence for every paper:

```bash
python scopus_affiliations.py --input papers_thailand.csv --all --abstract-mode all
```

To export from the existing cache without making new requests, use the notebook's final optional export cell.

## Validation and sources

The included offline tests exercise multi-affiliation links, singleton/list JSON structures, missing and truncated author lists, dual-affiliated authors, correspondence, safe identifier matching, partial pagination, quota handling, access-denied logging, cache persistence and full-workflow resuming. They do not establish live access with your key. No live authenticated retrieval has been performed here.

```bash
python -m unittest discover -s . -v
```

Official documentation checked on 18 November 2026:

- [Scopus Search fields and views](https://dev.elsevier.com/sc_search_views.html)
- [Scopus Search API specification](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl)
- [Abstract Retrieval API specification](https://dev.elsevier.com/documentation/AbstractRetrievalAPI.wadl)
- [Abstract Retrieval views](https://dev.elsevier.com/sc_abstract_retrieval_views.html)
- [API authentication](https://dev.elsevier.com/tecdoc_api_authentication.html)

The author-group and affiliation-reference structures were also checked against the current [pybliometrics Scopus parsers](https://github.com/pybliometrics-dev/pybliometrics/tree/master/pybliometrics/scopus). This package uses its own standard-library implementation and does not require pybliometrics.
