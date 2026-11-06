# Tesdal et al. (2026): sterodynamic uncertainty in FACTS

Processing, analysis, and plotting code for Tesdal et al. (2026).

The analysis requires two archives from the [Zenodo dataset](https://doi.org/10.5281/zenodo.23748983) cited in the paper:

- `tesdal26_facts_output.tgz`
- `tesdal26_supporting_data.tgz`

Both archives are parts of the same dataset release.

```text
tesdal26_facts_output.tgz + tesdal26_supporting_data.tgz
        ↓ extract into input_data/source/
dataset/scripts/build_analysis_data.py
        ↓
input_data/derived/                 local, ignored build product
        ↓ dataset/scripts/run_reproduction.py
reproduced/                         figures, tables, and executed notebooks

independently published source inputs
        ↓ verified DOI-based download recipes
external_data/                      local and ignored
```

To get started:

```bash
git clone https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances.git
cd Tesdal_et_al_2026_AGUAdvances
conda env create -f dataset/environment.yml
conda activate tesdal-2026-reproduction
```

Download the two archives from the Zenodo link above, then follow
[dataset/README.md](dataset/README.md) to extract the data and run the notebooks.
The exact 1,717-file,
34,045,526,260-byte source boundary is recorded in
[dataset/manifests/SOURCE_MANIFEST.csv](dataset/manifests/SOURCE_MANIFEST.csv).
[dataset/RESULT_COVERAGE.csv](dataset/RESULT_COVERAGE.csv) maps all 28 main and
supplementary results to their notebooks and required data.

## Repository contents

- [experiments/](experiments/README.md): the 28 experimental setups, their
  configuration files and paper roles, with tide-gauge and 1° grid evaluations
  documented together;
- [processing/](processing/README.md): retained intermediate-processing and
  AMOC provenance notebooks;
- [figures/](figures/README.md): notebooks producing manuscript and supplement
  figures;
- [tables/](tables/README.md): notebooks and deterministic table checks;
- [cmip6/](cmip6/README.md): upstream CMIP6 processing pipeline, kept
  separate from `processing/`;
- [data/](data/README.md): compact, version-controlled checkpoints and
  inventories;
- [external_data/](external_data/README.md): ignored inputs obtained from their
  authoritative original publications;
- [dataset/](dataset/README.md): download instructions, input manifests, validation,
  and reproduction tools;
- [input_data/](input_data/README.md): tracked empty skeleton for extracted
  source data and locally derived analysis data;
- [reproduced/](reproduced/README.md): generated outputs and verification
  reports.

The analysis-to-result map and known method-text issues are documented in
[ANALYSIS_REPRODUCTION.md](ANALYSIS_REPRODUCTION.md). Dataset provenance and
measured sizes are documented in [DATA_REQUIREMENTS.md](DATA_REQUIREMENTS.md)
and [dataset/SOURCE_DATA.md](dataset/SOURCE_DATA.md).
