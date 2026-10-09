# Tesdal et al. (2026) — AGU Advances

Repository for the analysis and reproduction materials associated with Tesdal
et al. (2026), *Sterodynamic uncertainty in FACTS*, AGU Advances.

## Reproduction design

A fresh clone contains the complete code, notebook, manifest, and directory
structure. The large immutable checkpoint files are published in **one
canonical Zenodo record** and populate `zenodo_data/source/`. The repository
then creates the smaller local analysis tree under `zenodo_data/derived/`; that
derived tree is not a second publication dataset.

```text
one Zenodo checkpoint record
        ↓  zenodo/scripts/build_analysis_data.py
zenodo_data/derived (local, ignored)
        ↓  zenodo/scripts/run_reproduction.py
reproduced figures, tables, and executed notebooks

independent original-publication inputs
        ↓  verified publisher download recipes
external_data/ (local, ignored; never republished)
```

Start with [`zenodo/README.md`](zenodo/README.md). The exact 1,991-file,
34.711 GB source boundary is tracked in
[`zenodo/manifests/SOURCE_MANIFEST.csv`](zenodo/manifests/SOURCE_MANIFEST.csv),
and [`zenodo/RESULT_COVERAGE.csv`](zenodo/RESULT_COVERAGE.csv) maps all 28 main
and supplementary results to their notebooks and required data.

## Repository contents

- [`processing/`](processing/README.md): retained intermediate-processing and
  AMOC provenance notebooks;
- [`figures/`](figures/README.md): notebooks producing manuscript and
  supplement figures;
- [`tables/`](tables/README.md): notebooks and deterministic table checks;
- [`cmip6/`](cmip6/README.md): the existing upstream CMIP6 processing pipeline,
  deliberately not duplicated under `processing/`;
- [`data/`](data/README.md): small GitHub-resident checkpoints and inventories;
- [`external_data/`](external_data/README.md): ignored, publisher-hosted source
  inputs that are deliberately not redistributed;
- [`zenodo_data/`](zenodo_data/README.md): tracked empty skeleton for downloaded
  source and locally derived data;
- [`reproduced/`](reproduced/README.md): generated outputs and verification
  reports.

The full analysis-to-result map and known method-text issues are documented in
[`ANALYSIS_REPRODUCTION.md`](ANALYSIS_REPRODUCTION.md). Dataset provenance and
measured sizes are documented in [`DATA_REQUIREMENTS.md`](DATA_REQUIREMENTS.md)
and [`zenodo/SOURCE_DATA.md`](zenodo/SOURCE_DATA.md).
