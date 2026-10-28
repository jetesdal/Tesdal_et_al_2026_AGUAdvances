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
| `exclude_cmip_models.ipynb` | Apply model-exclusion selections |

## AMOC acquisition and metrics

| Notebook | Role |
|---|---|
| `overturning_pyesgf_dload.ipynb` | Discover and download overturning data |
| `pyesgf_overturning.ipynb` | Process overturning data |
| `pangeo_overturning_from_vo.ipynb` | Derive overturning from meridional velocity |
| `amoc_strength.ipynb` | Calculate AMOC-strength metrics |
| `AMOC_strength_26N.ipynb` | Calculate AMOC strength near 26°N |
| `amoc_strength_metrics.ipynb` | Assemble present-day CMIP6 AMOC metrics |
| `AMOC_strength_constraint.ipynb` | Explore reanalysis weighting and write the constraint table |
| `AMOC_strength_constraint_Laplace.ipynb` | Reproduce the final Laplace-weighted constraint and 5–95% range |

The AMOC branch is retained here because it is separate from the CMIP6
preparation pipeline. Compact sidecar CSV files are included in the canonical
supporting-data archive and mirrored under [data/amoc/](../data/amoc/).

The input requirements and product footprint are documented in
[DATA_REQUIREMENTS.md](../DATA_REQUIREMENTS.md). Product-class totals are in
[data/processing_output_inventory.csv](../data/processing_output_inventory.csv).

The checkpoint boundary is defined in
[dataset/config/dataset_spec.json](../dataset/config/dataset_spec.json).
`dataset/scripts/build_analysis_data.py` creates `input_data/derived/`.
Retained processing notebooks read from that portable root and write generated
products below `reproduced/processing/`.
