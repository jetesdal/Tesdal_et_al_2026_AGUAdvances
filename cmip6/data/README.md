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

The completed `facts/` tree is then packaged for FACTS TLM/XTLM. The exact
Tesdal-study input is
[`tlm_sterodynamics_cmip6_v20221106_data.tgz`](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view),
downloaded separately rather than stored in the source repository. See
[`../TLM_INPUT_DATA.md`](../TLM_INPUT_DATA.md) for its verified checksum,
archive layout, and pipeline settings.

## Data not committed

Monthly CMIP6 stores and gridded annual `zos`, `psl`, and `zos_ibe` fields are
not included. The reproduction-critical uncommitted intermediates total
2,915,714,383,786 bytes (2.916 TB; 2.652 TiB). Put the spatial files outside the source repository and set `CMIP6_SPATIAL_DATA_DIR`. The default placeholder is
`external/spatial/`, whose contents are ignored by version control. `CMIP6_ZOS_IBE_DIR` can
override the Step 4 location for corrected `zos` specifically.

See [`../EXTERNAL_DATA_INVENTORY.md`](../EXTERNAL_DATA_INVENTORY.md) for the
complete inventory, totals, publication-size assessment, category CSV, and 4,406-file
manifest.
