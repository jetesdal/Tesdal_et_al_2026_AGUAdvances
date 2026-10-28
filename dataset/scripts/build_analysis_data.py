#!/usr/bin/env python3
"""Materialize the analysis-ready tree from the canonical source checkpoints.

The published archives contain original, full-resolution checkpoint files. This
script performs the documented scenario/workflow selections and creates the
smaller local tree consumed by the manuscript notebooks. The output is a build
artifact and is never uploaded as a second dataset.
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
DEFAULT_SOURCE = REPO / "input_data" / "source"
DEFAULT_OUTPUT = REPO / "input_data" / "derived"


@dataclass(frozen=True)
class Item:
    source: Path
    source_relative: Path
    destination: Path
    operation: str
    role: str


def sha256(path: Path, block_size: int = 16 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(block_size):
            digest.update(block)
    return digest.hexdigest()


def copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size == source.stat().st_size:
        return
    shutil.copy2(source, destination)


def iter_tree(source_dir: Path, source_prefix: Path, destination_dir: Path, role: str):
    for source in sorted(source_dir.rglob("*")):
        if source.is_file() and not source.name.startswith(".git"):
            relative = source.relative_to(source_dir)
            yield Item(source, source_prefix / relative, destination_dir / relative, "copy", role)


def experiment_names(spec: dict) -> list[str]:
    names = [
        template.format(scenario=scenario)
        for scenario in spec["tlm_scenarios"]
        for template in spec["tlm_experiment_templates"]
    ]
    return names + spec["k14_experiments"]


def all_experiment_names(spec: dict) -> list[str]:
    """Return every experiment represented in the FACTS source collection."""
    return experiment_names(spec) + [f"coupling.{scenario}" for scenario in spec["fair_scenarios"]]


def collect_items(spec: dict, source_root: Path, output: Path) -> tuple[list[Item], dict[Path, dict]]:
    facts_source = source_root / "facts"
    support_source = source_root / "supporting"
    items: list[Item] = []
    subset_specs: dict[Path, dict] = {}

    for subset in spec["aggregate_subsets"]:
        source_name = Path(subset["source"]).name
        source_relative = Path("facts") / source_name
        destination = output / subset["destination"]
        items.append(Item(facts_source / source_name, source_relative, destination, "subset", subset["purpose"]))
        subset_specs[destination] = subset

    seen: set[Path] = set()
    for pattern in spec["facts_top_level_globs"]:
        for source in sorted(facts_source.glob(pattern)):
            if source in seen:
                continue
            seen.add(source)
            relative = source.relative_to(facts_source)
            items.append(Item(source, Path("facts") / relative, output / "facts" / relative,
                              "copy", "plot-ready FACTS product"))

    for experiment in experiment_names(spec):
        output_dir = facts_source / "experiments" / experiment / "output"
        selected: set[Path] = set()
        for pattern in spec["experiment_output_globs"]:
            selected.update(output_dir.glob(pattern))
        for source in sorted(selected):
            relative = source.relative_to(facts_source)
            items.append(Item(source, Path("facts") / relative, output / "facts" / relative,
                              "copy", "FACTS TLM/K14 experiment checkpoint"))

    metadata_roles = {
        "config.yml": "FACTS experiment configuration",
        "location.lst": "FACTS experiment location list",
        "workflows.yml": "FACTS resolved workflow"
    }
    for experiment in all_experiment_names(spec):
        for name in spec["experiment_metadata_files"]:
            relative = Path("experiments") / experiment / name
            items.append(Item(facts_source / relative, Path("facts") / relative,
                              output / "facts" / relative, "copy",
                              metadata_roles.get(name, "FACTS experiment metadata")))

    for scenario in spec["fair_scenarios"]:
        experiment = f"coupling.{scenario}"
        name = f"{experiment}.temperature.fair.temperature_gsat.nc"
        relative = Path("experiments") / experiment / "output" / name
        items.append(Item(facts_source / relative, Path("facts") / relative,
                          output / "facts" / relative, "copy", "FACTS FaIR temperature samples"))

    for relative_text in spec["repository_supporting_directories"]:
        relative = Path(relative_text)
        items.extend(iter_tree(support_source / relative, Path("supporting") / relative,
                               output / relative, "supporting checkpoint"))

    for relative_text in spec.get("repository_supporting_files", []):
        relative = Path(relative_text)
        items.append(Item(support_source / relative, Path("supporting") / relative,
                          output / relative, "copy", "repository supporting checkpoint"))

    for entry in spec["external_supporting_directories"]:
        relative = Path(entry["destination"])
        items.extend(iter_tree(support_source / relative, Path("supporting") / relative,
                               output / relative, entry["dataset"]))

    for entry in spec["external_supporting_files"]:
        relative = Path(entry["destination"])
        items.append(Item(support_source / relative, Path("supporting") / relative,
                          output / relative, "copy", entry["dataset"]))

    reference = Path("reference_tables")
    items.extend(iter_tree(support_source / reference, Path("supporting") / reference,
                           output / reference, "published table reference"))

    # Compatibility view used by the historical notebooks. These are aliases of
    # files already present under cmip6/data, not additional source data.
    for kind in ("gsat", "gmtsl"):
        source_dir = support_source / "cmip6" / "data" / "annual" / kind
        for source in sorted(source_dir.glob("*.nc")):
            source_relative = Path("supporting/cmip6/data/annual") / kind / source.name
            destination = output / "data" / "cmip" / "slevel" / source.name
            items.append(Item(source, source_relative, destination, "copy", "portable legacy-layout alias"))

    return items, subset_specs


def check_source_manifest(source_root: Path, manifest_path: Path, items: list[Item], verify_hashes: bool) -> None:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing canonical source manifest: {manifest_path}")
    with manifest_path.open(newline="") as stream:
        manifest = {row["relative_path"]: row for row in csv.DictReader(stream)}

    errors: list[str] = []
    checked: set[str] = set()
    for item in items:
        key = item.source_relative.as_posix()
        if key in checked:
            continue
        checked.add(key)
        row = manifest.get(key)
        if row is None:
            errors.append(f"not listed in source manifest: {key}")
            continue
        if not item.source.is_file():
            errors.append(f"missing source file: {key}")
            continue
        if item.source.stat().st_size != int(row["bytes"]):
            errors.append(f"source size mismatch: {key}")
        elif verify_hashes and sha256(item.source) != row["sha256"]:
            errors.append(f"source checksum mismatch: {key}")
    if errors:
        raise RuntimeError("Canonical source validation failed:\n" + "\n".join(errors))


def subset_aggregate(source: Path, destination: Path, subset: dict) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        return

    import dask
    import xarray as xr
    temporary = destination.with_suffix(destination.suffix + ".partial")
    if temporary.exists():
        temporary.unlink()

    with xr.open_dataset(source, chunks={"scenario": 1, "workflow": 1, "samples": 250}) as dataset:
        selected = dataset.sel(scenario=subset["scenario"], workflow=subset["workflow"])
        selected.attrs.update({
            "reproduction_subset": "Tesdal et al. (2026) manuscript-required scenario/workflow combinations",
            "source_filename": source.name,
            "subset_scenarios": ",".join(subset["scenario"]),
            "subset_workflows": ",".join(subset["workflow"]),
            "samples_preserved": "all",
            "years_preserved": "all",
            "locations_preserved": "all"
        })
        encoding = {}
        for name, variable in selected.data_vars.items():
            if variable.dtype.kind in "fiu" and variable.ndim:
                limits = (1, 1, 250, 5, 344)
                chunks = tuple(min(size, limits[index] if index < len(limits) else size)
                               for index, size in enumerate(variable.shape))
                encoding[name] = {"zlib": True, "complevel": 4, "shuffle": True, "chunksizes": chunks}
        with dask.config.set(scheduler="single-threaded"):
            selected.to_netcdf(temporary, engine="netcdf4", format="NETCDF4", encoding=encoding)
    temporary.replace(destination)


def build(spec_path: Path, source_root: Path, output: Path, manifest_path: Path,
          verify_source_hashes: bool, dry_run: bool) -> dict:
    spec = json.loads(spec_path.read_text())
    items, subset_specs = collect_items(spec, source_root, output)
    missing = sorted({item.source_relative.as_posix() for item in items if not item.source.is_file()})
    if missing:
        raise FileNotFoundError("Required canonical source files are missing:\n" + "\n".join(missing))

    destinations: dict[Path, list[Path]] = {}
    for item in items:
        destinations.setdefault(item.destination, []).append(item.source)
    collisions = {dst: sources for dst, sources in destinations.items() if len(set(sources)) > 1}
    if collisions:
        raise RuntimeError(f"Destination collisions: {collisions!r}")

    check_source_manifest(source_root, manifest_path, items, verify_source_hashes)
    selected_source_files = len({item.source_relative for item in items})
    preflight = {
        "status": "PASS",
        "selected_source_files": selected_source_files,
        "derived_files_planned": len(items),
        "source_root": str(source_root),
        "output": str(output)
    }
    print(json.dumps(preflight, indent=2), flush=True)
    if dry_run:
        return preflight

    output.mkdir(parents=True, exist_ok=True)
    for number, item in enumerate(items, 1):
        if item.operation == "subset":
            print(f"[{number}/{len(items)}] subset {item.source.name}", flush=True)
            subset_aggregate(item.source, item.destination, subset_specs[item.destination])
        else:
            if number % 100 == 0:
                print(f"[{number}/{len(items)}] copy progress", flush=True)
            copy_file(item.source, item.destination)

    info = {
        "title": spec["title"],
        "dataset_version": spec["dataset_version"],
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source": "canonical analysis-checkpoint archives",
        "status": "local derived build product; do not publish as a second dataset"
    }
    (output / "COLLECTION_INFO.json").write_text(json.dumps(info, indent=2) + "\n")

    by_destination = {item.destination: item for item in items}
    rows = []
    for path in sorted([*by_destination, output / "COLLECTION_INFO.json"]):
        item = by_destination.get(path)
        rows.append({
            "relative_path": path.relative_to(output).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
            "operation": item.operation if item else "generated",
            "role": item.role if item else "collection metadata",
            "source_relative_path": item.source_relative.as_posix() if item else "dataset/config/dataset_spec.json",
            "source_bytes": item.source.stat().st_size if item else ""
        })

    with (output / "MANIFEST.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (output / "SHA256SUMS").open("w") as stream:
        for row in rows:
            stream.write(f"{row['sha256']}  {row['relative_path']}\n")

    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_version": spec["dataset_version"],
        "files": len(rows),
        "bytes": sum(int(row["bytes"]) for row in rows),
        "source_files_used": selected_source_files
    }
    (output / "BUILD_SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--source-manifest", type=Path, default=DATASET_DIR / "manifests" / "SOURCE_MANIFEST.csv")
    parser.add_argument("--verify-source-hashes", action="store_true",
                        help="Rehash all source files before building (recommended once after download).")
    parser.add_argument("--dry-run", action="store_true", help="Check membership and paths without writing outputs.")
    args = parser.parse_args()
    try:
        build(args.spec.resolve(), args.source_root.resolve(), args.output.resolve(),
              args.source_manifest.resolve(), args.verify_source_hashes, args.dry_run)
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
