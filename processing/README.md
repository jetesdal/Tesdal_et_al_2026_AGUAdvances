# Processing notebooks

These notebooks produce intermediate inputs used by the manuscript figure and
table notebooks.

## FACTS coupling and diagnostic products

| Notebook | Role |
|---|---|
| `coupling_tide_gauges.ipynb` | Aggregate FACTS coupling results at tide gauges |
| `coupling_gridded_to_zarr.ipynb` | Convert gridded coupling results to Zarr |
| `coupling_gridded_ds.ipynb` | Assemble gridded coupling datasets |
| `var_ratio-tide_gauges.ipynb` | Calculate local/global variance ratios at tide gauges |
| `var_ratio-gridded_ds.ipynb` | Calculate gridded variance-ratio datasets |
| `variance_ratio_timing_ds.ipynb` | Calculate the first threshold-crossing year |
| `tlm.gridded.ipynb` | Assemble gridded total-local-mean products |

## CMIP6 dynamic sea-level comparison

[`cmip6_dsl_comparison.ipynb`](cmip6_dsl_comparison.ipynb) calculates the comparison
grid used in Supplement Figure S2d. It calculates
SSP2-4.5 dynamic sea-level change as the 2081–2100 mean minus the 1986–2005
mean, using the 22-model/member selection listed in the notebook.

This upstream producer requires the FACTS CMIP6 module inputs, with historical
and SSP2-4.5 fields, and supplemental annual spatial fields. Set
`FACTS_MODULE_DATA_DIR` to the module input root (default `cmip6/data/facts/`)
and `CMIP6_SPATIAL_DATA_DIR` to the supplemental spatial root (default
`cmip6/data/external/spatial/`). These full spatial inputs are separate from
the compact analysis checkpoints included in the dataset release.

The notebook writes
`reproduced/processing/cmip6_dsl_comparison/CMIP6_FACTS_ssp245_global_dsl_change_2081to2100_ref_1986to2005.nc`.
It does not overwrite the retained source checkpoint. This upstream calculation
requires spatial inputs beyond the Zenodo checkpoints.
For Figure S2 reproduction, use the comparison grid included in the Zenodo dataset.
The upstream recipe has not been validated numerically against that grid.

## AMOC acquisition and metrics

| Notebook | Role |
|---|---|
| `overturning_pyesgf_dload.ipynb` | Discover and download overturning data |
| `pyesgf_overturning.ipynb` | Process overturning data |
| `pangeo_overturning_from_vo.ipynb` | Derive overturning from meridional velocity |
| `amoc_strength.ipynb` | Calculate AMOC-strength metrics |
| `AMOC_strength_26N.ipynb` | Calculate AMOC strength near 26°N |
| `amoc_strength_metrics.ipynb` | Assemble present-day CMIP6 AMOC metrics |
| `AMOC_strength_constraint.ipynb` | Self-contained comparison of Laplace, Gaussian, and equal weights |
| `AMOC_strength_constraint_Laplace.ipynb` | Show each step of the final Laplace-weighted constraint and 5–95% range |

The AMOC branch is retained here because it is separate from the CMIP6
preparation pipeline. Compact sidecar CSV files are included in the canonical
supporting-data archive and mirrored under [data/amoc/](../data/amoc/).

The paper input requirements and dataset sizes are documented in
[DATA_REQUIREMENTS.md](../DATA_REQUIREMENTS.md).

The checkpoint boundary is defined in
[dataset/config/dataset_spec.json](../dataset/config/dataset_spec.json).
`dataset/scripts/build_analysis_data.py` creates `input_data/derived/`.
Processing notebooks that consume the released checkpoints read from that
portable root and write generated products below `reproduced/processing/`.
The comparison producer above instead reads its separate upstream spatial
inputs.
