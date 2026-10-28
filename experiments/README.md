# Experiments used in the Tesdal paper

The paper uses **28 experimental setups**. Each is evaluated at tide-gauge
points, and 21 are also evaluated on the **1° global grid**. A gridded evaluation
uses the same scenario, models, projection methods, and statistical settings as
its tide-gauge counterpart. It is the same experiment evaluated at different
locations.

These evaluations occupy 49 folders and contain 101 configuration file sets:
28 tide-gauge sets and 73 grid-partition sets. Numbered grid folders divide the
locations across jobs; they do not add experiments.

The [configuration guide](CONFIGURATION_GUIDE.md) explains what the experiment
names mean, what is specified in `config.yml`, and how `location.lst` and the
generated `workflows.yml` are used.

## Experiments and their roles in the paper

Each row below is one experimental setup, with links to its tide-gauge
configuration and, where used, its gridded evaluation. F denotes a main-paper
figure, T a main-paper table, and S a supporting figure. The result columns
combine both location domains. The
[evaluation inventory](evaluation_inventory.csv) records which domain supplies
each result.

| Experiment | Configuration files | Main paper | Supporting information |
|---|---|---|---|
| `coupling.ssp119` | [tide gauges](configurations/coupling.ssp119/config.yml) · [1° grid](configurations/coupling.ssp119.gridded/) | — | S8, S9, S10 |
| `coupling.ssp126` | [tide gauges](configurations/coupling.ssp126/config.yml) · [1° grid](configurations/coupling.ssp126.gridded/) | F3, F4, F5 | S3, S8, S9, S10 |
| `coupling.ssp245` | [tide gauges](configurations/coupling.ssp245/config.yml) · [1° grid](configurations/coupling.ssp245.gridded/) | F1, F2, F3, F4, F5 | S3, S8, S9, S10 |
| `coupling.ssp245.n28.exclude.amoc` | [tide gauges](configurations/coupling.ssp245.n28.exclude.amoc/config.yml) | T2 | — |
| `coupling.ssp245.n41` | [tide gauges](configurations/coupling.ssp245.n41/config.yml) | T1, T2 | Table S6 |
| `coupling.ssp370` | [tide gauges](configurations/coupling.ssp370/config.yml) · [1° grid](configurations/coupling.ssp370.gridded/) | — | S8, S9, S10 |
| `coupling.ssp585` | [tide gauges](configurations/coupling.ssp585/config.yml) · [1° grid](configurations/coupling.ssp585.gridded/) | F3, F4, F5, F6 | S3, S4, S8, S9, S10 |
| `onemodule.k14.rcp26.nocorr` | [tide gauges](configurations/onemodule.k14.rcp26.nocorr/config.yml) | — | S5 |
| `onemodule.k14.rcp45.nocorr` | [tide gauges](configurations/onemodule.k14.rcp45.nocorr/config.yml) | — | S5 |
| `onemodule.k14.rcp85.nocorr` | [tide gauges](configurations/onemodule.k14.rcp85.nocorr/config.yml) | — | S5 |
| `onemodule.tlm.ssp126.n28.exclude.amoc` | [tide gauges](configurations/onemodule.tlm.ssp126.n28.exclude.amoc/config.yml) · [1° grid](configurations/onemodule.tlm.ssp126.n28.exclude.amoc.gridded/) | — | S11, S12 |
| `onemodule.tlm.ssp126.n41` | [tide gauges](configurations/onemodule.tlm.ssp126.n41/config.yml) · [1° grid](configurations/onemodule.tlm.ssp126.n41.gridded/) | — | S1, S11, S12 |
| `onemodule.tlm.ssp126.n41.cmip.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp126.n41.cmip.nocorr/config.yml) | — | S5 |
| `onemodule.tlm.ssp126.n41.exclude.gmtsl` | [tide gauges](configurations/onemodule.tlm.ssp126.n41.exclude.gmtsl/config.yml) · [1° grid](configurations/onemodule.tlm.ssp126.n41.exclude.gmtsl.gridded/) | — | S11, S12 |
| `onemodule.tlm.ssp126.n41.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp126.n41.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp126.n41.nocorr.gridded/) | — | S1, S5 |
| `onemodule.tlm.ssp126.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp126.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp126.nocorr.gridded/) | — | S6 |
| `onemodule.tlm.ssp245.n28.exclude.amoc` | [tide gauges](configurations/onemodule.tlm.ssp245.n28.exclude.amoc/config.yml) · [1° grid](configurations/onemodule.tlm.ssp245.n28.exclude.amoc.gridded/) | — | S11, S12 |
| `onemodule.tlm.ssp245.n41` | [tide gauges](configurations/onemodule.tlm.ssp245.n41/config.yml) · [1° grid](configurations/onemodule.tlm.ssp245.n41.gridded/) | — | S1, S11, S12 |
| `onemodule.tlm.ssp245.n41.cmip.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp245.n41.cmip.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp245.n41.cmip.nocorr.gridded/) | — | S2, S5 |
| `onemodule.tlm.ssp245.n41.exclude.gmtsl` | [tide gauges](configurations/onemodule.tlm.ssp245.n41.exclude.gmtsl/config.yml) · [1° grid](configurations/onemodule.tlm.ssp245.n41.exclude.gmtsl.gridded/) | — | S11, S12 |
| `onemodule.tlm.ssp245.n41.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp245.n41.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp245.n41.nocorr.gridded/) | — | S1, S5 |
| `onemodule.tlm.ssp245.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp245.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp245.nocorr.gridded/) | — | S6 |
| `onemodule.tlm.ssp585.n28.exclude.amoc` | [tide gauges](configurations/onemodule.tlm.ssp585.n28.exclude.amoc/config.yml) · [1° grid](configurations/onemodule.tlm.ssp585.n28.exclude.amoc.gridded/) | F7, F8 | S11, S12 |
| `onemodule.tlm.ssp585.n41` | [tide gauges](configurations/onemodule.tlm.ssp585.n41/config.yml) · [1° grid](configurations/onemodule.tlm.ssp585.n41.gridded/) | F6, F7, F8 | S1, S11, S12 |
| `onemodule.tlm.ssp585.n41.cmip.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp585.n41.cmip.nocorr/config.yml) | — | S5 |
| `onemodule.tlm.ssp585.n41.exclude.gmtsl` | [tide gauges](configurations/onemodule.tlm.ssp585.n41.exclude.gmtsl/config.yml) · [1° grid](configurations/onemodule.tlm.ssp585.n41.exclude.gmtsl.gridded/) | F7, F8 | S11, S12 |
| `onemodule.tlm.ssp585.n41.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp585.n41.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp585.n41.nocorr.gridded/) | — | S1, S5 |
| `onemodule.tlm.ssp585.nocorr` | [tide gauges](configurations/onemodule.tlm.ssp585.nocorr/config.yml) · [1° grid](configurations/onemodule.tlm.ssp585.nocorr.gridded/) | — | S6 |

