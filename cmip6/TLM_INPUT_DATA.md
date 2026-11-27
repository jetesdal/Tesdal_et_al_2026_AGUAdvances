# Definitive FACTS TLM input dataset

The CMIP6 dataset used for the FACTS TLM/XTLM experiments in Tesdal et al.
(2026) is:

```text
tlm_sterodynamics_cmip6_v20221106_data.tgz
```

Use this versioned archive for the paper's FACTS experiments. It is distributed
as a separate file alongside the two Zenodo analysis-checkpoint archives,
`tesdal26_facts_output.tgz` and `tesdal26_supporting_data.tgz`.

## Artifact identity

| Property | Value |
| --- | --- |
| Filename | `tlm_sterodynamics_cmip6_v20221106_data.tgz` |
| Role | Direct CMIP6 input bundle for the Tesdal et al. FACTS TLM/XTLM runs |
| Zenodo | [Dataset release — available after publication](https://doi.org/10.5281/zenodo.23748983) |
| Drive mirror | [Verified input archive](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view) |
| Size | 16,642,680,561 bytes (16.643 GB; 15.500 GiB) |
| SHA-256 | `f3bd379428af2e2d337976da6d234e29cf4fa9ccfd335e6d8d4fca499b3e9390` |
| Contents | 882 NetCDF files: 315 `tas`, 287 `zostoga`, and 280 `zos` |

The filename, byte count, and SHA-256 were verified against the shared Drive
file on 2026-11-26, and the same archive was uploaded to Zenodo. The Zenodo
draft remains unpublished; use the Drive mirror until public downloads are
available. After downloading from either location, verify the compressed archive:

```bash
echo 'f3bd379428af2e2d337976da6d234e29cf4fa9ccfd335e6d8d4fca499b3e9390  tlm_sterodynamics_cmip6_v20221106_data.tgz' | sha256sum --check
```

## How the archive is produced

[`Export_to_FACTS.ipynb`](https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances/blob/main/cmip6/notebooks/04_export_to_facts/Export_to_FACTS.ipynb)
writes the final per-model NetCDF files to a `cmip6/` directory. After all
scenarios and variables have been exported and validated, that directory is
packaged as the versioned archive. Its internal layout is:

```text
cmip6/
├── tas/{model}/
├── zostoga/{model}/
└── zos/{model}/
```

The corresponding repository staging location is `cmip6/data/facts/`. An
equivalent packaging command, run from the directory containing the completed
`cmip6/` output tree, is:

```bash
tar -czf tlm_sterodynamics_cmip6_v20221106_data.tgz cmip6/
```

Tar metadata and file ordering can change the compressed-file checksum, so the
SHA-256 above applies specifically to the archived study artifact, not to an
arbitrary repackaging of equivalent NetCDF files.

## FACTS pipeline compatibility

The GFDL/XTLM pipeline stages the archive with
`upload_and_extract_input_data`, extracts its top-level `cmip6/` directory, and
passes that directory to the sterodynamics preprocessing code as the CMIP6
model-data directory.

The paper configurations select `pipeline.gfdl.yml` and
`pipeline.gfdl.cmip.yml`. Configure the ocean-preprocessing task in the
selected pipeline to stage the verified archive above:

```yaml
upload_and_extract_input_data:
  - "tlm_sterodynamics_cmip6_v20221106_data.tgz"
```
