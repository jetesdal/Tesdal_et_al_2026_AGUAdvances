# Reproduction verification status

Validation date: 2026-10-09

## Canonical source record

- Status: **PASS**
- One Zenodo record, organized as two payload archives under the same DOI
- Source files: 1,991
- Source bytes: 34,710,606,164 (34.711 GB)
- FACTS checkpoints: 1,119 files; 34,643,147,080 bytes
- Supporting checkpoints: 872 files; 67,459,084 bytes
- SHA-256 failures: 0
- Size failures: 0

## Locally derived analysis tree

- Status: **PASS**
- Files: 2,382
- Bytes: 12,897,656,430 (12.898 GB)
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