The [experiment inventory](experiment_inventory.csv) has one row per setup,
including its scientific purpose, scenario, model choices, spatial evaluations,
and paper roles. The [evaluation inventory](evaluation_inventory.csv) retains
the corresponding 49 folder records and their processing evidence.

## What is in each evaluation folder

A tide-gauge folder contains one `config.yml`, its tide-gauge `location.lst`,
and its generated `workflows.yml`. A gridded folder contains numbered
partitions, each with the same three file types and its assigned grid locations.
The coupled grids use five partitions; the single-module grids use three.

For example, `coupling.ssp245` and `coupling.ssp245.gridded` are two spatial
evaluations of the same SSP2-4.5 coupled experiment. The tide-gauge configuration
also includes an extreme-sea-level stage that is omitted from the grid jobs;
its underlying sea-level projection settings are the same.

The inventory builder checks that every grid partition matches its experiment's
projection settings and that both evaluations have documented paper roles.
Location lists and generated workflow filenames can differ with the evaluation.

## Model selections

The n41 ensemble contains 41 models. Of these, 28 provide the AMOC diagnostics
required for the constraint. Table S5 excludes five of those 28, leaving 23.
The 13 models without AMOC diagnostics are recorded separately from the five
rejected by the constraint.

The coupled SSP245 AMOC configuration supplies Table 2. Figure 8 and supporting
Figures S11–S12 use the corresponding single-module configuration evaluated at
tide gauges and on the global grid. Table S5's five exclusions are read from
the [reference table](../dataset/reference_tables/supplement_table_s5_amoc_subset.csv).
The configuration guide explains the other method and model-selection variants.

## Inventory files and validation

| File | Purpose |
|---|---|
| [experiment_inventory.csv](experiment_inventory.csv) | The 28 experimental setups, paired spatial evaluations, and paper roles |
| [evaluation_inventory.csv](evaluation_inventory.csv) | The 49 evaluation folders, their location domains, and domain-specific paper roles |
| [paper_configuration_manifest.csv](paper_configuration_manifest.csv) | All 303 configuration, location, and workflow files, identified by experiment and evaluation, with checksums |
| [configuration_manifest.csv](configuration_manifest.csv) | The 101 physical config.yml files, including numbered grid copies |
| [configuration_corrections.json](configuration_corrections.json) | The documented correction to the Table 2 configuration and workflow names |
| [inventory_summary.json](inventory_summary.json) | Separate counts for experiments, evaluations, and file sets |
| [inventory_validation_report.json](inventory_validation_report.json) | Checks of paper roles, paired configurations, complete companion files, hashes, and AMOC selections |
| [verification_report.json](verification_report.json) | Model-membership and publication reproduction checks |

Refresh the inventories from the files in this repository:

```sh
python3 experiments/build_inventory.py
```

Run the focused checks with:

```sh
python3 -m unittest discover -s experiments -p 'test_*.py'
```

For figures and tables, use the
[result-to-input map](../dataset/RESULT_COVERAGE.csv) and
[dataset reproduction instructions](../dataset/README.md). Rerunning the FACTS
projections also requires compatible modules, their input archives, and resource
settings. See the configuration guide for the grid-partition naming details.
