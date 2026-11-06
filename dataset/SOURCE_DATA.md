# Canonical source data and derivation

## Publication boundary

The published dataset release contains **1,717 unique checkpoint files totaling
34,045,526,260 bytes (34.046 GB)** before archive compression.

| Release archive | Files | Bytes | Purpose |
| --- | ---: | ---: | --- |
| FACTS checkpoints | 845 | 33,978,067,224 | Experiment configurations, full aggregates, plot-ready products, selected experiment outputs, and FaIR samples |
| Supporting checkpoints | 872 | 67,459,036 | CMIP6-derived series, AMOC products, observations, metadata, and table references |
| **Total** | **1,717** | **34,045,526,260** | Canonical analysis-checkpoint dataset |

These values are generated in `manifests/SOURCE_BUILD_SUMMARY.json`; membership
and SHA-256 values are in `manifests/SOURCE_MANIFEST.csv` and
`manifests/SOURCE_SHA256SUMS`.

## FACTS checkpoint collection

The FACTS archive is the specific experiment/output dataset used by the paper.
It contains:

- the original full `coupling_tide_gauges.nc`,
  `coupling_n41_tide_gauges.nc`, and
  `coupling_n28_exclude_amoc_tide_gauges.nc` aggregates;
- selected single-module gridded products from the paper experiments,
  `coupling_ssp*.nc`, `coupling_gridded_*.nc`, and tide-gauge variance-ratio
  products;
- `_globalsl.nc`, `_localsl.nc`, `_OceanDyn.nc`, and `_CMIP.nc` output
  checkpoints for the documented TLM and K14 experiments;
- FaIR GSAT samples for SSP1-1.9, SSP1-2.6, SSP2-4.5, SSP3-7.0, and SSP5-8.5;
  and
- `config.yml`, `location.lst`, and resolved `workflows.yml` provenance for all
  26 retained TLM, K14, and coupling experiments.

The three original tide-gauge aggregates alone total 29,066,036,759 bytes.
Publishing them rather than only their selected slices exposes the complete
input to the repository's distillation step.

## Supporting checkpoint collection

Supporting files are physically separate from the FACTS archive but published
as part of the same dataset release:

- compact CMIP6 annual GSAT and thermosteric-sea-level series and pipeline
  metadata under `cmip6/data/`;
- AMOC time series, metrics, constraint tables, and compact derived CMIP6 AMOC
  trees under `data/amoc/` and `data/cmip/esgf/`;
- model-selection pickles and table sidecars under `data/processed/model_subsetting/` and `data/tables/`;
- the two per-model New York sterodynamic checkpoints used by Figure 6;
- the FACTS location list and one-degree grid area under `data/auxiliary/`;
- ECCO v4r3/v4r4 and RAPID retained observational checkpoints;
- the CMIP6 dynamic sea-level comparison grid; and
- structured references for manuscript-only supplement tables.

The four ECCO and RAPID files are externally maintained observation or
reanalysis inputs. Their original dataset citations must be retained and their
redistribution terms checked before including copies in the release. They may
instead be supplied through authoritative download recipes with pinned
versions and checksums; changing release membership requires revalidating
coverage.

The CMIP6 dynamic sea-level comparison grid is a derived output of this
study's processing. The restored
[`processing/cmip6_dsl_comparison.ipynb`](../processing/cmip6_dsl_comparison.ipynb)
records its producer, adapted from the original `zos_analysis.ipynb`. It uses
SSP2-4.5, the 1986–2005 baseline and 2081–2100 future period, and the original
22-model/member selection. Rebuilding it requires the upstream FACTS CMIP6
module inputs and supplemental annual spatial fields described in
[`processing/README.md`](../processing/README.md). The regenerated output is
written under `reproduced/processing/cmip6_dsl_comparison/`; the retained
source checkpoint is not overwritten. A full numerical rebuild from those
upstream inputs has not yet been verified in this workspace.

The Hermans et al. (2021) `ecs_cmip6.txt` and `tcr_cmip6.txt` files are handled
differently: they are original-publication inputs with an authoritative 4TU
record, so they are not redistributed. The verified retrieval
recipe, DOI, archive checksum, member checksums, and derived-table relationship
are documented in [`EXTERNAL_SOURCES.md`](EXTERNAL_SOURCES.md).

## Deterministic local derivation

`dataset/scripts/build_analysis_data.py` maps `input_data/source/` to
`input_data/derived/`. The only scientific reduction is named coordinate
selection on the three large aggregates:

| Source checkpoint | Retained scenario/workflow coordinates | Results |
| --- | --- | --- |
| `coupling_tide_gauges.nc` | all five SSPs; wf1e, wf2e, wf3e | F1, F5, F6 |
| `coupling_n41_tide_gauges.nc` | SSP2-4.5; wf1e, wf2e, wf3e | T1, ST6 and baseline comparisons |
| `coupling_n28_exclude_amoc_tide_gauges.nc` | SSP2-4.5; wf1e, wf2e, wf3e | T2 |

All 2,000 paired samples, ten projection years, 1,031 locations, six
components, and source values are retained. There is no averaging,
quantization, resampling, or sample reshuffling. NetCDF deflate compression is
lossless. Every other selected file is copied byte-for-byte.

The derived local tree contains 2,108 files totaling 12,232,576,574 bytes (12.233 GB), recreated from the published dataset release to make repeated
notebook execution practical.

## Deliberate upstream exclusions

The canonical dataset release does not contain raw CMIP6 `tas`, `zos`, `zostoga`, `psl`,
`thetao`, `so`, `msftyz`, `msftmz`, `vo`, or `vmo` archives, nor the entire
687.548 GB retained FACTS workspace. Those are upstream of this paper's
checkpoint boundary. The separate `cmip6/` pipeline documents the CMIP6 route;
this dataset release is sufficient for the final manuscript and supplement analyses.

It also does not contain the two original Hermans et al. EffCS/TCR text files.
Those can be retrieved from DOI `10.4121/12958079.v1` into the separate ignored
`external_data/` tree when rebuilding the upstream CMIP6 scenario tables.
