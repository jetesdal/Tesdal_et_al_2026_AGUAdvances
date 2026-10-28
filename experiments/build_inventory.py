#!/usr/bin/env python3
"""Inventory archived FACTS experiments and preserve selected configuration sets.

No model execution, source edits, or large output copies are performed.
Requires PyYAML, already used by FACTS.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

from amoc_selection import correct_amoc_config

SCENARIOS = ('ssp126', 'ssp245', 'ssp585')
ALL_SCENARIOS = ('ssp119', 'ssp126', 'ssp245', 'ssp370', 'ssp585')
COMPANIONS = ('config.yml', 'location.lst', 'workflows.yml')


def study_roles():
    """Explicit selection; never select a run using a substring search."""
    roles = {}

    def add(name, status, main, supplement, purpose, evidence):
        roles[name] = dict(selection=status, main_results=main,
                           supporting_results=supplement, paper_role=purpose,
                           evidence=evidence, historical_results='')

    for s in ALL_SCENARIOS:
        add(f'coupling.{s}', 'study',
            'F1;F2;F3;F4;F5' if s == 'ssp245' else ('F3;F4;F5;F6' if s == 'ssp585' else ('F3;F4;F5' if s == 'ssp126' else '')),
            'S8;S9' + (';S4' if s == 'ssp585' else ''),
            'Baseline coupled tide-gauge projections and FaIR climate checkpoints; '
            'all five scenarios supply tide-gauge overlays in supporting raster maps. '
            'Main tide-gauge results use three SSPs.',
            'dataset/config/dataset_spec.json:fair_scenarios; '
            'dataset/RESULT_COVERAGE.csv:F1,F5,F6,S4; '
            'figures/variance_ratio_maps_raster.ipynb:cells7,18; '
            'processing/var_ratio-tide_gauges.ipynb:cells3,9')
        add(f'coupling.{s}.gridded', 'study',
            ('F2;F3;F4' if s == 'ssp245' else 'F3;F4') if s in SCENARIOS else '',
            ('S3;' if s in SCENARIOS else '') + 'S8;S9;S10',
            'Upstream spatial partitions for coupled variance, barystatic and timing maps. '
            'All five SSPs and seven workflows are used in supporting raster figures.',
            'processing/coupling_gridded_to_zarr.ipynb:cell4; '
            'figures/variance_ratio_maps_raster.ipynb:cell4; '
            'figures/variance_ratio_timing_maps.ipynb:cell4; supplement.tex:403-427,539-555')

    add('coupling.ssp245.n41', 'study', 'T1;T2', 'Table S6',
        'Baseline 41-model coupling aggregate for the published SSP245 coastal tables.',
        'dataset/RESULT_COVERAGE.csv:T1,T2,ST6; processing/coupling_tide_gauges.ipynb:cell4')
    add('coupling.ssp245.n28.exclude.amoc', 'study', 'T2', '',
        'AMOC-constrained Table 2 aggregate: n28 parent minus the five Table S5 models, retaining 23. '
        'The curated configuration and workflow names are corrected; original archive files retain the legacy n41 settings.',
        'dataset/RESULT_COVERAGE.csv:T2; processing/coupling_tide_gauges.ipynb:cell4')

    variants = {
        'n41': ('S1;S11;S12', 'Baseline 41-model sterodynamic module'),
        'n41.nocorr': ('S1;S5', 'Remove DSL and thermal-expansion correlation for sensitivity and variance decomposition'),
        'n41.cmip.nocorr': ('S5', 'Direct CMIP6 thermal expansion with correlation disabled for variance decomposition'),
        'n41.exclude.gmtsl': ('S11;S12', 'Thermal-expansion based model exclusion'),
        'n41.exclude.amoc': ('S11;S12', 'AMOC based model exclusion from the 41-model parent ensemble'),
        'nocorr': ('S6', 'DSL fraction sensitivity with correlation disabled and overlap selection'),
    }
    for s in SCENARIOS:
        for v, (supp, purpose) in variants.items():
            main = ''
            if s == 'ssp585':
                main = {'n41': 'F6;F7;F8', 'n41.exclude.gmtsl': 'F7;F8',
                        'n41.exclude.amoc': 'F8'}.get(v, '')
            if v == 'n41.cmip.nocorr' and s == 'ssp245':
                supp = 'S2;S5'
            name = f'onemodule.tlm.{s}.{v}'
            add(name, 'study', main, supp, purpose,
                'dataset/RESULT_COVERAGE.csv; figures/OceanDynTECorr.ipynb; '
                'figures/var_decomp_sterodynamics.ipynb:cell5; figures/dsl_frac.ipynb:cell11; '
                'figures/tlm_comparison.ipynb:cell8; figures/GMTSLvsGSATvsAMOC.ipynb:cells121-122,142')
            # S5 uses local CMIP checkpoints for all three SSPs; only S2 needs its SSP245 grid.
            if v != 'n41.cmip.nocorr' or s == 'ssp245':
                grid_supp = {'n41': 'S1;S12', 'n41.nocorr': 'S1',
                             'n41.cmip.nocorr': 'S2', 'n41.exclude.gmtsl': 'S12',
                             'n41.exclude.amoc': 'S12', 'nocorr': 'S6'}[v]
                add(name + '.gridded', 'study',
                    'F8' if s == 'ssp585' and v in ('n41', 'n41.exclude.gmtsl', 'n41.exclude.amoc') else '',
                    grid_supp, 'Upstream spatial partitions. ' + purpose,
                    'figures/OceanDynTECorr.ipynb:cell3; figures/dsl_median_and_std_maps-Copy1.ipynb:cells7-8; '
                    'figures/dsl_frac.ipynb:cell11; dataset/RESULT_COVERAGE.csv:F8,S1,S2,S6,S12')
        add(f'onemodule.tlm.{s}.n28.exclude.amoc',
            'study', 'F7;F8' if s == 'ssp585' else '', 'S11;S12',
            'Paper AMOC selection: 28-model diagnostic parent minus the five models in Table S5; 23 retained. '
            'Used by corrected final model-subsetting figures and the main projection example.',
            'supplement.tex:372,467-471; figures/tlm_comparison.ipynb:cell8; '
            'figures/GMTSLvsGSATvsAMOC.ipynb; figures/FACTS_model_subsetting.ipynb')
        add(f'onemodule.tlm.{s}.n28.exclude.amoc.gridded',
            'study', 'F8' if s == 'ssp585' else '', 'S12',
            'Upstream spatial partitions for the paper AMOC-constrained 23-model maps.',
            'supplement.tex:372,467-471; processing/tlm.gridded.ipynb:cell5; '
            'figures/GMTSLvsGSATvsAMOC.ipynb; figures/FACTS_model_subsetting.ipynb')
        for suffix in ('', '.gridded'):
            legacy = roles[f'onemodule.tlm.{s}.n41.exclude.amoc{suffix}']
            legacy.update(selection='legacy_analysis', main_results='', supporting_results='',
                          historical_results='F8;S11;S12' if s == 'ssp585' else 'S11;S12',
                          paper_role='Historical 41-model parent minus nine exclusions; 32 retained. '
                          'Superseded in the corrected publication analysis by the n28 parent minus Table S5 five-model selection.')
    for r in ('rcp26', 'rcp45', 'rcp85'):
        add(f'onemodule.k14.{r}.nocorr', 'study', '', 'S5',
            'Kopp14 CMIP5 comparison with correlation disabled for variance decomposition.',
            'figures/var_decomp_sterodynamics.ipynb:cell5; dataset/RESULT_COVERAGE.csv:S5')
    return roles


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_csv(path, rows, columns):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def prepare_study_file(path, source, reference_table):
    """Correct only the copied n28 coupling metadata; keep the archive intact."""
    relative = path.relative_to(source)
    name = relative.parts[0]
    data = path.read_bytes()
    audit = None
    if name.startswith('coupling.') and name.endswith('.n28.exclude.amoc'):
        if path.name == 'config.yml':
            scenario = name.split('.')[1]
            baseline_path = source / f'onemodule.tlm.{scenario}.n28' / 'config.yml'
            corrected, audit = correct_amoc_config(data.decode(), baseline_path.read_text(), reference_table)
            audit.update(source_path=str(path), parent_config_path=str(baseline_path),
                         parent_config_sha256=sha(baseline_path.read_bytes()),
                         reference_table_path=str(reference_table),
                         reference_table_sha256=sha(reference_table.read_bytes()))
            data = corrected.encode()
        elif path.name == 'workflows.yml':
            old_name = name.replace('.n28.', '.n41.')
            corrected = data.decode().replace(old_name + '.', name + '.')
            if corrected.encode() != data:
                audit = dict(policy='Synchronize generated workflow output names with the n28 experiment',
                             source_path=str(path), changed=True)
                data = corrected.encode()
    return data, audit


def inferred_function(name):
    if name in ('tmp', 'v1.1.2dev'):
        return 'Temporary or version archive containing multiple older configurations; no final-result role assigned.'
    if name.startswith('onemodule.ar5TE.'):
        return 'IPCC AR5 thermal-expansion comparison variant; no final-result role identified.'
    parts = []
    if name.startswith('coupling.'):
        parts.append('Coupled sea-level projection variant')
    elif name.startswith('onemodule.k14.'):
        parts.append('Kopp14 CMIP5 sterodynamic comparison variant')
    else:
        parts.append('Single-module sterodynamic sensitivity variant')
    for token, meaning in [('cmip', 'direct CMIP thermal expansion'),
                           ('nocorr', 'correlation disabled'),
                           ('exclude.amoc', 'AMOC model exclusion'),
                           ('exclude.gmtsl', 'thermal-expansion model exclusion')]:
        if token in name:
            parts.append(meaning)
    match = re.search(r'\.n(\d+)(?:\.|$)', name)
    if match:
        parts.append('named parent ensemble n' + match.group(1))
    if name.endswith('.gridded'):
        parts.append('spatially partitioned grid')
    return '; '.join(parts) + '. No final-result role identified; retain in the source archive pending review.'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path,
                        default=Path('/scratch/cimes/jt7058/noaardhpcs/work/facts/experiments'))
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--copy-configs', action='store_true')
    args = parser.parse_args()
    source, output = args.source.resolve(), args.output.resolve()
    if source == output or source in output.parents:
        raise ValueError('The inventory destination must be outside the source experiment tree')
    output.mkdir(parents=True, exist_ok=True)
    roles = study_roles()
    top_dirs = sorted(p for p in source.iterdir() if p.is_dir())
    unknown_selected = set(roles) - {p.name for p in top_dirs}
    if unknown_selected:
        raise ValueError(f'Selected experiment folders are missing: {unknown_selected}')

    files = sorted(p for p in source.rglob('*') if p.is_file())
    by_top = defaultdict(list)
    for p in files:
        by_top[p.relative_to(source).parts[0]].append(p)
    definitions, config_rows, file_rows, copied_rows, corrections = [], [], [], [], []
    reference_table = Path(__file__).resolve().parent.parent / 'dataset/reference_tables/supplement_table_s5_amoc_subset.csv'
    groups = {'study': 'configurations', 'checkpoint_only': 'checkpoint_only',
              'legacy_analysis': 'legacy_analysis'}
    input_groups = defaultdict(list)
    for folder in top_dirs:
        name = folder.name
        configs = [p for p in by_top[name] if p.name == 'config.yml']
        kind = ('definition' if (folder / 'config.yml').is_file() else
                'grid_container' if name.endswith('.gridded') else 'archive_container')
        role = roles.get(name, dict(selection='unassigned', main_results='', supporting_results='',
                                    paper_role=inferred_function(name), evidence='Configuration and folder name; no final-result trace identified',
                                    historical_results=''))
        role = dict(role)
        role['evidence_level'] = ('upstream_product_mapping' if kind == 'grid_container' else
                                  'retained_source_contract' if role['selection'] == 'checkpoint_only' else
                                  'aggregate_lineage_mapping' if name.startswith('coupling.') and role['selection'] == 'study' else
                                  'explicit_result_input' if role['selection'] == 'study' else 'unassigned')
        role['provenance_notes'] = (
            'Derived map filenames and generic processing templates identify this upstream family; '
            'historical output-to-run provenance is not independently certified.'
            if role['evidence_level'] == 'upstream_product_mapping' else
            'The figure reads an aggregate checkpoint; its source run is mapped from the aggregate name '
            'and generic aggregation code. The retained processing notebook must be parameterized for this branch.'
            if role['evidence_level'] == 'aggregate_lineage_mapping' else '')
        representative = folder / 'config.yml' if kind == 'definition' else configs[0]
        cfg = yaml.safe_load(representative.read_text())
        options = cfg.get('global-options', {})
        ocean = cfg.get('sealevel_step', {}).get('ocean', {})
        ocean_options = ocean.get('options', {})
        excludes = ocean_options.get('exclude_cmip_models', '')
        if isinstance(excludes, list):
            excludes = ','.join(excludes)
        effective_excludes = excludes
        if role['selection'] == 'study' and name.startswith('coupling.') and name.endswith('.n28.exclude.amoc'):
            effective_data, _ = prepare_study_file(representative, source, reference_table)
            effective_excludes = yaml.safe_load(effective_data)['sealevel_step']['ocean']['options']['exclude_cmip_models']
        modules = []
        workflows = set()
        for section, entries in cfg.items():
            if section == 'global-options' or not isinstance(entries, dict):
                continue
            for mod in entries.values():
                if not isinstance(mod, dict):
                    continue
                if 'module' in mod:
                    modules.append(f"{mod.get('module_set', '')}/{mod['module']}")
                workflows.update(mod.get('include_in_workflow', []))
        row = dict(experiment=name, folder_kind=kind,
                   direct_config=int((folder / 'config.yml').is_file()),
                   recursive_config_count=len(configs), recursive_file_count=len(by_top[name]),
                   representative_config=str(representative.relative_to(source)),
                   scenario=options.get('scenario', ''), nsamps=options.get('nsamps', ''),
                   baseyear=options.get('baseyear', ''), projection_start=options.get('pyear_start', ''),
                   projection_end=options.get('pyear_end', ''), projection_step=options.get('pyear_step', ''),
                   ocean_pipeline=ocean.get('pipeline_file', options.get('pipeline_file', 'pipeline.yml')),
                   no_correlation=ocean_options.get('no_correlation', 0),
                   subset_overlap=ocean_options.get('subset_overlap', 0),
                   source_excluded_models=excludes, excluded_models=effective_excludes,
                   workflows=';'.join(sorted(workflows)),
                   modules=';'.join(modules), **role)
        definitions.append(row)
        if args.copy_configs and role['selection'] in groups:
            destination_dir = output / groups[role['selection']] / name
            for group in groups.values():
                previous_dir = output / group / name
                if group != groups[role['selection']] and previous_dir.exists():
                    if destination_dir.exists():
                        raise ValueError(f'Two retained copies of {name}; review before migrating')
                    destination_dir.parent.mkdir(parents=True, exist_ok=True)
                    previous_dir.rename(destination_dir)
        if kind == 'definition':
            triple = tuple(sha((folder / n).read_bytes()) for n in COMPANIONS)
            input_groups[triple].append(name)

    for path in files:
        relative = path.relative_to(source)
        top = relative.parts[0]
        role = roles.get(top, {'selection': 'unassigned'})
        kind = ('configuration' if path.name == 'config.yml' else
                'generated_workflow' if path.name == 'workflows.yml' else
                'location_input' if path.name == 'location.lst' else
                'model_output' if 'output' in relative.parts else 'other')
        file_rows.append(dict(path=str(relative), experiment=top, file_kind=kind,
                              bytes=path.stat().st_size, selection=role['selection']))
        if path.name == 'config.yml':
            data = path.read_bytes()
            config_rows.append(dict(path=str(relative), experiment=top, bytes=len(data), sha256=sha(data),
                                    selection=role['selection'],
                                    location_file_present=int((path.parent / 'location.lst').is_file()),
                                    workflow_file_present=int((path.parent / 'workflows.yml').is_file())))
        if role['selection'] != 'unassigned' and path.name in COMPANIONS:
            # Preserve relative experiment names because they label FACTS output files.
            group = groups[role['selection']]
            destination = output / group / relative
            source_data = path.read_bytes()
            data, audit = prepare_study_file(path, source, reference_table)
            if destination.exists() and destination.read_bytes() not in (source_data, data):
                raise ValueError(f'Refusing to replace a changed copied file: {destination}')
            if args.copy_configs:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
            if destination.is_file():
                if destination.read_bytes() != data:
                    raise ValueError(f'Run with --copy-configs to apply the paper correction: {destination}')
                copied_rows.append(dict(source_path=str(path), copied_path=str(destination.relative_to(output)),
                                        experiment=top, bytes=len(data), source_sha256=sha(source_data),
                                        sha256=sha(data), selection=role['selection'],
                                        correction=audit['policy'] if audit and audit['changed'] else ''))
                if audit and audit['changed']:
                    corrections.append(dict(copied_path=str(destination.relative_to(output)), **audit))

    duplicates = [{'experiments': names, 'config_sha256': h[0], 'location_sha256': h[1],
                   'workflow_sha256': h[2]} for h, names in input_groups.items() if len(names) > 1]
    counts = Counter(row['folder_kind'] for row in definitions)
    selected = [row for row in definitions if row['selection'] == 'study']
    summary = dict(audit_date=datetime.now(ZoneInfo('Europe/London')).date().isoformat(),
                   source=str(source), immediate_directories=len(top_dirs),
                   directories_with_recursive_config=sum(bool(row['recursive_config_count']) for row in definitions),
                   direct_definitions=counts['definition'], grid_containers=counts['grid_container'],
                   archive_containers=counts['archive_container'], recursive_config_files=len(config_rows),
                   recursive_workflow_files=sum(p.name == 'workflows.yml' for p in files),
                   recursive_location_files=sum(p.name == 'location.lst' for p in files),
                   recursive_files=len(files), config_content_hashes=len({r['sha256'] for r in config_rows}),
                   unique_direct_input_triples=len(input_groups), identical_direct_inputs=duplicates,
                   study_directories=len(selected),
                   study_direct_definitions=sum(r['folder_kind'] == 'definition' for r in selected),
                   study_grid_containers=sum(r['folder_kind'] == 'grid_container' for r in selected),
                   study_config_files=sum(r['recursive_config_count'] for r in selected),
                   checkpoint_only_directories=sum(r['selection'] == 'checkpoint_only' for r in definitions),
                   legacy_analysis_directories=sum(r['selection'] == 'legacy_analysis' for r in definitions),
                   unassigned_directories=sum(r['selection'] == 'unassigned' for r in definitions),
                   copied_files=len(copied_rows), copied_bytes=sum(r['bytes'] for r in copied_rows))
    write_csv(output / 'experiment_inventory.csv', definitions, list(definitions[0]))
    write_csv(output / 'configuration_manifest.csv', config_rows, list(config_rows[0]))
    write_csv(output / 'experiment_file_manifest.csv', file_rows, list(file_rows[0]))
    if copied_rows:
        write_csv(output / 'copied_file_manifest.csv', copied_rows, list(copied_rows[0]))
        paper_rows = [row for row in copied_rows if row['selection'] == 'study']
        write_csv(output / 'paper_configuration_manifest.csv', paper_rows, list(copied_rows[0]))
    (output / 'configuration_corrections.json').write_text(json.dumps(corrections, indent=2) + '\n')
    (output / 'inventory_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
