#!/usr/bin/env python3
"""Regenerate current Appendix Table A1 and Figure A6 from licensed local inputs.

The original analytical programs are retained unchanged:
- disciplinary_classification/h4_sensitivity.py (Table A1)
- ../Appendix_Figure_A7_Official_Q1_Boundary.ipynb (now Figure A6)

Run from any working directory. See APPENDIX_A1_A6.md for instructions.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def format_interval(row, mode):
    return f"[{row[mode + '_lo']:.1f}, {row[mode + '_hi']:.1f}]"


def reproduce_table(data_dir, out):
    out.mkdir(parents=True, exist_ok=True)
    source = HERE / "disciplinary_classification"
    subprocess.run([
        sys.executable, str(source / "h4_sensitivity.py"),
        "--data-dir", str(data_dir), "--module-dir", str(ROOT),
        "--out", str(out), "--bootstrap", "2000", "--seed", "20261129"
    ], check=True, cwd=ROOT)

    # Validate the newly computed estimates against the archived numerical results.
    for name in ("h4_estimates.csv", "h4_contrasts.csv"):
        actual = pd.read_csv(out / name)
        expected = pd.read_csv(source / "results_h4" / name)
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False,
                                      rtol=1e-8, atol=1e-8)
    estimates = pd.read_csv(out / "h4_estimates.csv")
    contrasts = pd.read_csv(out / "h4_contrasts.csv")
    definitions = (
        ("original_subject_query", "Original Scopus query"),
        ("journal_broad_area_exclusive", "SCImago broad area"),
        ("alternative_best_category_area", "SCImago best-category area"),
    )
    rows = []
    for key, label in definitions:
        for group in ("A", "B"):
            r = estimates.loc[(estimates.classification == key) &
                              (estimates.group == group)].iloc[0]
            rows.append({
                "Classification": label, "Group": group,
                "Papers": int(r.n_papers), "Excess (%)": f"{r.excess_pct:.1f}",
                "Paper 95% CI": format_interval(r, "paper"),
                "Journal 95% CI": format_interval(r, "journal")
            })
        r = contrasts.loc[contrasts.comparison == key + "_A_minus_B"].iloc[0]
        rows.append({
            "Classification": label, "Group": "A - B", "Papers": "",
            "Excess (%)": f"{r.delta_pp:.1f}",
            "Paper 95% CI": format_interval(r, "paper"),
            "Journal 95% CI": format_interval(r, "journal")
        })
    pd.DataFrame(rows).to_csv(out / "Table_A1.csv", index=False)
    print("Table A1: regenerated and validated against saved full-precision results.")


def reproduce_figure(data_dir, out):
    out.mkdir(parents=True, exist_ok=True)
    # Execute the frozen original notebook, not a newly specified estimator.
    # Only the data/output paths and the historical figure filename change.
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg", force=True)
    notebook = ROOT / "Appendix_Figure_A7_Official_Q1_Boundary.ipynb"
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    namespace = {"__name__": "__main__"}
    for i, cell in enumerate(cells):
        if cell["cell_type"] != "code":
            continue
        code = cell["source"]
        if isinstance(code, list):
            code = "".join(code)
        if i == 1:
            # Set paths before the original configuration creates directories.
            code = code.replace("DATA_DIR = Path('.')", f"DATA_DIR = Path({str(data_dir)!r})")
            code = code.replace("OUT = Path('outputs/official_boundary_robustness')",
                                f"OUT = Path({str(out)!r})")
        exec(compile(code, f"{notebook.name}:cell_{i}", "exec"), namespace)
        if i == 1:
            assert namespace["DATA_DIR"] == data_dir
            assert namespace["RANK_DIR"] == data_dir
            assert namespace["OUT"] == out
            assert namespace["BOOTSTRAP_REPS"] == 1000
            assert namespace["RUN_JOURNAL_BOOTSTRAP"] is True
            assert namespace["SEED"] == 42

    # Checks against the current manuscript (point estimates and common sample).
    assert len(namespace["matched"]) == 174790
    assert len(namespace["common"]) == 134171
    results = pd.read_csv(out / "boundary_estimates.csv")
    for measure, expected in (
        ("Current reconstruction", 14.26957306058672),
        ("Midpoint ranks", 13.422495882913566),
        ("Official-boundary aligned", 13.650286040179052),
    ):
        r = results.loc[(results["sample"] == "common") &
                        (results.measure == measure) & (results.width == 5) &
                        (results.bootstrap == "paper")].iloc[0]
        np.testing.assert_allclose(r.excess_pct_expected, expected, rtol=1e-8, atol=1e-8)
    for extension in ("png", "pdf"):
        (out / f"Appendix_Figure_A7_official_boundary.{extension}").replace(
            out / f"Figure_A6.{extension}")
    old_caption = out / "Appendix_Figure_A7_caption.txt"
    caption = old_caption.read_text(encoding="utf-8").replace(
        "Appendix Figure A7.", "Figure A6.", 1)
    (out / "Figure_A6_caption.txt").write_text(caption, encoding="utf-8")
    old_caption.unlink()
    print("Figure A6: regenerated; common sample and all three point estimates validated.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", required=True, type=Path,
                        help="Folder with papers_thailand.csv and annual SCImago CSVs.")
    parser.add_argument("--out", required=True, type=Path,
                        help="Local output directory; do not publish record-level audits.")
    parser.add_argument("--only", choices=("A1", "A6", "both"), default="both")
    args = parser.parse_args(argv)
    data_dir, out = args.data_dir.resolve(), args.out.resolve()
    if not (data_dir / "papers_thailand.csv").is_file():
        parser.error("Missing papers_thailand.csv")
    for year in range(2016, 2026):
        paths = [data_dir / f"scimagojr {year}.csv", data_dir / f"scimago_{year}.csv"]
        if sum(p.is_file() for p in paths) != 1:
            parser.error(f"Exactly one annual SCImago CSV is required for {year}")
    if args.only in ("A1", "both"):
        reproduce_table(data_dir, out / "table_A1")
    if args.only in ("A6", "both"):
        reproduce_figure(data_dir, out / "figure_A6")


if __name__ == "__main__":
    main()
