#!/usr/bin/env python3
"""Validate and refresh the paper experiment inventory from this checkout.

The role table defines the paper set. This script never scans an external
workspace, imports configurations, or launches FACTS projections.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from amoc_selection import load_paper_exclusions

COMPANIONS = ('config.yml', 'location.lst', 'workflows.yml')
MANIFEST_COLUMNS = ('source_path', 'copied_path', 'experiment', 'evaluation',
                    'evaluation_domain', 'bytes',
                    'source_sha256', 'sha256', 'selection', 'correction')
EXPERIMENT_COLUMNS = (
    'experiment', 'scenario', 'tide_gauge_directory', 'tide_gauge_config',
    'gridded_directory', 'gridded_config_count', 'nsamps', 'baseyear',
    'projection_start', 'projection_end', 'projection_step', 'ocean_pipeline',
    'no_correlation', 'subset_overlap', 'excluded_models', 'workflows', 'modules',
    'main_results', 'supporting_results', 'tide_gauge_main_results',
    'tide_gauge_supporting_results', 'gridded_main_results',
    'gridded_supporting_results', 'paper_role', 'evidence', 'provenance_notes',
)


def read_csv(path):
    with Path(path).open(newline='') as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, columns):
    with Path(path).open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def paper_roles(path, result_ids):
    """Reject entries without a documented role in the main paper or supplement."""
    rows = read_csv(path)
    if not rows:
        raise ValueError('The paper evaluation inventory is empty')
    names = set()
    for row in rows:
        name = row.get('experiment', '')
        if not name or Path(name).name != name or name in ('.', '..') or name in names:
            raise ValueError(f'Invalid or duplicated experiment name: {name}')
        names.add(name)
        if row.get('selection') != 'study':
            raise ValueError(f'Experiment is outside the paper selection: {name}')
        if not (row.get('main_results', '').strip() or row.get('supporting_results', '').strip()):
            raise ValueError(f'Experiment has no paper result: {name}')
        assigned = {label.strip().replace('Table S', 'ST')
                    for column in ('main_results', 'supporting_results')
                    for label in row.get(column, '').split(';') if label.strip()}
        if assigned - result_ids:
            raise ValueError(f'Experiment refers to an unknown paper result: {name}: '
                             + ', '.join(sorted(assigned - result_ids)))
        if not row.get('paper_role', '').strip() or not row.get('evidence', '').strip():
            raise ValueError(f'Experiment lacks its role or evidence: {name}')
    return rows


def evaluation_identity(row):
    """Return the shared experiment and the spatial domain for an evaluation."""
    name = row['experiment']
    if row.get('folder_kind') == 'definition' and not name.endswith('.gridded'):
        experiment, domain = name, 'tide_gauges'
    elif row.get('folder_kind') == 'grid_container' and name.endswith('.gridded'):
        experiment, domain = name[:-len('.gridded')], 'global_1deg_grid'
    else:
        raise ValueError(f'Evaluation name and folder kind disagree: {name}')
    if row.get('logical_experiment', experiment) != experiment:
        raise ValueError(f'Evaluation has the wrong logical experiment: {name}')
    if row.get('evaluation_domain', domain) != domain:
        raise ValueError(f'Evaluation has the wrong spatial domain: {name}')
    return experiment, domain


def merge_fields(rows, field, results=False):
    """Merge result references without losing grid-only or point-only roles."""
    values = []
    for row in rows:
        for value in row.get(field, '').split(';'):
            value = value.strip()
            if value and value not in values:
                values.append(value)
    if results:
        def order(value):
            normalized = value.replace('Table S', 'ST')
            match = re.fullmatch(r'([A-Z]+)(\d+)', normalized)
            return (match.group(1), int(match.group(2))) if match else (normalized, 0)
        values.sort(key=order)
    return ';'.join(values)


def grouped_experiments(roles):
    """One scientific experiment may have point and grid evaluation folders."""
    by_experiment = {}
    for row in roles:
        name, domain = evaluation_identity(row)
        by_experiment.setdefault(name, {})[domain] = row
    grouped = []
    for name, domains in sorted(by_experiment.items()):
        if 'tide_gauges' not in domains:
            raise ValueError(f'Gridded evaluation has no matching tide-gauge experiment: {name}')
        base, grid = domains['tide_gauges'], domains.get('global_1deg_grid', {})
        if grid and grid['scenario'] != base['scenario']:
            raise ValueError(f'Grid and tide-gauge evaluation scenarios differ: {name}')
        evaluations = [base] + ([grid] if grid else [])
        item = {column: base.get(column, '') for column in EXPERIMENT_COLUMNS}
        item.update(experiment=name, tide_gauge_directory='configurations/' + name,
                    tide_gauge_config=f'configurations/{name}/config.yml',
                    gridded_directory='configurations/' + grid['experiment'] if grid else '',
                    gridded_config_count=grid.get('recursive_config_count', 0),
                    main_results=merge_fields(evaluations, 'main_results', results=True),
                    supporting_results=merge_fields(evaluations, 'supporting_results', results=True),
                    tide_gauge_main_results=base.get('main_results', ''),
                    tide_gauge_supporting_results=base.get('supporting_results', ''),
                    gridded_main_results=grid.get('main_results', ''),
                    gridded_supporting_results=grid.get('supporting_results', ''),
                    paper_role=' | '.join(row['paper_role'] for row in evaluations),
                    evidence=merge_fields(evaluations, 'evidence'),
                    provenance_notes=' | '.join(dict.fromkeys(
                        row.get('provenance_notes', '') for row in evaluations
                        if row.get('provenance_notes', ''))))
        grouped.append(item)
    return grouped


def amoc_exclusions(corrections_path, reference_table):
    """Derive the 23-model selection from its documented parent and Table S5."""
    records = json.loads(Path(corrections_path).read_text())
    parents = [record['parent_excluded_models'] for record in records
               if 'parent_excluded_models' in record]
    if not parents or any(set(parent) != set(parents[0]) for parent in parents):
        raise ValueError('The AMOC parent model selection is missing or inconsistent')
    parent = parents[0]
    rejected = load_paper_exclusions(reference_table)
    if len(parent) != 21 or len(set(parent)) != 21 or set(parent) & set(rejected):
        raise ValueError('The AMOC parent and Table S5 exclusions must be distinct')
    return set(parent) | set(rejected)


def build_inventory(directory, reference_table=None, expected_counts=None, result_contract=None,
                    expected_experiments=None):
    """Validate the retained inputs before writing paper-only manifests.

    Existing retained checksums are enforced when a manifest is present. Source
    paths and hashes are provenance; the original source files are not needed
    to validate this checkout. No configuration bytes are modified.
    """
    directory = Path(directory).resolve()
    reference_table = (Path(reference_table) if reference_table else
                       directory.parent / 'dataset/reference_tables/supplement_table_s5_amoc_subset.csv')
    result_contract = (Path(result_contract) if result_contract else
                       directory.parent / 'dataset/RESULT_COVERAGE.csv')
    result_ids = {row['result_id'] for row in read_csv(result_contract)}
    roles = paper_roles(directory / 'evaluation_inventory.csv', result_ids)
    experiments = grouped_experiments(roles)
    if expected_experiments is not None and len(experiments) != expected_experiments:
        raise ValueError('Scientific experiment count differs from the declared release')
    configuration_root = directory / 'configurations'
    expected_names = {row['experiment'] for row in roles}
    actual_names = {path.name for path in configuration_root.iterdir() if path.is_dir()}
    if actual_names != expected_names:
        raise ValueError('Paper experiment folders differ from the role table: '
                         f'missing={sorted(expected_names - actual_names)}, '
                         f'undocumented={sorted(actual_names - expected_names)}')
    expected_amoc = amoc_exclusions(directory / 'configuration_corrections.json', reference_table)
    previous_path = directory / 'paper_configuration_manifest.csv'
    previous = {row['copied_path']: row for row in read_csv(previous_path)} if previous_path.exists() else {}
    file_rows, config_rows = [], []
    allowed_files = set()
    counts = Counter()
    amoc_configs = 0
    grid_configs_matched = 0
    base_configs = {}
    for role in roles:
        experiment, domain = evaluation_identity(role)
        if domain == 'tide_gauges':
            path = configuration_root / role['experiment'] / 'config.yml'
            if path.is_file():
                base_configs[experiment] = yaml.safe_load(path.read_text())
    for role in roles:
        name = role['experiment']
        experiment, domain = evaluation_identity(role)
        folder = configuration_root / name
        configs = sorted(folder.rglob('config.yml'))
        kind = role.get('folder_kind')
        if kind == 'definition':
            if configs != [folder / 'config.yml']:
                raise ValueError(f'A direct experiment must have exactly one root configuration: {name}')
        elif kind == 'grid_container':
            if not configs or any(path.parent.parent != folder or
                                  len(path.parent.name) != 3 or not path.parent.name.isdigit()
                                  for path in configs):
                raise ValueError(f'Grid configurations must be inside numbered partitions: {name}')
        else:
            raise ValueError(f'Unexpected paper experiment folder kind: {kind}')
        if len(configs) != int(role['recursive_config_count']):
            raise ValueError(f'Configuration count differs from the role table: {name}')
        counts[kind] += 1
        for config in configs:
            parsed = yaml.safe_load(config.read_text())
            if not isinstance(parsed, dict):
                raise ValueError(f'Configuration is not a YAML mapping: {config}')
            if parsed.get('global-options', {}).get('scenario') != role['scenario']:
                raise ValueError(f'Configuration scenario differs from the role table: {name}')
            if domain == 'global_1deg_grid':
                expected = dict(base_configs.get(experiment, {}))
                # Coupled grid files omit the tide-gauge extreme-level stage.
                # Every scientific option shared by the two evaluations must agree.
                if 'esl_step' not in parsed:
                    expected.pop('esl_step', None)
                if parsed != expected:
                    raise ValueError(f'Grid evaluation changes the scientific experiment: {config}')
                grid_configs_matched += 1
            if '.n28.exclude.amoc' in name:
                exclusions = parsed['sealevel_step']['ocean']['options']['exclude_cmip_models'].split(',')
                if len(exclusions) != 26 or set(exclusions) != expected_amoc:
                    raise ValueError(f'Configuration does not use the paper AMOC selection: {config}')
                amoc_configs += 1
            for filename in COMPANIONS:
                path = config.parent / filename
                if not path.is_file() or path.is_symlink():
                    raise ValueError(f'Experiment companion file is missing or is a symlink: {path}')
                allowed_files.add(path)
                relative = path.relative_to(directory).as_posix()
                data = path.read_bytes()
                checksum = sha(data)
                original = previous.get(relative, {})
                if original and (original['sha256'] != checksum or int(original['bytes']) != len(data)):
                    raise ValueError(f'Retained file differs from its recorded checksum: {relative}')
                file_rows.append(dict(source_path=original.get('source_path', ''), copied_path=relative,
                                      experiment=experiment, evaluation=name, evaluation_domain=domain,
                                      bytes=len(data),
                                      source_sha256=original.get('source_sha256', ''), sha256=checksum,
                                      selection='study', correction=original.get('correction', '')))
            config_rows.append(dict(path=config.relative_to(directory).as_posix(), experiment=experiment,
                                    evaluation=name, evaluation_domain=domain,
                                    bytes=config.stat().st_size, sha256=sha(config.read_bytes()),
                                    selection='study', location_file_present=1, workflow_file_present=1))
    actual_files = {path for path in configuration_root.rglob('*') if path.is_file()}
    if actual_files != allowed_files:
        raise ValueError('Undocumented files in the paper configurations: ' +
                         ', '.join(str(path.relative_to(directory)) for path in sorted(actual_files - allowed_files)))
    if previous and set(previous) != {row['copied_path'] for row in file_rows}:
        raise ValueError('Retained file manifest differs from the paper configuration set')
    if expected_counts and (len(roles), len(config_rows), len(file_rows)) != tuple(expected_counts):
        raise ValueError('Paper experiment/configuration/file counts differ from the declared release')
    file_rows.sort(key=lambda row: row['copied_path'])
    config_rows.sort(key=lambda row: row['path'])
    summary = dict(audit_date=datetime.now(ZoneInfo('Europe/London')).date().isoformat(),
                   scope='Tesdal paper experiments', scientific_experiments=len(experiments),
                   evaluation_directories=len(roles), study_directories=len(roles),
                   study_direct_definitions=counts['definition'], study_grid_containers=counts['grid_container'],
                   study_config_files=len(config_rows), copied_files=len(file_rows),
                   copied_bytes=sum(row['bytes'] for row in file_rows))
    report = dict(status='PASS', scope='paper configurations', experiment_roles_verified=len(experiments),
                  evaluation_roles_verified=len(roles),
                  configuration_files_parsed=len(config_rows), companion_files_verified=len(file_rows),
                  retained_checksums_verified=len(previous), amoc_configurations_verified=amoc_configs,
                  gridded_configurations_matched_to_point_experiment=grid_configs_matched,
                  gridded_evaluations_share_scientific_settings=True,
                  every_experiment_has_result_assignment=True,
                  every_result_assignment_exists_in_paper_contract=True,
                  evidence_levels=dict(Counter(row.get('evidence_level', '') for row in roles)),
                  model_runs_launched=False)
    write_csv(directory / 'paper_configuration_manifest.csv', file_rows, MANIFEST_COLUMNS)
    write_csv(directory / 'copied_file_manifest.csv', file_rows, MANIFEST_COLUMNS)
    write_csv(directory / 'configuration_manifest.csv', config_rows, list(config_rows[0]))
    write_csv(directory / 'experiment_inventory.csv', experiments, EXPERIMENT_COLUMNS)
    (directory / 'inventory_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (directory / 'inventory_validation_report.json').write_text(json.dumps(report, indent=2) + '\n')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent,
                        help='Paper experiments directory containing the role table and configurations')
    args = parser.parse_args()
    print(json.dumps(build_inventory(args.output, expected_counts=(49, 101, 303),
                                     expected_experiments=28), indent=2))


if __name__ == '__main__':
    main()
