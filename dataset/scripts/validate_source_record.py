#!/usr/bin/env python3
"""Validate the extracted canonical source-checkpoint archives."""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATASET_DIR = HERE.parent
REPO = DATASET_DIR.parent
DEFAULT_SOURCE = REPO / "input_data" / "source"
DEFAULT_MANIFEST = DATASET_DIR / "manifests" / "SOURCE_MANIFEST.csv"
DEFAULT_SPEC = DATASET_DIR / "config" / "dataset_spec.json"
IGNORED = {".gitkeep", "README.md", "SOURCE_VALIDATION_REPORT.json", "SOURCE_MANIFEST.csv",
           "SOURCE_SHA256SUMS", "SOURCE_BUILD_SUMMARY.json"}

def expected_experiment_metadata(spec: dict) -> set[str]:
    experiments = [
        template.format(scenario=scenario)
        for scenario in spec["tlm_scenarios"]
        for template in spec["tlm_experiment_templates"]
    ]
    experiments.extend(spec["k14_experiments"])
    experiments.extend(f"coupling.{scenario}" for scenario in spec["fair_scenarios"])
    return {
        f"facts/experiments/{experiment}/{name}"
        for experiment in experiments
        for name in spec["experiment_metadata_files"]
    }


def sha256(path: Path, block_size: int = 16 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(block_size):
            digest.update(block)
    return digest.hexdigest()


def validate(source_root: Path, manifest_path: Path, spec_path: Path, check_hashes: bool) -> dict:
    with manifest_path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    listed = {row["relative_path"]: row for row in rows}
    actual = {
        path.relative_to(source_root).as_posix(): path
        for path in source_root.rglob("*")
        if path.is_file() and path.name != ".gitkeep" and path.relative_to(source_root).as_posix() not in IGNORED
    }
    errors = []
    spec = json.loads(spec_path.read_text())
    expected_metadata = expected_experiment_metadata(spec)
    allowed_experiments = {Path(path).parts[2] for path in expected_metadata}
    for relative in sorted(listed):
        parts = Path(relative).parts
        if len(parts) > 2 and parts[:2] == ('facts', 'experiments') and parts[2] not in allowed_experiments:
            errors.append(f'experiment outside the paper selection: {relative}')
        if len(parts) == 2 and parts[0] == 'facts' and parts[1].startswith('onemodule_') and relative.endswith('.nc'):
            if not any(fnmatch.fnmatchcase(parts[1], pattern) for pattern in spec['facts_top_level_globs']):
                errors.append(f'gridded product outside the paper selection: {relative}')
    for relative in sorted(expected_metadata - set(listed)):
        errors.append(f"required experiment metadata absent from manifest: {relative}")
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
    report = {
        "validated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if not errors else "FAIL",
        "manifest_files": len(rows),
        "manifest_bytes": total_bytes,
        "actual_files": len(actual),
        "checksum_validation": check_hashes,
        "checksum_failures": checksum_failures,
        "size_failures": size_failures,
        "experiment_metadata_files": len(expected_metadata),
        "errors": errors
    }
    source_root.mkdir(parents=True, exist_ok=True)
    (source_root / "SOURCE_VALIDATION_REPORT.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--skip-hashes", action="store_true",
                        help="Check membership and byte sizes only (full hashes are recommended after download).")
    args = parser.parse_args()
    report = validate(args.source_root.resolve(), args.manifest.resolve(), args.spec.resolve(),
                      not args.skip_hashes)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
