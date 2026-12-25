#!/usr/bin/env python3
"""Lightweight negative controls for the public target-ordering witness parser."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('efast_ii_target_ordering',
                                              REPO / 'scripts/efast_ii_target_ordering.py')
witness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(witness)


def membership(present):
    return [[name, name in present] for name in witness.NAMES]


def valid_records():
    records = []
    previous = set()
    ordinal = 0
    for kind, label, names in witness.EXPECTED:
        before = set(previous)
        if kind == 'accept':
            after = previous | set(names)
        else:
            after = previous | witness.HELD_DELTAS[label]
        row = {'kind': kind, 'label': label, 'names': names,
               'beforeKnown': membership(before), 'afterKnown': membership(after)}
        if kind == 'accept':
            row['ordinal'] = ordinal
            ordinal += 1
        records.append(row)
        previous = after
    return records


class TargetOrderingParser(unittest.TestCase):
    def test_valid_kernel_sequence_and_final_membership(self):
        records = valid_records()
        result = witness.check_records(records)
        self.assertEqual(result['accepted'], 3)
        self.assertEqual(result['held'], 3)
        self.assertEqual(result['next_ordinal'], 3)
        self.assertEqual(result['final_present'], sorted(witness.NAMES))
        self.assertEqual(result['accepted_present'], sorted([
            witness.NAMES[0], witness.NAMES[1], witness.NAMES[3]]))
        self.assertEqual(result['held_but_present'], sorted([
            witness.NAMES[2], witness.NAMES[4]]))
        self.assertEqual(result['held_membership_changes']['duplicate'], [])
        self.assertEqual(result['held_membership_changes']['forward'], [witness.NAMES[2]])
        forward = result['records'][3]
        self.assertEqual(forward['kind'], 'hold')
        self.assertIn(witness.NAMES[3], result['final_present'])

    def test_parse_prefixes_and_ignore_unrelated_output(self):
        lines = ['unrelated public output']
        for row in valid_records():
            raw = {key: value for key, value in row.items() if key != 'kind'}
            prefix = witness.PREFIX_ACCEPT if row['kind'] == 'accept' else witness.PREFIX_HOLD
            lines.append(prefix + json.dumps(raw, separators=(',', ':')))
        parsed = witness.parse_output('\n'.join(lines))
        self.assertEqual(len(parsed), 6)
        self.assertEqual(witness.check_records(parsed)['accepted'], 3)

    def test_missing_negative_control_rejected(self):
        records = valid_records()
        del records[3]
        with self.assertRaisesRegex(ValueError, 'record count'):
            witness.check_records(records)

    def test_forward_acceptance_rejected(self):
        records = valid_records()
        records[3] = {'kind': 'accept', 'label': 'forward', 'names': [witness.NAMES[2]],
                      'ordinal': 2, 'beforeKnown': records[3]['beforeKnown'],
                      'afterKnown': records[3]['afterKnown']}
        with self.assertRaises(ValueError):
            witness.check_records(records)

    def test_acceptance_order_and_membership_drift_rejected(self):
        wrong_order = valid_records()
        wrong_order[1]['ordinal'] = 0
        with self.assertRaisesRegex(ValueError, 'witnessed acceptance order'):
            witness.check_records(wrong_order)
        drift = valid_records()
        drift[3]['afterKnown'] = membership({witness.NAMES[2]})
        with self.assertRaises(ValueError):
            witness.check_records(drift)

    def test_duplicate_json_and_extra_records_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
            witness.parse_output(witness.PREFIX_HOLD + '{"label":"x","label":"y"}')
        records = valid_records()
        records.append(copy.deepcopy(records[-1]))
        with self.assertRaisesRegex(ValueError, 'record count'):
            witness.check_records(records)


if __name__ == '__main__':
    unittest.main()
