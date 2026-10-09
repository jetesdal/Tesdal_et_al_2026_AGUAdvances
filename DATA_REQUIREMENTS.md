# Data requirements

The final manuscript and supplement workflow has one dataset published by this
project: the canonical Zenodo analysis-checkpoint record described in
[`zenodo/README.md`](zenodo/README.md). Independently published upstream data
remain at their authoritative repositories and are not republished by this
project. A fresh clone does not need access to Stellar, GFDL, `/work/jet`,
`/scratch/cimes`, or the original notebook tree.

## Required published record

The record contains 1,991 files totaling 34,710,606,164 bytes (34.711 GB) and
is organized as two archives under the same DOI.

| Collection | Files | Bytes | Contents |
| --- | ---: | ---: | --- |
| FACTS checkpoints | 1,119 | 34,643,147,080 | Three complete tide-gauge aggregates, selected TLM/K14 experiment outputs, gridded/tide-gauge diagnostics, and FaIR samples |
| Supporting checkpoints | 872 | 67,459,084 | Compact CMIP6 annual series, AMOC products, observations, metadata, model-selection and table sidecars, and published table references |
| **Total** | **1,991** | **34,710,606,164** | **Single canonical Zenodo record** |

Exact membership, sizes, roles, publisher provenance, and SHA-256 checksums are
in [`zenodo/manifests/SOURCE_MANIFEST.csv`](zenodo/manifests/SOURCE_MANIFEST.csv)
and [`zenodo/manifests/SOURCE_SHA256SUMS`](zenodo/manifests/SOURCE_SHA256SUMS).

## External original-publication source

The two Hermans et al. (2021) EffCS/TCR text files are deliberately excluded
from the project Zenodo record and Git bundle. Their authoritative source is
the 4TU.ResearchData dataset
[`10.4121/12958079.v1`](https://doi.org/10.4121/12958079.v1), specifically
`Data/ecs_tcr/ecs_cmip6.txt` and `Data/ecs_tcr/tcr_cmip6.txt` inside
`Data_final.zip`.

Use `python zenodo/scripts/fetch_hermans2021.py` to download and verify the
official archive and extract the two files into ignored `external_data/`. The
download is 82,827,424 bytes; the two extracted members total 3,640 bytes. Full
provenance, checksums, and the publication-boundary rationale are in
[`zenodo/EXTERNAL_SOURCES.md`](zenodo/EXTERNAL_SOURCES.md).

The repository scenario tables retain derived `F`, `lambda`, `ECS`, `TCR`, and
`T140` columns from this source. All nonmissing values were checked against the
official files with zero mismatches. The external download is required for an
upstream rebuild of those CMIP6 scenario tables, not for the final-notebook
route that begins at the documented analysis-checkpoint boundary. If the
optional upstream provenance rebuild is performed, the project Zenodo payload
plus the official Hermans archive total 34,793,433,588 downloaded bytes
(34.793 GB).

## FACTS experiment dataset

The FACTS collection is the experiment-specific dataset for this paper. It
contains:

- `coupling_tide_gauges.nc`, `coupling_n41_tide_gauges.nc`, and
  `coupling_n28_exclude_amoc_tide_gauges.nc`;
- selected outputs for baseline, n41, no-correlation, CMIP-only, GMTSL-subset,
  AMOC-subset, and K14 experiments;
- plot-ready gridded and tide-gauge summary products; and
- FaIR GSAT samples for the five SSP scenarios.

The record publishes the original complete aggregates.
`build_analysis_data.py` selects only named scenario/workflow coordinates for
the local tree, without averaging, resampling, quantization, or reshuffling.

## Supporting datasets

The supporting archive contains:

- compact annual CMIP6 GSAT and GMTSL products plus the existing `cmip6/`
  processing manifests;
- derived basin-maximum and 26°N AMOC checkpoints and metric CSVs;
- ECCO v4r3/v4r4 and RAPID transport checkpoints;
- the CMIP6/FACTS dynamic-sea-level comparison grid;
- the FACTS location/grid metadata;
- the two per-model New York sterodynamic CSVs required by Figure 6;
- three model-subsetting pickle checkpoints;
- CMIP6 model metadata, table-building sidecars, and the two small 2100
  baseline table CSVs; and
- structured reference tables for manuscript-only supplement tables.

## Local products

Running `python zenodo/scripts/build_analysis_data.py` creates an ignored local
analysis tree with 2,382 files totaling 12,897,656,430 bytes (12.898 GB). This
is a deterministic build product, not a second Zenodo dataset. It contains all
inputs matched by the 28 contracts in
[`zenodo/RESULT_COVERAGE.csv`](zenodo/RESULT_COVERAGE.csv).

Running `python zenodo/scripts/run_reproduction.py` then writes figures,
tables, processing outputs, and executed notebooks below `reproduced/`. The
verified release run passed 20 of 20 configured executions from 19 distinct
producer notebooks and independently
matched all rows of Main Tables 1–2 and Supplement Table S6.

## Relationship to the CMIP6 pipeline

The raw multi-terabyte CMIP6 acquisition and preprocessing route remains
documented under [`cmip6/`](cmip6/README.md) and is deliberately not duplicated
here. Those raw archives are upstream provenance, not required downloads for
the paper reproduction route. The canonical record begins at retained analysis
checkpoints produced by that upstream workflow.

## Small Git-resident mirror

`data/` retains 66 compact checkpoints (25,671,003 bytes) with a separate
checksum inventory. They are useful for provenance and code review, but the
formal reproduction contract always starts from the complete canonical Zenodo
record so that every figure and table follows one self-consistent path.
