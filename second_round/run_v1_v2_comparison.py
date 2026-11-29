"""Run the already audited Thai reference comparison using bundled raw inputs."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
required = [
    root / "comparison_tools" / "coefficient_audit.py",
    root / "baseline_v2_code" / "bunching_tools.py",
    root / "raw_data" / "papers_thailand.csv",
    *[root / "raw_data" / f"scimagojr {year}.csv" for year in range(2016, 2026)],
]
missing = [str(path) for path in required if not path.is_file()]
if missing:
    raise SystemExit("Missing packaged inputs:\n" + "\n".join(missing))

command = [
    sys.executable, str(required[0]),
    "--data-root", str(root / "raw_data"),
    "--rank-dir", str(root / "raw_data"),
    "--module", str(required[1]),
    "--out", str(root / "new_comparison_runs" / "thailand_reference"),
]
raise SystemExit(subprocess.call(command))
