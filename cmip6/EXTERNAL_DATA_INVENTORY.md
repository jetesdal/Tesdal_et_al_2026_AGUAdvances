# External CMIP6 data inventory

This inventory documents generated CMIP6/FACTS data found in the relocated
workflow snapshot but **not available in the GitHub repository**. It was
measured on 2026-10-08 from `/scratch/cimes/jt7058/noaardhpcs/work`, which
mirrors the original `/work/jet` workspace.

Sizes below are apparent file bytes—the amount that would be uploaded—not
filesystem block usage. GB is decimal (10^9 bytes); GiB and TiB are binary.

## Headline totals

| Scope | Files | Bytes | GB | TiB |
| --- | ---: | ---: | ---: | ---: |
| Reproduction-critical intermediates | 3,295 | 2,915,714,383,786 | 2,915.714 | 2.652 |
| Pipeline-adjacent/legacy products and versioned packages | 235 | 287,187,569,876 | 287.188 | 0.261 |
| Final FACTS-ready outputs (not intermediates) | 882 | 22,728,016,098 | 22.728 | 0.021 |
| Archive directories/likely duplicate copies | 383 | 32,000,035,546 | 32.000 | 0.029 |
| **All generated material physically absent from GitHub** | **4,795** | **3,257,630,005,306** | **3,257.630** | **2.963** |


The total needed for the documented processing chain is **2,915,714,383,786 bytes
(2,915.714 GB; 2.652 TiB)**. The larger **3,257.630 GB
(2.963 TiB)** total also counts pipeline-adjacent products, retained package
versions, final FACTS outputs, and physical archive copies. Archive copies are reported
but should not be treated as unique scientific content.

The committed GSAT/GMTSL annual NetCDFs, summary CSVs, observational CSV, and
grid auxiliaries are not included here because they are already in GitHub.

## Original Hermans et al. climate-sensitivity input

The exploratory `zostoga_analysis.ipynb` and `zostoga_vs_gsat.ipynb` notebooks
merge `ecs_cmip6.txt` and `tcr_cmip6.txt` from the supporting dataset for
Hermans et al. (2021). These are not generated CMIP6 products and must not be
placed in the Tesdal et al. Zenodo record. Fetch them from the authoritative
4TU.ResearchData Version 1 record, DOI `10.4121/12958079.v1`, using
`python ../zenodo/scripts/fetch_hermans2021.py`. Exact archive/member checksums
and the derived-table validation are in `../zenodo/EXTERNAL_SOURCES.md`.

## Definitive Tesdal-study FACTS input archive

The direct CMIP6 input used for the Tesdal et al. FACTS TLM/XTLM runs is
**`tlm_sterodynamics_cmip6_v20221104_data.tgz`**. It packages the final Step 4
`cmip6/tas/`, `cmip6/zostoga/`, and `cmip6/zos/` trees; it is not an
additional independent scientific dataset.

| Property | Value |
| --- | --- |
| Size | 16,024,651,093 bytes (16.025 GB; 14.924 GiB) |
| SHA-256 | `f75e80eb26b5e6188e16639728905de6b7f1dab2f71a304da1447692bb471f43` |
| Source | `/work/jet/data/cmip/slevel/tlm_sterodynamics_cmip6_v20221104_data.tgz` |
| Distribution | Zenodo deposit planned; DOI and URL to be added |

This exact version is the study artifact. Five older packages in the same
directory are superseded, and the later `v2024` archive named by current
GFDL/XTLM pipeline code is not the Tesdal-study input. See
[TLM_INPUT_DATA.md](TLM_INPUT_DATA.md) for the complete version table and
pipeline compatibility notes.

## Reproduction-critical intermediates

### Step 1: standardized and derived monthly archives

These are tarred Zarr stores in `/work/jet/data/cmip/zarr/`.

