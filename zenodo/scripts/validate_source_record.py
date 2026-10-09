#!/usr/bin/env python3
"""Validate an extracted canonical Zenodo source-checkpoint record."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
ZENODO_DIR = HERE.parent
REPO = ZENODO_DIR.parent
DEFAULT_SOURCE = REPO / "zenodo_data" / "source"
DEFAULT_MANIFEST = ZENODO_DIR / "manifests" / "SOURCE_MANIFEST.csv"
IGNORED = {".gitkeep", "README.md", "SOURCE_VALIDATION_REPORT.json", "SOURCE_MANIFEST.csv",
           "SOURCE_SHA256SUMS", "SOURCE_BUILD_SUMMARY.json"}
LIMIT = 50_000_000_000


def sha256(path: Path, block_size: int = 16 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(block_size):
            digest.update(block)
    return digest.hexdigest()


def validate(source_root: Path, manifest_path: Path, check_hashes: bool) -> dict:
    with manifest_path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    listed = {row["relative_path"]: row for row in rows}
    actual = {
        path.relative_to(source_root).as_posix(): path
        for path in source_root.rglob("*")
        if path.is_file() and path.name != ".gitkeep" and path.relative_to(source_root).as_posix() not in IGNORED
    }
    errors = []
    for relative in sorted(set(listed) - set(actual)):
        errors.append(f"listed but missing: {relative}")
    for relative in sorted(set(actual) - set(listed)):
        errors.append(f"unlisted file: {relative}")

    size_failures = 0
    checksum_failures = 0
    for relative, row in listed.items():
        path = actual.get(relative)
        if path is None:
            continue
        if path.stat().st_size != int(row["bytes"]):
            errors.append(f"size mismatch: {relative}")
            size_failures += 1
        elif check_hashes and sha256(path) != row["sha256"]:
            errors.append(f"checksum mismatch: {relative}")
            checksum_failures += 1

    total_bytes = sum(int(row["bytes"]) for row in rows)
    if total_bytes >= LIMIT:
        errors.append(f"source record is {total_bytes} bytes and exceeds the default Zenodo quota")
    report = {
        "validated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if not errors else "FAIL",
        "manifest_files": len(rows),
        "manifest_bytes": total_bytes,
        "actual_files": len(actual),
        "checksum_validation": check_hashes,
        "checksum_failures": checksum_failures,
        "size_failures": size_failures,
        "zenodo_default_limit_bytes": LIMIT,
        "errors": errors
    }
    source_root.mkdir(parents=True, exist_ok=True)
    (source_root / "SOURCE_VALIDATION_REPORT.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--skip-hashes", action="store_true",
                        help="Check membership and byte sizes only (full hashes are recommended after download).")
    args = parser.parse_args()
    report = validate(args.source_root.resolve(), args.manifest.resolve(), not args.skip_hashes)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
