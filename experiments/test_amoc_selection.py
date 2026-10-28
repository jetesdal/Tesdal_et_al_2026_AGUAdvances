"""Focused safeguards for the paper's AMOC configuration correction."""

import csv
import tempfile
import unittest
from pathlib import Path

import yaml

from amoc_selection import canonical_amoc_exclusions, correct_amoc_config, load_paper_exclusions


class AmocSelectionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.table = Path(self.directory.name) / 'table_s5.csv'
        self.exclusions = ['AMOC' + str(i) for i in range(5)]
        self.write_table(self.exclusions)
        self.baseline_exclusions = ['PARENT' + str(i) for i in range(21)]
        self.baseline = self.configuration(self.baseline_exclusions)

    def write_table(self, names):
        with self.table.open('w', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['model'])
            writer.writerows([name] for name in names)

    @staticmethod
    def configuration(exclusions):
        return ('# Preserve this provenance comment\n'
                'global-options:\n'
                '    scenario: ssp245\n'
                '    nsamps: 2000\n'
                '    baseyear: 2005\n'
                'sealevel_step:\n'
                '    ocean:\n'
                '        module_set: "tlm"\n'
                '        module: "sterodynamics"\n'
                '        options:\n'
                '            no_correlation: 0\n'
                '            exclude_cmip_models: "' + ','.join(exclusions) + '" # retain this note\n'
                '    other:\n'
                '        options:\n'
                '            exclude_cmip_models: "unrelated"\n'
                'totaling_step:\n'
                '    total:\n'
                '        module_set: facts\n'
                '        module: total\n')

    def test_corrects_only_ocean_selection_and_preserves_parent(self):
        original = self.configuration(['OLD' + str(i) for i in range(17)])
        corrected, audit = correct_amoc_config(original, self.baseline, self.table)
        before = original.splitlines(keepends=True)
        after = corrected.splitlines(keepends=True)
        changed = [(a, b) for a, b in zip(before, after) if a != b]
        self.assertEqual(len(before), len(after))
        self.assertEqual(len(changed), 1)
        self.assertIn('# retain this note', changed[0][1])
        configuration = yaml.safe_load(corrected)
        actual = configuration['sealevel_step']['ocean']['options']['exclude_cmip_models'].split(',')
        self.assertEqual(set(actual), set(self.baseline_exclusions + self.exclusions))
        self.assertEqual(len(actual), 26)
        self.assertEqual(audit['parent_model_count'], 28)
        self.assertEqual(audit['retained_model_count'], 23)
        self.assertEqual(configuration['sealevel_step']['other']['options']['exclude_cmip_models'], 'unrelated')
        self.assertTrue(audit['changed'])

    def test_existing_canonical_selection_is_byte_preserved(self):
        # Correct selection remains untouched even in a different list order.
        original = self.configuration(self.exclusions + self.baseline_exclusions)
        corrected, audit = correct_amoc_config(original, self.baseline, self.table)
        self.assertEqual(corrected, original)
        self.assertFalse(audit['changed'])

    def test_table_rejects_duplicate_or_incomplete_exclusions(self):
        for names in [self.exclusions[:4], self.exclusions[:4] + [self.exclusions[0]]]:
            with self.subTest(names=names):
                self.write_table(names)
                with self.assertRaises(ValueError):
                    load_paper_exclusions(self.table)

    def test_rejects_parent_that_already_excludes_a_paper_model(self):
        baseline = self.configuration(self.baseline_exclusions[:20] + [self.exclusions[0]])
        with self.assertRaisesRegex(ValueError, 'already absent'):
            canonical_amoc_exclusions(baseline, self.table)

    def test_rejects_different_scenario_and_ambiguous_scalar(self):
        original = self.configuration(['old'])
        with self.assertRaisesRegex(ValueError, 'same SSP'):
            correct_amoc_config(original.replace('ssp245', 'ssp585'), self.baseline, self.table)
        duplicate = original.replace('            no_correlation: 0\n',
                                     '            no_correlation: 0\n'
                                     '            exclude_cmip_models: "second"\n')
        with self.assertRaisesRegex(ValueError, 'duplicated'):
            correct_amoc_config(duplicate, self.baseline, self.table)


if __name__ == '__main__':
    unittest.main()
