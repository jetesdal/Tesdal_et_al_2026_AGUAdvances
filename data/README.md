# Practical repository data bundle

This directory contains the compact checkpoints needed by the manuscript
notebooks that can reasonably be distributed in a normal Git repository. The
bundle contains **66 files, 25,671,003 bytes (24.48 MiB)**.

| Directory | Files | Bytes | Contents |
|---|---:|---:|---|
| `auxiliary/` | 2 | 3,192,711 | Tide-gauge/grid catalogue and one-degree grid area |
| `amoc/` | 8 | 103,431 | AMOC observations, constraints, and metric tables |
| `tables/` | 13 | 161,802 | CMIP6 metadata and table-building sidecars |
| `processed/variance_ratio/` | 19 | 10,919,065 | Main-panel gridded and tide-gauge variance ratios |
| `processed/timing/` | 9 | 4,802,166 | Main-panel threshold-crossing maps |
| `processed/model_subsetting/` | 15 | 6,491,828 | TLM subset maps and model-selection checkpoints |

The exact source path, size, SHA-256 digest, role, and producer/origin for every
file are recorded in
[`repository_bundle_manifest.csv`](repository_bundle_manifest.csv). Verify a
checkout from the repository root with:

```bash
sha256sum -c data/SHA256SUMS
```

## Notebook paths

The affected notebooks discover the repository root by walking upward from the
current working directory until they find `DATA_REQUIREMENTS.md`. They then use
these repository-relative roots:

```python
AUX_DATA = PROJECT_ROOT / "data" / "auxiliary"
AMOC_DATA = PROJECT_ROOT / "data" / "amoc"
TABLE_DATA = PROJECT_ROOT / "data" / "tables"
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"
```

Consequently, bundled inputs and outputs no longer depend on the original
`/work/jet`, `/scratch/cimes`, `/home/jt7058/notebooks`, or GFDL paths. Producer
notebooks write the selected checkpoints back to the same directories used by
their consumers:

- `processing/var_ratio-gridded_ds.ipynb` -> `processed/variance_ratio/`
- `processing/var_ratio-tide_gauges.ipynb` -> `processed/variance_ratio/`
- `processing/variance_ratio_timing_ds.ipynb` -> `processed/timing/`
- `processing/tlm.gridded.ipynb` -> `processed/model_subsetting/`
- `processing/AMOC_strength*.ipynb` -> `amoc/`
- table-building notebooks and `figures/GMTSLvsGSAT.ipynb` -> `tables/`
- `figures/GMTSLvsGSATvsAMOC.ipynb` -> model-selection pickle files in
  `processed/model_subsetting/`

The selected map notebooks are configured for the bundled main-panel cases:
SSP1-2.6, SSP2-4.5, and SSP5-8.5 with workflows `wf1e`, `wf2e`, and `wf3e`.

## Scope

This is a plot-ready checkpoint bundle, not a copy of the complete FACTS
experiment archive. Multi-gigabyte coupling aggregates, Zarr stores, raw AMOC
fields, and the full supplemental map collections remain external. Notebooks
that regenerate the compact checkpoints therefore still require those large
upstream inputs; their measured requirements are documented in
[`../DATA_REQUIREMENTS.md`](../DATA_REQUIREMENTS.md).

The three `*.pkl` checkpoints were written with NumPy 2/Pandas 2 and were
successfully loaded with NumPy 2.3.3 and Pandas 2.3.3. Older Pandas releases may
not deserialize them.

## Hermans et al. columns

The `tlm_sterodynamics_cmip6_ssp*.csv` analysis checkpoints contain derived
`F`, `lambda`, `ECS`, `TCR`, and `T140` columns originating from Hermans et al.
(2021). The original `ecs_cmip6.txt` and `tcr_cmip6.txt` files are not included
in this bundle or the project Zenodo record. Fetch and verify them directly
from the original 4TU source with `python zenodo/scripts/fetch_hermans2021.py`;
see [`../zenodo/EXTERNAL_SOURCES.md`](../zenodo/EXTERNAL_SOURCES.md).
