#!/usr/bin/env python3
"""Verify that imported second-round source files match the archived handover bytes."""
from pathlib import Path
import hashlib
import json
import sys

REPO = Path(__file__).resolve().parents[1]
MANIFEST = Path(__file__).with_name("source_hashes.json")

def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def main() -> int:
    spec = json.loads(MANIFEST.read_text(encoding="utf-8"))["sources"]
    errors = []
    for rel, info in sorted(spec.items()):
        path = REPO / rel
        if not path.is_file():
            errors.append(f"MISSING: {rel}")
            continue
        data = path.read_bytes()
        if len(data) != info["size_bytes"]:
            errors.append(f"SIZE: {rel}: {len(data)} != {info['size_bytes']}")
        got = git_blob_sha1(data)
        if got != info["git_blob_sha1"]:
            errors.append(f"HASH: {rel}: {got} != {info['git_blob_sha1']}")
    print(f"Validated {len(spec) - len(errors)} of {len(spec)} imported files")
    for msg in errors:
        print(msg, file=sys.stderr)
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
