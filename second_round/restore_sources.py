#!/usr/bin/env python3
"""Restore the independently saved second-round analysis from the handover ZIP.

Does not download data, call the Scopus API, or alter the baseline v2 code.
Inputs are local files explicitly supplied by the researcher.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from zipfile import ZipFile

HANDOVER_ROOT = "Scientometrics_New_Thread_Handover"
REQUIRED = (
    "baseline_v2_code/bunching_tools.py",
    "raw_data/papers_thailand.csv",
    "raw_data/scimagojr 2025.csv",
    "worldwide_volume_benchmark/check_worldwide_volume.py",
    "journal_exclusion_comparison/compare_exclusions.py",
    "quartile_transition_analysis/analyse_quartile_transitions.py",
)

def restore(archive: Path, destination: Path) -> Path:
    archive = archive.expanduser().resolve()
    if not archive.is_file():
        raise FileNotFoundError(f"Handover archive not found: {archive}")
    with ZipFile(archive) as z:
        names = set(z.namelist())
        missing = [f"{HANDOVER_ROOT}/{x}" for x in REQUIRED
                   if f"{HANDOVER_ROOT}/{x}" not in names]
        if missing:
            raise ValueError(f"Required handover members missing: {missing}")
        target = destination.resolve()
        target.mkdir(parents=True, exist_ok=True)
        # Extract only known relative names below the expected root.
        for member in z.infolist():
            if not member.filename.startswith(HANDOVER_ROOT + "/"):
                continue
            local = (target / member.filename).resolve()
            if not local.is_relative_to(target):
                raise ValueError(f"Unsafe archive member: {member.filename}")
            if member.is_dir():
                local.mkdir(parents=True, exist_ok=True)
                continue
            local.parent.mkdir(parents=True, exist_ok=True)
            with z.open(member) as src, local.open("wb") as out:
                import shutil
                shutil.copyfileobj(src, out)
    return target / HANDOVER_ROOT

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handover", type=Path, help="Local handover ZIP (not in public GitHub)")
    parser.add_argument("--out", type=Path, default=Path("second_round/_work"))
    parser.add_argument("--audit", type=Path, help="Optional separate SCImago disciplinary audit ZIP")
    a = parser.parse_args()
    base = restore(a.handover, a.out)
    print("Restored second-round source and saved outputs:", base)
    if a.audit:
        audit_dir = a.out / "disciplinary_audit"
        audit_dir.mkdir(parents=True, exist_ok=True)
        with ZipFile(a.audit.expanduser()) as z:
            for item in z.infolist():
                target = (audit_dir / item.filename).resolve()
                if not target.is_relative_to(audit_dir.resolve()):
                    raise ValueError(f"Unsafe audit member: {item.filename}")
            z.extractall(audit_dir)
        source_link = audit_dir / "input"
        if not source_link.exists():
            try:
                source_link.symlink_to(base.resolve(), target_is_directory=True)
            except OSError:
                print("Could not create audit/input symlink; create it manually.")
        print("Restored disciplinary audit:", audit_dir)
    print("See second_round/README.md for tests, runtime requirements and limits.")

if __name__ == "__main__":
    main()
