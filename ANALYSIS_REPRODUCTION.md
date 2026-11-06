# Manuscript analysis and reproduction map

This inventory maps the analysis notebooks retained in this repository to the
figures and tables in the merged manuscript PDF and manuscript source.

The selected notebooks are copied into:

- `processing/`: intermediate FACTS, variance, TLM, and AMOC processing
- `figures/`: notebooks that directly render manuscript or supplement figures
- `tables/`: notebooks that calculate or assemble manuscript tables

The notebooks retain their stored outputs and most of their provenance state.
All final-result notebooks resolve inputs from the local derived-data tree and
write to repository-local reproduction directories. The canonical source archives and derivation script replace cluster-specific final-analysis paths.

## Overall analysis flow

1. The existing `cmip6/` pipeline processes CMIP6 climate and sea-level fields.
   Those notebooks are not duplicated here. Their construction
   of the scenario summary tables merges the two Hermans et al. (2021)
   EffCS/TCR files available from DOI `10.4121/12958079.v1`.
2. FACTS projection experiments use those processed inputs. The selected original
   FACTS analysis checkpoints required by the paper are published in the single
   canonical dataset release; the complete upstream experiment workspace is not a
   reproduction prerequisite.
3. The notebooks in `processing/` aggregate coupling diagnostics, total-local-
   mean (TLM) fields, variance ratios, timing diagnostics, and AMOC metrics.
4. The notebooks in `figures/` and `tables/` consume those products and the
   FACTS experiment outputs to produce the manuscript results.

## Main manuscript

| Result | Notebook(s) |
|---|---|
| Figure 1, example FACTS projections at tide gauges | `figures/coupling_tide_gauges_proj.ipynb` |
| Figure 2, 2050 sterodynamic variance-ratio maps | `figures/variance_ratio_maps_raster.ipynb` |
| Figure 3, 2100 sterodynamic variance-ratio maps | `figures/variance_ratio_maps_raster.ipynb` |
| Figure 4, year when local uncertainty exceeds global uncertainty | `figures/variance_ratio_timing_maps.ipynb` |
| Figure 5, variance-ratio time series | `figures/var_ratio_ts.ipynb` |
| Figure 6, GSAT, GMTSL, and AMOC relationships | `figures/GMTSLvsGSAT.ipynb` |
| Figure 7, TLM subsetting example | `figures/tlm_comparison.ipynb` |
| Figure 8, constrained FACTS model subsetting | `figures/GMTSLvsGSATvsAMOC.ipynb` |
| Table 1, 2050 sea-level ranges | `tables/SLR_comparion_TG_table.ipynb` |
| Table 2, 2100 constrained sea-level ranges | `tables/SLR_comparion_TG_table_USEC.ipynb`, `tables/SLR_comparion_TG_table_EU.ipynb` |

The historical notebook names and embedded figures were checked against the
rendered manuscript figures. Those original image matches exceeded 0.98
correlation for Figures 1–5, 7, and 8. Figure 6's stored output predates some
final layout revisions. Figure 8 and Figures S11–S12 now use the paper's revised
AMOC selection described below; their corrected renders are verified by
execution and ensemble membership, rather than by matching the earlier images.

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
| Table S2, AMOC reanalysis estimates | Manually encoded in `supplement.tex`; no dedicated producer notebook was found |
| Table S3, FACTS workflow catalogue | Manually encoded in `supplement.tex`; no analysis notebook is required |
| Tables S4–S5, model inclusion/exclusion | `figures/GMTSLvsGSATvsAMOC.ipynb`, `figures/FACTS_model_subsetting.ipynb`, and the AMOC constraint notebooks |
| Table S6, baseline 2100 sea-level ranges | `tables/SLR_comparion_TG_table_USEC.ipynb` and `tables/SLR_comparion_TG_table_EU.ipynb` |

## AMOC constraint lineage

### Paper selection consistency correction

The final AMOC selection starts from the 28 models with AMOC diagnostics and
excludes the five models in `dataset/reference_tables/supplement_table_s5_amoc_subset.csv`,
leaving 23 models. The 41-model baseline remains the comparison ensemble;
13 baseline models without the diagnostics are tracked separately from the
five models rejected by the AMOC constraint.

`figures/GMTSLvsGSATvsAMOC.ipynb` and `figures/FACTS_model_subsetting.ipynb`
now read `onemodule.tlm.{scenario}.n28.exclude.amoc` outputs and corresponding
gridded products for the AMOC branch. They read the five constraint exclusions
from Table S5. The experiment configurations and dataset specification include
only the selections used by the paper's main or supporting results.

Main Table 2 already reads `coupling_n28_exclude_amoc_tide_gauges.nc`, while
Tables 1 and S6 use the 41-model baseline. The curated SSP245 coupling
configuration now matches the 23-model sterodynamic outputs in that aggregate.
Its generated workflow names also use the correct `n28` experiment prefix.
The paper experiment inventory groups the 28 experimental setups with their
tide-gauge and 1° grid evaluations, linking each setup to its main-paper or
supporting-information results.

The corrected experiment inventory, configuration hashes, and transformation
audit are in [experiments/](experiments/README.md). Targeted figure execution
and numerical table comparison reports are under
`reproduced/amoc_consistency/`. This correction does not establish that the
revised figures are pixel-identical to the archived manuscript images.

