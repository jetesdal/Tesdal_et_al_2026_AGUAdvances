#!/usr/bin/env python3
"""Install or update the common portable path block in analysis notebooks."""

from __future__ import annotations

import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
GROUPS = ("figures", "tables", "processing")
MARKER = "PROJECT_ROOT = _find_project_root()"

PATH_BLOCK = '''from pathlib import Path

def _find_project_root() -> Path:
    start = Path.cwd().resolve()
    for candidate in (start, *start.parents):
        if (candidate / "DATA_REQUIREMENTS.md").exists():
            return candidate
    raise FileNotFoundError("Could not locate repository root")

PROJECT_ROOT = _find_project_root()

# The canonical source archives are distilled into this local directory.
# Override it with TESDAL26_DATA when the derived data live elsewhere.
import os
INPUT_DATA_ROOT = Path(
    os.environ.get("TESDAL26_DATA", PROJECT_ROOT / "input_data" / "derived")
).expanduser().resolve()
FACTS_DATA = INPUT_DATA_ROOT / "facts"
DATA_ROOT = INPUT_DATA_ROOT / "data"
CMIP6_DATA = INPUT_DATA_ROOT / "cmip6" / "data"
OBSERVATION_DATA = INPUT_DATA_ROOT / "observations"
COMPARISON_DATA = INPUT_DATA_ROOT / "comparisons"
REFERENCE_TABLE_DATA = INPUT_DATA_ROOT / "reference_tables"
AUX_DATA = DATA_ROOT / "auxiliary"
AMOC_DATA = DATA_ROOT / "amoc"
TABLE_DATA = DATA_ROOT / "tables"
PROCESSED_DATA = DATA_ROOT / "processed"

REPRODUCED_ROOT = PROJECT_ROOT / "reproduced"
REPRO_PROCESSING_DIR = Path(
    os.environ.get("TESDAL_PROCESSING_OUTPUT_DIR", REPRODUCED_ROOT / "processing")
).expanduser().resolve()
FIGURE_OUTPUT_DIR = Path(
    os.environ.get("TESDAL_FIGURE_OUTPUT_DIR", REPRODUCED_ROOT / "figures")
).expanduser().resolve()
TABLE_OUTPUT_DIR = Path(
    os.environ.get("TESDAL_TABLE_OUTPUT_DIR", REPRODUCED_ROOT / "tables")
).expanduser().resolve()
for _directory in (REPRO_PROCESSING_DIR, FIGURE_OUTPUT_DIR, TABLE_OUTPUT_DIR):
    _directory.mkdir(parents=True, exist_ok=True)
'''


def update_notebook(path: Path) -> bool:
    notebook = json.loads(path.read_text())
    code_cells = [cell for cell in notebook["cells"] if cell.get("cell_type") == "code"]
    if not code_cells:
        return False

    bootstrap = next(
        (cell for cell in code_cells if MARKER in "".join(cell.get("source", []))),
        None,
    )
    if bootstrap is None:
        code_cells[0]["source"] = (
            PATH_BLOCK + "\n" + "".join(code_cells[0].get("source", []))
        ).splitlines(True)
    else:
        source = "".join(bootstrap.get("source", []))
        start = source.find("from pathlib import Path")
        marker = "for _directory in (REPRO_PROCESSING_DIR, FIGURE_OUTPUT_DIR, TABLE_OUTPUT_DIR):\n    _directory.mkdir(parents=True, exist_ok=True)\n"
        end = source.find(marker)
        if start < 0 or end < 0:
            return False
        end += len(marker)
        updated = source[:start] + PATH_BLOCK + source[end:]
        if updated == source:
            return False
        bootstrap["source"] = updated.splitlines(True)

    path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n")
    return True


def main() -> None:
    changed = []
    for group in GROUPS:
        for path in sorted((REPO / group).glob("*.ipynb")):
            if update_notebook(path):
                changed.append(path.relative_to(REPO).as_posix())
    print(f"Updated {len(changed)} notebooks")
    for path in changed:
        print(path)


if __name__ == "__main__":
    main()
