# FACTS-ready output

`Export_to_FACTS.ipynb` writes generated `tas/`, `zostoga/`, and `zos/` model
directories here. The repository currently contains the upstream annual scalar
products, not a pre-generated copy of all final FACTS files.

After every required scenario and variable has been exported and validated,
the completed output tree is packaged with a top-level `cmip6/` directory. The
definitive archive used by the Tesdal et al. FACTS TLM/XTLM experiments is:

```text
tlm_sterodynamics_cmip6_v20221104_data.tgz
```

It is not stored in the source repository. It is distributed separately as a
dataset member. Its exact
size, SHA-256, archive layout, version history, and the distinction from the
newer `v2024` pipeline bundle are documented in
[`../../TLM_INPUT_DATA.md`](../../TLM_INPUT_DATA.md).
