# FACTS-ready output

`Export_to_FACTS.ipynb` writes generated `tas/`, `zostoga/`, and `zos/` model
directories here. The repository currently contains the upstream annual scalar
products, not a pre-generated copy of all final FACTS files.

After every required scenario and variable has been exported and validated,
the completed output tree is packaged with a top-level `cmip6/` directory. The
definitive archive used by the Tesdal et al. FACTS TLM/XTLM experiments is:

```text
tlm_sterodynamics_cmip6_v20221106_data.tgz
```

Download it from
[Google Drive](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view).
It is not stored in the source repository. Its verified size, SHA-256,
archive layout, and pipeline settings are documented in
[`../../TLM_INPUT_DATA.md`](../../TLM_INPUT_DATA.md).
