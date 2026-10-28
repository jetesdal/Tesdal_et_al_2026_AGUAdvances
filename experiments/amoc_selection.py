"""Derive the paper's AMOC model selection without rewriting experiment YAML.

The 28-model parent is defined by the archived ``onemodule.tlm.SSP.n28``
configuration. Table S5 supplies the five additional AMOC exclusions. No model
names are duplicated here, and these helpers never write files or run FACTS.
"""

import csv
import json
from copy import deepcopy
from pathlib import Path

import yaml
from yaml.nodes import MappingNode, ScalarNode


EXCLUSION_PATH = ('sealevel_step', 'ocean', 'options', 'exclude_cmip_models')
CANDIDATE_MODEL_COUNT = 49
PARENT_MODEL_COUNT = 28
PAPER_EXCLUSION_COUNT = 5


def load_paper_exclusions(table_path):
    """Read the five unique excluded model names from the Table S5 CSV."""
    with Path(table_path).open(newline='') as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or 'model' not in reader.fieldnames:
            raise ValueError('Table S5 must contain a model column')
        models = [(row.get('model') or '').strip() for row in reader]
    if len(models) != PAPER_EXCLUSION_COUNT or any(not model for model in models):
        raise ValueError('Table S5 must contain exactly five nonempty model names')
    if len(set(models)) != len(models):
        raise ValueError('Table S5 contains duplicate model names')
    return models


def _configuration(text):
    configuration = yaml.safe_load(text)
    if not isinstance(configuration, dict):
        raise ValueError('An experiment configuration must be a mapping')
    try:
        ocean = configuration['sealevel_step']['ocean']
        value = ocean['options']['exclude_cmip_models']
    except (KeyError, TypeError) as error:
        raise ValueError('The ocean model exclusion option is missing') from error
    if ocean.get('module_set') != 'tlm' or ocean.get('module') != 'sterodynamics':
        raise ValueError('The ocean module must be tlm/sterodynamics')
    if not isinstance(value, str):
        raise ValueError('Model exclusions must be a comma-separated scalar string')
    models = [model.strip() for model in value.split(',')]
    if any(not model for model in models) or len(set(models)) != len(models):
        raise ValueError('Model exclusions must contain unique nonempty names')
    return configuration, models


def canonical_amoc_exclusions(baseline_config_text, table_path):
    """Combine the n28 parent exclusions with Table S5, validating the policy."""
    _, baseline = _configuration(baseline_config_text)
    if len(baseline) != CANDIDATE_MODEL_COUNT - PARENT_MODEL_COUNT:
        raise ValueError('The n28 baseline must exclude 21 of the 49 candidate models')
    additional = load_paper_exclusions(table_path)
    overlap = set(baseline) & set(additional)
    if overlap:
        raise ValueError('Table S5 models are already absent from the n28 parent: ' +
                         ', '.join(sorted(overlap)))
    return sorted(set(baseline) | set(additional))


def _exclusion_scalar(text):
    node = yaml.compose(text, Loader=yaml.SafeLoader)
    for key in EXCLUSION_PATH:
        if not isinstance(node, MappingNode):
            raise ValueError('The exclusion path must contain YAML mappings')
        matches = [value for name, value in node.value
                   if isinstance(name, ScalarNode) and name.value == key]
        if len(matches) != 1:
            raise ValueError('The exclusion path is missing or duplicated: ' + key)
        node = matches[0]
    if not isinstance(node, ScalarNode) or node.style in ('|', '>'):
        raise ValueError('The exclusion option must be a single-line scalar')
    return node


def correct_amoc_config(config_text, baseline_config_text, table_path):
    """Return corrected YAML and an audit record; only the ocean scalar changes.

    Counts describe the configured 49-model catalogue, rather than certifying
    which input files are available to a future run. Validate actual model
    coordinates separately when comparing historical output products.
    """
    configuration, previous = _configuration(config_text)
    baseline, baseline_exclusions = _configuration(baseline_config_text)
    scenario = configuration.get('global-options', {}).get('scenario')
    baseline_scenario = baseline.get('global-options', {}).get('scenario')
    if not scenario or scenario != baseline_scenario:
        raise ValueError('The target and n28 baseline must use the same SSP scenario')
    final = canonical_amoc_exclusions(baseline_config_text, table_path)
    additional = load_paper_exclusions(table_path)
    node = _exclusion_scalar(config_text)
    # Preserve an already-correct file byte-for-byte, including ordering/quotes.
    if set(previous) == set(final):
        corrected = config_text
    else:
        corrected = (config_text[:node.start_mark.index] + json.dumps(','.join(final)) +
                     config_text[node.end_mark.index:])
    expected = deepcopy(configuration)
    expected['sealevel_step']['ocean']['options']['exclude_cmip_models'] = ','.join(final)
    result = yaml.safe_load(corrected)
    if set(previous) == set(final):
        expected['sealevel_step']['ocean']['options']['exclude_cmip_models'] = (
            configuration['sealevel_step']['ocean']['options']['exclude_cmip_models'])
    if result != expected:
        raise ValueError('Correcting AMOC exclusions changed another configuration option')
    audit = {
        'scenario': scenario,
        'policy': 'n28 parent ensemble minus the five models in Table S5',
        'candidate_model_count': CANDIDATE_MODEL_COUNT,
        'parent_model_count': PARENT_MODEL_COUNT,
        'retained_model_count': PARENT_MODEL_COUNT - len(additional),
        'parent_excluded_models': baseline_exclusions,
        'paper_excluded_models': additional,
        'previous_excluded_models': previous,
        'excluded_models': final,
        'changed': corrected != config_text,
    }
    return corrected, audit
