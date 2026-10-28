# Experiments used in the Tesdal paper

This directory contains the configurations for 49 experiment folders used by
the main paper or its supporting information: 28 direct experiment definitions
and 21 containers of spatial partitions. Together they contain 101 configuration
sets, each consisting of `config.yml`, `location.lst`, and `workflows.yml`.

Every experiment is listed below with the result it supports. The
[experiment inventory](experiment_inventory.csv) adds its scientific purpose,
model selection, and the notebook or processing evidence for that role.
The inventory covers only the experiments retained in this repository.

## Experiment roles

F means a main-paper figure, T a main-paper table, and S a supporting figure.
Gridded folders supply the spatial inputs used by the map-producing notebooks;
their numbered subfolders divide locations across runs of the same experiment.

| Experiment | Main paper | Supporting information |
|---|---|---|
| [coupling.ssp119](configurations/coupling.ssp119/) | — | S8, S9 |
| [coupling.ssp119.gridded](configurations/coupling.ssp119.gridded/) | — | S8, S9, S10 |
| [coupling.ssp126](configurations/coupling.ssp126/) | F3, F4, F5 | S8, S9 |
| [coupling.ssp126.gridded](configurations/coupling.ssp126.gridded/) | F3, F4 | S3, S8, S9, S10 |
| [coupling.ssp245](configurations/coupling.ssp245/) | F1, F2, F3, F4, F5 | S8, S9 |
| [coupling.ssp245.gridded](configurations/coupling.ssp245.gridded/) | F2, F3, F4 | S3, S8, S9, S10 |
| [coupling.ssp245.n28.exclude.amoc](configurations/coupling.ssp245.n28.exclude.amoc/) | T2 | — |
| [coupling.ssp245.n41](configurations/coupling.ssp245.n41/) | T1, T2 | Table S6 |
| [coupling.ssp370](configurations/coupling.ssp370/) | — | S8, S9 |
| [coupling.ssp370.gridded](configurations/coupling.ssp370.gridded/) | — | S8, S9, S10 |
| [coupling.ssp585](configurations/coupling.ssp585/) | F3, F4, F5, F6 | S8, S9, S4 |
| [coupling.ssp585.gridded](configurations/coupling.ssp585.gridded/) | F3, F4 | S3, S8, S9, S10 |
| [onemodule.k14.rcp26.nocorr](configurations/onemodule.k14.rcp26.nocorr/) | — | S5 |
| [onemodule.k14.rcp45.nocorr](configurations/onemodule.k14.rcp45.nocorr/) | — | S5 |
| [onemodule.k14.rcp85.nocorr](configurations/onemodule.k14.rcp85.nocorr/) | — | S5 |
| [onemodule.tlm.ssp126.n28.exclude.amoc](configurations/onemodule.tlm.ssp126.n28.exclude.amoc/) | — | S11, S12 |
| [onemodule.tlm.ssp126.n28.exclude.amoc.gridded](configurations/onemodule.tlm.ssp126.n28.exclude.amoc.gridded/) | — | S12 |
| [onemodule.tlm.ssp126.n41](configurations/onemodule.tlm.ssp126.n41/) | — | S1, S11, S12 |
| [onemodule.tlm.ssp126.n41.cmip.nocorr](configurations/onemodule.tlm.ssp126.n41.cmip.nocorr/) | — | S5 |
| [onemodule.tlm.ssp126.n41.exclude.gmtsl](configurations/onemodule.tlm.ssp126.n41.exclude.gmtsl/) | — | S11, S12 |
| [onemodule.tlm.ssp126.n41.exclude.gmtsl.gridded](configurations/onemodule.tlm.ssp126.n41.exclude.gmtsl.gridded/) | — | S12 |
| [onemodule.tlm.ssp126.n41.gridded](configurations/onemodule.tlm.ssp126.n41.gridded/) | — | S1, S12 |
| [onemodule.tlm.ssp126.n41.nocorr](configurations/onemodule.tlm.ssp126.n41.nocorr/) | — | S1, S5 |
| [onemodule.tlm.ssp126.n41.nocorr.gridded](configurations/onemodule.tlm.ssp126.n41.nocorr.gridded/) | — | S1 |
| [onemodule.tlm.ssp126.nocorr](configurations/onemodule.tlm.ssp126.nocorr/) | — | S6 |
| [onemodule.tlm.ssp126.nocorr.gridded](configurations/onemodule.tlm.ssp126.nocorr.gridded/) | — | S6 |
| [onemodule.tlm.ssp245.n28.exclude.amoc](configurations/onemodule.tlm.ssp245.n28.exclude.amoc/) | — | S11, S12 |
| [onemodule.tlm.ssp245.n28.exclude.amoc.gridded](configurations/onemodule.tlm.ssp245.n28.exclude.amoc.gridded/) | — | S12 |
| [onemodule.tlm.ssp245.n41](configurations/onemodule.tlm.ssp245.n41/) | — | S1, S11, S12 |
| [onemodule.tlm.ssp245.n41.cmip.nocorr](configurations/onemodule.tlm.ssp245.n41.cmip.nocorr/) | — | S2, S5 |
| [onemodule.tlm.ssp245.n41.cmip.nocorr.gridded](configurations/onemodule.tlm.ssp245.n41.cmip.nocorr.gridded/) | — | S2 |
| [onemodule.tlm.ssp245.n41.exclude.gmtsl](configurations/onemodule.tlm.ssp245.n41.exclude.gmtsl/) | — | S11, S12 |
| [onemodule.tlm.ssp245.n41.exclude.gmtsl.gridded](configurations/onemodule.tlm.ssp245.n41.exclude.gmtsl.gridded/) | — | S12 |
| [onemodule.tlm.ssp245.n41.gridded](configurations/onemodule.tlm.ssp245.n41.gridded/) | — | S1, S12 |
| [onemodule.tlm.ssp245.n41.nocorr](configurations/onemodule.tlm.ssp245.n41.nocorr/) | — | S1, S5 |
| [onemodule.tlm.ssp245.n41.nocorr.gridded](configurations/onemodule.tlm.ssp245.n41.nocorr.gridded/) | — | S1 |
| [onemodule.tlm.ssp245.nocorr](configurations/onemodule.tlm.ssp245.nocorr/) | — | S6 |
| [onemodule.tlm.ssp245.nocorr.gridded](configurations/onemodule.tlm.ssp245.nocorr.gridded/) | — | S6 |
| [onemodule.tlm.ssp585.n28.exclude.amoc](configurations/onemodule.tlm.ssp585.n28.exclude.amoc/) | F7, F8 | S11, S12 |
| [onemodule.tlm.ssp585.n28.exclude.amoc.gridded](configurations/onemodule.tlm.ssp585.n28.exclude.amoc.gridded/) | F8 | S12 |
| [onemodule.tlm.ssp585.n41](configurations/onemodule.tlm.ssp585.n41/) | F6, F7, F8 | S1, S11, S12 |
| [onemodule.tlm.ssp585.n41.cmip.nocorr](configurations/onemodule.tlm.ssp585.n41.cmip.nocorr/) | — | S5 |
| [onemodule.tlm.ssp585.n41.exclude.gmtsl](configurations/onemodule.tlm.ssp585.n41.exclude.gmtsl/) | F7, F8 | S11, S12 |
| [onemodule.tlm.ssp585.n41.exclude.gmtsl.gridded](configurations/onemodule.tlm.ssp585.n41.exclude.gmtsl.gridded/) | F8 | S12 |
| [onemodule.tlm.ssp585.n41.gridded](configurations/onemodule.tlm.ssp585.n41.gridded/) | F8 | S1, S12 |
| [onemodule.tlm.ssp585.n41.nocorr](configurations/onemodule.tlm.ssp585.n41.nocorr/) | — | S1, S5 |
| [onemodule.tlm.ssp585.n41.nocorr.gridded](configurations/onemodule.tlm.ssp585.n41.nocorr.gridded/) | — | S1 |
| [onemodule.tlm.ssp585.nocorr](configurations/onemodule.tlm.ssp585.nocorr/) | — | S6 |
| [onemodule.tlm.ssp585.nocorr.gridded](configurations/onemodule.tlm.ssp585.nocorr.gridded/) | — | S6 |

