"""Invented cases only. The peer reader also runs separately in private integration."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lean_corpus.track_e import formalmath_admission as a


class Parser:
    EVIDENCE_FIELDS = {"class", "pair_id", "origins", "family"}
    _check_target = staticmethod(lambda t: a.require(t == a.TARGET, "target"))
    parse_stream = staticmethod(lambda data, name: list(map(json.loads, data.splitlines())))
    _check_origin = staticmethod(lambda origin: origin)
    _check_pair = staticmethod(lambda p: (p["goals"], p["tactic"]))
    family_disposition = staticmethod(lambda group: "continue")

    @staticmethod
    def encode_model_input(goals, tactic, vocab):
        ids = []
        for g in goals:
            if ids:
                ids.append(4)
            ids.extend(vocab.get(c, 3) for c in g)
        return ids[-1200:] + [1] + [vocab.get(c, 3) for c in tactic] + [2]


def fixture():
    rows, decisions = {}, {}
    for i in range(2):
        goals, tactic = ["⊢ " + "a" * 1200, "⊢ True"], ["trivial", "exact True.intro"][i]
        key = a.literal_id(goals, tactic)
        fam = a.digest("family")
        row = dict(pair_id=key, goals=goals, tactic=tactic, family=fam, visible_group=fam,
                   source=a.digest("file"), declaration=a.digest(i))
        rows[key] = row
        checks = {k: dict(status="passed", owner="custodian" if k == "blind" else "Euler",
                          evidence=a.digest([i, k])) for k in a.ROLES}
        chrono = dict(source_date_status="at-or-before-pin", target_family_match="none")
        origin = dict(chrono, declaration=row["declaration"], file=row["source"],
                      revision=a.digest("revision"), environment=a.digest("env"),
                      occurrence=a.digest(["occ", i]), evidence=a.digest(["evidence", i]),
                      creator="other", compatibility="unchanged", source=a.digest("src"), patch=None)
        decisions[key] = dict(row=a.digest(row), audit="pending", checks=checks, closed_family=fam,
                              chronology=[chrono], origins=[origin], split="train", **{"class": "A"})
    return rows, dict(decisions=decisions, inventory=a.digest(rows), target=a.TARGET,
                      snapshot=a.digest("selection"), recipe=a.digest("recipe"), policy=a.POLICY)


class Admission(unittest.TestCase):
    def setUp(self):
        self.rows, self.doc = fixture()
        self.first, self.second = self.doc["decisions"].values()
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def check(self, guard=lambda: None, reader=Parser):
        return a.run(self.rows, self.doc, a.digest(self.doc), self.out, guard, reader)

    def test_async_audit_and_resume(self):
        result = self.check()
        self.assertEqual(result, self.check())
        self.assertEqual((result["admitted"], result["pending_audit"], result["audited"]), (2, 2, 0))
        (self.out / "pairs.jsonl").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.check()

    def test_revocation(self):
        self.first["checks"]["withdrawal"]["status"] = "failed"
        self.assertEqual(self.check()["admitted"], 1)

    def test_missing_blind_receipt(self):
        self.first["checks"]["blind"]["status"] = a.PENDING
        self.assertEqual(self.check()["admitted"], 0)
        self.assertFalse((self.out / "manifest.json").exists())

    def test_disputed_family(self):
        self.first.update(audit="discrepancy", audit_evidence=a.digest("finding"))
        self.assertEqual(self.check()["admitted"], 0)

    def test_benchmark_family(self):
        self.first["chronology"][0]["target_family_match"] = "benchmark"
        self.assertEqual(self.check()["admitted"], 0)

    def test_split_leak(self):
        self.first["closed_family"] = a.digest("other")
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_origin(self):
        self.first["origins"][0]["occurrence"] = self.second["origins"][0]["occurrence"]
        with self.assertRaises(ValueError):
            self.check()
        self.assertFalse((self.out / "complete.json").exists())

    def test_roles(self):
        self.first["checks"]["blind"]["owner"] = "Euler"
        with self.assertRaises(ValueError):
            self.check()

    def test_stop(self):
        def stop():
            raise RuntimeError("stopped")
        with self.assertRaises(RuntimeError):
            self.check(stop)
        self.assertFalse((self.out / "complete.json").exists())

    def test_pin_and_content(self):
        pin = a.digest(self.doc)
        self.first["row"] = a.digest("foreign")
        with self.assertRaises(ValueError):
            a.reconcile(self.rows, self.doc, pin, lambda: None)
        with self.assertRaises(ValueError):
            self.check()

    def test_no_reader(self):
        with self.assertRaises(ValueError):
            self.check(reader=None)

    def test_evidence_on_pass(self):
        del self.first["checks"]["source"]["evidence"]
        with self.assertRaises((ValueError, KeyError)):
            self.check()
