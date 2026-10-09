# Figure notebooks

These notebooks render the figures used in the main manuscript and supplement.

| Notebook | Manuscript result |
|---|---|
| `coupling_tide_gauges_proj.ipynb` | Main Figure 1 |
| `variance_ratio_maps_raster.ipynb` | Main Figures 2–3; Supplement Figures S8–S9 |
| `variance_ratio_timing_maps.ipynb` | Main Figure 4; Supplement Figure S10 |
| `var_ratio_ts.ipynb` | Main Figure 5 |
| `GMTSLvsGSAT.ipynb` | Main Figure 6; Supplement Figure S4 |
| `tlm_comparison.ipynb` | Main Figure 7 |
| `GMTSLvsGSATvsAMOC.ipynb` | Main Figure 8 and model-subsetting inputs |
| `OceanDynTECorr.ipynb` | Supplement Figure S1 |
| `dsl_median_and_std_maps-Copy1.ipynb` | Supplement Figure S2 |
| `barystatic_sl_median_and_std_maps.ipynb` | Supplement Figure S3 |
| `var_decomp_sterodynamics.ipynb` | Supplement Figure S5 |
| `dsl_frac.ipynb` | Supplement Figure S6 |
| `AMOC_strength_scatter_plots.ipynb` | Earlier AMOC figure retained for provenance |
| `AMOC_strength_scatter_plots_psi26N_vs_psi_vs_dpsi_perdegC.ipynb` | Revised Supplement Figure S7 |
| `FACTS_model_subsetting.ipynb` | Supplement Figures S11–S12 and Tables S4–S5 |

See [ANALYSIS_REPRODUCTION.md](../ANALYSIS_REPRODUCTION.md) for input
requirements and AMOC method notes.

For complete reproduction, extract `tesdal26_facts_output.tgz` and
`tesdal26_supporting_data.tgz` into `input_data/source/`, then follow
[dataset/README.md](../dataset/README.md). Every notebook reads from the locally
derived tree and writes to a separate directory below `reproduced/figures/`.
The exact per-result input contract is
[dataset/RESULT_COVERAGE.csv](../dataset/RESULT_COVERAGE.csv).
