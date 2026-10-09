#!/usr/bin/env python3
"""Recreate and numerically verify manuscript Tables 1, 2, and S6."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr


HERE = Path(__file__).resolve().parent
DATASET_DIR = HERE.parent
REPO = DATASET_DIR.parent

NAE_2050 = [
    ("T1: St. John’s", 393), ("T11: Newport", 351), ("T21: Chesapeake Bay", 1635),
    ("T31: Fernandina Beach", 112), ("T41: Naples", 1107), ("T51: Galveston", 828),
    ("T61: Coatzacoalcos", 692), ("T71: South Sound", 1426)
]
EU_2050 = [
    ("T1: Vardo", 524), ("T11: Kristiansund", 682), ("T21: West-Terschelling", 236),
    ("T31: Islay", 1772), ("T41: Port Tudy", 1247), ("T51: Santander", 485),
    ("T61: Cascais", 52)
]
WP_2050 = [
    ("T1: Yuzhno Kurilsk", 546), ("T11: Kamaisi", 1346), ("T21: Ito", 1343),
    ("T31: Shirahama", 1150), ("T41: Nisinoomote", 1096)
]
NAE_2100 = [
    ("T1: St. John’s", 393), ("T3: North Sydney", 1299), ("T5: Bar Harbor", 525),
    ("T7: Portland", 183), ("T9: Boston", 235), ("T11: Newport", 351),
    ("T13: Montauk", 519), ("T14: New York", 12), ("T15: Sandy Hook", 366),
    ("T17: Cape May", 1153), ("T19: Ocean City Inlet", 2292),
    ("T21: Chesapeake Bay", 1635), ("T23: Duck Pier", 1636),
    ("T25: Cape Hatteras", 2294), ("T27: Wilmington", 396),
    ("T29: Charleston", 234), ("T31: Fernandina Beach", 112),
    ("T33: Mayport", 316), ("T35: Trident Pier", 2123),
    ("T37: Miami Beach", 363), ("T39: Vaca Key", 1701)
]
EU_2100 = EU_2050
WORKFLOWS = ["wf1e", "wf2e", "wf3e"]
COMPONENTS = ["AIS", "GrIS_GIS", "glaciers", "landwaterstorage", "sterodynamics"]
BARSTATIC = ["AIS", "GrIS_GIS", "glaciers", "landwaterstorage"]


def compute(path: Path, year: int, locations: list[tuple[str, int]]) -> pd.DataFrame:
    ids = [location for _, location in locations]
    with xr.open_dataset(path, chunks={"samples": 500}) as source:
        dataset = source.sel(scenario="ssp245", workflow=WORKFLOWS, years=year, locations=ids)[COMPONENTS]
        total = sum(dataset[name] for name in COMPONENTS).rename("total")
        barystatic = sum(dataset[name] for name in BARSTATIC).rename("barystatic")
        values = xr.merge([total, dataset["sterodynamics"], barystatic]).quantile([0.17, 0.83], dim="samples").compute()

    rows = []
    for label, location in locations:
        per_workflow = values.sel(locations=location)
        total_low = per_workflow.total.sel(quantile=0.17).values
        total_high = per_workflow.total.sel(quantile=0.83).values
        sd_low = per_workflow.sterodynamics.sel(quantile=0.17).values
        sd_high = per_workflow.sterodynamics.sel(quantile=0.83).values
        bs_low = per_workflow.barystatic.sel(quantile=0.17).values
        bs_high = per_workflow.barystatic.sel(quantile=0.83).values
        total_span = total_high - total_low
        sd_percent = 100 * (sd_high - sd_low) / total_span
        bs_percent = 100 * (bs_high - bs_low) / total_span
        rows.append(
            {
                "tide_gauge": label,
                "total_mm": f"{np.round(total_low).astype(int).min()}-{np.round(total_high).astype(int).max()}",
                "sterodynamic_mm_percent": (
                    f"{np.round(sd_low).astype(int).min()}-{np.round(sd_high).astype(int).max()} "
                    f"({np.round(sd_percent).astype(int).min()}-{np.round(sd_percent).astype(int).max()}%)"
                ),
                "barystatic_mm_percent": (
                    f"{np.round(bs_low).astype(int).min()}-{np.round(bs_high).astype(int).max()} "
                    f"({np.round(bs_percent).astype(int).min()}-{np.round(bs_percent).astype(int).max()}%)"
                )
            }
        )
    return pd.DataFrame(rows)


def span(text: str) -> int:
    low, high = (int(value) for value in re.match(r"(-?\d+)-(-?\d+)", text).groups())
    return high - low


def constrained_table(baseline: pd.DataFrame, constrained: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for base, new in zip(baseline.to_dict("records"), constrained.to_dict("records"), strict=True):
        row = {"tide_gauge": new["tide_gauge"]}
        for source_column, output_column in [
            ("total_mm", "total_mm_percent_change"),
            ("sterodynamic_mm_percent", "sterodynamic_mm_percent_change")
        ]:
            base_range = base[source_column].split()[0]
            new_range = new[source_column].split()[0]
            change = 100 * (span(new_range) - span(base_range)) / span(base_range)
            rounded = int(np.round(change))
            row[output_column] = f"{new_range} ({rounded:+d}%)" if rounded else f"{new_range} (0%)"
        rows.append(row)
    return pd.DataFrame(rows)


def normalized(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["tide_gauge"] = result["tide_gauge"].str.replace("’", "'", regex=False)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, required=True, help="Merged extraction root containing facts/")
    parser.add_argument("--output", type=Path, default=DATASET_DIR.parent / "reproduced" / "tables")
    parser.add_argument("--reference-root", type=Path, default=DATASET_DIR / "reference_tables")
    args = parser.parse_args()
    facts = args.data_root.resolve() / "facts"
    args.output.mkdir(parents=True, exist_ok=True)

    table1 = compute(facts / "coupling_n41_tide_gauges.nc", 2050, NAE_2050 + EU_2050 + WP_2050)
    table_s6 = compute(facts / "coupling_n41_tide_gauges.nc", 2100, NAE_2100)
    baseline_t2 = compute(facts / "coupling_n41_tide_gauges.nc", 2100, NAE_2100 + EU_2100)
    constrained = compute(facts / "coupling_n28_exclude_amoc_tide_gauges.nc", 2100, NAE_2100 + EU_2100)
    table2 = constrained_table(baseline_t2, constrained)

    outputs = {
        "published_main_table_1.csv": table1,
        "published_main_table_2.csv": table2,
        "published_supplement_table_s6.csv": table_s6
    }
    comparisons = {}
    for name, frame in outputs.items():
        target = args.output / name
        frame.to_csv(target, index=False)
        reference = pd.read_csv(args.reference_root / name)
        equal = normalized(frame).equals(normalized(reference))
        try:
            output_name = target.resolve().relative_to(REPO).as_posix()
        except ValueError:
            output_name = str(target.resolve())
        comparisons[name] = {"rows": len(frame), "matches_published": equal, "output": output_name}

    report = {"status": "PASS" if all(item["matches_published"] for item in comparisons.values()) else "FAIL", "tables": comparisons}
    report_path = args.output / "TABLE_REPRODUCTION_REPORT.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
