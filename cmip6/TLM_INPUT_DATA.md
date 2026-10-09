# Definitive FACTS TLM input dataset

The CMIP6 dataset used for the FACTS TLM/XTLM experiments in Tesdal et al.
(2026) is:

```text
tlm_sterodynamics_cmip6_v20221104_data.tgz
```

This versioned archive—not an unversioned `tlm_sterodynamics_cmip6_data.tgz`
bundle and not the later `v2024` bundle—is the authoritative study input.

## Artifact identity

| Property | Value |
| --- | --- |
| Filename | `tlm_sterodynamics_cmip6_v20221104_data.tgz` |
| Role | Direct CMIP6 input bundle for the Tesdal et al. FACTS TLM/XTLM runs |
| Size | 16,024,651,093 bytes (16.025 GB; 14.924 GiB) |
| SHA-256 | `f75e80eb26b5e6188e16639728905de6b7f1dab2f71a304da1447692bb471f43` |
| Original path | `/work/jet/data/cmip/slevel/tlm_sterodynamics_cmip6_v20221104_data.tgz` |
| Relocated snapshot | `/scratch/cimes/jt7058/noaardhpcs/work/data/cmip/slevel/tlm_sterodynamics_cmip6_v20221104_data.tgz` |
| Public archive | Zenodo deposit planned; DOI and URL will be added here |

The checksum identifies the exact archive used by the study and should be
verified after downloading it from Zenodo.

## How the archive is produced

[`Export_to_FACTS.ipynb`](notebooks/04_export_to_facts/Export_to_FACTS.ipynb)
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
tar -czf tlm_sterodynamics_cmip6_v20221104_data.tgz cmip6/
```

Tar metadata and file ordering can change the compressed-file checksum, so the
SHA-256 above applies specifically to the archived study artifact, not to an
arbitrary repackaging of equivalent NetCDF files.

## FACTS pipeline compatibility

The GFDL/XTLM pipeline stages the archive with
`upload_and_extract_input_data`, extracts its top-level `cmip6/` directory, and
passes that directory to the sterodynamics preprocessing code as the CMIP6
model-data directory.

The current FACTS file
`facts/modules/tlm/sterodynamics/pipeline.gfdl.x.yml` names
`tlm_sterodynamics_cmip6_v2024_data.tgz`. That filename belongs to a newer
pipeline/data release. It documents the same archive-staging mechanism, but it
does not change the provenance of the Tesdal study. For exact study
reproduction, configure the pipeline to stage
`tlm_sterodynamics_cmip6_v20221104_data.tgz` and verify the SHA-256 above.

## Version history in the source workspace

Six packaged versions were retained in `/work/jet/data/cmip/slevel/`. Only the
last one is the definitive Tesdal-study input.

| Archive | Bytes | Status |
| --- | ---: | --- |
| `tlm_sterodynamics_cmip6_v20220809_data.tgz` | 2,868,680,679 | Superseded |
| `tlm_sterodynamics_cmip6_v20220822_data.tgz` | 1,431,976,726 | Superseded |
| `tlm_sterodynamics_cmip6_v20220825_data.tgz` | 13,645,104,605 | Superseded |
| `tlm_sterodynamics_cmip6_v20220826_data.tgz` | 13,645,053,565 | Superseded |
| `tlm_sterodynamics_cmip6_v20221021_data.tgz` | 10,392,537,480 | Superseded |
| **`tlm_sterodynamics_cmip6_v20221104_data.tgz`** | **16,024,651,093** | **Used in Tesdal et al.** |

The version stamp is part of the scientific provenance. A newer archive should
not be substituted when reproducing the published experiments.
