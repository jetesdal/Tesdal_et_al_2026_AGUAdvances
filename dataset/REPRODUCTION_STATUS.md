# Reproduction verification status

Validation date: 2026-10-09

## Canonical dataset release

- Status: **PASS**
- One published dataset release, organized as two payload archives
- Source files: 2,078
- Source bytes: 34,711,489,204 (34.711 GB)
- FACTS checkpoints: 1,206 files; 34,644,030,168 bytes
- Supporting checkpoints: 872 files; 67,459,036 bytes
- SHA-256 failures: 0
- Size failures: 0

## Locally derived analysis tree

- Status: **PASS**
- Files: 2,469
- Bytes: 12,898,539,518 (12.899 GB)
- NetCDF files opened successfully: 2,319
- Results with complete dependency coverage: 28 of 28
- Missing result patterns: 0
- SHA-256 failures: 0
- Required notebook code cells with cluster-specific paths: 0

## End-to-end result execution

- Status: **PASS**
- Configured executions planned/executed/passed: **20/20/20**
- Distinct producer notebooks: **19** (the variance-ratio map notebook runs for
  both 2050 and 2100)
- Figures covered: Main Figures 1–8 and Supplement Figures S1–S12
- Named figure assets freshly produced: **20/20**
- Figure verification: **PASS**
- Tables covered: Main Tables 1–2 and Supplement Tables S1–S6
- Machine-readable report: `reproduced/REPRODUCTION_REPORT.json`

The formal runner omits cells tagged `skip-reproduction`; these are retained
archival exploratory cells after a notebook's mapped publication result, not
inputs to any result in `RESULT_COVERAGE.csv`.

## Numerical table reproduction

- Main Table 1: **PASS**, 20/20 rows match the published values
- Main Table 2: **PASS**, 28/28 rows match the published values
- Supplement Table S6: **PASS**, 21/21 rows match the published values
- Supplement Tables S1–S5: structured source/reference tables are present and
  covered by `RESULT_COVERAGE.csv`

The compact comparison reports and recreated reference tables are retained
under `reproduced/tables/`.
