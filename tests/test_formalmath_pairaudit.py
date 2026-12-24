import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from formalmath_pairaudit import align, assess, ORDER
from lean_corpus.track_e.formalmath_queue import digest


class PairAudit(unittest.TestCase):
    def setUp(self):
        self.work = dict(units=[[1, 0, "a", "x"], [2, 0, "b", "y"]], held=["d"])
        self.roster = {(1, 0): ["a", "b"], (2, 0): ["c"], (3, 0): ["d"]}
        self.prod = {(1, 0): (["a", "b"], ("a", "x", "match", False, "p")),
                     (2, 0): (["c"], ("b", "y", "metadata", None, "q"))}
        self.base = align(self.work, self.roster, self.prod, digest)

    def test_exact_coverage(self):
        self.assertEqual(self.base["counts"], dict(match=2, metadata=1, input_hold=1))
        self.assertEqual(self.base["verified"], 1)
        for held in ([], ["other"], ["d", "d"]):
            with self.assertRaises(ValueError):
                align(dict(self.work, held=held), self.roster, self.prod, digest)
        for bad in ((["b", "a"], self.prod[1, 0][1]), (["a", "b"], ("z", "x", "match", True, "p")),
                    (["a", "b"], ("a", "x", "match", None, "p"))):
            with self.assertRaises(ValueError):
                align(self.work, self.roster, {**self.prod, (1, 0): bad}, digest)
        with self.assertRaises(ValueError):
            align(dict(self.work, units=self.work["units"] * 2), self.roster, self.prod, digest)

    def test_compare_with_external_receipts(self):
        arms = {k: dict(self.base, fresh=True, eligible=0, uses=[], cpu=7 if k.startswith("R") else 4,
                        wall=5 if k.startswith("R") else 3) for k in sorted(ORDER)}
        result = assess(arms, self.base, [1, 2])
        self.assertEqual(result["extra_seconds_at_1_5"], [dict(cpu=0, wall=0)] * 2)
        self.assertTrue(all(r["threshold"] for r in result["local"]))
        self.assertFalse(result["promote"])
        self.assertFalse(any(r["threshold"] for r in assess(arms, self.base, [2, 3])["local"]))
        for change in (dict(oracle="drift"), dict(plan="other"), dict(counts={}), dict(eligible=1)):
            other = copy.deepcopy(arms)
            for a in other.values():
                a.update(change)
            with self.assertRaises(ValueError):
                assess(other, self.base, [0, 0])
