# Compact checkpoint mirror

This directory contains small checkpoints that are useful for inspection,
provenance review, and lightweight development. The 66 scientific files total
25,671,003 bytes (24.48 MiB).

| Directory | Files | Bytes | Contents |
|---|---:|---:|---|
| `auxiliary/` | 2 | 3,192,711 | Tide-gauge/grid catalogue and one-degree grid area |
| `amoc/` | 8 | 103,431 | AMOC observations, constraints, and metric tables |
| `tables/` | 13 | 161,802 | CMIP6 metadata and table-building sidecars |
| `processed/variance_ratio/` | 19 | 10,919,065 | Main-panel variance ratios |
| `processed/timing/` | 9 | 4,802,166 | Main-panel threshold-crossing maps |
| `processed/model_subsetting/` | 15 | 6,491,828 | TLM subset maps, including the 23-model AMOC selection, and metadata checkpoints |

[repository_bundle_manifest.csv](repository_bundle_manifest.csv) records the
size, SHA-256 digest, role, and producer or origin of each file. Verify the
bundle from the repository root with:

```bash
sha256sum -c data/SHA256SUMS
```

## Relationship to the complete dataset

This directory is not the authoritative input root for full-paper
reproduction. The complete workflow is:

```text
tesdal26_facts_output.tgz + tesdal26_supporting_data.tgz
    → input_data/source/
    → input_data/derived/
    → manuscript notebooks
```

The notebooks therefore default to `input_data/derived/`. The compact mirror
exists so selected checkpoints remain easy to inspect without downloading the
complete dataset.

The three `*.pkl` checkpoints require a recent NumPy and Pandas environment.

## Hermans et al. columns

The `tlm_sterodynamics_cmip6_ssp*.csv` checkpoints contain derived `F`,
`lambda`, `ECS`, `TCR`, and `T140` columns originating from Hermans et
al. (2021). The two original text files are excluded. Fetch and verify them
from DOI `10.4121/12958079.v1` with
`python dataset/scripts/fetch_hermans2021.py`; see
[dataset/EXTERNAL_SOURCES.md](../dataset/EXTERNAL_SOURCES.md).
