# Processing notebooks

These notebooks produce intermediate inputs used by the manuscript figure and
table notebooks. They were copied from the indicated locations below the source
root `/home/jt7058/notebooks/gfdl/251020/SeaLevel`, except where an absolute
source path is shown.

## FACTS coupling and diagnostic products

| Notebook | Original location | Role |
|---|---|---|
| `coupling_tide_gauges.ipynb` | `facts/coupling_tide_gauges.ipynb` | Aggregate FACTS coupling results at tide gauges |
| `coupling_gridded_to_zarr.ipynb` | `facts/coupling_gridded_to_zarr.ipynb` | Convert gridded coupling results to Zarr |
| `coupling_gridded_ds.ipynb` | `facts/coupling_gridded_ds.ipynb` | Assemble gridded coupling datasets |
| `var_ratio-tide_gauges.ipynb` | `facts/var_ratio-tide_gauges.ipynb` | Calculate local/global variance ratios at tide gauges |
| `var_ratio-gridded_ds.ipynb` | `facts/var_ratio-gridded_ds.ipynb` | Calculate gridded variance-ratio datasets |
| `variance_ratio_timing_ds.ipynb` | `facts/variance_ratio_timing_ds.ipynb` | Calculate the first threshold-crossing year |
| `tlm.gridded.ipynb` | `facts/tlm.gridded.ipynb` | Assemble gridded total-local-mean products |
| `exclude_cmip_models.ipynb` | `facts/exclude_cmip_models.ipynb` | Apply the model-exclusion selections |

## AMOC acquisition and metrics

| Notebook | Original location | Role |
|---|---|---|
| `overturning_pyesgf_dload.ipynb` | `cmip/overturning_pyesgf_dload.ipynb` | Discover/download overturning data through ESGF |
| `pyesgf_overturning.ipynb` | `cmip/esgf/pyesgf_overturning.ipynb` | ESGF overturning data workflow |
| `pangeo_overturning_from_vo.ipynb` | `cmip/pangeo_overturning_from_vo.ipynb` | Derive overturning from meridional velocity |
| `amoc_strength.ipynb` | `cmip/esgf/amoc_strength.ipynb` | Calculate AMOC-strength metrics |
| `AMOC_strength_26N.ipynb` | `cmip/esgf/AMOC_strength_26N.ipynb` | Calculate AMOC strength near 26 degrees N |
| `AMOC_strength.ipynb` | `/home/jt7058/notebooks/AMOC_strength.ipynb` | Assemble present-day CMIP6 AMOC metrics |
| `AMOC_strength_constraint.ipynb` | `/home/jt7058/notebooks/AMOC_strength_constraint.ipynb` | Explore reanalysis weighting cases and write the constraint table |
| `AMOC_strength_constraint_Laplace.ipynb` | `/home/jt7058/notebooks/AMOC_strength_constraint_Laplace.ipynb` | Reproduce the final Laplace-weighted AMOC constraint and 5–95% range |

The AMOC branch was retained because it is not present in the destination's
existing `cmip6/` notebook pipeline. Its compact sidecar CSV files are included
under [`../data/amoc/`](../data/README.md) and referenced through
repository-relative paths.

The input datasets, measured processing-product footprint, output naming
patterns, and GitHub checkpoint recommendations are documented in
[../DATA_REQUIREMENTS.md](../DATA_REQUIREMENTS.md). Machine-readable product
class totals are in
[../data/processing_output_inventory.csv](../data/processing_output_inventory.csv).
The selected plot-ready outputs actually included in the repository are listed
in [../data/repository_bundle_manifest.csv](../data/repository_bundle_manifest.csv).

The publishable checkpoint boundary is defined in
[`../zenodo/config/dataset_spec.json`](../zenodo/config/dataset_spec.json).
The public reproduction pipeline begins with the original checkpoints from the
one canonical Zenodo record. `build_analysis_data.py` performs the required
distillation into `../zenodo_data/derived/`. Retained processing notebooks use
that portable root and configurable output directories below
`../reproduced/processing/`; no final-result notebook needs the original FACTS
or cluster workspace. Raw CMIP6 acquisition
remains documented separately under `../cmip6/` and is not duplicated in the
Zenodo checkpoint collection.
