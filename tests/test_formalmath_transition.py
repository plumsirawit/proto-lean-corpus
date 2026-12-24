from hashlib import sha256
import unittest

from lean_corpus.track_e.formalmath_admission import digest, frame
from lean_corpus.track_e.formalmath_transition import reconcile_exports


def files(keys):
    return {"pairs.jsonl": b"".join(frame(dict(pair_id=k, tactic="trivial")) for k in keys),
            "evidence.jsonl": b"".join(frame(dict(pair_id=k, record="original")) for k in keys),
            "manifest.json": b"synthetic", "receipt.json": b"synthetic"}


def pins(data):
    return {n: sha256(raw).hexdigest() for n, raw in data.items()}


class Transition(unittest.TestCase):
    def setUp(self):
        self.keys = sorted(map(digest, range(4)))
        self.before, self.after = self.keys[:3], self.keys[1:]
        self.left, self.right = files(self.before), files(self.after)

    def check(self):
        return reconcile_exports(self.left, self.right, old_pins=pins(self.left),
                                 new_pins=pins(self.right), old_ids=iter(self.before),
                                 new_ids=iter(self.after), guard=lambda: None)

    def test_exact_delta(self):
        self.assertEqual(self.check(), dict(added=1, removed=1, retained=2))

    def test_resealed_origin_drift(self):
        self.right["evidence.jsonl"] = self.right["evidence.jsonl"].replace(
            b"original", b"changed", 1)
        with self.assertRaisesRegex(ValueError, "changed retained"):
            self.check()

    def test_replacement_duplicate_and_missing(self):
        for keys in (self.before, sorted(self.after * 2), self.after[:-1], self.after[::-1]):
            with self.subTest(count=len(keys)), self.assertRaises(ValueError):
                self.right = files(keys)
                self.check()

    def test_misaligned_evidence_and_changed_receipt(self):
        self.right["evidence.jsonl"] = self.left["evidence.jsonl"]
        with self.assertRaises(ValueError):
            self.check()
        original = pins(self.left)
        self.left["receipt.json"] += b"!"
        with self.assertRaisesRegex(ValueError, "file drift"):
            reconcile_exports(self.left, self.right, old_pins=original, new_pins=pins(self.right),
                              old_ids=self.before, new_ids=self.after, guard=lambda: None)
