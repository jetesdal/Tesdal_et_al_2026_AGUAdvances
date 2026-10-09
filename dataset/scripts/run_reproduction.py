#!/usr/bin/env python3
"""Execute the final-result notebooks from the locally derived published archive data.

Each notebook is executed into its own output directory, preserving inline
figures even when a historical notebook uses the generic filename figure.png.
A JSON report records success, failure, timing, and every executed notebook.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATASET_DIR = HERE.parent
REPO = DATASET_DIR.parent
DEFAULT_DATA = REPO / "input_data" / "derived"
DEFAULT_OUTPUT = REPO / "reproduced"


def portable_path(path: Path) -> str:
    """Return a repository-relative path when possible."""
    try:
        return path.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return str(path.resolve())


@contextmanager
def reproduction_kernel(requested: str | None):
    """Use the runner's Python interpreter without requiring kernel registration."""
    if requested:
        yield requested
        return

    with tempfile.TemporaryDirectory(prefix="tesdal26-kernel-") as directory:
        kernel_root = Path(directory)
        spec_dir = kernel_root / "kernels" / "tesdal26-current"
        spec_dir.mkdir(parents=True)
        (spec_dir / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": "Tesdal et al. current environment",
            "language": "python",
        }, indent=2) + "\n")
        previous = os.environ.get("JUPYTER_PATH")
        os.environ["JUPYTER_PATH"] = os.pathsep.join(
            [str(kernel_root)] + ([previous] if previous else [])
        )
        try:
            yield "tesdal26-current"
        finally:
            if previous is None:
                os.environ.pop("JUPYTER_PATH", None)
            else:
                os.environ["JUPYTER_PATH"] = previous


