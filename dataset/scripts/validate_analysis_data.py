#!/usr/bin/env python3
"""Validate locally derived analysis data and the figure/table input contract."""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path



HERE = Path(__file__).resolve().parent
DATASET_DIR = HERE.parent
REPO = DATASET_DIR.parent
DEFAULT_DATA = REPO / "input_data" / "derived"
DEFAULT_SPEC = DATASET_DIR / "config" / "dataset_spec.json"
GENERATED_METADATA = {"MANIFEST.csv", "SHA256SUMS", "BUILD_SUMMARY.json",
                      "VALIDATION_REPORT.json", "RESULT_COVERAGE_REPORT.csv"}


def expected_experiment_metadata() -> set[str]:
    spec = json.loads(DEFAULT_SPEC.read_text())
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


def matches(data_root: Path, pattern: str) -> list[Path]:
    return sorted(path for path in data_root.glob(pattern) if path.is_file())


def validate(data_root: Path, check_hashes: bool, check_netcdf: bool) -> dict:
    errors: list[str] = []
    manifest_path = data_root / "MANIFEST.csv"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing derived-data manifest: {manifest_path}")
    with manifest_path.open(newline="") as stream:
        manifest = list(csv.DictReader(stream))

    actual = {
        path.relative_to(data_root).as_posix(): path
        for path in data_root.rglob("*")
        if path.is_file() and path.name != ".gitkeep"
        and path.relative_to(data_root).as_posix() not in GENERATED_METADATA
    }
    listed = {row["relative_path"] for row in manifest}
    if listed != set(actual):
        for item in sorted(listed - set(actual)):
            errors.append(f"listed but missing: {item}")
        for item in sorted(set(actual) - listed):
            errors.append(f"unlisted file: {item}")

    expected_metadata = expected_experiment_metadata()
    spec = json.loads(DEFAULT_SPEC.read_text())
    allowed_experiments = {Path(path).parts[2] for path in expected_metadata}
    for relative in sorted(actual):
        parts = Path(relative).parts
        if len(parts) > 2 and parts[:2] == ('facts', 'experiments') and parts[2] not in allowed_experiments:
            errors.append(f'experiment outside the paper selection: {relative}')
        if len(parts) == 2 and parts[0] == 'facts' and parts[1].startswith('onemodule_') and relative.endswith('.nc'):
            if not any(fnmatch.fnmatchcase(parts[1], pattern) for pattern in spec['facts_top_level_globs']):
                errors.append(f'gridded product outside the paper selection: {relative}')
    for relative in sorted(expected_metadata - set(actual)):
        errors.append(f"missing experiment metadata: {relative}")

    checksum_failures = 0
    size_failures = 0
    if check_hashes:
        for row in manifest:
            path = actual.get(row["relative_path"])
            if path is None:
                continue
            if path.stat().st_size != int(row["bytes"]):
                errors.append(f"size mismatch: {row['relative_path']}")
                size_failures += 1
            elif sha256(path) != row["sha256"]:
                errors.append(f"checksum mismatch: {row['relative_path']}")
                checksum_failures += 1

    netcdf_failures = 0
    netcdf_files = [path for path in actual.values() if path.suffix == ".nc"]
    if check_netcdf:
        import netCDF4

        for path in netcdf_files:
            try:
                with netCDF4.Dataset(path, "r") as dataset:
                    _ = tuple(dataset.dimensions), tuple(dataset.variables)
            except Exception as error:
                errors.append(f"NetCDF unreadable: {path}: {error}")
                netcdf_failures += 1

    expected_aggregates = {
        "coupling_tide_gauges.nc": {
            "scenario": ["ssp119", "ssp126", "ssp245", "ssp370", "ssp585"],
            "workflow": ["wf1e", "wf2e", "wf3e"]
        },
        "coupling_n41_tide_gauges.nc": {"scenario": ["ssp245"], "workflow": ["wf1e", "wf2e", "wf3e"]},
        "coupling_n28_exclude_amoc_tide_gauges.nc": {"scenario": ["ssp245"], "workflow": ["wf1e", "wf2e", "wf3e"]}
    }
    aggregate_schemas = {}
    if check_netcdf:
        import xarray as xr

    for name, expected in expected_aggregates.items():
        if not check_netcdf:
            aggregate_schemas[name] = {"status": "skipped"}
            continue
        path = data_root / "facts" / name
        try:
            with xr.open_dataset(path) as dataset:
                observed = {
                    "scenario": [str(value) for value in dataset.scenario.values],
                    "workflow": [str(value) for value in dataset.workflow.values],
                    "samples": int(dataset.sizes["samples"]),
                    "years": int(dataset.sizes["years"]),
                    "locations": int(dataset.sizes["locations"]),
                    "variables": sorted(dataset.data_vars)
                }
            aggregate_schemas[name] = observed
            if observed["scenario"] != expected["scenario"] or observed["workflow"] != expected["workflow"]:
                errors.append(f"aggregate selection mismatch: {name}")
            if observed["samples"] != 2000 or observed["years"] != 10 or observed["locations"] != 1031:
                errors.append(f"aggregate scientific dimensions changed: {name}")
            expected_vars = sorted(["AIS", "GrIS_GIS", "glaciers", "landwaterstorage",
                                    "sterodynamics", "verticallandmotion"])
            if observed["variables"] != expected_vars:
                errors.append(f"aggregate variables changed: {name}")
        except Exception as error:
            errors.append(f"aggregate validation failed: {name}: {error}")

    coverage_rows = []
    producer_notebooks: set[str] = set()
    with (DATASET_DIR / "RESULT_COVERAGE.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            missing_patterns = [pattern for pattern in row["required_globs"].split(";")
                                if not matches(data_root, pattern)]
            status = "complete" if not missing_patterns else "missing"
            coverage_rows.append({**row, "status": status, "missing_patterns": missing_patterns})
            if missing_patterns:
                errors.append(f"{row['result_id']} missing: {', '.join(missing_patterns)}")
            producer_notebooks.update(name for name in row["producer_notebook"].split(" + ")
                                      if name.endswith(".ipynb"))

    notebook_audit = []
    machine_path_pattern = re.compile(r"\/(?:home|work|scratch|net2|archive|uda|vftmp|data_cmip6)\/")
    for relative in sorted(producer_notebooks):
        path = REPO / relative
        notebook = json.loads(path.read_text())
        code = "\n".join("".join(cell.get("source", [])) for cell in notebook["cells"]
                         if cell.get("cell_type") == "code")
        forbidden = sorted(set(machine_path_pattern.findall(code)))
        # The default data path may use separate components or one relative string.
        has_root = "TESDAL26_DATA" in code and any(
            literal in code
            for literal in ('"derived"', "'derived'", '"input_data/derived"', "'input_data/derived'")
        )
        status = "portable" if has_root and not forbidden else "failed"
        notebook_audit.append({"notebook": relative, "status": status,
                               "forbidden_paths": forbidden})
        if status != "portable":
            errors.append(f"notebook path audit failed: {relative}: {forbidden}")

    scenarios = ["ssp119", "ssp126", "ssp245", "ssp370", "ssp585"]
    workflows = ["wf1e", "wf1f", "wf2e", "wf2f", "wf3e", "wf3f", "wf4"]
    matrix_templates = {
        "variance_ratio_2050": "facts/coupling_{scenario}_gridded_sl_var_ratio_at2050_sterodynamics_{workflow}.nc",
        "variance_ratio_2100": "facts/coupling_{scenario}_gridded_sl_var_ratio_at2100_sterodynamics_{workflow}.nc",
        "threshold_timing": "facts/coupling_{scenario}_year_below_threshold_pt50_var_ratio_sterodynamics_{workflow}.nc"
    }
    matrix_checks = {}
    for label, template in matrix_templates.items():
        missing = [template.format(scenario=scenario, workflow=workflow)
                   for scenario in scenarios for workflow in workflows
                   if not matches(data_root, template.format(scenario=scenario, workflow=workflow))]
        matrix_checks[label] = {"expected": 35, "present": 35 - len(missing), "missing": missing}
        if missing:
            errors.append(f"incomplete {label} scenario/workflow matrix: {len(missing)} missing")

    report = {
        "validated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "manifest_files": len(manifest),
        "derived_bytes": sum(path.stat().st_size for path in actual.values()),
        "netcdf_files": len(netcdf_files),
        "checksum_validation": check_hashes,
        "checksum_failures": checksum_failures,
        "size_failures": size_failures,
        "netcdf_header_validation": check_netcdf,
        "netcdf_failures": netcdf_failures,
        "experiment_metadata_files": len(expected_metadata),
        "aggregate_schemas": aggregate_schemas,
        "supplement_matrix_checks": matrix_checks,
        "notebook_path_audit": notebook_audit,
        "result_coverage": coverage_rows,
        "results_complete": sum(row["status"] == "complete" for row in coverage_rows),
        "results_total": len(coverage_rows)
    }
    (data_root / "VALIDATION_REPORT.json").write_text(json.dumps(report, indent=2) + "\n")
    with (data_root / "RESULT_COVERAGE_REPORT.csv").open("w", newline="") as stream:
        fields = ["result_id", "published_asset", "producer_notebook", "status", "missing_patterns"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in coverage_rows:
            writer.writerow({field: ";".join(row[field]) if isinstance(row[field], list) else row[field]
                             for field in fields})
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--skip-hashes", action="store_true")
    parser.add_argument("--skip-netcdf", action="store_true")
    args = parser.parse_args()
    report = validate(args.data_root.resolve(), not args.skip_hashes, not args.skip_netcdf)
    keys = ("status", "manifest_files", "netcdf_files", "derived_bytes",
            "results_complete", "results_total", "errors")
    print(json.dumps({key: report[key] for key in keys}, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
