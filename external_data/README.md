# Externally maintained source data

This directory is for source data downloaded from its original publisher. Its
payload is ignored by Git and is not part of the Tesdal et al. Zenodo record.

The Hermans et al. (2021) EffCS/TCR files can be fetched and verified with:

```bash
python zenodo/scripts/fetch_hermans2021.py
```

They are written below `hermans2021/ecs_tcr/`. See
[`../zenodo/EXTERNAL_SOURCES.md`](../zenodo/EXTERNAL_SOURCES.md) for DOI,
checksums, provenance, and their relationship to the derived scenario tables.