The `evidence_level` and `provenance_notes` fields distinguish direct notebook
inputs from the upstream configurations that produce aggregate or gridded
inputs. A result assignment describes the scientific configuration required
by that analysis; it does not establish the identity of every historical run.

## Model selections

The baseline ensemble has 41 models. Of these, 28 provide the AMOC diagnostics
required for the constraint. Table S5 excludes five of those 28 models, leaving
23. The 13 baseline models without AMOC diagnostics are recorded separately
from the five rejected by the constraint.

The coupled SSP245 configuration used for Table 2 applies this selection.
Figure 8 and supporting Figures S11–S12 use the corresponding single-module
and gridded configurations. Table S5's five exclusions are read from the
[reference table](../dataset/reference_tables/supplement_table_s5_amoc_subset.csv).

## Files and validation

| File | Purpose |
|---|---|
| [experiment_inventory.csv](experiment_inventory.csv) | One row per paper experiment, with its main/SI roles and evidence |
| [paper_configuration_manifest.csv](paper_configuration_manifest.csv) | All 303 retained configuration, location, and workflow files and their checksums |
| [configuration_manifest.csv](configuration_manifest.csv) | The 101 retained config.yml files |
| [configuration_corrections.json](configuration_corrections.json) | The documented correction to the Table 2 configuration and workflow names |
| [inventory_summary.json](inventory_summary.json) | Counts for the retained paper set |
| [inventory_validation_report.json](inventory_validation_report.json) | Portable checks of experiment roles, folder membership, complete file sets, hashes, and AMOC selections |
| [verification_report.json](verification_report.json) | Scientific model-membership and reproduction checks |

Refresh the inventory from the files in this repository:

```sh
python3 experiments/build_inventory.py
```

The builder checks that every retained experiment has a main-paper or
supporting-information result and rejects extra experiment folders. It reads
only this paper configuration set; it does not import other archived experiments.
Run the focused checks with:

```sh
python3 -m unittest discover -s experiments -p 'test_*.py'
```

For final figures and tables, use the
[result-to-input map](../dataset/RESULT_COVERAGE.csv) and
[dataset reproduction instructions](../dataset/README.md).
Rerunning FACTS projections additionally requires the compatible module code,
module input archives, and resource settings. Preserve the original experiment
IDs when running numbered grid partitions: their folder organization was
changed after execution, and FACTS otherwise derives output names from the
last directory component.
