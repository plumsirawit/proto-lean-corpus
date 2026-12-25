"""Synthetic historical census draws only."""
import json
from pathlib import Path
import tempfile
import unittest

from lean_corpus.track_e import formalmath_census_draw as audit
from lean_corpus.track_e.formalmath_queue import digest


class Census(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        groups = sorted(digest(i) for i in range(310))
        self.bindings = {h: [h, h] for h in groups}
        self.states = {h: "active" for h in groups}
        self.outcomes = {n: {h: [n == "math_types" or (i == 0 and n == "fallback"), False, False]
                             for i, h in enumerate(groups)} for n in audit.CHANNELS}
        records = [dict(family=h, members=[dict(family=h, handle=h, binding=h)],
                        withdrawal="active", disposition="continue" if i else "pending")
                   for i, h in enumerate(groups)]
        self.inputs = {n: digest(n) for n in audit.PINS}
        self.inputs.update(expected=digest(records), subset=digest(groups[1:]),
                           decisions=digest(self.outcomes))

    def check(self):
        return audit.reconcile(self.root, self.inputs, self.bindings, self.states, self.outcomes,
                               guard=lambda: None)

    def test_all_controls_and_no_redraw(self):
        self.assertEqual(self.check(), dict(families=310, members=310, uniform=300))
        files = {p: p.read_bytes() for p in self.root.iterdir()}
        result = json.loads(files[self.root / "sample.json"])
        self.assertEqual(len(result["targeted_census"]), 310)
        self.assertNotIn(min(self.bindings), result["uniform"])
        self.check()
        self.assertEqual(files, {p: p.read_bytes() for p in self.root.iterdir()})
        self.inputs["policy"] = digest("wrong")
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_seed(self):
        self.check()
        (self.root / "seed.json").unlink()
        with self.assertRaisesRegex(ValueError, "lost seed"):
            self.check()

    def test_wrong_proposal(self):
        self.inputs["expected"] = digest("other")
        with self.assertRaisesRegex(ValueError, "historical commitment"):
            self.check()
        self.assertFalse(list(self.root.iterdir()))

    def test_incomplete_channel(self):
        self.outcomes.pop("math_types")
        with self.assertRaisesRegex(ValueError, "coverage"):
            self.check()
