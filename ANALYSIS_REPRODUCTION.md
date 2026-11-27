# Manuscript analysis and reproduction map

Use this map to find the notebooks and inputs for each paper result.

- `processing/`: FACTS, variance, TLM, and AMOC calculations.
- `figures/`: main-paper and supplementary figure notebooks.
- `tables/`: table calculations.
- `cmip6/`: upstream CMIP6 acquisition and preprocessing.

For figures and tables, download `tesdal26_facts_output.tgz` and
`tesdal26_supporting_data.tgz` from
[Zenodo](https://doi.org/10.5281/zenodo.23748983), then follow
[dataset/README.md](dataset/README.md). The release also includes a separate
[CMIP6 input archive](cmip6/TLM_INPUT_DATA.md) for rerunning FACTS experiments.
The current Zenodo draft remains unpublished; public downloads become available
after publication. The plotting and table notebooks read `input_data/derived/`
and write their results under `reproduced/`.

## Main manuscript

| Result | Notebook(s) |
|---|---|
| Figure 1, example FACTS projections at tide gauges | `figures/coupling_tide_gauges_proj.ipynb` |
| Figure 2, 2050 sterodynamic variance-ratio maps | `figures/variance_ratio_maps_raster.ipynb` |
| Figure 3, 2100 sterodynamic variance-ratio maps | `figures/variance_ratio_maps_raster.ipynb` |
| Figure 4, decade when the sterodynamic variance ratio falls below 0.5 | `figures/variance_ratio_timing_maps.ipynb` |
| Figure 5, variance-ratio time series | `figures/var_ratio_ts.ipynb` |
| Figure 6, GSAT, GMTSL, and AMOC relationships | `figures/GMTSLvsGSAT.ipynb` |
| Figure 7, TLM subsetting example | `figures/tlm_comparison.ipynb` |
| Figure 8, constrained FACTS model subsetting | `figures/GMTSLvsGSATvsAMOC.ipynb` |
| Table 1, 2050 sea-level ranges | `tables/SLR_comparion_TG_table.ipynb` |
| Table 2, 2100 constrained sea-level ranges | `tables/SLR_comparion_TG_table_USEC.ipynb`, `tables/SLR_comparion_TG_table_EU.ipynb` |

## Supplement

| Result | Notebook(s) or status |
|---|---|
| Figure S1, ocean-dynamic/thermosteric correlation | `figures/OceanDynTECorr.ipynb` |
| Figure S2, sterodynamic projection maps | `figures/dsl_median_and_std_maps-Copy1.ipynb` |
| Figure S3, barystatic projection maps | `figures/barystatic_sl_median_and_std_maps.ipynb` |
| Figure S4, GSAT and GMTSL outliers | `figures/GMTSLvsGSAT.ipynb` |
| Figure S5, sterodynamic variance decomposition | `figures/var_decomp_sterodynamics.ipynb` |
| Figure S6, dynamic sea-level fraction | `figures/dsl_frac.ipynb` |
| Figure S7, AMOC strength and observational constraint | `figures/AMOC_strength_scatter_plots_psi26N_vs_psi_vs_dpsi_perdegC.ipynb` |
| Figures S8–S9, raster variance-ratio maps | `figures/variance_ratio_maps_raster.ipynb` |
| Figure S10, variance-ratio threshold-crossing decade | `figures/variance_ratio_timing_maps.ipynb` |
| Figures S11–S12, alternative model-subsetting diagnostics | `figures/FACTS_model_subsetting.ipynb` |
| Table S1, CMIP6 model specifications | `tables/facts_tlm_cmip6_models_table.ipynb`, `tables/CMIP6_Source_IDs.ipynb`, `tables/ECS_vs_tas_fit.ipynb`, and `tables/latex_table_output_processing.ipynb`; final LaTeX assembly is manual |
| Table S2, AMOC reanalysis estimates | Values tabulated in `supplement.tex` |
| Table S3, FACTS workflow catalogue | Workflow definitions tabulated in `supplement.tex` |
| Tables S4–S5, model inclusion/exclusion | `figures/GMTSLvsGSATvsAMOC.ipynb`, `figures/FACTS_model_subsetting.ipynb`, and the AMOC constraint notebooks |
| Table S6, baseline 2100 sea-level ranges | `tables/SLR_comparion_TG_table_USEC.ipynb` and `tables/SLR_comparion_TG_table_EU.ipynb` |

## AMOC calculations and model selection

The baseline includes 41 models. The AMOC constraint uses the 28 models with
AMOC diagnostics, excluding the five listed in
`dataset/reference_tables/supplement_table_s5_amoc_subset.csv`, leaving 23.
Models without AMOC diagnostics are distinct from models rejected by the constraint.

| Notebook | Purpose |
|---|---|
| `processing/amoc_strength_metrics.ipynb` | Present-day CMIP6 AMOC metrics |
| `processing/AMOC_strength_constraint_Laplace.ipynb` | Step-by-step paper constraint using Laplace weights, the Kish standard error, and a Student-t predictive interval |
| `processing/AMOC_strength_constraint.ipynb` | Comparison of Laplace, Gaussian, and equal weights |
| `figures/AMOC_strength_scatter_plots_psi26N_vs_psi_vs_dpsi_perdegC.ipynb` | Two-panel Figure S7 |

The calculation notebooks are self-contained. The Laplace calculation gives
present-day AMOC strength `20.477 +/- 0.817 Sv`, constrained weakening
`-2.595 +/- 0.825 Sv per degree C`, and a 5–95% interval of
`[-4.003, -1.187] Sv per degree C`.

Figure 8 and Figures S11–S12 use `onemodule.tlm.{scenario}.n28.exclude.amoc`
outputs. Table 2 uses `coupling_n28_exclude_amoc_tide_gauges.nc`; Tables 1 and S6
use the 41-model baseline. See [experiments/](experiments/README.md) for scenarios,
workflows, locations, and configuration files.

## Inputs and scope

The Zenodo archives contain the analysis checkpoints needed by the figure and
table notebooks. They do not contain the multi-terabyte raw CMIP6 fields or the
complete upstream FACTS workspace. The separate [CMIP6 guide](cmip6/README.md)
describes upstream processing.

The AMOC calculation reads `amoc_26N_time_series.csv`,
`AMOC_strength_ocean_reanalysis_1993to2010_1993to2010.csv`, and
`CMIP6_AMOC_and_GSAT_change_1993to2010_2071to2100.csv` under `data/amoc/`,
and `CMIP6_table_interim.csv` under `data/tables/` in the local input tree.

The CMIP6 comparison grid used in Figure S2d is included in the dataset.
`processing/cmip6_dsl_comparison.ipynb` describes its calculation from upstream
spatial fields; those additional fields are not required to plot Figure S2.

The Hermans et al. (2021) EffCS/TCR inputs are required only for upstream
CMIP6 table calculations. Their download instructions and checksums are in
[dataset/EXTERNAL_SOURCES.md](dataset/EXTERNAL_SOURCES.md).

## Numerical interpretation

The paper constraint uses Laplace weights, `exp(-abs(delta)/s)`, and the Kish
standard error of the weighted mean. Its RAPID input is the day-weighted
annual-mean 2005–2015 estimate, `17.019721 Sv`.

The Figure S7 notebook contains scenario/member averaging and a normal density,
while the final constraint notebook selects SSP5-8.5 and one member per model
and uses Student-t interval quantiles. Its saved interval and plotted RAPID
reference should therefore not be substituted for the final calculation outputs.

The predictor CSVs contain precomputed AMOC diagnostics. Some upstream metric
cells use a 20N boundary, whereas the manuscript describes a 20S boundary;
the checkpoint calculation alone does not resolve this domain difference.
