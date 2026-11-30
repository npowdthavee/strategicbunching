import requests
import pandas as pd
import time
import os
import csv

API_KEY = "API KEY HERE"

HEADERS = {
    "X-ELS-APIKey": API_KEY,
    "Accept": "application/json",
}

COUNTRIES = ["Thailand", "Malaysia", "Singapore"]
START_YEAR = 2016
END_YEAR = 2025

SUBJECT_AREAS = {
    "AGRI": "Agricultural and Biological Sciences",
    "ARTS": "Arts and Humanities",
    "BIOC": "Biochemistry, Genetics and Molecular Biology",
    "BUSI": "Business, Management and Accounting",
    "CHEM": "Chemistry",
    "CENG": "Chemical Engineering",
    "COMP": "Computer Science",
    "DECI": "Decision Sciences",
    "DENT": "Dentistry",
    "EART": "Earth and Planetary Sciences",
    "ECON": "Economics, Econometrics and Finance",
    "ENER": "Energy",
    "ENGI": "Engineering",
    "ENVI": "Environmental Science",
    "IMMU": "Immunology and Microbiology",
    "MATE": "Materials Science",
    "MATH": "Mathematics",
    "MEDI": "Medicine",
    "NEUR": "Neuroscience",
    "NURS": "Nursing",
    "PHAR": "Pharmacology, Toxicology and Pharmaceutics",
    "PHYS": "Physics and Astronomy",
    "PSYC": "Psychology",
    "SOCI": "Social Sciences",
    "VETE": "Veterinary",
    "MULT": "Multidisciplinary",
}

COLUMNS = ["scopus_paper_id", "first_author", "affil_country",
           "journal", "issn", "eissn", "year", "subject_code", "subject_area"]

# Select a local output directory; never commit downloaded publication data.
BASE_DIR = os.environ.get("SCOPUS_OUTPUT_DIR", os.path.join(os.getcwd(), "raw_data"))
os.makedirs(BASE_DIR, exist_ok=True)

def get_output_file(country):
    return os.path.join(BASE_DIR, f"papers_{country.lower()}.csv")

def search_scopus(country, year, subject_code):
    base_url = "https://api.elsevier.com/content/search/scopus"
    query = f"AFFILCOUNTRY({country}) AND PUBYEAR IS {year} AND DOCTYPE(ar) AND SUBJAREA({subject_code})"
    results = []
    start = 0
    count = 25
    total = 0
    while True:
        params = {"query": query, "count": count, "start": start}
        # Retry up to 3 times on server errors
        for attempt in range(3):
            try:
                resp = requests.get(base_url, headers=HEADERS, params=params, timeout=60)
                if resp.status_code in [503, 504]:
                    print(f"  SERVER ERROR {resp.status_code} — retrying in 10s (attempt {attempt+1}/3)...")
                    time.sleep(10)
                    continue
                break
            except Exception as e:
                print(f"  REQUEST ERROR: {e} — retrying in 10s (attempt {attempt+1}/3)...")
                time.sleep(10)
        else:
            print(f"  Failed after 3 attempts — skipping page")
            return results, total
        if resp.status_code == 429:
            print(f"  QUOTA EXCEEDED — stopping.")
            return None, 0
        if resp.status_code != 200:
            print(f"  ERROR {resp.status_code}: {resp.text[:200]}")
            return results, total
        data = resp.json()
        sr = data.get("search-results", {})
        entries = sr.get("entry", [])
        total = int(sr.get("opensearch:totalResults", 0))
        if not entries or "error" in entries[0]:
            break
        results.extend(entries)
        start += count
        if start >= total or start >= 4975:
            if total > 4975:
                print(f"  WARNING: {country} {year} {subject_code} has {total:,} — capped at 4,975")
            break
        time.sleep(0.3)
    return results, total

def parse_papers(papers, country, subject_code, subject_name):
    rows = []
    for paper in papers:
        pub_date = paper.get("prism:coverDate", "")
        year = int(pub_date[:4]) if pub_date and len(pub_date) >= 4 else None
        rows.append({
            "scopus_paper_id": paper.get("dc:identifier", ""),
            "first_author":    paper.get("dc:creator", ""),
            "affil_country":   country,
            "journal":         paper.get("prism:publicationName", ""),
            "issn":            paper.get("prism:issn", "").replace("-", "").strip(),
            "eissn":           paper.get("prism:eIssn", "").replace("-", "").strip(),
            "year":            year,
            "subject_code":    subject_code,
            "subject_area":    subject_name,
        })
    return rows

def load_progress(output_file):
    if os.path.exists(output_file) and os.path.getsize(output_file) > 50:
        df = pd.read_csv(output_file)
        seen = set(df["scopus_paper_id"].tolist())
        df_with_papers = df[df["scopus_paper_id"].str.strip() != ""]
        done = set(zip(df_with_papers["affil_country"],
                       df_with_papers["year"].astype(str),
                       df_with_papers["subject_code"]))
        print(f"  Resuming from {len(df):,} existing rows ({len(done):,} cells done).")
        return seen, done, False
    else:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            csv.DictWriter(f, fieldnames=COLUMNS).writeheader()
        print(f"  Created new file: {output_file}")
        return set(), set(), True

quota_exceeded = False

for country in COUNTRIES:
    if quota_exceeded:
        break

    output_file = get_output_file(country)
    print(f"\n{'='*50}\nFetching: {country}")
    seen_paper_ids, done_cys, _ = load_progress(output_file)

    # Check if country is fully complete (all year x subject combos done)
    expected_cells = len(range(START_YEAR, END_YEAR + 1)) * len(SUBJECT_AREAS)
    if len(done_cys) >= expected_cells:
        print(f"  {country} fully complete ({len(done_cys)} cells) — skipping.")
        continue

    for year in range(START_YEAR, END_YEAR + 1):
        if quota_exceeded:
            break
        year_total = 0

        for code, name in SUBJECT_AREAS.items():
            if (country, str(year), code) in done_cys:
                continue

            papers, total = search_scopus(country, year, code)
            if papers is None:
                quota_exceeded = True
                break

            new_papers = [p for p in papers if p.get("dc:identifier", "") not in seen_paper_ids]
            for p in new_papers:
                seen_paper_ids.add(p.get("dc:identifier", ""))

            rows = parse_papers(new_papers, country, code, name)

            if rows:
                with open(output_file, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=COLUMNS)
                    for row in rows:
                        writer.writerow(row)

            year_total += len(new_papers)
            print(f"    {country} {year} {code}: {len(new_papers):,} papers — saved.")
            time.sleep(0.3)

        if not quota_exceeded:
            print(f"  {country} {year}: {year_total:,} unique papers total.")

if quota_exceeded:
    print(f"\nQuota exceeded — progress saved. Rerun to continue.")
else:
    print(f"\nAll done!")
    for country in COUNTRIES:
        f = get_output_file(country)
        if os.path.exists(f):
            n = sum(1 for _ in open(f)) - 1
            print(f"  {country}: {n:,} rows -> {f}")
