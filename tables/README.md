# Table notebooks

These notebooks calculate or assemble values used in the manuscript tables.

| Notebook | Manuscript result |
|---|---|
| `SLR_comparion_TG_table.ipynb` | Main Table 1 |
| `SLR_comparion_TG_table_USEC.ipynb` | Main Table 2 and Supplement Table S6, eastern North America |
| `SLR_comparion_TG_table_EU.ipynb` | Main Table 2 and Supplement Table S6, western Europe |
| `facts_tlm_cmip6_models_table.ipynb` | Supplement Table S1 assembly |
| `CMIP6_Source_IDs.ipynb` | Supplement Table S1 model metadata |
| `ECS_vs_tas_fit.ipynb` | Supplement Table S1 climate-sensitivity inputs |
| `latex_table_output_processing.ipynb` | Supplement Table S1 formatting |

Supplement Tables S2 and S3 are encoded in the manuscript source and require no
dedicated analysis notebook. Tables S4 and S5 are handled by the
model-subsetting notebooks under `figures/`. The final Table S1 CSV is a
sidecar assembly rather than the output of a single notebook.

`dataset/scripts/reproduce_tables.py` recalculates Main Tables 1–2 and
Supplement Table S6 from sample-level FACTS files and requires exact
row-for-row agreement with the published values. Notebook inputs use
`input_data/derived/`, or the `TESDAL26_DATA` override, and generated files
are written below `reproduced/tables/`.
