from hashlib import sha256
from io import BytesIO
import unittest

from lean_corpus.track_e.formalmath_candidate_intake import intake
from lean_corpus.track_e.formalmath_withdrawals import epoch, SCHEMA
from lean_corpus.track_e.formalmath_admission import digest, frame


class IntakeTest(unittest.TestCase):
    def setUp(self):
        self.a, self.b = sorted(map(digest, (1, 2)))
        self.bindings = {h: [digest(h), digest(3)] for h in (self.a, self.b)}
        self.rows = [dict(handle=h, binding=digest(h), family=digest(3), role="proof_supervision",
                          environment=digest(4), source_review=digest(5), surface=digest(6),
                          name_hash=digest(h), structural=digest(7), windows=[digest(8)],
                          subtrees=[digest(9)], dependencies=[], origins=[digest(11), digest(12)])
                     for h in self.bindings]
        self.status = dict(schema=SCHEMA, request=digest(13), policy=digest(14), issued=10,
                           expires=20, registry=digest(15), staging=digest(16), generation=3,
                           statuses={self.a: "pending", self.b: "revoked"})

    def read(self, data=None, *, update=None, clock=lambda: 10, guard=lambda: None):
        data = b"".join(map(frame, self.rows)) if data is None else data
        self.status["epoch"] = epoch(self.status)
        env = {k: self.status[k] for k in ("request", "policy", "generation", "epoch", "staging")}
        env.update(environment=digest(4), raw=sha256(data).hexdigest(), selection=digest(17),
                   bindings=digest(self.bindings))
        pin = digest(env)
        env.update(update or {})
        return intake(BytesIO(data), self.bindings, env, self.status, envelope_pin=pin,
                      clock=clock, guard=guard)

    def test_holds_are_preserved(self):
        features, holds = self.read()
        self.assertEqual(holds, self.status["statuses"])
        self.assertEqual(set(features), self.bindings.keys())
        self.assertNotIn("binding", features[self.a])
        holds.clear()
        self.assertEqual(len(self.status["statuses"]), 2)

    def test_resealed_incomplete_or_reordered_stream(self):
        first, second = map(frame, self.rows)
        for bad in (second + first, first * 2, first, first + second + b" ",
                    first + second[:-1], b" " + first + second, first + second + first):
            with self.assertRaises(ValueError):
                self.read(bad)

    def test_changed_fields_even_with_recomputed_raw_digest(self):
        original = self.rows[1]
        for wrong in (dict(handle=self.a), dict(binding=digest(0)), dict(family=digest(0)),
                      dict(role="other"), dict(extra=0), dict(origins=[]), dict(windows=[1]),
                      dict(environment=digest(0)), dict(subtrees=[digest(9)] * 2)):
            self.rows[1] = dict(original, **wrong)
            with self.assertRaises(ValueError):
                self.read()

    def test_status_must_cover_exact_universe(self):
        for invalid in ({}, {self.a: "active"}, {self.a: "active", self.b: "unknown"},
                        dict.fromkeys([self.a, self.b, digest(0)], "active")):
            self.status["statuses"] = invalid
            with self.assertRaises(ValueError):
                self.read()

    def test_expiry_during_read_and_before_issue(self):
        for times in ([10, 20], [9, 10]):
            with self.assertRaises(ValueError):
                self.read(clock=iter(times).__next__)

    def test_epoch_and_binding_drift(self):
        for field in ("generation", "selection", "policy", "epoch", "staging", "raw", "request"):
            with self.assertRaises(ValueError):
                self.read(update={field: digest(100)})
        with self.assertRaises(ValueError):
            self.read(guard=lambda: self.status["statuses"].update({self.a: "active"}))

    def test_stop_during_decode(self):
        def stop():
            if next(calls) == 3:
                raise InterruptedError
        calls = iter(range(10))
        with self.assertRaises(InterruptedError):
            self.read(guard=stop)
