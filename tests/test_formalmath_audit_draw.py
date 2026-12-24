"""No live candidates or audit draws."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lean_corpus.track_e import formalmath_audit_draw as a


class FrozenAudit(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.inputs = {k: a.digest(k) for k in a.REQUIRED}
        self.families = {
            a.digest(i): dict(members=sorted(a.digest([i, j]) for j in range(2)),
                              passing=i < 320,
                              strata={k: [a.digest([k, i % 4])] for k in a.AXES})
            for i in range(322)}
        self.universe = {k for f in self.families.values() for k in f["members"]}

    def freeze(self):
        return a.freeze(self.inputs, self.families, self.universe, suspicious=[a.digest(320)],
                        controls=[a.digest(321)], guard=lambda: None)

    def draw(self, frozen):
        return a.draw(self.root, frozen, expected=a.digest(frozen), guard=lambda: None)

    def test_full_membership_separate_denominators_and_retry(self):
        frozen = self.freeze()
        def fresh(size):
            self.assertEqual(size, 32)
            self.assertEqual((self.root / "freeze.json").read_bytes(), a.wire(frozen))
            self.assertTrue((self.root / "reserved.json").exists())
            return "c" * 64
        with patch.object(a.secrets, "token_hex", side_effect=fresh) as generate:
            first = self.draw(frozen)
            self.assertEqual(first, self.draw(frozen))
            self.assertEqual(generate.call_count, 1)
        self.assertEqual(len(set(first["uniform"])), 300)
        self.assertEqual(first["proposed"], 320)
        for i in (320, 321):
            self.assertNotIn(a.digest(i), first["uniform"])
            self.assertIn(a.digest(i), first["members"])
        for k, members in first["members"].items():
            self.assertEqual(members, self.families[k]["members"])
        for axis in a.AXES:
            self.assertEqual(len(first["targeted"][axis]), 4)

    def test_small_or_empty_pool(self):
        for k, f in self.families.items():
            f["passing"] = k == a.digest(0)
        self.assertEqual(self.draw(self.freeze())["uniform"], [a.digest(0)])
        self.families[a.digest(0)]["passing"] = False
        with TemporaryDirectory() as tmp:
            self.root = Path(tmp)
            result = self.draw(self.freeze())
            self.assertFalse(result["uniform"])
            self.assertEqual(len(result["members"]), 2)

    def test_missing_seed_is_a_hold(self):
        frozen = self.freeze()
        with patch.object(a.secrets, "token_hex", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.draw(frozen)
        with self.assertRaisesRegex(ValueError, "lost seed"):
            self.draw(frozen)

    def test_interrupted_after_seed_reuses_seed(self):
        frozen = self.freeze()
        with patch.object(a, "_selection", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.draw(frozen)
        with patch.object(a.secrets, "token_hex", side_effect=AssertionError):
            self.assertEqual(len(self.draw(frozen)["uniform"]), 300)

    def test_incomplete_and_changed_evidence(self):
        frozen = self.freeze()
        self.draw(frozen)
        self.inputs["reference"] = a.digest("changed")
        with self.assertRaises(ValueError):
            self.draw(self.freeze())
        self.universe.add(a.digest("extra"))
        with self.assertRaisesRegex(ValueError, "member universe"):
            self.freeze()

    def test_duplicate_member_and_missing_stratum(self):
        one, two = list(self.families.values())[:2]
        old = one["members"]
        one["members"] = two["members"]
        with self.assertRaisesRegex(ValueError, "overlap"):
            self.freeze()
        one["members"] = old
        del two["strata"]["distance"]
        with self.assertRaisesRegex(ValueError, "strata"):
            self.freeze()
