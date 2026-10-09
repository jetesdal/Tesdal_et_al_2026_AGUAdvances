# External original-publication sources

## Hermans et al. (2021) effective climate sensitivity and TCR

The following two plain-text inputs are original publication data from Hermans
et al. (2021), rather than outputs of the Tesdal et al. FACTS experiments:

- `Data/ecs_tcr/ecs_cmip6.txt` (1,920 bytes), SHA-256
  `634666681e2c2cdd5af51820b9c10e147341fb68a1a8d0144b324f79cdf7ba57`;
- `Data/ecs_tcr/tcr_cmip6.txt` (1,720 bytes), SHA-256
  `43b6e0ebbb1e5666f8ef07771f8e3326b616cb2c2a86355ee7c33c174bea8abb`.

Authoritative source:

- Hermans, T. H. J., Gregory, J. M., Palmer, M. D., Ringer, M. A., Katsman,
  C. A., and Slangen, A. B. A. (2021), *Supporting data for Projecting Global
  Mean Sea-Level Change Using CMIP6 Models*, Version 1, 4TU.ResearchData,
  <https://doi.org/10.4121/12958079.v1>;
- dataset landing page:
  <https://data.4tu.nl/articles/dataset/Supporting_data_for_Projecting_Global_Mean_Sea-Level_Change_Using_CMIP6_Models/12958079>;
- related publication: Hermans et al. (2021), *Projecting Global Mean
  Sea-Level Change Using CMIP6 Models*, *Geophysical Research Letters*,
  <https://doi.org/10.1029/2020GL092064>;
- archive: `Data_final.zip`, 82,827,424 bytes, direct download
  <https://ndownloader.figshare.com/files/26175320>, MD5
  `a38d9bba969f7014e0e3388e8612ccd6`, distributed under CC0.

The files retained on the original HPC workspace at
`/scratch/cimes/jt7058/noaardhpcs/net2/hermans2021/ecs_tcr/` were compared
byte-for-byte with the two members downloaded from the official Version 1
archive on 2026-10-09. Both pairs are identical.

## Retrieval

Run from the repository root:

```bash
python zenodo/scripts/fetch_hermans2021.py
```

The script downloads the official archive, verifies its MD5, extracts only the
two required members, verifies their sizes and SHA-256 digests, and writes them
to the ignored directory `external_data/hermans2021/ecs_tcr/`. It also verifies
the Hermans-derived columns in each repository scenario table.

For an already downloaded archive:

```bash
python zenodo/scripts/fetch_hermans2021.py --archive /path/to/Data_final.zip
```

## Publication boundary

The two original text files are deliberately excluded from:

- the Tesdal et al. canonical Zenodo record;
- `zenodo/manifests/SOURCE_MANIFEST.csv` and `SOURCE_SHA256SUMS`;
- the Git-resident `data/` bundle; and
- the local `zenodo_data/source/` and `zenodo_data/derived/` trees.

The CMIP6 preprocessing notebooks merged these original values with processed
GSAT, thermosteric sea-level, and AMOC metrics. Consequently,
`data/tables/tlm_sterodynamics_cmip6_ssp126.csv`, `ssp245.csv`, and `ssp585.csv`
contain derived analysis-checkpoint columns `F`, `lambda`, `ECS`, `TCR`, and
`T140`. All nonmissing values in those columns match the official Hermans files
exactly. Retaining the derived tables does not make the two original text files
members of the project dataset; the authoritative raw source remains the 4TU
record above.

The external download is needed when rebuilding those scenario tables from the
upstream CMIP6 processing notebooks. It is not an additional Zenodo download
for users reproducing the paper from the documented analysis-checkpoint
boundary.
