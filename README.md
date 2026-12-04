# Tesdal et al. (2026): sterodynamic uncertainty in FACTS

Processing, analysis, and plotting code for Tesdal et al. (2026).

The three data archives are published on [Zenodo](https://doi.org/10.5281/zenodo.23748983) and can be downloaded without signing in.

| Archive | Purpose |
| --- | --- |
| `tesdal26_facts_output.tgz` | FACTS experiment configurations and output checkpoints for the paper analyses |
| `tesdal26_supporting_data.tgz` | Supporting CMIP6, AMOC, observational, and tabular checkpoints for those analyses |
| `tlm_sterodynamics_cmip6_v20221106_data.tgz` | CMIP6 model inputs for rerunning the FACTS TLM/XTLM experiments |

Download the first two archives to reproduce the figures and tables. The third
archive is needed when rerunning the FACTS experiments.

The sterodynamic module updates used in this study are proposed for FACTS v1.2
in [pull request #386](https://github.com/radical-collaboration/facts/pull/386).
For published versions, see the [FACTS releases](https://github.com/radical-collaboration/facts/releases).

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

Download the two analysis archives from the Zenodo link above, then follow
[dataset/README.md](dataset/README.md) to extract the data and run the notebooks.
To find the notebook and input data for a particular figure or table, see
[dataset/RESULT_COVERAGE.csv](dataset/RESULT_COVERAGE.csv).
The member-level list for the two analysis archives is in
[dataset/manifests/SOURCE_MANIFEST.csv](dataset/manifests/SOURCE_MANIFEST.csv).
The Zenodo record lists a checksum for each archive and includes `README.md`
and `SOURCE_DATA.md` for guidance on the files and their sources.

The separate CMIP6 archive's verified size, SHA-256, download links, and pipeline
settings are documented in [cmip6/TLM_INPUT_DATA.md](cmip6/TLM_INPUT_DATA.md).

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
