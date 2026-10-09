#!/usr/bin/env python3
"""Install the common Zenodo input/output path block in repository notebooks."""

from __future__ import annotations

import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
GROUPS = ("figures", "tables", "processing")
MARKER = "PROJECT_ROOT = _find_project_root()"

OLD_PATH_BLOCK = '''PROJECT_ROOT = _find_project_root()
DATA_ROOT = PROJECT_ROOT / "data"
AUX_DATA = DATA_ROOT / "auxiliary"
AMOC_DATA = DATA_ROOT / "amoc"
TABLE_DATA = DATA_ROOT / "tables"
PROCESSED_DATA = DATA_ROOT / "processed"
'''

NEW_PATH_BLOCK = '''PROJECT_ROOT = _find_project_root()

# The canonical Zenodo record is distilled into this local directory. Override it
# with TESDAL_ZENODO_DATA when the derived data live elsewhere.
import os
ZENODO_DATA_ROOT = Path(
    os.environ.get("TESDAL_ZENODO_DATA", PROJECT_ROOT / "zenodo_data" / "derived")
).expanduser().resolve()
FACTS_DATA = ZENODO_DATA_ROOT / "facts"
DATA_ROOT = ZENODO_DATA_ROOT / "data"
CMIP6_DATA = ZENODO_DATA_ROOT / "cmip6" / "data"
OBSERVATION_DATA = ZENODO_DATA_ROOT / "observations"
COMPARISON_DATA = ZENODO_DATA_ROOT / "comparisons"
REFERENCE_TABLE_DATA = ZENODO_DATA_ROOT / "reference_tables"
AUX_DATA = DATA_ROOT / "auxiliary"
AMOC_DATA = DATA_ROOT / "amoc"
TABLE_DATA = DATA_ROOT / "tables"
PROCESSED_DATA = DATA_ROOT / "processed"

# Generated products are deliberately separate from the immutable input data.
REPRODUCED_ROOT = PROJECT_ROOT / "reproduced"
REPRO_PROCESSING_DIR = Path(
    os.environ.get("TESDAL_PROCESSING_OUTPUT_DIR", REPRODUCED_ROOT / "processing")
).expanduser().resolve()
FIGURE_OUTPUT_DIR = Path(
    os.environ.get("TESDAL_FIGURE_OUTPUT_DIR", REPRODUCED_ROOT / "figures")
).expanduser().resolve()
TABLE_OUTPUT_DIR = Path(
    os.environ.get("TESDAL_TABLE_OUTPUT_DIR", REPRODUCED_ROOT / "tables")
).expanduser().resolve()
for _directory in (REPRO_PROCESSING_DIR, FIGURE_OUTPUT_DIR, TABLE_OUTPUT_DIR):
    _directory.mkdir(parents=True, exist_ok=True)
'''

PREPEND_BLOCK = '''from pathlib import Path

def _find_project_root() -> Path:
    start = Path.cwd().resolve()
    for candidate in (start, *start.parents):
        if (candidate / "DATA_REQUIREMENTS.md").exists():
            return candidate
    raise FileNotFoundError("Could not locate repository root")

''' + NEW_PATH_BLOCK


COMMON_REPLACEMENTS = {
    "workdir = '/scratch/cimes/jt7058/noaardhpcs/work/'": "workdir = str(ZENODO_DATA_ROOT) + '/'",
    "rootdir = '/scratch/cimes/jt7058/noaardhpcs/work/'": "rootdir = str(ZENODO_DATA_ROOT) + '/'",
    "rootdir = '/work/jet/'": "rootdir = str(ZENODO_DATA_ROOT) + '/'",
    "rootdir = workdir#'/work/jet/'": "rootdir = workdir",
    "rootdir = '/work/jet/facts/experiments/'": "rootdir = str(FACTS_DATA / 'experiments') + '/'",
    "facts_dir = '/work/jet/facts/experiments/'": "facts_dir = str(FACTS_DATA / 'experiments') + '/'",
    "exp_path = '/work/jet/facts/experiments/'": "exp_path = str(FACTS_DATA / 'experiments') + '/'",
    "rootdir = '/work/jet/facts/'": "rootdir = str(FACTS_DATA) + '/'",
    "outdir = '/work/jet/facts/'": "outdir = str(FACTS_DATA) + '/'",
    "outdir = '/work/jet/data/interim/'": "outdir = str(COMPARISON_DATA) + '/'",
    "rootdir = '/work/jet/data/'": "rootdir = str(DATA_ROOT) + '/'",
    "'/work/jet/facts/coupling_tide_gauges.nc'": "FACTS_DATA / 'coupling_tide_gauges.nc'",
    "'/work/jet/facts/coupling_n41_cmip_tide_gauges.nc'": "FACTS_DATA / 'coupling_n41_cmip_tide_gauges.nc'",
    "'/work/jet/eccov4r4_AtlArc_1992to2017_amoc_z_monthly.nc'": "OBSERVATION_DATA / 'eccov4r4_AtlArc_1992to2017_amoc_z_monthly.nc'",
    "'/work/jet/data/meridional_transports.nc'": "OBSERVATION_DATA / 'meridional_transports.nc'",
    "'/work/jet/data/moc_transports.nc'": "OBSERVATION_DATA / 'moc_transports.nc'",
    "'/work/jet/figure.png'": "FIGURE_OUTPUT_DIR / 'figure.png'",
    "'/work/jet/figure.pdf'": "FIGURE_OUTPUT_DIR / 'figure.pdf'",
    "'/home/jt7058/figure.png'": "FIGURE_OUTPUT_DIR / 'figure.png'",
    "'/home/jt7058/figure.pdf'": "FIGURE_OUTPUT_DIR / 'figure.pdf'",
    "!du -sh /scratch/cimes/jt7058/noaardhpcs/work/facts/experiments/onemodule.tlm.ssp585.*": "!du -sh {FACTS_DATA}/experiments/onemodule.tlm.ssp585.*",
    "ls -lah /scratch/cimes/jt7058/noaardhpcs/work/facts/coupling_tide_gauges_sl_var_ratio_*.nc": "!ls -lah {FACTS_DATA}/coupling_tide_gauges_sl_var_ratio_*.nc",
    "ls -lah /scratch/cimes/jt7058/noaardhpcs/work/facts/archive/coupling_tide_gauges.nc": "!ls -lah {FACTS_DATA}/coupling_tide_gauges.nc",
    "ls -lah /work/jet/facts/coupling_tide_gauges.nc": "!ls -lah {FACTS_DATA}/coupling_tide_gauges.nc"
}