| Dataset class | Files | GB | GiB |
| --- | ---: | ---: | ---: |
| `zarr_halosteric` | 45 | 92.989 | 86.603 |
| `zarr_halosteric_ref` | 27 | 15.420 | 14.361 |
| `zarr_ocean_z` | 72 | 32.931 | 30.669 |
| `zarr_psl` | 342 | 94.527 | 88.035 |
| `zarr_steric` | 107 | 148.888 | 138.663 |
| `zarr_steric_ref` | 154 | 67.065 | 62.460 |
| `zarr_swmt_variables` | 91 | 1,520.473 | 1,416.050 |
| `zarr_tas` | 377 | 88.682 | 82.591 |
| `zarr_thermosteric` | 54 | 105.356 | 98.120 |
| `zarr_thermosteric_gr` | 1 | 0.335 | 0.312 |
| `zarr_thermosteric_ref` | 48 | 19.919 | 18.551 |
| `zarr_thetao_and_so` | 4 | 93.017 | 86.629 |
| `zarr_zos` | 385 | 409.364 | 381.250 |

Subtotal: **2,688,965,570,560 bytes (2,688.966 GB; 2.446 TiB)**.

### Step 1: monthly NetCDF and static-grid intermediates

These are the pipeline-relevant files selected from
`/work/jet/data/cmip/interim/`; unrelated AMOC files in that shared directory
are excluded.

| Dataset class | Files | GB | GiB |
| --- | ---: | ---: | ---: |
| `interim_static_global` | 26 | 0.197 | 0.183 |
| `interim_tref` | 403 | 0.015 | 0.014 |
| `interim_zostoga` | 184 | 0.012 | 0.011 |
| `interim_zostoga_ref` | 228 | 0.008 | 0.007 |

### Steps 2-3: annual spatial products

These are the large fields needed for the spatial branch and inverse-barometer
correction.

| Dataset class | Files | GB | GiB |
| --- | ---: | ---: | ---: |
| `annual_zos_native` | 180 | 100.377 | 93.483 |
| `annual_zos_1x1deg` | 189 | 32.919 | 30.658 |
| `annual_psl_1x1deg` | 189 | 30.680 | 28.573 |
| `annual_zos_ibe_1x1deg` | 189 | 62.541 | 58.246 |

## Other generated data and retained package versions

Most rows below are generated products in the same sea-level workspace that
are not on the observed dependency chain ending at `Export_to_FACTS.ipynb`.
The `packaged_tlm_sterodynamics_tgz` row is the exception: it counts all six
retained versions of the post-export TLM input bundle, including the definitive
`v20221104` study artifact. All rows remain in the machine-readable inventory
so their physical storage is not silently lost.

| Dataset class | Files | GB | GiB |
| --- | ---: | ---: | ---: |
| `adjacent_halosteric_sea_level_0mean_annual` | 17 | 12.859 | 11.976 |
| `adjacent_halosteric_sea_level_0mean_annual_1x1deg_bilinear` | 17 | 3.533 | 3.290 |
| `adjacent_halosteric_sea_level_annual` | 17 | 12.859 | 11.976 |
| `adjacent_mass_sea_level_derived_0mean_annual` | 17 | 11.775 | 10.966 |
| `adjacent_mass_sea_level_derived_0mean_annual_10thdeg_nearest_s2d` | 9 | 117.107 | 109.064 |
| `adjacent_mass_sea_level_derived_0mean_annual_1x1deg_bilinear` | 17 | 3.140 | 2.925 |
| `adjacent_mass_sea_level_derived_annual` | 9 | 5.870 | 5.467 |
| `adjacent_steric_sea_level_0mean_annual` | 17 | 12.859 | 11.976 |
| `adjacent_steric_sea_level_0mean_annual_1x1deg_bilinear` | 17 | 3.533 | 3.290 |
| `adjacent_steric_sea_level_0mean_annual_1x1deg_nearest_s2d` | 10 | 1.439 | 1.341 |
| `adjacent_steric_sea_level_annual` | 17 | 12.859 | 11.976 |
| `adjacent_steric_sea_level_annual_1x1deg` | 5 | 0.785 | 0.731 |
| `adjacent_steric_sea_level_annual_1x1deg_nearest_s2d` | 9 | 1.309 | 1.219 |
| `adjacent_thermosteric_sea_level_0mean_annual` | 17 | 12.859 | 11.976 |
| `adjacent_thermosteric_sea_level_0mean_annual_1x1deg_bilinear` | 17 | 3.533 | 3.290 |
| `adjacent_thermosteric_sea_level_annual` | 17 | 12.859 | 11.976 |
| `packaged_tlm_sterodynamics_tgz` | 6 | 58.008 | 54.024 |

