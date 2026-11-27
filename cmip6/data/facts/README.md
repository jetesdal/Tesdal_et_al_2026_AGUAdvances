# FACTS-ready output

`Export_to_FACTS.ipynb` writes generated `tas/`, `zostoga/`, and `zos/` model
directories here. The repository and supporting-data package contain the
upstream annual scalar products; the complete FACTS model input is supplied
by the separate archive below.

After every required scenario and variable has been exported and validated,
the completed output tree is packaged with a top-level `cmip6/` directory. The
definitive archive used by the Tesdal et al. FACTS TLM/XTLM experiments is:

```text
tlm_sterodynamics_cmip6_v20221106_data.tgz
```

It is included in the [Zenodo dataset](https://doi.org/10.5281/zenodo.23748983) alongside the two
analysis-checkpoint archives. Public Zenodo downloads become available after
publication. Until then, download the verified file from the
[Drive mirror](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view).
Its verified size is **16,642,680,561 bytes**, and its SHA-256 is:

```text
f3bd379428af2e2d337976da6d234e29cf4fa9ccfd335e6d8d4fca499b3e9390
```

The archive extracts to a top-level `cmip6/` directory containing `tas/`,
`zostoga/`, and `zos/`. See the
[input-archive instructions](https://github.com/jetesdal/Tesdal_et_al_2026_AGUAdvances/blob/main/cmip6/TLM_INPUT_DATA.md)
for checksum verification and pipeline settings.