The AMOC calculation notebooks are self-contained: formulas, input selection, and numerical steps are shown directly in their cells. The retained notebooks are:
1. `processing/amoc_strength_metrics.ipynb` calculates the CMIP6 present-day AMOC
   metrics.
2. `processing/AMOC_strength_constraint.ipynb` compares Laplace, Gaussian, and equal
   weights with the calculation included directly in the notebook. It writes `weighting_sensitivity.csv` under
   `reproduced/processing/`, leaving the archived constraints CSV unchanged.
3. `processing/AMOC_strength_constraint_Laplace.ipynb` is the clean final
   calculation for the selected Laplace case. Its stored output gives
   present-day AMOC strength `20.477 +/- 0.817 Sv`, constrained weakening
   `-2.595 +/- 0.825 Sv per degree C`, and a 5–95% interval of
   `[-4.003, -1.187] Sv per degree C`.
4. `figures/AMOC_strength_scatter_plots_psi26N_vs_psi_vs_dpsi_perdegC.ipynb`
   retains the original Figure S7 plotting code and saved figure outputs at the author's request. Its stored outputs are not a fresh validation of the constraint calculation.

The other top-level `AMOC_*.ipynb` notebooks were reviewed but not copied:
`AMOC_strength_constraint_perdegC.ipynb` is an earlier expanded constraint
version, `AMOC_strength_scatter_plot_psi_vs_dpsi_perdegC.ipynb` and
`AMOC_strength_vs_dpsi_perdegC.ipynb` are preliminary single-panel plots, and
`AMOC_strength_scatter_plots_psi26N_bs_psi_vs_dpsi.ipynb` is the earlier
non-temperature-normalized two-panel version. Their required final calculations
are represented by the clean Laplace and revised Figure S7 notebooks above.

## Existing CMIP6 work skipped

The destination's `cmip6/` directory already represents the CMIP6 processing
pipeline for fields such as `tas`, `zos`, `zostoga`, `psl`, inverse-barometer
corrections, intercomparison assembly, and export. None of its 51 notebook
basenames were recopied into `processing/`, `figures/`, or `tables/`.

The AMOC notebooks retained in `processing/` cover a separate overturning-
strength branch that is not represented in that destination pipeline.

## Reproducibility notes and external prerequisites

- The paper constraint uses Laplace weights, `exp(-abs(delta)/s)`, and the Kish
  standard error of the weighted mean. The supplement has been corrected to
  describe those formulas; the duplicate `psise` equations have been removed.
- The original Figure S7 notebook is preserved. Its regression cells pool scenarios
  and average members, and its saved final interval does not follow from a fresh
  top-to-bottom execution. Its density uses a normal distribution, whereas the
  final constraint notebook uses Student-t quantiles. These plotting issues remain
  separate from the reproducible numerical constraint.
- The final calculation uses the day-weighted annual-mean 2005–2015 RAPID
  estimate, `17.019721 Sv`. The restored original Figure S7 code uses a separate
  2005–2014 reference and labels `17.2 Sv`. The supplement caption currently
  states `17.02 Sv`; it must be reconciled with the retained image before publication.
- The archived predictor CSVs are not regenerated from raw CMIP6 fields here.
  Some upstream metric code uses `south = 20` (20N), whereas the manuscript
  describes a 20S boundary. The exact producer of the predictor CSV and the
  reanalysis-product version mapping still require a separate provenance audit.
  No latitude-domain change is inferred from the successful constraint rebuild.
- The older `figures/AMOC_strength_scatter_plots.ipynb` reads
  `AMOC_strength_metrics_CMIP6_n40_historical_1993to2010.csv` and
  `AMOC_strength_ocean_reanalysis_1993to2010_1993to2010.csv` from
  `data/amoc/`. `processing/amoc_strength_metrics.ipynb` writes the former; the exact
  producer of the latter was not found.
- The clean AMOC workflow also consumes `amoc_26N_time_series.csv`,
  `CMIP6_AMOC_and_GSAT_change_1993to2010_2071to2100.csv`, and
  `facts/figures/CMIP6_table_interim.csv`; all three sidecar inputs are now
  included under `data/amoc/` or `data/tables/`.
- `figures/GMTSLvsGSAT.ipynb` reads the two AMOC-efficiency metric CSVs
  from `data/amoc/`. They are included, although no producer for those exact
  files was found in the source tree.
- The final Table S1 file, `CMIP6_models_latex_table_n41.csv`, is included
  under `data/tables/`; it is assembled from sidecar data and is not written by
  a single source notebook.
- The original Hermans et al. `ecs_cmip6.txt` and `tcr_cmip6.txt` inputs are
  not redistributed. The upstream `zostoga_analysis.ipynb` and
  `zostoga_vs_gsat.ipynb` notebooks read them before constructing the scenario
  tables. A pinned publisher download and validation recipe is documented in
  `dataset/EXTERNAL_SOURCES.md`.
- All executable cells in the publication notebooks use the local derived-data
  root or repository-local output directories.

The canonical analysis-checkpoint archives make every final plotting and table
stage portable, covering the analysis-checkpoint boundary only. The
multi-terabyte raw CMIP6 and complete FACTS module workflow cannot be rerun
from this repository alone.