NOTEBOOK_REPLACEMENTS = {
    "figures/GMTSLvsGSAT.ipynb": {
        "net2dir = '/scratch/cimes/jt7058/noaardhpcs/net2/'\ndf_ecs = pd.read_csv(net2dir+'hermans2021/ecs_tcr/ecs_cmip6.txt', delim_whitespace=True)\ndf_tcr = pd.read_csv(net2dir+'hermans2021/ecs_tcr/tcr_cmip6.txt', delim_whitespace=True)\ndf = pd.merge(df_ecs, df_tcr, left_index=True, right_index=True, how='inner')":
        "hermans_data = PROJECT_ROOT / 'external_data' / 'hermans2021' / 'ecs_tcr'\ndf_ecs = pd.read_csv(hermans_data / 'ecs_cmip6.txt', sep=r'\\s+')\ndf_tcr = pd.read_csv(hermans_data / 'tcr_cmip6.txt', sep=r'\\s+')\ndf = pd.merge(df_ecs, df_tcr, left_index=True, right_index=True, how='inner')"
    },
    "figures/GMTSLvsGSATvsAMOC.ipynb": {
        "net2dir = '/scratch/cimes/jt7058/noaardhpcs/net2/'\ndf_ecs = pd.read_csv(net2dir+'hermans2021/ecs_tcr/ecs_cmip6.txt', delim_whitespace=True)\ndf_tcr = pd.read_csv(net2dir+'hermans2021/ecs_tcr/tcr_cmip6.txt', delim_whitespace=True)\ndf = pd.merge(df_ecs, df_tcr, left_index=True, right_index=True, how='inner')":
        "hermans_data = PROJECT_ROOT / 'external_data' / 'hermans2021' / 'ecs_tcr'\ndf_ecs = pd.read_csv(hermans_data / 'ecs_cmip6.txt', sep=r'\\s+')\ndf_tcr = pd.read_csv(hermans_data / 'tcr_cmip6.txt', sep=r'\\s+')\ndf = pd.merge(df_ecs, df_tcr, left_index=True, right_index=True, how='inner')",
        "tmpdir = '/scratch/cimes/jt7058/noaardhpcs/work/facts/experiments/onemodule.tlm.ssp585/output/'":
        "tmpdir = str(FACTS_DATA / 'experiments' / 'onemodule.tlm.ssp585' / 'output') + '/'"
    },
    "figures/dsl_frac.ipynb": {
        "xr.open_dataset('/work/jet/facts/onemodule_tlm_%s_nocorr_gridded_dsl_ratio_at%s.nc'%(scenario,str(yr)))":
        "xr.open_dataset(FACTS_DATA / ('onemodule_tlm_%s_nocorr_gridded_dsl_ratio_at%s.nc' % (scenario, str(yr))))"
    },
    "tables/CMIP6_Source_IDs.ipynb": {
        "df_final.reset_index().rename(columns={'index': 'Model'}).to_csv('/work/jet/data/esdoc_cmip6.csv', index=False)":
        "df_final.reset_index().rename(columns={'index': 'Model'}).to_csv(TABLE_OUTPUT_DIR / 'esdoc_cmip6.csv', index=False)"
    },
    "figures/variance_ratio_maps_raster.ipynb": {
        "#outdir = str(FACTS_DATA) + '/'\noutdir = PROCESSED_DATA / 'variance_ratio'": "outdir = FACTS_DATA",
        "scenarios = ['ssp126', 'ssp245', 'ssp585']\nworkflows = ['wf1e', 'wf2e', 'wf3e']":
        "scenarios = ['ssp119', 'ssp126', 'ssp245', 'ssp370', 'ssp585']\nworkflows = ['wf1e', 'wf1f', 'wf2e', 'wf2f', 'wf3e', 'wf3f', 'wf4']"
    },
    "figures/variance_ratio_timing_maps.ipynb": {
        "#outdir = str(FACTS_DATA) + '/'\noutdir = PROCESSED_DATA / 'timing'": "outdir = FACTS_DATA",
        "scenarios = ['ssp126', 'ssp245', 'ssp585']\nworkflows = ['wf1e', 'wf2e', 'wf3e']":
        "scenarios = ['ssp119', 'ssp126', 'ssp245', 'ssp370', 'ssp585']\nworkflows = ['wf1e', 'wf1f', 'wf2e', 'wf2f', 'wf3e', 'wf3f', 'wf4']",
        "xr.open_dataset(PROCESSED_DATA / 'variance_ratio' / fname)": "xr.open_dataset(FACTS_DATA / fname)"
    },
    "figures/var_ratio_ts.ipynb": {
        "xr.open_dataset(PROCESSED_DATA / 'variance_ratio' / 'coupling_tide_gauges_sl_var_ratio_sterodynamics.nc')":
        "xr.open_dataset(FACTS_DATA / 'coupling_tide_gauges_sl_var_ratio_sterodynamics.nc')",
        "#ratio = xr.open_dataset('/work/jet/facts/coupling_tide_gauges_sl_var_ratio_AIS.nc').ratio":
        "# ratio_AIS = xr.open_dataset(FACTS_DATA / 'coupling_tide_gauges_sl_var_ratio_AIS.nc').ratio"
    },
    "figures/dsl_median_and_std_maps-Copy1.ipynb": {
        "xr.open_dataset(workdir+'data/CMIP6_FACTS_ssp245_global_dsl_change_2081to2100_ref_1986to2005.nc')":
        "xr.open_dataset(COMPARISON_DATA / 'CMIP6_FACTS_ssp245_global_dsl_change_2081to2100_ref_1986to2005.nc')"
    }
}


