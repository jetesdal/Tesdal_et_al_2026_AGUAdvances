# Figure notebooks

These notebooks directly render one or more figures used in the main manuscript
or supplement. Original locations are relative to
`/home/jt7058/notebooks/gfdl/251020/SeaLevel`, except where an absolute source
path is shown.

| Notebook | Original location | Manuscript result |
|---|---|---|
| `coupling_tide_gauges_proj.ipynb` | `facts/figures/coupling_tide_gauges_proj.ipynb` | Main Figure 1 |
| `variance_ratio_maps_raster.ipynb` | `facts/figures/variance_ratio_maps_raster.ipynb` | Main Figures 2–3; Supplement Figures S8–S9 |
| `variance_ratio_timing_maps.ipynb` | `facts/figures/variance_ratio_timing_maps.ipynb` | Main Figure 4; Supplement Figure S10 |
| `var_ratio_ts.ipynb` | `facts/figures/var_ratio_ts.ipynb` | Main Figure 5 |
| `GMTSLvsGSAT.ipynb` | `facts/figures/GMTSLvsGSAT.ipynb` | Main Figure 6; Supplement Figure S4 |
| `tlm_comparison.ipynb` | `facts/figures/tlm_comparison.ipynb` | Main Figure 7 |
| `GMTSLvsGSATvsAMOC.ipynb` | `facts/figures/GMTSLvsGSATvsAMOC.ipynb` | Main Figure 8 and model-subsetting inputs |
| `OceanDynTECorr.ipynb` | `facts/figures/OceanDynTECorr.ipynb` | Supplement Figure S1 |
| `dsl_median_and_std_maps-Copy1.ipynb` | `facts/figures/dsl_median_and_std_maps-Copy1.ipynb` | Supplement Figure S2 |
| `barystatic_sl_median_and_std_maps.ipynb` | `facts/figures/barystatic_sl_median_and_std_maps.ipynb` | Supplement Figure S3 |
| `var_decomp_sterodynamics.ipynb` | `facts/figures/var_decomp_sterodynamics.ipynb` | Supplement Figure S5 |
| `dsl_frac.ipynb` | `facts/figures/dsl_frac.ipynb` | Supplement Figure S6 |
| `AMOC_strength_scatter_plots.ipynb` | `facts/figures/AMOC_strength_scatter_plots.ipynb` | Earlier AMOC figure version retained for provenance |
| `AMOC_strength_scatter_plots_psi26N_vs_psi_vs_dpsi_perdegC.ipynb` | `/home/jt7058/notebooks/AMOC_strength_scatter_plots_psi26N_vs_psi_vs_dpsi_perdegC.ipynb` | Revised Supplement Figure S7 |
| `FACTS_model_subsetting.ipynb` | `facts/figures/FACTS_model_subsetting.ipynb` | Supplement Figures S11–S12 and Tables S4–S5 |

The mapping was established from code, output filenames, notebook output images,
and the final rendered figures. See `../ANALYSIS_REPRODUCTION.md` for external
input requirements and AMOC method notes.

For portable reproduction, extract both archives from the one canonical record
into `../zenodo_data/source/` and run `build_analysis_data.py` as described in
[`../zenodo/README.md`](../zenodo/README.md). Every notebook listed above reads
from the locally derived tree; the runner gives each notebook a separate output
directory below `../reproduced/figures/`. The exact per-result input contract is
[`../zenodo/RESULT_COVERAGE.csv`](../zenodo/RESULT_COVERAGE.csv).
