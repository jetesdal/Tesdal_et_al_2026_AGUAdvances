# One-record Zenodo reproduction workflow

This repository uses **one canonical Zenodo record**. That record contains the
original, unique analysis checkpoints used by Tesdal et al. (2026), not a
pre-distilled second dataset. The transformations from those checkpoints to the
smaller notebook-ready tree are executable and versioned here.

The record has two payload archives for organization, but they belong to the
same DOI:

1. `tesdal-et-al-facts-checkpoints-v1.0.0.tar.zst` — the specific FACTS
   experiment/output checkpoints (1,119 files; 34,643,147,080 bytes before
   archive compression);
2. `tesdal-et-al-supporting-checkpoints-v1.0.0.tar.zst` — CMIP6-derived
   products, AMOC checkpoints, observations/reanalyses, metadata, and table
   references (872 files; 67,459,084 bytes).

The exact canonical boundary is 1,991 files and 34,710,606,164 bytes. It fits
within [Zenodo's default 50 GB record quota](https://help.zenodo.org/docs/deposit/manage-quota/). `manifests/SOURCE_MANIFEST.csv`
records every member, original publisher path, byte count, role, and SHA-256.

## Directory contract in a fresh clone

```text
zenodo_data/
├── source/                 # immutable files extracted from the Zenodo record
│   ├── facts/
│   └── supporting/
└── derived/                # local build product; ignored by Git and not uploaded

reproduced/
├── processing/
├── figures/
├── tables/
└── executed_notebooks/
```

The empty source and derived directories are tracked, while their contents are
ignored. A user may keep the derived data elsewhere by setting
`TESDAL_ZENODO_DATA`; all notebooks otherwise default to
`zenodo_data/derived/`.

## Reproduce from the canonical record

After cloning, download both archive files from the **same Zenodo record** and
extract them from the repository root:

```bash
zstd -dc /path/to/tesdal-et-al-facts-checkpoints-v1.0.0.tar.zst \
  | tar -xf - -C zenodo_data/source
zstd -dc /path/to/tesdal-et-al-supporting-checkpoints-v1.0.0.tar.zst \
  | tar -xf - -C zenodo_data/source
```

The archives contain their `facts/` and `supporting/` directory names. Then run:

```bash
# One-time integrity verification of all downloaded bytes
python zenodo/scripts/validate_source_record.py

# Transparent, restartable source -> analysis-ready transformation
python zenodo/scripts/build_analysis_data.py

# Validate checksums, NetCDF headers, schemas, notebook paths, and 28-result coverage
python zenodo/scripts/validate_analysis_data.py

# Show or execute the complete final-result notebook plan
python zenodo/scripts/run_reproduction.py --plan
python zenodo/scripts/run_reproduction.py
```

The Hermans et al. (2021) EffCS/TCR source files are not included in either
archive. They remain available from their authoritative 4TU.ResearchData DOI
and can be downloaded and verified separately with
`python zenodo/scripts/fetch_hermans2021.py`. They are needed only to rebuild
the upstream CMIP6 scenario tables; see
[`EXTERNAL_SOURCES.md`](EXTERNAL_SOURCES.md).

`run_reproduction.py` executes each producer notebook into its own directory,
preserves the executed notebook and inline figures, and independently
recalculates Main Tables 1–2 and Supplement Table S6. Its final evidence file is
`reproduced/REPRODUCTION_REPORT.json`.

For a faster structural check, omit the expensive source rehash and NetCDF
opens only when the full validation has already passed:

```bash
python zenodo/scripts/validate_source_record.py --skip-hashes
python zenodo/scripts/validate_analysis_data.py --skip-hashes --skip-netcdf
```

## What the local build does

`config/dataset_spec.json` is the membership and selection specification.
`build_analysis_data.py`:

1. requires every selected source to appear in the canonical source manifest;
2. selects named scenario/workflow coordinates from the three full tide-gauge
   aggregates while retaining every sample, year, location, component, and
   original floating-point value;
3. copies all other required FACTS and supporting checkpoints byte-for-byte;
4. creates the small legacy-layout aliases used by historical notebooks; and
5. writes a complete local manifest, SHA-256 list, and build summary.

The expected local result is 2,382 data/metadata files totaling 12,897,656,430 bytes (12.898 GB).
It is reproducible from the canonical record and is therefore neither committed
to GitHub nor deposited as a second Zenodo dataset.

## Result coverage

`RESULT_COVERAGE.csv` maps Figures 1–8, Tables 1–2, Figures S1–S12, and Tables
S1–S6 to producer notebooks and required derived-data paths. `FIGURE_OUTPUTS.csv`
maps all 20 published figure assets to their exact notebook cell and configured
variant. The standard plan has 20 executions from 19 distinct notebooks. Validation fails
if any of the 28 result contracts is incomplete, if any of the three 5-by-7
supplement matrices is incomplete, or if a producer notebook contains a
cluster-specific code path.

The source record is an **analysis-checkpoint boundary**. It is sufficient for
the paper analyses but does not claim to contain raw multi-terabyte CMIP6 input
or the complete 687.5 GB FACTS workspace. The existing `cmip6/` documentation
records that upstream lineage.

## Maintainer-only publication commands

These commands are not needed by reproduction users. They assemble the record
from the retained publisher sources, emit the tracked source manifest, validate
it, and create two archive files for one Zenodo deposit:

```bash
python zenodo/scripts/stage_source_record.py \
  --facts-root /path/to/original/facts \
  --work-root /path/to/original/work
bash zenodo/scripts/package_source_record.sh
```

By default, the upload-ready files are written to
`zenodo/dist/canonical-v1.0.0/`, isolated from any older local packaging
artifacts.

`--manifest-only` inventories without copying the 34.7 GB payload. Publisher
source locations are arguments and are never embedded in notebook code or in
the public reproduction procedure.
