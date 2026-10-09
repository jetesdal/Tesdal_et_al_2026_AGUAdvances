#!/usr/bin/env python3
"""Fetch and verify the two Hermans et al. (2021) EffCS/TCR source files."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DEFAULT_OUTPUT = REPO / "external_data" / "hermans2021" / "ecs_tcr"
DATASET_DOI = "https://doi.org/10.4121/12958079.v1"
DOWNLOAD_URL = "https://ndownloader.figshare.com/files/26175320"
ARCHIVE_MD5 = "a38d9bba969f7014e0e3388e8612ccd6"
ARCHIVE_BYTES = 82_827_424
MEMBERS = {
    "Data/ecs_tcr/ecs_cmip6.txt": {
        "name": "ecs_cmip6.txt",
        "bytes": 1_920,
        "sha256": "634666681e2c2cdd5af51820b9c10e147341fb68a1a8d0144b324f79cdf7ba57",
    },
    "Data/ecs_tcr/tcr_cmip6.txt": {
        "name": "tcr_cmip6.txt",
        "bytes": 1_720,
        "sha256": "43b6e0ebbb1e5666f8ef07771f8e3326b616cb2c2a86355ee7c33c174bea8abb",
    },
}


def digest(path: Path, algorithm: str) -> str:
    checksum = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def download(destination: Path) -> None:
    request = urllib.request.Request(
        DOWNLOAD_URL,
        headers={"User-Agent": "Tesdal-et-al-reproduction/1.0"},
    )
    with urllib.request.urlopen(request) as response, destination.open("wb") as output:
        shutil.copyfileobj(response, output, length=1024 * 1024)


def extract_and_verify(archive: Path, output: Path) -> dict[str, Path]:
    if archive.stat().st_size != ARCHIVE_BYTES:
        raise RuntimeError(
            f"Archive size mismatch: expected {ARCHIVE_BYTES}, got {archive.stat().st_size}"
        )
    if digest(archive, "md5") != ARCHIVE_MD5:
        raise RuntimeError("Archive MD5 mismatch")

    output.mkdir(parents=True, exist_ok=True)
    extracted: dict[str, Path] = {}
    with zipfile.ZipFile(archive) as bundle:
        for member, expected in MEMBERS.items():
            info = bundle.getinfo(member)
            if info.file_size != expected["bytes"]:
                raise RuntimeError(f"Member size mismatch: {member}")
            destination = output / str(expected["name"])
            with bundle.open(member) as source, destination.open("wb") as target:
                shutil.copyfileobj(source, target)
            if digest(destination, "sha256") != expected["sha256"]:
                raise RuntimeError(f"Member SHA-256 mismatch: {member}")
            extracted[str(expected["name"])] = destination
    return extracted


def read_whitespace_table(path: Path) -> dict[str, dict[str, float]]:
    lines = [line.split() for line in path.read_text().splitlines() if line.strip()]
    columns = lines[0]
    return {
        fields[0]: {column: float(value) for column, value in zip(columns, fields[1:])}
        for fields in lines[1:]
    }


def values_match(actual: str, expected: float) -> bool:
    if actual.strip() == "":
        return math.isnan(expected)
    value = float(actual)
    return (math.isnan(value) and math.isnan(expected)) or abs(value - expected) <= 1e-12


def validate_derived_tables(extracted: dict[str, Path]) -> dict[str, int]:
    source = read_whitespace_table(extracted["ecs_cmip6.txt"])
    tcr = read_whitespace_table(extracted["tcr_cmip6.txt"])
    for model, values in tcr.items():
        source.setdefault(model, {}).update(values)

    results: dict[str, int] = {}
    for scenario in ("ssp126", "ssp245", "ssp585"):
        table_path = REPO / "data" / "tables" / f"tlm_sterodynamics_cmip6_{scenario}.csv"
        with table_path.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        comparisons = 0
        errors: list[str] = []
        for row in rows:
            expected = source.get(row["model"])
            if expected is None:
                continue
            for column in ("F", "lambda", "ECS", "TCR", "T140"):
                if not values_match(row[column], expected.get(column, float("nan"))):
                    errors.append(f"{scenario}:{row['model']}:{column}")
                comparisons += 1
        if errors:
            raise RuntimeError("Derived Hermans value mismatch: " + ", ".join(errors))
        results[scenario] = comparisons
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        type=Path,
        help="Use an existing official Data_final.zip instead of downloading it.",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    if args.archive is not None:
        archive = args.archive.expanduser().resolve()
        extracted = extract_and_verify(archive, args.output.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix="hermans2021-") as temporary:
            archive = Path(temporary) / "Data_final.zip"
            download(archive)
            extracted = extract_and_verify(archive, args.output.resolve())

    table_checks = validate_derived_tables(extracted)
    report = {
        "status": "PASS",
        "source_doi": DATASET_DOI,
        "archive_md5": ARCHIVE_MD5,
        "output": str(args.output.resolve()),
        "files": {
            name: {
                "bytes": path.stat().st_size,
                "sha256": digest(path, "sha256"),
            }
            for name, path in sorted(extracted.items())
        },
        "derived_table_values_checked": table_checks,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
