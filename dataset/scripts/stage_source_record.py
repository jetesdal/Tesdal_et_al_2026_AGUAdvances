#!/usr/bin/env python3
"""Stage and inventory the canonical analysis-checkpoint archives.

This is a maintainer utility. Reproduction users download its output and run
build_analysis_data.py; they never need the original workspace paths supplied
to this command.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATASET_DIR = HERE.parent
REPO = DATASET_DIR.parent
DEFAULT_SPEC = DATASET_DIR / "config" / "dataset_spec.json"
DEFAULT_STAGING = DATASET_DIR / "source_staging"
DEFAULT_MANIFEST_DIR = DATASET_DIR / "manifests"


@dataclass(frozen=True)
class SourceItem:
    collection: str
    source: Path
    relative_path: Path
    role: str


def sha256(path: Path, block_size: int = 16 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(block_size):
            digest.update(block)
    return digest.hexdigest()


def iter_tree(collection: str, source_dir: Path, destination: Path, role: str):
    for source in sorted(source_dir.rglob("*")):
        if source.is_file() and not source.name.startswith(".git"):
            yield SourceItem(collection, source, destination / source.relative_to(source_dir), role)


def experiment_names(spec: dict) -> list[str]:
    names = [template.format(scenario=scenario)
             for scenario in spec["tlm_scenarios"]
             for template in spec["tlm_experiment_templates"]]
    return names + spec["k14_experiments"]


def all_experiment_names(spec: dict) -> list[str]:
    """Return every experiment represented in the FACTS source collection."""
    return experiment_names(spec) + [f"coupling.{scenario}" for scenario in spec["fair_scenarios"]]


def collect_source_items(spec: dict, facts_root: Path, work_root: Path) -> list[SourceItem]:
    items: list[SourceItem] = []

    for subset in spec["aggregate_subsets"]:
        source = work_root / subset["source"]
        items.append(SourceItem("facts", source, Path("facts") / source.name, subset["purpose"]))

    for pattern in spec["facts_top_level_globs"]:
        for source in sorted(facts_root.glob(pattern)):
            items.append(SourceItem("facts", source, Path("facts") / source.name,
                                    "original plot-ready FACTS product"))

    for experiment in experiment_names(spec):
        output_dir = facts_root / "experiments" / experiment / "output"
        selected: set[Path] = set()
        for pattern in spec["experiment_output_globs"]:
            selected.update(output_dir.glob(pattern))
        for source in sorted(selected):
            relative = source.relative_to(facts_root)
            items.append(SourceItem("facts", source, Path("facts") / relative,
                                    "FACTS TLM/K14 experiment output checkpoint"))

    metadata_roles = {
        "config.yml": "FACTS experiment configuration",
        "location.lst": "FACTS experiment location list",
        "workflows.yml": "FACTS resolved workflow"
    }
    for experiment in all_experiment_names(spec):
        experiment_dir = facts_root / "experiments" / experiment
        for name in spec["experiment_metadata_files"]:
            source = experiment_dir / name
            relative = source.relative_to(facts_root)
            items.append(SourceItem("facts", source, Path("facts") / relative,
                                    metadata_roles.get(name, "FACTS experiment metadata")))

    for scenario in spec["fair_scenarios"]:
        experiment = f"coupling.{scenario}"
        name = f"{experiment}.temperature.fair.temperature_gsat.nc"
        source = facts_root / "experiments" / experiment / "output" / name
        items.append(SourceItem("facts", source, Path("facts") / source.relative_to(facts_root),
                                "FACTS FaIR temperature samples"))

    for relative_text in spec["repository_supporting_directories"]:
        relative = Path(relative_text)
        items.extend(iter_tree("supporting", REPO / relative, Path("supporting") / relative,
                               "repository supporting checkpoint"))

    for relative_text in spec.get("repository_supporting_files", []):
        relative = Path(relative_text)
        items.append(SourceItem("supporting", REPO / relative, Path("supporting") / relative,
                                "repository supporting checkpoint"))

    for entry in spec["external_supporting_directories"]:
        source_dir = work_root / Path(entry["source"]).relative_to("work")
        destination = Path("supporting") / entry["destination"]
        items.extend(iter_tree("supporting", source_dir, destination, entry["dataset"]))

    for entry in spec["external_supporting_files"]:
        source = work_root / Path(entry["source"]).relative_to("work")
        destination = Path("supporting") / entry["destination"]
        items.append(SourceItem("supporting", source, destination, entry["dataset"]))

    reference_dir = DATASET_DIR / "reference_tables"
    items.extend(iter_tree("supporting", reference_dir, Path("supporting/reference_tables"),
                           "published table reference"))

    # The same physical file can be discovered by overlapping FACTS globs.
    by_destination: dict[Path, SourceItem] = {}
    for item in items:
        previous = by_destination.get(item.relative_path)
        if previous is not None and previous.source != item.source:
            raise RuntimeError(f"Canonical destination collision: {item.relative_path}")
        by_destination[item.relative_path] = item
    return [by_destination[path] for path in sorted(by_destination)]


def load_reused_hashes(path: Path | None) -> dict[str, tuple[int, str]]:
    if path is None or not path.is_file():
        return {}
    reused = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row.get("operation") not in (None, "", "copy"):
                continue
            try:
                size = int(row.get("source_bytes") or row["bytes"])
                checksum = row["sha256"]
            except (KeyError, TypeError, ValueError):
                continue
            for key in (row.get("source_path"), row.get("relative_path")):
                if key:
                    reused[key] = (size, checksum)
    return reused


def stage(spec_path: Path, facts_root: Path, work_root: Path, staging: Path,
          manifest_dir: Path, manifest_only: bool, reuse_manifest: Path | None) -> dict:
    spec = json.loads(spec_path.read_text())
    items = collect_source_items(spec, facts_root, work_root)
    missing = [str(item.source) for item in items if not item.source.is_file()]
    if missing:
        raise FileNotFoundError("Required publisher sources are missing:\n" + "\n".join(missing))

    reused = load_reused_hashes(reuse_manifest)
    rows = []
    for number, item in enumerate(items, 1):
        if not manifest_only:
            destination = staging / item.relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists() or destination.stat().st_size != item.source.stat().st_size:
                shutil.copy2(item.source, destination)
        known = (reused.get(str(item.source))
                 or reused.get(item.relative_path.as_posix()))
        checksum = known[1] if known and known[0] == item.source.stat().st_size else sha256(item.source)
        rows.append({
            "collection": item.collection,
            "relative_path": item.relative_path.as_posix(),
            "bytes": item.source.stat().st_size,
            "sha256": checksum,
            "role": item.role
        })
        if number % 100 == 0 or number == len(items):
            print(f"[{number}/{len(items)}] inventoried", flush=True)

    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest = manifest_dir / "SOURCE_MANIFEST.csv"
    with manifest.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (manifest_dir / "SOURCE_SHA256SUMS").open("w") as stream:
        for row in rows:
            stream.write(f"{row['sha256']}  {row['relative_path']}\n")

    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_version": spec["dataset_version"],
        "files": len(rows),
        "bytes": sum(int(row["bytes"]) for row in rows),
        "collections": {
            collection: {
                "files": sum(row["collection"] == collection for row in rows),
                "bytes": sum(int(row["bytes"]) for row in rows if row["collection"] == collection)
            }
            for collection in ("facts", "supporting")
        }
    }
    (manifest_dir / "SOURCE_BUILD_SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
    if not manifest_only:
        shutil.copy2(manifest, staging / "SOURCE_MANIFEST.csv")
        shutil.copy2(manifest_dir / "SOURCE_SHA256SUMS", staging / "SOURCE_SHA256SUMS")
        shutil.copy2(manifest_dir / "SOURCE_BUILD_SUMMARY.json", staging / "SOURCE_BUILD_SUMMARY.json")
    print(json.dumps(summary, indent=2), flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts-root", type=Path, required=True,
                        help="Maintainer-only original FACTS directory.")
    parser.add_argument("--work-root", type=Path, required=True,
                        help="Maintainer-only original work directory containing facts/ and support data.")
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--staging", type=Path, default=DEFAULT_STAGING)
    parser.add_argument("--manifest-dir", type=Path, default=DEFAULT_MANIFEST_DIR)
    parser.add_argument("--manifest-only", action="store_true",
                        help="Write inventories without copying the checkpoint payload.")
    parser.add_argument("--reuse-hashes-from", type=Path,
                        help="Reuse hashes for byte-identical copy operations from an older build manifest.")
    args = parser.parse_args()
    try:
        stage(args.spec.resolve(), args.facts_root.resolve(), args.work_root.resolve(),
              args.staging.resolve(), args.manifest_dir.resolve(), args.manifest_only,
              args.reuse_hashes_from.resolve() if args.reuse_hashes_from else None)
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