The unpacked final Step 4 FACTS-ready outputs are also absent: 315 `tas`
files (0.005 GB), 287 `zostoga` files (0.006 GB), and 280 `zos` files
(22.716 GB). The definitive `v20221104` archive is the compressed package of
those outputs used by FACTS, so it is not additional unique scientific
content. Two archive directories add another 32.000 GB of likely duplicate
material.

## Upstream data not counted

The inventory deliberately excludes raw/retrievable CMIP6 inputs and unrelated
project data. In the snapshot these include `data/cmip/netcdf/` (~5.7 TB),
`data/cmip/esgf/` (~228 GB), `data/cmip/pangeo/` (~188 GB), and
`data/cmip/uda/` (~43 GB). These are source downloads/caches, not generated
interim datasets, and some belong to unrelated analyses. The broader
`/work/jet/facts/` tree is likewise outside this CMIP6 preprocessing scope.

## Can this be stored in Zenodo?

The definitive Tesdal-study input archive can be stored in Zenodo and will be
provided there. It is one 16.025 GB file, below the normal single-record size
and file-count limits. The DOI and download URL will be added to
[TLM_INPUT_DATA.md](TLM_INPUT_DATA.md) after publication.

The complete multi-terabyte intermediate collection cannot be stored as a
normal single Zenodo deposit. Zenodo currently allows 50 GB and 100 files per
record. A one-time quota increase can raise a single record to at most 200 GB,
and Zenodo explicitly says that splitting one large dataset across many records
merely to evade the 50 GB limit is not fair use:

- [Zenodo: manage files](https://help.zenodo.org/docs/deposit/manage-files/)
- [Zenodo: manage storage quota](https://help.zenodo.org/docs/deposit/manage-quota/)
- [Zenodo size-limit and fair-use FAQ](https://support.zenodo.org/help/en-gb/1-upload-deposit/80-what-are-the-size-limitations-of-zenodo)

The 2.916 TB critical set is about 14.6 times the exceptional 200 GB
single-record ceiling. The complete 3.258 TB physical footprint is about 16.3
times that ceiling. It also contains thousands of files, so packaging would be
required even for smaller subsets.

A practical publication plan is:

1. Keep code, notebooks, manifests, and lightweight checkpoints in GitHub.
2. Deposit `tlm_sterodynamics_cmip6_v20221104_data.tgz` in the Tesdal Zenodo
   record together with the GitHub release metadata, inventory, and checksum.
3. Publish the Zenodo DOI in this repository and verify downloaded copies
   against the recorded SHA-256.
4. Store the multi-terabyte monthly and annual-spatial intermediates in an
   institutional/object store designed for large scientific datasets, with
   durable HTTPS or Globus access.
5. Link that large-data location from both the repository and Zenodo record.
6. If additional oversized subsets are to be placed in Zenodo, obtain an
   explicit exceptional agreement rather than splitting one dataset across
   many records.

Some semantically independent subsets fit individually: the annual 1-degree
`psl` set is 30.680 GB and the annual 1-degree `zos` set is 32.919 GB. The
62.541 GB corrected `zos_ibe` and 100.377 GB native `zos` sets require increased
quota. More than 100 files in each spatial set means they would also need to be
packaged into archives.

## Machine-readable inventories

- [`external_data_inventory.csv`](external_data_inventory.csv) summarizes every
  dataset class and evaluates the 50 GB, 200 GB, and 100-file thresholds.
- [`external_file_manifest.csv`](external_file_manifest.csv) lists all
  4,795 physical files, logical `/work/jet` path, class, and exact size.

The manifest intentionally omits checksums for the full 3.258 TB collection
because hashing it would require reading the entire dataset. The definitive
Tesdal input archive has been hashed separately: its SHA-256 is
`f75e80eb26b5e6188e16639728905de6b7f1dab2f71a304da1447692bb471f43`.
Checksums should likewise be generated for any additional publication
packages at packaging time.
