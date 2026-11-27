# Committed CMIP6 data

This directory contains the lightweight data needed to inspect the processing
results and run the scalar branches of the final FACTS export without access to
the complete upstream workspace.

## Inventory

| Directory | Files | Approximate size | Role |
| --- | ---: | ---: | --- |
| `annual/gsat/` | 206 NetCDF | 2.4 MB | Annual, dedrifted global surface-air-temperature anomalies |
| `annual/gmtsl/` | 184 NetCDF | 2.1 MB | Annual, dedrifted global-mean thermosteric sea-level anomalies |
| `auxiliary/` | 3 | 3.7 MB | FACTS location list and two 1-degree grid-area files |
| `summaries/` | 10 CSV | 2.7 MB | GSAT and GMTSL tables for five SSP scenarios |
| `observations/` | 1 CSV | 11 KB | Dangendorf et al. (2024) comparison series used by the GMTSL notebook |

`SHA256SUMS` records a checksum for every copied data file.

## Provenance

The files were copied from the retained workflow snapshot without modifying
the scientific data.

Source mappings:

- `work/data/cmip/slevel/*_gsat_annual.nc` -> `annual/gsat/`
- `work/data/cmip/slevel/*_gmtsl_annual.nc` -> `annual/gmtsl/`
- `work/facts/location.lst` -> `auxiliary/location.lst`
- `work/facts/grid_area_global_1x1*.nc` -> `auxiliary/`
- `work/data/cmip6_gsat_global_ssp*.csv` -> `summaries/`
- `work/data/cmip6_gmtsl_global_ssp*.csv` -> `summaries/`
- `work/sldata/dangendorf2024_gmsl_budg.csv` -> `observations/`

## Notebook path contract

The edited core notebooks locate the repository's `cmip6/` directory at run
time and build paths beneath `DATA_DIR`. In particular:

- `tas_intercomparison.ipynb` reads and writes `annual/gsat/` and writes GSAT
  CSVs to `summaries/`.
- `zostoga_intercomparison.ipynb` reads and writes `annual/gmtsl/`, reads the
  observational CSV, and writes GMTSL CSVs to `summaries/`.
- `facts_grid_area_1x1.ipynb` reads `auxiliary/location.lst` and writes both
  grid-area NetCDF files back to `auxiliary/`.
- `zos_intercomparison.ipynb` and `psl_intercomparison.ipynb` read the local
  location list.
- `ibe_correction.ipynb` reads the local longitude-shifted grid-area file.
- `Export_to_FACTS.ipynb` reads GSAT and GMTSL here and writes FACTS-ready files
  beneath `facts/`.

## Input archive for FACTS projections

The full CMIP6 input for rerunning the FACTS projections is a separate
download from the repository and this supporting-data package.

| Property | Value |
| --- | --- |
| Filename | `tlm_sterodynamics_cmip6_v20221106_data.tgz` |
| Zenodo | [Dataset release — available after publication](https://doi.org/10.5281/zenodo.23748983) |
| Drive mirror | [Verified input archive](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view) |
| Size | 16,642,680,561 bytes |
| SHA-256 | `f3bd379428af2e2d337976da6d234e29cf4fa9ccfd335e6d8d4fca499b3e9390` |

The archive extracts to `cmip6/tas/`, `cmip6/zostoga/`, and `cmip6/zos/`.
See the [input-archive instructions](https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances/blob/main/cmip6/TLM_INPUT_DATA.md)
for checksum verification and pipeline settings.

## Data not committed

Monthly CMIP6 stores and gridded annual `zos`, `psl`, and `zos_ibe` fields are
not included. The reproduction-critical uncommitted intermediates total
2,915,714,383,786 bytes (2.916 TB; 2.652 TiB). Put the spatial files outside the source repository and set `CMIP6_SPATIAL_DATA_DIR`. The default placeholder is
`external/spatial/`, whose contents are ignored by version control. `CMIP6_ZOS_IBE_DIR` can
override the Step 4 location for corrected `zos` specifically.

See the [external data inventory](https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances/blob/main/cmip6/EXTERNAL_DATA_INVENTORY.md) for the
complete inventory, totals, publication-size assessment, category CSV, and 4,406-file
manifest.
