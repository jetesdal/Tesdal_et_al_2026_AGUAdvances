# Data requirements

The final manuscript and supplement workflow uses one project dataset published
as two files at [Zenodo](https://doi.org/10.5281/zenodo.23748983):

- `tesdal26_facts_output.tgz`
- `tesdal26_supporting_data.tgz`

The reproduction procedure depends only on these filenames and their verified
contents, not on a particular hosting service. Independently published upstream
data remain with their original publications and are not republished here.

## Canonical dataset release

| Archive | Files | Uncompressed bytes | Contents |
| --- | ---: | ---: | --- |
| `tesdal26_facts_output.tgz` | 845 | 33,978,067,224 | Experiment configurations, complete tide-gauge aggregates, selected TLM/K14 outputs, gridded and tide-gauge diagnostics, and FaIR samples |
| `tesdal26_supporting_data.tgz` | 872 | 67,459,036 | Compact CMIP6 series, AMOC products, observations, metadata, model-selection and table sidecars, and reference tables |
| **Total** | **1,717** | **34,045,526,260** | **One canonical dataset release** |

Exact membership, sizes, roles, and SHA-256 checksums are in
[dataset/manifests/SOURCE_MANIFEST.csv](dataset/manifests/SOURCE_MANIFEST.csv)
and [dataset/manifests/SOURCE_SHA256SUMS](dataset/manifests/SOURCE_SHA256SUMS).

## External original-publication source

The two Hermans et al. (2021) EffCS/TCR text files are excluded.
Their authoritative dataset is identified by DOI
[10.4121/12958079.v1](https://doi.org/10.4121/12958079.v1), specifically
`Data/ecs_tcr/ecs_cmip6.txt` and `Data/ecs_tcr/tcr_cmip6.txt` inside
`Data_final.zip`.

Use `python dataset/scripts/fetch_hermans2021.py` to download and verify the
official archive and extract the two files into ignored `external_data/`.
The download is 82,827,424 bytes; the two extracted files total 3,640 bytes.
Checksums and provenance are documented in
[dataset/EXTERNAL_SOURCES.md](dataset/EXTERNAL_SOURCES.md).

These files are required only for an optional upstream rebuild of the CMIP6
scenario tables. They are not required for the final-notebook route beginning
with the two `tesdal26_*.tgz` archives.

## FACTS experiment data

`tesdal26_facts_output.tgz` contains:

- `coupling_tide_gauges.nc`, `coupling_n41_tide_gauges.nc`, and
  `coupling_n28_exclude_amoc_tide_gauges.nc`;
- selected baseline, n41, no-correlation, CMIP-only, GMTSL-subset,
  AMOC-subset, and K14 outputs;
- plot-ready gridded and tide-gauge summary products;
- FaIR GSAT samples for five SSP scenarios; and
- experiment `config.yml`, `location.lst`, and resolved `workflows.yml` files.

The complete aggregates are published. `build_analysis_data.py` selects only
the named scenario and workflow coordinates needed locally, without averaging,
resampling, quantization, or reshuffling.

## Supporting data

`tesdal26_supporting_data.tgz` contains:

- compact annual CMIP6 GSAT and GMTSL products and processing manifests;
- derived basin-maximum and 26°N AMOC checkpoints and metric CSVs;
- ECCO v4r3/v4r4 and RAPID transport checkpoints;
- the CMIP6/FACTS dynamic-sea-level comparison grid;
- FACTS location and grid metadata;
- per-model New York sterodynamic checkpoints required by Figure 6;
- model-subsetting checkpoints and table-building sidecars;
- structured reference tables for manuscript-only supplement tables.

## Local products

`python dataset/scripts/build_analysis_data.py` creates
`input_data/derived/`: 2,108 files totaling 12,232,576,574 bytes, a
deterministic local build product.

`python dataset/scripts/run_reproduction.py` writes figures, tables,
processing outputs, and executed notebooks below `reproduced/`. The verified
release run passed all 20 configured executions from 19 producer notebooks and
matched every row of Main Tables 1–2 and Supplement Table S6.

## Relationship to the CMIP6 pipeline

The raw multi-terabyte CMIP6 acquisition and preprocessing route is documented
under [cmip6/](cmip6/README.md) and is not duplicated elsewhere. Those raw
inputs are upstream provenance, not required downloads for the paper
reproduction route.

## Compact repository checkpoints

`data/` retains 66 compact checkpoints totaling 25,671,003 bytes. They support
inspection, provenance, and lightweight development, but the complete
reproduction contract starts from the two canonical archives so every figure
and table follows one self-consistent route.
