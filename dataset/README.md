# Canonical dataset reproduction workflow

The [Zenodo dataset](https://doi.org/10.5281/zenodo.23748983) contains three
archives. Its uploaded files are verified, and the draft remains unpublished;
public downloads become available after publication.

To reproduce the figures and tables, download these two analysis-checkpoint
archives:

1. `tesdal26_facts_output.tgz` — the FACTS experiment configurations and output
   checkpoints (845 files; 33,978,067,224 bytes before archive compression);
2. `tesdal26_supporting_data.tgz` — CMIP6-derived products, AMOC checkpoints,
   observations and reanalyses, metadata, and table references (872 files;
   67,460,158 bytes).

Together they contain 1,717 files totaling 34,045,527,382 bytes. `manifests/SOURCE_MANIFEST.csv` records every
member, byte count, scientific role, and SHA-256 checksum.

The separate `tlm_sterodynamics_cmip6_v20221106_data.tgz` archive supplies the
CMIP6 model input for rerunning the FACTS TLM/XTLM experiments. It contains
882 NetCDF files and is distributed alongside the two analysis archives.
It is outside the analysis-checkpoint totals and source/derived manifests.
See [the input-archive guide](../cmip6/TLM_INPUT_DATA.md) for its checksum,
layout, and pipeline settings.

Compressed-archive checksums and the local integrity audit are recorded in
[manifests/RELEASE_VALIDATION_REPORT.json](manifests/RELEASE_VALIDATION_REPORT.json).
The uploaded files and independent download checks are recorded in
[manifests/ZENODO_DRAFT_VERIFICATION.json](manifests/ZENODO_DRAFT_VERIFICATION.json).

The experiment selection follows the paper-role inventory in
[experiments/experiment_inventory.csv](../experiments/experiment_inventory.csv).
The package includes the paper experiments and their required gridded products.
Model-subsetting products from unused ensemble variants are excluded by explicit
filename patterns in `config/dataset_spec.json`. Validation rejects experiment
outputs or gridded products outside that selection.

## Directory contract

```text
input_data/
├── source/                 # immutable files extracted from the two archives
│   ├── facts/
│   └── supporting/
└── derived/                # local build product; ignored and not republished

reproduced/
├── processing/
├── figures/
├── tables/
└── executed_notebooks/
```

The empty directories are tracked while their payloads are ignored. Set
`TESDAL26_DATA` only when the derived tree is stored somewhere other than
`input_data/derived/`.

## Reproduce the paper

Download `FILE_SHA256SUMS` alongside the archives you need. From their download
directory, verify the files present:

```bash
sha256sum --check --ignore-missing FILE_SHA256SUMS
```

The checksum list covers all three archives and the release documents;
`--ignore-missing` allows downloading only the files needed for your workflow.
Then extract the two analysis archives from the repository root:

```bash
tar -xzf /path/to/tesdal26_facts_output.tgz -C input_data/source
tar -xzf /path/to/tesdal26_supporting_data.tgz -C input_data/source
```

The archives contain their `facts/` and `supporting/` directory names. Then
run:

```bash
# Verify membership, sizes, and checksums inside both analysis archives.
python dataset/scripts/validate_source_record.py

# Create the notebook-ready analysis tree.
python dataset/scripts/build_analysis_data.py

# Validate checksums, NetCDF schemas, portable notebook paths, and result coverage.
python dataset/scripts/validate_analysis_data.py

# Preview or execute the complete final-result plan.
python dataset/scripts/run_reproduction.py --plan
python dataset/scripts/run_reproduction.py
```

The runner executes notebooks with the same Python interpreter used to start
it; no separately registered notebook kernel or machine-specific kernel name is
required.

The Hermans et al. (2021) EffCS/TCR source files are not included in either
archive. They can be downloaded and verified separately with
`python dataset/scripts/fetch_hermans2021.py` when rebuilding the upstream
CMIP6 scenario tables; see [EXTERNAL_SOURCES.md](EXTERNAL_SOURCES.md).

`run_reproduction.py` executes each producer notebook in an isolated output
directory, preserves the executed notebook and inline figures, and independently
recalculates Main Tables 1–2 and Supplement Table S6. Its final evidence file is
`reproduced/REPRODUCTION_REPORT.json`.

For a faster structural check after a full validation has already passed:

```bash
python dataset/scripts/validate_source_record.py --skip-hashes
python dataset/scripts/validate_analysis_data.py --skip-hashes --skip-netcdf
```

## What the local build does

`config/dataset_spec.json` defines membership and selection.
`build_analysis_data.py`:

1. requires every selected source to appear in the canonical source manifest;
2. selects named scenario and workflow coordinates from the three complete
   tide-gauge aggregates while retaining every sample, year, location,
   component, and floating-point value;
3. copies all other required FACTS and supporting checkpoints byte-for-byte;
4. creates the small compatibility aliases required by historical notebooks;
5. writes a local manifest, checksum list, and build summary.

The resulting analysis tree contains 2,108 data and metadata files totaling
12,232,577,648 bytes, reproducible from the two canonical archives.

## Result coverage

`RESULT_COVERAGE.csv` maps Figures 1–8, Tables 1–2, Figures S1–S12, and Tables
S1–S6 to producer notebooks and required data paths. `FIGURE_OUTPUTS.csv`
maps all 20 published figure assets to notebook cells and configured variants.
The standard plan has 20 executions from 19 distinct notebooks. Validation
fails when a result contract or supplement matrix is incomplete, or when a
producer notebook contains a machine-specific path.

The source archives define an analysis-checkpoint boundary. They support every
paper analysis but do not include the multi-terabyte raw CMIP6 inputs or the
complete FACTS workspace. The [CMIP6 documentation](../cmip6/README.md) records
that upstream lineage.

## License

The Zenodo dataset uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Cite the paper dataset and the original observational, reanalysis, and CMIP6
sources described in [SOURCE_DATA.md](SOURCE_DATA.md); source-specific rights
and attribution requirements remain applicable.
