from __future__ import annotations
import json, sys, unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import run_noema005_run75 as run75

def read_schema(name):
    path=ROOT/'data/noema-005'/name
    schema=json.loads(path.read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema,format_checker=FormatChecker())

class Noema005Run75Tests(unittest.TestCase):
    def setUp(self):
        self.raw=run75.read_gzip(run75.RAW)
        self.derived=run75.read_gzip(run75.DERIVED)
        self.manifest=json.loads(run75.MANIFEST.read_text(encoding='utf-8'))

    def test_frozen_hashes_and_derived_reproduction(self):
        run75.check()
        self.assertEqual(run75.derive(self.raw),self.derived)

    def test_three_artifact_schemas(self):
        read_schema('run75-independent-kvm-openmp-raw.schema.json').validate(self.raw)
        read_schema('run75-independent-kvm-openmp-derived.schema.json').validate(self.derived)
        read_schema('run75-independent-kvm-openmp-manifest.schema.json').validate(self.manifest)

    def test_dimensions_and_actual_openmp_team_sizes(self):
        self.assertEqual(len(self.raw['runs']),40)
        self.assertEqual(sum(len(x['samples_wall_ns']) for x in self.raw['runs']),800)
        for row in self.raw['runs']:
            self.assertEqual(row['actual_threads'],row['requested_threads'])
            self.assertEqual(len(row['sample_results']),20)

    def test_accuracy_matrix_matches_run73_exact_counts(self):
        totals={method:sum(sum(v==row['exact_reference'] for v in row['sample_results']) for row in self.raw['runs'] if row['method']==method) for method in ('naive','kahan','neumaier','long_double','pairwise')}
        self.assertEqual(totals,{'naive':0,'kahan':40,'neumaier':160,'long_double':120,'pairwise':0})

    def test_oversubscription_is_explicit(self):
        env=self.raw['environment']
        self.assertEqual(env['visible_cpu_count'],5)
        self.assertEqual(env['cgroup']['cpu_quota_equivalents'],4.0)
        self.assertIn(8,[x['requested_threads'] for x in self.raw['runs']])
        self.assertTrue(any('eight workers are oversubscribed' in x for x in self.manifest['limitations']))

if __name__=='__main__': unittest.main()
