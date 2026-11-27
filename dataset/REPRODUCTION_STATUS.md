# Reproduction verification status

## Paper-only reproduction on 28 October 2026

All 20 configured publication executions passed using the reduced paper-only
dataset. The source and derived datasets contain only the retained experiment
families, and every experiment configuration has a main-paper or supporting
result in `experiments/experiment_inventory.csv`.

The AMOC selection uses the 28-model parent minus the five Table S5 exclusions,
leaving 23 models compared with the 41-model baseline. Figure execution and
model membership are checked; pixel equality to the archived figure images is
not asserted.

The complete run is recorded in `reproduced/paper_only/REPRODUCTION_REPORT.json`.
Numerical table checks are in
`reproduced/paper_only/tables/verified/TABLE_REPRODUCTION_REPORT.json`.

Validation date: 2026-10-28

The supporting archive's documentation was refreshed on 27 November 2026.
Only two README files changed; the other 870 archived files and the FACTS
output archive are unchanged. Source and derived-data validation passed again,
including all SHA-256 checks and 1,967 NetCDF header checks. The byte totals
below reflect this refresh; figure and table execution results remain from
28 October 2026.

Zenodo draft 23748983 was updated and verified on 27 November 2026. It contains
the two analysis-checkpoint archives, the separate versioned CMIP6 input,
and matching metadata and checksums. The draft remains unpublished; the remote
size/MD5 checks and metadata download SHA-256 checks are recorded in
[manifests/ZENODO_DRAFT_VERIFICATION.json](manifests/ZENODO_DRAFT_VERIFICATION.json).

## Canonical dataset release

- Status: **PASS**
- Analysis-checkpoint collection organized as two payload archives
- Source files: 1,717
- Source bytes: 34,045,527,382 (34.046 GB)
- FACTS checkpoints: 845 files; 33,978,067,224 bytes
- Supporting checkpoints: 872 files; 67,460,158 bytes
- SHA-256 failures: 0
- Size failures: 0

## Locally derived analysis tree

- Status: **PASS**
- Files: 2,108
- Bytes: 12,232,577,648 (12.233 GB)
- NetCDF files opened successfully: 1,967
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
- Machine-readable report: `reproduced/paper_only/REPRODUCTION_REPORT.json`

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
under `reproduced/paper_only/tables/verified/`.
