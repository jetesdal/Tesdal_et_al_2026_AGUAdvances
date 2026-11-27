# CMIP6 input preparation for FACTS

This directory preserves the notebooks used to transform CMIP6 output into the
CMIP6 input datasets consumed by the FACTS experiments for Tesdal et al. (2026).
The workflow below was reverse-engineered from notebook code, stored outputs,
and file names.

The definitive CMIP6 input archive used by the Tesdal et al. FACTS TLM/XTLM
experiments is **`tlm_sterodynamics_cmip6_v20221106_data.tgz`**, included in the
[Zenodo dataset](https://doi.org/10.5281/zenodo.23748983) alongside the two analysis archives.
The draft remains unpublished; use the verified [Drive mirror](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view)
until the Zenodo downloads become public.
Its verified size, SHA-256, and pipeline settings are recorded in
[TLM_INPUT_DATA.md](TLM_INPUT_DATA.md).

The scientific calculations and saved notebook outputs are preserved. Seven
core producer/consumer notebooks have portability-only edits: included files
are read from and written to `cmip6/data`, figures are written to
`cmip6/figures`, and the very large spatial products can be located with an
environment variable. Many notebooks still contain alternative code paths,
commented configuration choices, and hard-coded model or scenario selections.
Read **Before running** before running them.

## Directory structure

~~~
cmip6/
├── README.md
├── environment.yml              # Single pinned environment for all steps
├── TLM_INPUT_DATA.md          # Definitive TLM archive identity and provenance
├── data/
│   ├── annual/
│   │   ├── gsat/                # 206 annual GSAT NetCDF files
│   │   └── gmtsl/               # 184 annual GMTSL NetCDF files
│   ├── auxiliary/               # FACTS location list and 1-degree cell areas
│   ├── observations/            # Small observational comparison input
│   ├── summaries/               # Scenario-level GSAT/GMTSL CSV tables
│   ├── external/spatial/        # Placeholder for uncommitted large fields
│   └── facts/                   # FACTS-ready output written by Step 4
├── figures/                     # Figure output from the edited core notebooks
└── notebooks/
    ├── 01_prepare_monthly/
    │   ├── tas/                  # Generic CMIP6 temperature preparation
    │   ├── zostoga/              # Generic, model-specific, and alternate steric routes
    │   ├── zos/                  # Generic CMIP6 dynamic sea-level preparation
    │   ├── psl/                  # Generic CMIP6 sea-level-pressure preparation
    │   └── special_sources/      # GFDL, CM4-high-resolution, and SPEAR routes
    ├── 02_build_annual_products/ # Annualization, drift removal, baselines, regridding
    ├── 03_apply_inverse_barometer/
    └── 04_export_to_facts/
~~~

There are 55 notebooks in this snapshot. The large number in
[zostoga/model_specific](notebooks/01_prepare_monthly/zostoga/model_specific/)
reflects model-specific grids, calendars, missing fields, and alternate routes
used to calculate or retrieve thermosteric sea level.

## Pipeline overview

Run the workflow for one target scenario at a time. The notebooks recognize
ssp119, ssp126, ssp245, ssp370, and ssp585, although model coverage is not
identical across scenarios.

~~~
CMIP6/Pangeo/ESGF/GFDL source data
                  |
                  v
Step 1: standardized monthly tas, zostoga, zos, and psl
                  |
                  v
Step 2: annual, dedrifted GSAT and GMTSL; annual 1-degree zos and psl
                  |
                  v
Step 3: inverse-barometer-corrected 1-degree zos
                  |
                  v
Step 4: FACTS historical and scenario NetCDF inputs
                  |
                  v
Step 5: package tlm_sterodynamics_cmip6_v20221106_data.tgz
                  |
                  v
FACTS TLM/XTLM experiments
~~~

The lightweight products required by the final export are included at:

- `data/annual/gsat/` for annual, dedrifted GSAT.
- `data/annual/gmtsl/` for annual, dedrifted GMTSL.
- `data/auxiliary/` for the FACTS location list and grid-cell areas.
- `data/observations/` and `data/summaries/` for lightweight figure inputs and
  scenario summary tables.
- `data/facts/` for final FACTS-ready output.

Each edited core notebook locates `cmip6/` from the current working directory,
so it can be opened from either the repository root or its notebook directory.
No user-specific absolute path is needed for the included files.

The standardized monthly stores and the spatial annual fields are too large to
commit. Step 1 notebooks use `TESDAL26_CMIP6_WORK` for generated working files
and `TESDAL26_CMIP6_SOURCE` for locally acquired upstream inputs. By default,
these resolve to `input_data/cmip6_work/` and `input_data/cmip6_source/`.
The source root uses neutral subdirectories such as `archive/`, `mirror/`,
`raw/gfdl/`, and `observations/`; users can populate only the branches needed
for the model-specific route they run.
For Steps 2C, 2D, and 3B, set `CMIP6_SPATIAL_DATA_DIR` to a directory containing
the annual `zos`, `psl`, and corrected `zos_ibe` products. If it is not set,
the notebooks look in `data/external/spatial/`. For Step 4 `zos` export, the
more specific `CMIP6_ZOS_IBE_DIR` may be set. Set `FACTS_MODULE_DATA_DIR` only
when comparing generated output with a separate FACTS module-data installation.

See [data/README.md](data/README.md) for the committed-data inventory and
provenance.

## Environment

From the repository root, create the same pinned environment for every step:

```bash
conda env create -f cmip6/environment.yml
conda activate tesdal-cmip6
```

The pins retain the `momlevel` behavior used for thermosteric calculations
while providing xESMF and ESMF for the spatial processing. GFDL-specific
notebooks that import `om4labs` additionally require that internal package and
access to the corresponding GFDL archives.

## Step 1 — Prepare standardized monthly data

### Purpose

Retrieve CMIP6 or local GFDL output, normalize dimensions and coordinates,
retain time-step duration (dt) where needed, and write consistently named
monthly products for piControl, historical, and the selected SSP scenario.

### Notebooks

The generic routes are:

- [cmip6_tas.ipynb](notebooks/01_prepare_monthly/tas/cmip6_tas.ipynb) for
  near-surface air temperature.
- [cmip6_steric.ipynb](notebooks/01_prepare_monthly/zostoga/cmip6_steric.ipynb)
  for published or calculated thermosteric sea level.
- [cmip6_zos.ipynb](notebooks/01_prepare_monthly/zos/cmip6_zos.ipynb) for
  dynamic sea level.
- [cmip6_psl.ipynb](notebooks/01_prepare_monthly/psl/cmip6_psl.ipynb) for
  sea-level pressure.

For zostoga, use a notebook from
[zostoga/model_specific](notebooks/01_prepare_monthly/zostoga/model_specific/)
when the generic route does not handle a model's grid, calendar, available
variables, or reference state. All 29 model-specific steric notebooks found
with the original workflow are retained there.

Additional routes and helpers are preserved in:

- [zostoga/alternate_sources](notebooks/01_prepare_monthly/zostoga/alternate_sources/)
  for file-based and ESGF zostoga ingestion.
- [zostoga/helpers](notebooks/01_prepare_monthly/zostoga/helpers/) for AWI and
  KIOST regridding and areacella handling.
- [special_sources/gfdl](notebooks/01_prepare_monthly/special_sources/gfdl/)
  for GFDL CM4/ESM4 source processing.
- [special_sources/cm4hires](notebooks/01_prepare_monthly/special_sources/cm4hires/)
  for CM4X high-resolution fields and thermosteric calculations.
- [special_sources/spear](notebooks/01_prepare_monthly/special_sources/spear/)
  for SPEAR tas, zostoga, zos, and sea-level-pressure conversion to standardized
  CMIP-style names.

### Inputs

- Pangeo CMIP6 catalog at
  https://storage.googleapis.com/cmip6/pangeo-cmip6.json.
- ESGF/OpenDAP data and locally downloaded CMIP6 NetCDF files.
- GFDL archive or local raw output for CM4, CM4X, ESM4, and SPEAR branches.
- Static grid fields such as areacella, sftlf, ocean volume, and wet masks.

### Intermediate products

The downstream notebooks discover products using these naming conventions:

~~~
$TESDAL26_CMIP6_WORK/data/cmip/interim/
  {model}_{experiment}_{member}_global_{years}_tref_monthly.nc
  {model}_{experiment}_{member}_global_{years}_zostoga_monthly.nc
  {model}_{scenario}_{member}_global_{years}_zostoga_ref_monthly.nc

$TESDAL26_CMIP6_WORK/data/cmip/zarr/
  {model}_{experiment}_{member}_global_{years}_tas_monthly/
  {model}_{experiment}_{member}_global_{years}_zos_monthly/
  {model}_{experiment}_{member}_global_{years}_psl_monthly/
~~~

Some alternate branches use steric_ref, slp, or source-specific temporary names
before converting to these standardized names.

### Milestone 1

Do not continue until every selected model has readable monthly data for:

1. piControl;
2. historical through 2014; and
3. the target SSP scenario from 2015 onward.

For each historical/scenario member intended for FACTS, the same member must be
present in both periods. The discovery cells at the start of the Step 2
notebooks should list the model without reporting **No file available**. The
monthly products must also contain, or have a matching Zarr store containing,
the dt values used for duration-weighted annual means.

## Step 2 — Build annual, dedrifted products

The four notebooks in
[02_build_annual_products](notebooks/02_build_annual_products/) can be run as
independent variable branches after Milestone 1.

### Step 2A — GSAT

Notebook:
[tas_intercomparison.ipynb](notebooks/02_build_annual_products/tas_intercomparison.ipynb)

Processing:

1. Match historical and scenario ensemble members.
2. Select the corresponding piControl segment using the notebook's
   model/member-specific yr_init mapping.
3. Calculate duration-weighted annual means.
4. Fit and remove a linear piControl drift.
5. Express temperature relative to the 1961–1990 mean.

Output:

~~~
cmip6/data/annual/gsat/
  {model}_ens_{scenario}_global_{start}to{end}_gsat_annual.nc

cmip6/data/summaries/cmip6_gsat_global_{scenario}.csv
~~~

### Step 2B — GMTSL

Notebook:
[zostoga_intercomparison.ipynb](notebooks/02_build_annual_products/zostoga_intercomparison.ipynb)

Processing:

1. Join historical and scenario zostoga for common ensemble members.
2. Select the matching piControl segment using yr_init.
3. Calculate duration-weighted annual means.
4. Fit and remove linear piControl drift.
5. Remove the 2002–2018 climatology.
6. Convert the resulting anomaly to millimetres.

Output:

~~~
cmip6/data/annual/gmtsl/
  {model}_ens_{scenario}_global_{start}to{end}_gmtsl_annual.nc

cmip6/data/summaries/cmip6_gmtsl_global_{scenario}.csv
~~~

### Step 2C — Dynamic sea level (zos)

Notebook:
[zos_intercomparison.ipynb](notebooks/02_build_annual_products/zos_intercomparison.ipynb)

Processing:

1. Join historical and scenario members and align them with piControl.
2. Calculate annual means and remove linear control drift.
3. Remove each grid point's 2002–2018 climatology.
4. Remove each field's time-varying global area-weighted ocean mean using
   areacello and the stable wet mask.
5. Save the native-grid annual field.
6. Regrid to a global 1-degree grid with xESMF, normally using bilinear.

Outputs:

~~~
${CMIP6_SPATIAL_DATA_DIR}/
  {model}_ens_{scenario}_global_{start}to{end}_zos_annual.nc
  {model}_ens_{scenario}_global_{start}to{end}_zos_annual_1x1deg_bilinear.nc
~~~

### Step 2D — Sea-level pressure (psl)

Notebook:
[psl_intercomparison.ipynb](notebooks/02_build_annual_products/psl_intercomparison.ipynb)

Processing:

1. Join common historical and scenario members.
2. Calculate duration-weighted annual means.
3. Remove the 2002–2018 climatology.
4. Regrid to the same global 1-degree grid used for zos.

Output:

~~~
${CMIP6_SPATIAL_DATA_DIR}/
  {model}_ens_{scenario}_global_{start}to{end}_psl_annual_1x1deg_bilinear.nc
~~~

### Milestone 2

For every model to receive an inverse-barometer correction, both 1-degree files
must exist and must share at least one ensemble member:

~~~
*_zos_annual_1x1deg_bilinear.nc
*_psl_annual_1x1deg_bilinear.nc
~~~

For every model to be exported, its gsat_annual.nc and/or gmtsl_annual.nc must
also exist, depending on the FACTS variable being prepared. Confirm that the
annual year coordinate begins with the available historical record and reaches
the intended scenario endpoint.

## Step 3 — Apply the inverse-barometer correction

### Step 3A — Create the common grid-area file

Notebook:
[facts_grid_area_1x1.ipynb](notebooks/03_apply_inverse_barometer/facts_grid_area_1x1.ipynb)

Input:

~~~
cmip6/data/auxiliary/location.lst
~~~

Outputs:

~~~
cmip6/data/auxiliary/grid_area_global_1x1.nc
cmip6/data/auxiliary/grid_area_global_1x1_0to359.nc
~~~

The longitude-shifted 0to359 file is the one currently read by the correction
notebook.

### Step 3B — Correct zos

Notebook:
[ibe_correction.ipynb](notebooks/03_apply_inverse_barometer/ibe_correction.ipynb)

For each common model/member, the notebook masks pressure with the valid zos
ocean domain, removes the area-weighted pressure mean, and calculates:

~~~
IBE = -pressure_anomaly / (rho * g)
rho = 1025.0 kg m-3
g   = 9.80665 m s-2
~~~

The correction is converted to millimetres and added to zos. The output dataset
contains corrected zos and the ibe field.

Intended canonical output:

~~~
${CMIP6_SPATIAL_DATA_DIR}/
  {model}_ens_{scenario}_global_{start}to{end}_zos_ibe_annual_1x1deg_bilinear.nc
~~~

### Milestone 3

The canonical zos_ibe_annual_1x1deg_bilinear.nc file must exist for each model
to be exported. Verify that it contains the expected members, the variables zos
and ibe, and the same annual coverage as the Step 2 inputs.

The current correction notebook writes a filename ending in
**_bilinear_new.nc**, while the export notebook searches for
**_bilinear.nc**. This discrepancy must be resolved explicitly before Step 4;
otherwise the export notebook will report that no file is available. The
preserved notebooks have not been edited to hide this historical mismatch.

## Step 4 — Export FACTS-ready CMIP6 inputs

Notebook:
[Export_to_FACTS.ipynb](notebooks/04_export_to_facts/Export_to_FACTS.ipynb)

Run this notebook separately for each combination of scenario and input
variable:

| var | Input product | FACTS variable directory |
| --- | --- | --- |
| tas | *_gsat_annual.nc | tas/ |
| zostoga | *_gmtsl_annual.nc | zostoga/ |
| zos | *_zos_ibe_annual_1x1deg_bilinear.nc | zos/ |

Processing:

1. Discover available models from the annual product names.
2. Select the intended ensemble member for each model/scenario.
3. Drop missing years and invalid all-NaN fields.
4. Convert zostoga and zos from millimetres to metres.
5. Linearly extrapolate records ending in 2096–2099 through 2100.
6. Construct annual mid-year Gregorian time coordinates.
7. Split data into historical (through 2014) and scenario (from 2015) files.

Outputs:

~~~
cmip6/data/facts/tas/{model}/
  tas_Ayr_{model}_historical_{member}_gn_{start}-2014_dedrifted.nc
  tas_Ayr_{model}_{scenario}_{member}_gn_2015-{end}_dedrifted.nc

cmip6/data/facts/zostoga/{model}/
  zostoga_Oyr_{model}_historical_{member}_gn_{start}-2014_dedrifted.nc
  zostoga_Oyr_{model}_{scenario}_{member}_gn_2015-{end}_dedrifted.nc

cmip6/data/facts/zos/{model}/
  zos_Oyr_{model}_historical_{member}_gn_{start}-2014_dedrifted_0mean_1deg_ibe.nc
  zos_Oyr_{model}_{scenario}_{member}_gn_2015-{end}_dedrifted_0mean_1deg_ibe.nc
~~~

### Milestone 4 — FACTS input directory complete

For every selected model/member/variable, confirm that:

1. one historical and one scenario file exist;
2. historical ends in 2014 and the scenario starts in 2015;
3. variables use the expected units (tas in temperature units and sea level in
   metres);
4. the final year is the intended scenario endpoint, normally 2100; and
5. the directory-comparison cells in Export_to_FACTS.ipynb report no
   unexplained missing models relative to the intended FACTS module-data set.

Only after this milestone should the generated files be packaged for the FACTS
projection experiments.

## Step 5 — Package the Tesdal-study TLM input archive

After `Export_to_FACTS.ipynb` has been run for all required variable/scenario
combinations and Milestone 4 has been satisfied, package the completed
top-level `cmip6/` directory as:

```text
tlm_sterodynamics_cmip6_v20221106_data.tgz
```

This archive is the final CMIP6 dataset used to run the FACTS TLM/XTLM
experiments in the Tesdal study. It contains `cmip6/tas/`,
`cmip6/zostoga/`, and `cmip6/zos/`. The study artifact is 16,642,680,561
bytes and has SHA-256
`f3bd379428af2e2d337976da6d234e29cf4fa9ccfd335e6d8d4fca499b3e9390`.

The archive is not committed to the repository. It is included in the
[Zenodo dataset](https://doi.org/10.5281/zenodo.23748983) as a separate file alongside the two
analysis-checkpoint archives. While the Zenodo draft is unpublished, download
the verified file from the [Drive mirror](https://drive.google.com/file/d/1j_PrzKiAn9dlZUvr0yU6_3SeQiyhUNaM/view). See [TLM_INPUT_DATA.md](TLM_INPUT_DATA.md) for verification
instructions and the archive layout.

The paper configurations select `pipeline.gfdl.yml` and
`pipeline.gfdl.cmip.yml`. Configure the ocean-preprocessing task in the
selected pipeline to stage `tlm_sterodynamics_cmip6_v20221106_data.tgz`. See
[TLM_INPUT_DATA.md](TLM_INPUT_DATA.md) for the pipeline staging contract.

### Milestone 5 — Publication/run artifact verified

Before launching FACTS, confirm that:

1. the archive extracts to a top-level `cmip6/` directory containing `tas/`,
   `zostoga/`, and `zos/`;
2. its filename is `tlm_sterodynamics_cmip6_v20221106_data.tgz`; and
3. its SHA-256 matches the value above.

## Before running

- Set scenario, model, member, and variable selections explicitly; saved cells
  show the last partial run. Remove active model restrictions before a full run.
- Preserve each notebook's `yr_init` mapping between members and piControl
  branch years.
- For zostoga, select the appropriate generic, model-specific, or alternate
  route and use the filename suffix expected by the annual notebook.
- Use a clean export directory. Historical output names are scenario-independent,
  while the 2002–2018 sea-level baseline includes scenario years.
- Set the documented external-data environment variables. GFDL and SPEAR routes
  additionally require their source archives.
- Create and activate the single environment in `cmip6/environment.yml`.
- Use the verified `v20221106` archive for FACTS experiments and check its
  SHA-256 before running.

## Data-size boundary

The repository includes about 11 MB of annual scalar products, summary tables,
and grid auxiliaries. The reproduction-critical generated intermediates that
remain outside repository total **2,915,714,383,786 bytes (2.916 TB; 2.652 TiB)**.
This includes 2.689 TB of monthly Zarr archives and these annual spatial fields:

- annual 1-degree `psl`: approximately 30.7 GB;
- native-grid annual `zos`: approximately 100.4 GB;
- annual 1-degree `zos`: approximately 32.9 GB; and
- inverse-barometer-corrected `zos`: approximately 62.5 GB.

Counting pipeline-adjacent products and final FACTS outputs brings the
inventoried generated-but-uncommitted footprint to **3.168 TB
(2.881 TiB)**. Packaged inputs and duplicate archive copies are excluded
from this generated-product inventory.

The verified compressed TLM input archive packages FACTS-ready CMIP6 files.
Its 16.643 GB size is reported separately from this historical snapshot's
storage totals. It can be distributed as one file, unlike the multi-terabyte
intermediate collection.

Keep those products outside the version-controlled tree and point `CMIP6_SPATIAL_DATA_DIR` (and, when
needed, `CMIP6_ZOS_IBE_DIR`) at their location.

The complete category inventory, exact byte totals, published archive feasibility
assessment, and file-level manifest are in
[EXTERNAL_DATA_INVENTORY.md](EXTERNAL_DATA_INVENTORY.md).

## Files not included

Plot-only intercomparison notebooks and downstream scientific-analysis
notebooks were not copied. Notebooks such as slevel_ens_decomp.ipynb and
slevel_ens_1x1.ipynb consume related products but are not on the observed path
that creates the three inputs read by Export_to_FACTS.ipynb.
