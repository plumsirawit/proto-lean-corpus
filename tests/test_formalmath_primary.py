"""Synthetic rows only. Exercise the independent comparator and frozen draw."""
import hashlib
import io
import random
import unittest

import test_formalmath_reference_audit as fixture
from lean_corpus.track_e import formalmath_primary as primary
from lean_corpus.track_e.formalmath_audit_compare import check_channel
from lean_corpus.track_e.formalmath_queue import digest, wire


class Primary(unittest.TestCase):
    def test_all_channels_and_frozen_draw(self):
        case = fixture.Pipeline()
        case.setUp()
        self.addCleanup(case.doCleanups)
        for name, n in primary.GROUPS.items():
            case.reference[name].update(rows=n, sha256=hashlib.sha256(case.lines[name] * n).hexdigest())
        reference = case.reference
        def stream(name):
            return io.BytesIO(case.lines[name] * reference[name]["rows"])
        case.refresh()
        found = primary.screen(case.candidates, reference, evidence_pin=digest(case.candidates),
                               reference_pin=digest(reference), key=case.key,
                               open_stream=stream, guard=lambda: None)
        self.assertEqual(found, case.outcomes)
        case.outcomes = found
        case.refresh()
        checked = case.check()
        self.assertEqual(checked["channels"], 11)
        self.assertEqual(checked["comparisons"], 3 * sum(r["rows"] for r in reference.values()))

    def test_independent_agreement(self):
        rng = random.Random(801)
        key = b"Q" * 32
        def seal(x):
            return hashlib.blake2b(bytes.fromhex(digest(x)), key=key, digest_size=24).hexdigest()
        for channel in ("type", "surface"):
            values = [rng.sample(range(30), rng.randrange(18)) for _ in range(80)]
            candidates = {digest(i): dict(name_hash=digest(i), surface=digest(200+i),
                                          structural=digest(200+i), windows=list(map(digest, ids)),
                                          subtrees=list(map(digest, ids))) for i, ids in enumerate(values)}
            lines = []
            for i in range(100):
                terms = sorted(map(seal, rng.sample(range(30), rng.randrange(18))))
                pair = [seal(i+251), terms]
                row = [seal(i+43), pair]
                if channel == "surface":
                    row.insert(1, 0)
                lines.append(wire(row) + b"\n")
            lines += [lines[-1]] * 2001
            options = dict(key=key, channel=channel, guard=lambda: None, count=len(lines),
                           file_pin=hashlib.sha256(b"".join(lines)).hexdigest())
            results = primary.channel_hits(candidates, lines, **options)
            selection = dict(members={digest("group"): list(candidates)})
            check_channel(selection, candidates, results, lines, **options)
            for changed in [lines[:-1], lines + lines[:1], list(reversed(lines))]:
                with self.assertRaises(ValueError):
                    primary.channel_hits(candidates, changed, **options)

    def test_stop(self):
        def stop():
            raise RuntimeError("stopped")
        with self.assertRaises(RuntimeError):
            primary.channel_hits({}, [], channel="surface", key=b"", count=0,
                                 file_pin="", guard=stop)
