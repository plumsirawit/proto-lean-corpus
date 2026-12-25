#!/usr/bin/env python3
"""Lightweight controls for the tracked E-Fast II public-target scaling driver."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('efast_ii_target_scaling',
                                              REPO / 'scripts/efast_ii_target_scaling.py')
driver = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(driver)


class TargetScalingControls(unittest.TestCase):
    def setUp(self):
        self.old_manifest = driver.MANIFEST
        driver.MANIFEST = REPO / 'tests/fixtures/efast_ii_target_modules.json'

    def tearDown(self):
        driver.MANIFEST = self.old_manifest

    def test_manifest_counts_disjointness_and_hash(self):
        manifest = json.loads(driver.MANIFEST.read_text())
        driver.validate_manifest(manifest)
        self.assertEqual(driver.sha(driver.MANIFEST), driver.EXPECTED_MANIFEST_SHA)
        self.assertEqual(manifest['counts'], {'calibration': 12, 'development': 48,
                                             'holdout': 18, 'reserve': 6})
        names = [row['name'] for row in manifest['modules']]
        sources = [row['source'] for row in manifest['modules']]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(sources), len(set(sources)))

    def test_invalid_manifest_config_rejected(self):
        manifest = json.loads(driver.MANIFEST.read_text())
        for mutate in (
            lambda value: value['counts'].__setitem__('development', 47),
            lambda value: value['target'].__setitem__('lean', 'leanprover/lean4:v4.19.0'),
            lambda value: value['modules'].__setitem__(1, copy.deepcopy(value['modules'][0])),
        ):
            invalid = copy.deepcopy(manifest)
            mutate(invalid)
            with self.assertRaises(AssertionError):
                driver.validate_manifest(invalid)

    def test_exact_cycle_index_and_reverse_order(self):
        modules = [{'name': name} for name in ('a', 'b', 'c')]
        forward = driver.build_items(modules, 2, 'forward')
        reverse = driver.build_items(modules, 2, 'reverse')
        self.assertEqual([(r['cycle'], r['module']['name']) for r in forward],
                         [(0, 'a'), (0, 'b'), (0, 'c'), (1, 'a'), (1, 'b'), (1, 'c')])
        self.assertEqual([(r['cycle'], r['module']['name']) for r in reverse],
                         [(1, 'c'), (1, 'b'), (1, 'a'), (0, 'c'), (0, 'b'), (0, 'a')])
        self.assertEqual([r['index'] for r in forward], list(range(6)))
        self.assertEqual([r['index'] for r in reverse], list(range(6)))
        with self.assertRaises(AssertionError):
            driver.build_items(modules, 2, 'sideways')

    def test_utc_nanoseconds_and_malformed_rejection(self):
        parsed = driver.parse_utc('2026-12-25T20:49:12.599173850+00:00')
        self.assertEqual(parsed.isoformat(), '2026-12-25T20:49:12.599173+00:00')
        self.assertEqual(driver.parse_utc('2026-12-25T20:49:12Z').isoformat(),
                         '2026-12-25T20:49:12+00:00')
        for malformed in ('2026-12-25 20:49:12', '2026-12-25T20:49:12',
                          'not-a-timestamp'):
            with self.assertRaises(ValueError):
                driver.parse_utc(malformed)

    def test_gnu_time_parsing_and_malformed_rejection(self):
        self.assertEqual(driver.parse_timing('prefix\nEOPT_TIME 1.25 0.50 0.25 2048\n'),
                         (1.25, 0.75, 2.0))
        for malformed in ('', 'EOPT_TIME malformed', 'EOPT_TIME 1 2 3'):
            with self.assertRaises(ValueError):
                driver.parse_timing(malformed)

    def test_output_parity_and_drift_detection(self):
        base = {'olean_sha256': 'o', 'ilean_sha256': 'i', 'stdout_sha256': 's',
                'stderr_sha256': 'e', 'returncode': 0, 'passed': True}
        same = driver.module_output_groups([dict(base, module='a'), dict(base, module='a')])
        drift = driver.module_output_groups([
            dict(base, module='a'), dict(base, module='a', stdout_sha256='different')])
        self.assertEqual(len(same['a']), 1)
        self.assertEqual(len(drift['a']), 2)

    def test_complete_and_incomplete_fixed_windows(self):
        records = [{'finish_offset': 14.0}, {'finish_offset': 15.0},
                   {'finish_offset': 194.9}, {'finish_offset': 195.0}]
        complete = driver.fixed_window(records, 0.0, 15, 180)
        self.assertTrue(complete['common_window_complete'])
        self.assertEqual(complete['completion_count'], 2)
        self.assertEqual(complete['proxy_process_completions_per_hour'], 40)
        incomplete = driver.fixed_window(records[:2], 0.0, 15, 180)
        self.assertFalse(incomplete['common_window_complete'])
        self.assertIsNone(incomplete['proxy_process_completions_per_hour'])

    def test_queue_and_slot_idle_calculations(self):
        records = [
            {'submitted_offset': 0.0, 'start_offset': 1.0, 'finish_offset': 3.0,
             'queue_wait_seconds': 1.0, 'pool': 0, 'slot': 0},
            {'submitted_offset': 0.0, 'start_offset': 2.0, 'finish_offset': 4.0,
             'queue_wait_seconds': 2.0, 'pool': 0, 'slot': 1},
        ]
        queue = driver.queue_summary(records)
        self.assertEqual(queue['logical_max'], 2)
        self.assertAlmostEqual(queue['logical_mean'], 0.75)
        self.assertEqual(queue['wait_seconds']['max'], 2.0)
        slots = driver.slot_summary(records, 3, 3.0)
        self.assertEqual(len(slots['busy_fraction_by_slot']), 3)
        self.assertAlmostEqual(slots['busy_fraction_by_slot'][2], 0.0)
        self.assertAlmostEqual(slots['idle_seconds_by_slot'][2], 3.0)

    def test_in_job_scheduler_and_manifest_controls(self):
        result = driver.run_unit_controls()
        self.assertGreaterEqual(result['passed'], 15)
        self.assertIn('continuous_queue_bound', result['controls'])
        self.assertIn('batch48_barrier_and_final_partial', result['controls'])
        self.assertIn('invalid_manifest_rejected', result['controls'])


if __name__ == '__main__':
    unittest.main()
