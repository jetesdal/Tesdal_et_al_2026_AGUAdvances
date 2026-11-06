# Canonical dataset reproduction workflow

The reproduction begins with one canonical dataset release organized as two
archives:

1. `tesdal26_facts_output.tgz` — the FACTS experiment configurations and output
   checkpoints (845 files; 33,978,067,224 bytes before archive compression);
2. `tesdal26_supporting_data.tgz` — CMIP6-derived products, AMOC checkpoints,
   observations and reanalyses, metadata, and table references (872 files;
   67,459,036 bytes).

Together they contain 1,717 files totaling 34,045,526,260 bytes. The hosting
service is not part of the directory structure, filenames, scripts, or
notebook configuration. `manifests/SOURCE_MANIFEST.csv` records every
member, byte count, scientific role, and SHA-256 checksum.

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

After obtaining both files from the published data release, extract them from
the repository root:

```bash
tar -xzf /path/to/tesdal26_facts_output.tgz -C input_data/source
tar -xzf /path/to/tesdal26_supporting_data.tgz -C input_data/source
```

The archives contain their `facts/` and `supporting/` directory names. Then
run:

```bash
# Verify membership, sizes, and checksums of all downloaded files.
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
12,232,576,574 bytes, reproducible from the two canonical archives.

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

## Maintainer-only packaging

These commands are not required for reproduction. They stage the retained
sources, build the manifest, validate the payload, and create the two
`tesdal26_*.tgz` archives:

```bash
python dataset/scripts/stage_source_record.py \
  --facts-root /path/to/retained/facts \
  --work-root /path/to/retained/supporting
bash dataset/scripts/package_source_record.sh
```

The output files are written to `dataset/dist/`. Source locations are command
arguments and are never embedded in notebooks, manifests, or user-facing
instructions.

## Upload an unpublished Zenodo draft

The dataset record contains only `README.md`, `tesdal26_facts_output.tgz`, and
`tesdal26_supporting_data.tgz`. The short dataset README comes from
`RELEASE_README.md`; this document remains the detailed repository guide.
The uploader checks those three files against the internal
`dist/FILE_SHA256SUMS` list. It does not upload that list or the other repository
sidecars. Check the local bundle without contacting Zenodo:

```bash
python3 dataset/scripts/upload_zenodo_draft.py
```

Create a personal access token in
[Zenodo's token settings](https://zenodo.org/account/settings/applications/tokens/new/)
with only the `deposit:write` scope. Then run from an interactive terminal:

```bash
python3 dataset/scripts/upload_zenodo_draft.py --upload
```

Enter the token at the hidden terminal prompt. The uploader does not save it.
It verifies transferred files and prints the draft URL. Re-running resumes the
same draft and skips completed files after checking their sizes and checksums;
an interrupted file must restart. The draft ID is saved in the ignored
`dataset/zenodo_upload_state.json`, outside the upload bundle.

To check authenticated account access without reading the large archives or
creating a draft:

```bash
python3 dataset/scripts/upload_zenodo_draft.py --check-access
```

The upload command also makes this account-access check before checking the
bundle. Successful authenticated access does not guarantee permission to create
a draft: Zenodo also requires email confirmation before the first upload.
If Zenodo reports a network traffic block, follow its support instructions;
adding publishing permission will not resolve that block.

Review the title, creators, description, original-source references, and license
in Zenodo before publishing. The uploader does not publish or set those fields.

To simplify an existing draft that already contains both archives:

```bash
python3 dataset/scripts/upload_zenodo_draft.py --sync-draft
```

This verifies both remote archives against the local files, replaces the README
when needed, and removes the known repository sidecars from that draft. It
requires an existing draft ID in the local state or `--deposition-id`. This mode
does not create a new draft or upload, replace, or delete either archive.
