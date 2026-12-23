"""Synthetic metadata regression checks. No private fixtures required."""

import json
import unittest

from lean_corpus.track_e.formalmath_lineage import match_extensions, match_parents, sha


def encode(obj):
    return json.dumps(obj, separators=(",", ":")).encode()


class ParentCheck(unittest.TestCase):
    def setUp(self):
        self.registry = encode(dict(previous_parents=1, previous_prefix=sha(encode(["v7"])),
                                    offers={"entry": dict(pin="admitted")}))
        origin = dict(origin="test", revision="version", root_grant_sha256="root",
                      observed_file_licenses=["demo"], file_notice_and_attribution_commitment="notice",
                      root_grant_bytes_verified=True)
        self.entry = dict(producer_commit="producer", role="proof", sources=[origin],
                          historical_rights_sha256="prior", evidence_level="historical_producer_rights")
        self.register = dict(consumer_registry=sha(self.registry), cohort_count=1,
                             cohorts={"entry": self.entry}, snapshot="base", tokenizer="t")
        self.p = dict(index=1, origin="E", parent_sha256="admitted", producer_revision="producer",
                      records=dict(whole=3), declared_license=None)
        parents = [dict(index=0, origin="v7", parent_sha256="v7"), self.p]
        parents.extend(dict(index=i + 1, origin="H9", cohort=i, records=dict(whole=2, source=2))
                       for i in (1, 2))
        self.inventory = dict(parents=parents, uses=[], training=False, release=False,
                              summary=dict(snapshot="final", counts=dict(whole=7)))
        change = dict(records=2, duplicates=1)
        a = dict(base="base", snapshot="next", tokenizer="t", release=False, training=False,
                 role_files={"proof": "pin"}, delta=dict(whole=change, source=change))
        b = dict(a, base="next", snapshot="final", predecessor=sha(encode(a)), counts=dict(whole=7))
        self.reports = [encode(a), encode(b)]
        self.inventory["register_sha256"] = sha(self.reports[-1])
        self.views = [dict(files={"proof": "pin"}, counts=dict(ready_for_dedup=3)) for _ in range(2)]

    def check(self):
        return match_parents(self.inventory, self.register, self.registry)

    def extensions(self):
        return match_extensions(self.inventory, self.register, self.reports, self.views)

    def test_incomplete_declaration_stays_incomplete(self):
        self.assertEqual(self.check()["missing_declaration_whole"], 3)
        self.assertIsNone(self.p["declared_license"])

    def test_wrong_parent_same_producer(self):
        self.p["parent_sha256"] = "other"
        with self.assertRaisesRegex(ValueError, "parent drift"):
            self.check()

    def test_changed_historical_base(self):
        self.inventory["parents"][0]["parent_sha256"] = "other"
        with self.assertRaisesRegex(ValueError, "prefix drift"):
            self.check()

    def test_mismatched_role(self):
        self.entry["role"] = "source_lm"
        with self.assertRaisesRegex(ValueError, "role drift"):
            self.check()

    def test_missing_evidence(self):
        self.entry["sources"][0]["root_grant_bytes_verified"] = False
        with self.assertRaisesRegex(ValueError, "grant check"):
            self.check()

    def test_license_disagreement(self):
        self.p["declared_license"] = "wrong"
        with self.assertRaisesRegex(ValueError, "license conflict"):
            self.check()

    def test_duplicate_accounting(self):
        self.assertEqual(self.extensions(), [dict(retained=2, duplicates=1)] * 2)
        self.views[0]["counts"]["ready_for_dedup"] += 1
        with self.assertRaisesRegex(ValueError, "extension counts"):
            self.extensions()

    def test_changed_previous_report(self):
        self.reports[0] += b" "
        with self.assertRaisesRegex(ValueError, "predecessor drift"):
            self.extensions()
