#!/usr/bin/env python3
"""Validate and refresh the paper experiment inventory from this checkout.

The role table defines the paper set. This script never scans an external
workspace, imports configurations, or launches FACTS projections.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from amoc_selection import load_paper_exclusions

COMPANIONS = ('config.yml', 'location.lst', 'workflows.yml')
MANIFEST_COLUMNS = ('source_path', 'copied_path', 'experiment', 'bytes',
                    'source_sha256', 'sha256', 'selection', 'correction')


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
        raise ValueError('The paper experiment inventory is empty')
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


def build_inventory(directory, reference_table=None, expected_counts=None, result_contract=None):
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
    roles = paper_roles(directory / 'experiment_inventory.csv', result_ids)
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
    for role in roles:
        name = role['experiment']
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
                                      experiment=name, bytes=len(data),
                                      source_sha256=original.get('source_sha256', ''), sha256=checksum,
                                      selection='study', correction=original.get('correction', '')))
            config_rows.append(dict(path=config.relative_to(directory).as_posix(), experiment=name,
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
                   scope='Tesdal paper experiments', study_directories=len(roles),
                   study_direct_definitions=counts['definition'], study_grid_containers=counts['grid_container'],
                   study_config_files=len(config_rows), copied_files=len(file_rows),
                   copied_bytes=sum(row['bytes'] for row in file_rows))
    report = dict(status='PASS', scope='paper configurations', experiment_roles_verified=len(roles),
                  configuration_files_parsed=len(config_rows), companion_files_verified=len(file_rows),
                  retained_checksums_verified=len(previous), amoc_configurations_verified=amoc_configs,
                  every_experiment_has_result_assignment=True,
                  every_result_assignment_exists_in_paper_contract=True,
                  evidence_levels=dict(Counter(row.get('evidence_level', '') for row in roles)),
                  model_runs_launched=False)
    write_csv(directory / 'paper_configuration_manifest.csv', file_rows, MANIFEST_COLUMNS)
    write_csv(directory / 'copied_file_manifest.csv', file_rows, MANIFEST_COLUMNS)
    write_csv(directory / 'configuration_manifest.csv', config_rows, list(config_rows[0]))
    (directory / 'inventory_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (directory / 'inventory_validation_report.json').write_text(json.dumps(report, indent=2) + '\n')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent,
                        help='Paper experiments directory containing the role table and configurations')
    args = parser.parse_args()
    print(json.dumps(build_inventory(args.output, expected_counts=(49, 101, 303)), indent=2))


if __name__ == '__main__':
    main()
