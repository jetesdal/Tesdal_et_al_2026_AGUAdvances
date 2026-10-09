# Externally maintained source data

This directory is for source data downloaded from its original publisher. Its
payload is excluded from version control and is not part of the Tesdal et al. dataset release.

The Hermans et al. (2021) EffCS/TCR files can be fetched and verified with:

```bash
python dataset/scripts/fetch_hermans2021.py
```

They are written below `hermans2021/ecs_tcr/`. See
[`../dataset/EXTERNAL_SOURCES.md`](../dataset/EXTERNAL_SOURCES.md) for DOI,
checksums, provenance, and their relationship to the derived scenario tables.
