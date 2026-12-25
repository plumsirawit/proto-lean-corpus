"""Synthetic checks of the pre-signing custodian path."""
import hashlib
import io
import unittest

import test_formalmath_audit_holds as fixture
from lean_corpus.track_e import formalmath_prospective as check
from lean_corpus.track_e.formalmath_audit_draw import REQUIRED
from lean_corpus.track_e.formalmath_queue import digest, wire
from pathlib import Path
from tempfile import TemporaryDirectory


class Prospective(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.f = f = fixture.AuditHolds()
        f.setUp()
        self.key = b"G" * 32
        for h, item in f.features.items():
            item.update(surface=h, structural=h, windows=[h], subtrees=[h])
        self.lines = {}
        for name, kind in check.CHANNELS.items():
            h = f.handles[0]
            sealed = hashlib.blake2b(bytes.fromhex(h), key=self.key, digest_size=24).hexdigest()
            row = [sealed, [sealed, [sealed]]]
            if kind == "surface":
                row.insert(1, 0)
            count = check.GROUPS.get(name, f.reference[name]["rows"])
            line = wire(row) + b"\n"
            self.lines[name] = line
            f.reference[name].update(rows=count, sha256=hashlib.sha256(line * count).hexdigest())
            f.outcomes[name][h] = [True] * 3

    def run_check(self, **changes):
        f = self.f
        bindings = {h: [h, group] for h, group in f.partition.items()}
        inputs = {k: digest(k) for k in REQUIRED}
        inputs.update(coverage=digest(f.graph), evidence=digest(f.features),
                      decisions=digest(f.outcomes), reference=digest(f.reference))
        frozen = check.prepare(inputs, f.graph, f.features, f.outcomes, f.reference,
                               guard=lambda: None)
        options = dict(binding=digest(1), roster_pin=digest(f.roster), bindings_pin=digest(bindings),
                       freeze_pin=digest(frozen), key=self.key, guard=lambda: None,
                       open_stream=lambda n: io.BytesIO(self.lines[n] * f.reference[n]["rows"]))
        return check.review(self.root, inputs, f.graph, f.roster, bindings, f.features,
                            f.outcomes, f.reference, **(options | changes))

    def test_full_audit(self):
        data, audit, subset = self.run_check()
        self.assertEqual(len(data.splitlines()), 6)
        self.assertEqual(subset, digest(sorted(self.f.handles[-2:])))
        self.assertEqual(audit["decisions"], hashlib.sha256(data).hexdigest())
        with self.assertRaises(ValueError):
            self.run_check(binding=digest(2))

    def test_invalid_scope_before_sampling(self):
        for field in ("roster_pin", "bindings_pin", "freeze_pin"):
            with self.assertRaises(ValueError):
                self.run_check(**{field: digest("wrong")})
        self.assertFalse(list(self.root.iterdir()))

    def test_missed_match(self):
        self.f.outcomes["mini_surface"][self.f.handles[0]][0] = False
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.run_check()
        self.assertTrue((self.root / "sample.json").exists())
        self.assertFalse((self.root / "checked.json").exists())
