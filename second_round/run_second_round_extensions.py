#!/usr/bin/env python3
"""Run the second-round Thai journal analyses without a private handover ZIP.

Uses the original analytical scripts in a local staging directory. Requires
licensed original Thai publication CSV and annual SCImago 2016-2025 CSVs.
The staging directory includes sensitive derived audits; never commit it.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FOLDERS = ("quartile_transition_analysis", "quartile_transition_official_labels",
           "journal_exclusion_comparison", "worldwide_volume_benchmark")


def run(argv, cwd):
    print("Running:", " ".join(map(str, argv)), flush=True)
    subprocess.run([sys.executable, *map(str, argv)], cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True,
                        help="New local directory outside this repository.")
    args = parser.parse_args()
    data, out = args.data_dir.resolve(), args.out.resolve()
    if ROOT == out or ROOT in out.parents:
        parser.error("Keep derived data outside the repository.")
    if out.exists():
        parser.error("Use a new output directory to prevent stale results.")
    files = {"papers_thailand.csv": data / "papers_thailand.csv"}
    for y in range(2016, 2026):
        candidates = [data / f"scimagojr {y}.csv", data / f"scimago_{y}.csv"]
        present = [p for p in candidates if p.is_file()]
        if len(present) != 1:
            parser.error(f"Exactly one original SCImago CSV required for {y}")
        files[f"scimagojr {y}.csv"] = present[0]
    if not files["papers_thailand.csv"].is_file():
        parser.error("Missing original papers_thailand.csv")
    out.mkdir(parents=True)
    raw = out / "raw_data"
    raw.mkdir()
    for name, source in files.items():
        target = raw / name
        try:
            target.symlink_to(source)
        except OSError:
            shutil.copy2(source, target)
    baseline = out / "baseline_v2_code"
    baseline.mkdir()
    shutil.copy2(ROOT / "bunching_tools.py", baseline)
    for folder in FOLDERS:
        dst = out / folder
        dst.mkdir()
        for path in (HERE / folder).glob("*.py"):
            shutil.copy2(path, dst)
    # The original exclusion program reads this one reference row from the
    # historical results archive to check its focal-five point estimate.
    # Preserve the original CSV row and archive member name, not the full ZIP.
    reference = HERE / "comparison_results" / "baseline_focal_five_reference.csv"
    with ZipFile(out / "saved_v2_results.zip", "w", compression=ZIP_DEFLATED) as z:
        z.write(reference, "composition/journal_exclusions.csv")
    run([out / "quartile_transition_analysis/analyse_quartile_transitions.py",
         "--bundle", out, "--rebuild-panel"], out)
    run([out / "quartile_transition_analysis/compare_periods.py"], out)
    run([out / "quartile_transition_official_labels/analyse_quartile_transitions.py",
         "--bundle", out, "--rebuild-panel"], out)
    run([out / "journal_exclusion_comparison/compare_exclusions.py",
         "--bundle", out, "--bootstrap", 2000, "--comparison-sets", 2000,
         "--seed", 20261119], out)
    run([out / "worldwide_volume_benchmark/check_worldwide_volume.py",
         "--bundle", out, "--bootstrap", 2000, "--seed", 20261118], out)
    run([HERE / "registered_fit_sensitivity.py", "--panel",
         out / "quartile_transition_analysis/results/journal_year_panel.csv.gz",
         "--rank-dir", raw, "--out", out / "registered_fit_sensitivity.csv"], out)
    print("Analyses finished. Keep staging files local; compare aggregates with archived results.")


if __name__ == "__main__":
    main()