def update_notebook(path: Path) -> bool:
    notebook = json.loads(path.read_text())
    changed = False
    code_cells = [cell for cell in notebook["cells"] if cell.get("cell_type") == "code"]
    bootstrap = next((cell for cell in code_cells if MARKER in "".join(cell.get("source", []))), None)
    if bootstrap is None:
        if not code_cells:
            return False
        code_cells[0]["source"] = (PREPEND_BLOCK + "\n" + "".join(code_cells[0].get("source", []))).splitlines(True)
        changed = True
    else:
        source = "".join(bootstrap["source"])
        if OLD_PATH_BLOCK in source:
            source = source.replace(OLD_PATH_BLOCK, NEW_PATH_BLOCK)
        portable = source.replace(
            'PROJECT_ROOT / "zenodo_data")',
            'PROJECT_ROOT / "zenodo_data" / "derived")'
        ).replace(
            "Both Zenodo archives are extracted into this common directory.",
            "The canonical Zenodo record is distilled into this local directory."
        ).replace(
            'REPRO_PROCESSING_DIR = REPRODUCED_ROOT / "processing"\nFIGURE_OUTPUT_DIR = REPRODUCED_ROOT / "figures"\nTABLE_OUTPUT_DIR = REPRODUCED_ROOT / "tables"',
            'REPRO_PROCESSING_DIR = Path(\n    os.environ.get("TESDAL_PROCESSING_OUTPUT_DIR", REPRODUCED_ROOT / "processing")\n).expanduser().resolve()\nFIGURE_OUTPUT_DIR = Path(\n    os.environ.get("TESDAL_FIGURE_OUTPUT_DIR", REPRODUCED_ROOT / "figures")\n).expanduser().resolve()\nTABLE_OUTPUT_DIR = Path(\n    os.environ.get("TESDAL_TABLE_OUTPUT_DIR", REPRODUCED_ROOT / "tables")\n).expanduser().resolve()'
        )
        if portable != "".join(bootstrap["source"]):
            bootstrap["source"] = portable.splitlines(True)
            changed = True

    for cell in code_cells:
        source = "".join(cell.get("source", []))
        updated = source
        for old, new in COMMON_REPLACEMENTS.items():
            updated = updated.replace(old, new)
        for old, new in NOTEBOOK_REPLACEMENTS.get(path.relative_to(REPO).as_posix(), {}).items():
            updated = updated.replace(old, new)
        if updated != source:
            cell["source"] = updated.splitlines(True)
            changed = True

    if changed:
        path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n")
    return changed


def main() -> None:
    changed = []
    for group in GROUPS:
        for path in sorted((REPO / group).glob("*.ipynb")):
            if update_notebook(path):
                changed.append(path.relative_to(REPO).as_posix())
    print(f"Updated {len(changed)} notebooks")
    for path in changed:
        print(path)


if __name__ == "__main__":
    main()
