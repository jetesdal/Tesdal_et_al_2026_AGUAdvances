# Canonical source data and derivation

## Publication boundary

The two analysis-checkpoint archives contain **1,717 unique files totaling
34,045,527,382 bytes (34.046 GB)** before archive compression.

| Release archive | Files | Bytes | Purpose |
| --- | ---: | ---: | --- |
| FACTS checkpoints | 845 | 33,978,067,224 | Experiment configurations, full aggregates, plot-ready products, selected experiment outputs, and FaIR samples |
| Supporting checkpoints | 872 | 67,460,158 | CMIP6-derived series, AMOC products, observations, metadata, and table references |
| **Total** | **1,717** | **34,045,527,382** | Canonical analysis-checkpoint dataset |

These values are generated in `manifests/SOURCE_BUILD_SUMMARY.json`; membership
and SHA-256 values are in `manifests/SOURCE_MANIFEST.csv` and
`manifests/SOURCE_SHA256SUMS`.

The separate `tlm_sterodynamics_cmip6_v20221106_data.tgz` archive is also
distributed with this release for rerunning the FACTS TLM/XTLM experiments.
Its 882 CMIP6 NetCDF inputs total 22,983,322,418 uncompressed bytes; the
compressed archive is 16,642,680,561 bytes. These upstream model inputs are
outside the analysis-checkpoint totals and manifests above. Their archive
checksum and staging instructions are in `TLM_INPUT_DATA.md`, supplied with
the download and maintained in the repository's `cmip6/` directory.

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
These complete aggregates are the inputs to the scenario and workflow
selection in `build_analysis_data.py`.

## Supporting checkpoint collection

Supporting files are physically separate from the FACTS archive and included
in the same dataset release:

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

The ECCO and RAPID inputs are observation and reanalysis products. Cite their
original datasets as well as the paper dataset when using these inputs; their
original records identify the applicable licenses.

The CMIP6 dynamic sea-level comparison grid is a derived output of this
study's processing.
[`processing/cmip6_dsl_comparison.ipynb`](https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances/blob/main/processing/cmip6_dsl_comparison.ipynb)
documents the upstream calculation. It uses
SSP2-4.5, the 1986–2005 baseline and 2081–2100 future period, and the
22-model/member selection listed in the notebook. Rebuilding it requires the
upstream FACTS CMIP6
module inputs and supplemental annual spatial fields described in
[`processing/README.md`](https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances/blob/main/processing/README.md). The regenerated output is
written under `reproduced/processing/cmip6_dsl_comparison/`; the retained
source checkpoint is not overwritten. Use the included comparison grid for
the Figure S2 reproduction workflow;
recalculating that grid requires the additional upstream spatial inputs.
The upstream recipe has not been validated numerically against the included grid.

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

The derived local tree contains 2,108 files totaling 12,232,577,648 bytes (12.233 GB), recreated from the two analysis archives to make repeated
notebook execution practical.

## Deliberate upstream exclusions

The release includes the processed FACTS-ready CMIP6 `tas`, `zos`, and `zostoga`
inputs in the separate versioned archive described above. It excludes the full
multi-terabyte collection of raw CMIP6 fields and intermediate products used to
prepare those inputs, including additional `psl`, `thetao`, `so`, `msftyz`,
`msftmz`, `vo`, and `vmo` fields. It also excludes the entire 687.548 GB retained
FACTS workspace. The separate `cmip6/` pipeline documents that upstream route.
The two analysis-checkpoint archives are sufficient for the final manuscript
and supplement analyses.

It also does not contain the two original Hermans et al. EffCS/TCR text files.
Those can be retrieved from DOI `10.4121/12958079.v1` into the separate ignored
`external_data/` tree when rebuilding the upstream CMIP6 scenario tables.
