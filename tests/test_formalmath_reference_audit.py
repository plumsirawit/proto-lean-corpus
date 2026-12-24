"""Synthetic only. No protected inputs, live keys or deployment access."""
import copy
import hashlib
import io
from pathlib import Path
import tempfile
import unittest

from lean_corpus.track_e import formalmath_reference_audit as pipeline
from lean_corpus.track_e.formalmath_audit_draw import AXES, REQUIRED
from lean_corpus.track_e.formalmath_queue import digest, wire


class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.a = digest("one")
        self.b = digest("two")
        self.c = digest("held")
        self.key = b"K" * 32
        self.control = digest("control")
        strata = {k: [digest(k)] for k in AXES}
        self.families = {
            digest("family"): dict(members=sorted([self.a, self.b]), passing=True, strata=strata),
            self.control: dict(members=[self.c], passing=False, strata=strata)}
        self.candidates = {x: dict(name_hash=x, structural=x, surface=x, subtrees=[x], windows=[x])
                           for x in (self.a, self.b, self.c)}
        self.outcomes = {n: {x: [x == self.c] * 3 for x in self.candidates}
                         for n in pipeline.CHANNELS}
        self.reference, self.lines = {}, {}
        sealed = hashlib.blake2b(bytes.fromhex(self.c), key=self.key, digest_size=24).hexdigest()
        for name, channel in pipeline.CHANNELS.items():
            count = dict(math_surface=94072, math_types=268881,
                         **pipeline.TYPES).get(name, 1)
            row = [sealed, [sealed, [sealed]]]
            if channel == "surface":
                row.insert(1, 0)
            self.lines[name] = wire(row) + b"\n"
            self.reference[name] = dict(rows=count, sha256=hashlib.sha256(
                self.lines[name] * count).hexdigest())
        self.options = dict(controls={self.control}, suspicious=set(), guard=lambda: None)
        self.refresh()

    def refresh(self):
        self.inputs = {k: digest(k) for k in REQUIRED}
        self.inputs.update(evidence=digest(self.candidates), decisions=digest(self.outcomes),
                           reference=digest(self.reference))
        self.args = [self.inputs, self.families, self.candidates, self.outcomes, self.reference]
        self.expected = digest(pipeline.proposal(*self.args, **self.options))

    def check(self):
        return pipeline.audit(self.root, *self.args, **self.options, key=self.key,
                              expected=self.expected, open_stream=lambda n: io.BytesIO(
                                  self.lines[n] * self.reference[n]["rows"]))

    def test_missing_channel(self):
        self.reference.pop("scoped_common")
        with self.assertRaisesRegex(ValueError, "channel coverage"):
            self.check()

    def test_primary_coverage_before_draw(self):
        self.outcomes["fallback"].pop(self.b)
        with self.assertRaisesRegex(ValueError, "incomplete primary"):
            self.check()
        self.assertFalse(any(self.root.iterdir()))

    def test_changed_population(self):
        self.reference["math_types"]["rows"] -= 1
        with self.assertRaisesRegex(ValueError, "math population"):
            self.refresh()

    def test_forged_binding(self):
        self.inputs["reference"] = digest("stale")
        with self.assertRaisesRegex(ValueError, "unbound"):
            self.check()

    def test_planted_miss_and_retry(self):
        first = next(iter(pipeline.CHANNELS))
        self.outcomes[first][self.c][2] = False
        self.refresh()
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.check()
        sample = (self.root / "sample.json").read_bytes()
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.check()
        self.assertEqual(sample, (self.root / "sample.json").read_bytes())
        self.assertFalse((self.root / "comparisons.json").exists())

    def test_membership_changed_after_freeze(self):
        self.families = copy.deepcopy(self.families)
        self.families[self.control]["passing"] = True
        self.args[1] = self.families
        with self.assertRaisesRegex(ValueError, "freeze commitment"):
            self.check()