def notebook_plan() -> list[Path]:
    plan: list[Path] = []
    with (DATASET_DIR / "RESULT_COVERAGE.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            for name in row["producer_notebook"].split(" + "):
                if name.endswith(".ipynb"):
                    path = Path(name)
                    if path not in plan:
                        plan.append(path)
    return plan


def execute_notebook(relative: Path, data_root: Path, output_root: Path,
                     kernel: str | None, timeout: int, variant: str = "default",
                     extra_environment: dict[str, str] | None = None) -> dict:
    import nbformat
    from nbconvert.preprocessors import ExecutePreprocessor

    source = REPO / relative
    category = relative.parent.name
    run_name = relative.stem if variant == "default" else f"{relative.stem}_{variant}"
    workdir = output_root / category / run_name
    executed_dir = output_root / "executed_notebooks" / category
    workdir.mkdir(parents=True, exist_ok=True)
    executed_dir.mkdir(parents=True, exist_ok=True)
    output_path = executed_dir / (run_name + ".executed.ipynb")

    variables = {
        "TESDAL26_DATA": str(data_root),
        "TESDAL_FIGURE_OUTPUT_DIR": str(output_root / "figures" / relative.stem),
        "TESDAL_TABLE_OUTPUT_DIR": str(output_root / "tables" / relative.stem),
        "TESDAL_PROCESSING_OUTPUT_DIR": str(output_root / "processing" / relative.stem)
    }
    if extra_environment:
        variables.update(extra_environment)
    for value in variables.values():
        if value != str(data_root):
            Path(value).mkdir(parents=True, exist_ok=True)
    previous = {name: os.environ.get(name) for name in variables}
    os.environ.update(variables)

    notebook = nbformat.read(source, as_version=4)
    notebook.cells = [cell for cell in notebook.cells
                      if "skip-reproduction" not in cell.metadata.get("tags", [])]
    selected_kernel = kernel
    if selected_kernel is None:
        selected_kernel = notebook.metadata.get("kernelspec", {}).get("name", "python3")
    processor = ExecutePreprocessor(timeout=timeout, kernel_name=selected_kernel, allow_errors=False)
    started = time.monotonic()
    status = "PASS"
    log = ""
    try:
        processor.preprocess(notebook, {"metadata": {"path": str(workdir)}})
    except Exception:
        status = "FAIL"
        log = traceback.format_exc()
    finally:
        nbformat.write(notebook, output_path)
        for name, value in previous.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    return {
        "notebook": relative.as_posix(),
        "variant": variant,
        "status": status,
        "returncode": 0 if status == "PASS" else 1,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "executed_notebook": portable_path(output_path),
        "working_output_directory": portable_path(workdir),
        "log": log[-12000:]
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--kernel")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--only", action="append", default=[],
                        help="Run only a matching notebook path or stem; repeat as needed.")
    parser.add_argument("--plan", action="store_true", help="Print the execution plan and exit.")
    parser.add_argument("--continue-on-error", action="store_true")
    parser.add_argument("--skip-preflight", action="store_true")
    args = parser.parse_args()

    data_root = args.data_root.resolve()
    output_root = args.output_root.resolve()
    notebook_paths = notebook_plan()
    if args.only:
        notebook_paths = [path for path in notebook_paths
                          if any(token == path.as_posix() or token == path.stem
                                 for token in args.only)]
    plan: list[tuple[Path, str, dict[str, str]]] = []
    for path in notebook_paths:
        if path.as_posix() == "figures/variance_ratio_maps_raster.ipynb":
            plan.append((path, "year2050", {"TESDAL_ANALYSIS_YEAR": "2050"}))
            plan.append((path, "year2100", {"TESDAL_ANALYSIS_YEAR": "2100"}))
        else:
            plan.append((path, "default", {}))
    if args.plan:
        for path, variant, _ in plan:
            suffix = "" if variant == "default" else f" [{variant}]"
            print(path.as_posix() + suffix)
        return
    if not plan:
        raise SystemExit("No notebooks selected")

    output_root.mkdir(parents=True, exist_ok=True)
    if not args.skip_preflight:
        command = [sys.executable, str(HERE / "validate_analysis_data.py"),
                   "--data-root", str(data_root), "--skip-hashes", "--skip-netcdf"]
        subprocess.run(command, cwd=REPO, check=True)

    results = []
    run_started_epoch = time.time()
    with reproduction_kernel(args.kernel) as selected_kernel:
        for number, (relative, variant, extra_environment) in enumerate(plan, 1):
            suffix = "" if variant == "default" else f" [{variant}]"
            print(f"[{number}/{len(plan)}] {relative}{suffix}", flush=True)
            result = execute_notebook(relative, data_root, output_root, selected_kernel,
                                      args.timeout, variant, extra_environment)
            results.append(result)
            print(f"  {result['status']} ({result['elapsed_seconds']} s)", flush=True)
            if result["status"] == "FAIL" and not args.continue_on_error:
                break

    tables = subprocess.run(
        [sys.executable, str(HERE / "reproduce_tables.py"), "--data-root", str(data_root),
         "--output", str(output_root / "tables" / "verified")],
        cwd=REPO, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    with (DATASET_DIR / "FIGURE_OUTPUTS.csv").open(newline="") as stream:
        expected_figures = [row["published_asset"] for row in csv.DictReader(stream)]
    recent_figure_files = [path for path in (output_root / "figures").rglob("*")
                           if path.is_file() and path.stat().st_mtime >= run_started_epoch - 2]
    produced_names = {path.name for path in recent_figure_files}
    missing_figures = [name for name in expected_figures if name not in produced_names]
    figure_verification = "PASS" if not missing_figures else "FAIL"

    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if len(results) == len(plan) and all(item["status"] == "PASS" for item in results)
                  and tables.returncode == 0 and figure_verification == "PASS" else "FAIL",
        "data_root": portable_path(data_root),
        "notebooks_planned": len(plan),
        "notebooks_executed": len(results),
        "notebooks_passed": sum(item["status"] == "PASS" for item in results),
        "table_verification": "PASS" if tables.returncode == 0 else "FAIL",
        "figure_verification": figure_verification,
        "figure_assets_expected": len(expected_figures),
        "figure_assets_found": len(expected_figures) - len(missing_figures),
        "missing_figure_assets": missing_figures,
        "table_verification_log": tables.stdout.replace(str(REPO) + os.sep, "")[-12000:],
        "notebooks": results
    }
    report_path = output_root / "REPRODUCTION_REPORT.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "notebooks_planned",
                                                    "notebooks_executed", "notebooks_passed",
                                                    "table_verification", "figure_verification",
                                                    "figure_assets_expected", "figure_assets_found")}, indent=2))
    print(f"Full report: {report_path}")
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
