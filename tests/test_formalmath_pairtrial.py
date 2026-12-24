import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import formalmath_pairtrial as trial


class Fixture:
    compact = staticmethod(lambda value: json.dumps(value).encode())
    parse = staticmethod(json.loads)
    check = staticmethod(lambda *args: True)


class PairTrial(unittest.TestCase):
    def test_round_trip(self):
        r = dict(frame=trial.hash_bytes(b"case"), binding=trial.hash_bytes(b"{}"),
                 seconds=1, exit=0, out=trial.pack(b'["ok"]'), err=trial.pack(b""))
        self.assertEqual(trial.outcome(Fixture, {}, b"case", r)[2], "match")
        with self.assertRaises(ValueError):
            trial.outcome(Fixture, {}, b"other", r)
        r["out"] = trial.pack(b'["parse"]')
        self.assertEqual(trial.outcome(Fixture, {}, b"case", r)[2], "parse_hold")
        r.update(exit=1, err=trial.pack(b"unreviewed metadata"), out=trial.pack(b""))
        self.assertEqual(trial.outcome(Fixture, {}, b"case", r)[2], "metadata")
        for change in (dict(exit=-9), dict(seconds=56), dict(err=trial.pack(b"other"))):
            with self.assertRaises(ValueError):
                trial.outcome(Fixture, {}, b"case", dict(r, **change))

    def test_bad_bytes(self):
        data = trial.pack(b"real")
        with self.assertRaises(ValueError):
            trial.unpack(dict(data, pin=trial.hash_bytes(b"changed")))
        with self.assertRaises(ValueError):
            trial.unpack(dict(data, packed=trial.b64encode(
                trial.b64decode(data["packed"]) + b"!").decode()))

    def test_both_rounds(self):
        arms = {k: dict(cpu=2 if k.startswith("R") else 1, wall=1,
                        fresh=True, verified=3, oracle="same") for k in trial.ORDER}
        self.assertTrue(all(r["threshold"] for r in trial.compare(arms, 0, 0)))
        self.assertFalse(any(r["threshold"] for r in trial.compare(arms, 2, 0)))
        arms["AB2"]["wall"] = 2
        self.assertFalse(trial.compare(arms, 0, 0)[1]["threshold"])
        for mutation in (dict(fresh=False), dict(oracle="other"), dict(verified=4)):
            other = copy.deepcopy(arms)
            other["AB1"].update(mutation)
            with self.assertRaises(ValueError):
                trial.compare(other, 0, 0)
