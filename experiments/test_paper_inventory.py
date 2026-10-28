"""Safeguards against adding unused experiments or changing the paper selection."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from build_inventory import build_inventory


class PaperInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.parent = ['PARENT' + str(index) for index in range(21)]
        self.rejected = ['AMOC' + str(index) for index in range(5)]
        self.reference = self.root / 'table_s5.csv'
        self.contract = self.root / 'result_coverage.csv'
        self.contract.write_text('result_id\nF8\nS12\n')
        with self.reference.open('w', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['model'])
            writer.writerows([name] for name in self.rejected)
        (self.root / 'configuration_corrections.json').write_text(json.dumps([
            {'parent_excluded_models': self.parent}]))
        self.name = 'onemodule.tlm.ssp245.n28.exclude.amoc'
        self.folder = self.root / 'configurations' / self.name
        self.folder.mkdir(parents=True)
        self.config = ('global-options:\n  scenario: ssp245\n'
                       'sealevel_step:\n  ocean:\n    options:\n'
                       '      exclude_cmip_models: "' + ','.join(self.parent + self.rejected) + '"\n')
        (self.folder / 'config.yml').write_text(self.config)
        (self.folder / 'location.lst').write_text('New_York\t12\t40.7\t-74.01\n')
        (self.folder / 'workflows.yml').write_text('{}\n')
        self.role = dict(experiment=self.name, selection='study', main_results='F8',
                         supporting_results='S12', paper_role='AMOC-constrained projections',
                         evidence='Final notebook input', evidence_level='explicit_result_input',
                         folder_kind='definition', recursive_config_count='1', scenario='ssp245')
        self.write_role()

    def write_role(self):
        with (self.root / 'experiment_inventory.csv').open('w', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(self.role))
            writer.writeheader()
            writer.writerow(self.role)

    def build(self):
        return build_inventory(self.root, self.reference, expected_counts=(1, 1, 3),
                               result_contract=self.contract)

    def test_portable_refresh_preserves_file_bytes_and_hashes(self):
        first = self.build()
        before = (self.root / 'paper_configuration_manifest.csv').read_bytes()
        self.assertEqual(self.build(), first)
        self.assertEqual((self.root / 'paper_configuration_manifest.csv').read_bytes(), before)
        self.assertEqual((self.folder / 'config.yml').read_text(), self.config)
        report = json.loads((self.root / 'inventory_validation_report.json').read_text())
        self.assertEqual(report['retained_checksums_verified'], 3)

    def test_rejects_experiment_without_paper_role(self):
        self.role.update(main_results='', supporting_results='')
        self.write_role()
        with self.assertRaisesRegex(ValueError, 'no paper result'):
            self.build()

    def test_rejects_an_unknown_figure_reference(self):
        self.role['main_results'] = 'F99'
        self.write_role()
        with self.assertRaisesRegex(ValueError, 'unknown paper result'):
            self.build()

    def test_rejects_an_undocumented_experiment_or_output_file(self):
        extra = self.root / 'configurations' / 'unlisted'
        extra.mkdir()
        with self.assertRaisesRegex(ValueError, 'undocumented'):
            self.build()
        extra.rmdir()
        (self.folder / 'output.nc').write_text('not an experiment input')
        with self.assertRaisesRegex(ValueError, 'Undocumented files'):
            self.build()

    def test_rejects_model_selection_drift(self):
        wrong = self.config.replace(self.rejected[0], 'different_model')
        (self.folder / 'config.yml').write_text(wrong)
        with self.assertRaisesRegex(ValueError, 'paper AMOC selection'):
            self.build()

    def test_rejects_a_missing_location_list_and_changed_recorded_file(self):
        self.build()
        location = self.folder / 'location.lst'
        original = location.read_bytes()
        location.unlink()
        with self.assertRaisesRegex(ValueError, 'companion file is missing'):
            self.build()
        location.write_bytes(original + b'Another_site\t13\t0\t0\n')
        with self.assertRaisesRegex(ValueError, 'recorded checksum'):
            self.build()


if __name__ == '__main__':
    unittest.main()
