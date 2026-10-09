# Table notebooks

These notebooks calculate or assemble values used in the manuscript tables.
Original locations are relative to
`/home/jt7058/notebooks/gfdl/251020/SeaLevel`.

| Notebook | Original location | Manuscript result |
|---|---|---|
| `SLR_comparion_TG_table.ipynb` | `facts/figures/SLR_comparion_TG_table.ipynb` | Main Table 1 |
| `SLR_comparion_TG_table_USEC.ipynb` | `facts/figures/SLR_comparion_TG_table_USEC.ipynb` | Main Table 2 and Supplement Table S6, eastern North America |
| `SLR_comparion_TG_table_EU.ipynb` | `facts/figures/SLR_comparion_TG_table_EU.ipynb` | Main Table 2 and Supplement Table S6, western Europe |
| `facts_tlm_cmip6_models_table.ipynb` | `facts/esdoc/facts_tlm_cmip6_models_table.ipynb` | Supplement Table S1 assembly |
| `CMIP6_Source_IDs.ipynb` | `facts/esdoc/CMIP6_Source_IDs.ipynb` | Supplement Table S1 model metadata |
| `ECS_vs_tas_fit.ipynb` | `facts/esdoc/ECS_vs_tas_fit.ipynb` | Supplement Table S1 climate-sensitivity inputs |
| `latex_table_output_processing.ipynb` | `facts/figures/latex_table_output_processing.ipynb` | Supplement Table S1 LaTeX formatting |

Supplement Tables S2 and S3 are manually encoded in `supplement.tex`; no
dedicated analysis notebook was found. Tables S4 and S5 are handled by the
model-subsetting notebooks in `../figures/`. The final Table S1 CSV is also a
manual/sidecar assembly rather than the output of one notebook.

The one canonical Zenodo record includes structured reference CSVs for all
manuscript-only tables. `../zenodo/scripts/reproduce_tables.py` recalculates Main Tables 1–2 and
Supplement Table S6 from the distilled sample-level FACTS files and requires an
exact row-for-row match with the final manuscript values. Notebook inputs use the locally derived `zenodo_data/derived/` tree (or the
`TESDAL_ZENODO_DATA` override); regenerated files go to separate directories
below `../reproduced/tables/`.
