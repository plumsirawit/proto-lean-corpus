"""Synthetic envelope integrity and independent commitment controls."""
import hashlib
import json
import unittest

from lean_corpus.track_e.formalmath_reference_envelope import envelope
from lean_corpus.track_e.formalmath_reference_ingress import GROUPS, TYPES, NAMES
from lean_corpus.track_e.formalmath_reference_stage import _binding
from lean_corpus.track_e.formalmath_queue import digest, wire


class Envelope(unittest.TestCase):
    def setUp(self):
        self.files = {n+".jsonl": dict(bytes=100, sha256=digest(n)) for n in NAMES}
        self.files["sources.json"] = dict(bytes=1, sha256=digest("sources"))
        self.plan = {"schema": "reference-intake/1", "streams": {
            n: dict(self.files[n+".jsonl"]) for n in NAMES}}
        self.inv = {}
        for name in TYPES:
            self.plan["streams"][name]["modules"] = 2
            self.inv[name] = dict(type_records=TYPES[name], distinct_names=TYPES[name],
                                  sorted_names_sha256=digest(name),
                                  sorted_row_digests_sha256=digest([name]))
        self.old = {n: self.inv[n].copy() for n in TYPES}
        for name in GROUPS:
            self.inv[name] = dict(groups=GROUPS[name], signatures=GROUPS[name],
                                  diagnostic_files=0, unresolved_files=0,
                                  ordered_groups_sha256=digest(name))

    def check(self, **kwargs):
        raw = [wire(v)+b"\n" for v in (self.plan, self.inv)]
        for name, data in zip(["plan.json", "inventory.json"], raw):
            self.files[name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        opts = dict(files=self.files, previous=digest("prev"), manifest=digest("current"))
        expected = digest(_binding(**opts))
        opts.update(receipt=dict(binding=expected, members=12, activated=False), expected=expected,
                    corrected=self.old, corrected_pin=digest(self.old), seal_pin=digest("local"),
                    synthetic=True, guard=lambda: None)
        return envelope(*raw, **(opts | kwargs))

    def test_valid(self):
        req = json.loads(self.check())
        self.assertIs(req["synthetic"], True)
        self.assertEqual(req["inventory"], self.inv)

    def test_rebound_predecessor(self):
        with self.assertRaisesRegex(ValueError, "stage"):
            self.check(previous=digest("other"))

    def test_drift_despite_new_manifest(self):
        self.inv["mini_native"]["sorted_row_digests_sha256"] = digest("altered")
        with self.assertRaisesRegex(ValueError, "historical type"):
            self.check()

    def test_bool_in_module_count(self):
        self.plan["streams"]["mini_common"]["modules"] = True
        with self.assertRaisesRegex(ValueError, "module"):
            self.check()

    def test_stream_mismatch(self):
        self.plan["streams"]["fallback"]["sha256"] = digest("wrong")
        with self.assertRaisesRegex(ValueError, "manifest and plan"):
            self.check()

    def test_empty_source_in_emitting_stream(self):
        self.inv["mini_surface"]["unresolved_files"] = 1
        with self.assertRaisesRegex(ValueError, "surface"):
            self.check()

    def test_wrong_historical_commitment(self):
        with self.assertRaisesRegex(ValueError, "historical commitment"):
            self.check(corrected_pin=digest("wrong"))
