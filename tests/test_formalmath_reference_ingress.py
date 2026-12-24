import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from lean_corpus.track_e import formalmath_reference_ingress as intake


def line(value):
    return (json.dumps(value, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class ReferenceTransport(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.streams = {}
        for name, count in intake.GROUPS.items():
            self.write(name, b"".join(line([digest(line(i)), 0, [["x"]]]) for i in range(count)))
        for name, count in intake.TYPES.items():
            self.write(name, line(["duplicate", [0, [[1]]]]) * count + line([count, 1, 1]))

    def write(self, name, raw):
        (self.folder / (name + ".jsonl")).write_bytes(raw)
        self.streams[name] = dict(sha256=digest(raw), bytes=len(raw))
        if name in intake.TYPES:
            self.streams[name]["modules"] = 1

    def run_check(self, pin=None, guard=lambda: None):
        plan = line(dict(schema="reference-intake/1", streams=self.streams))
        return intake.intake(self.folder, plan, expected=pin or digest(plan), guard=guard)

    def test_repeated_types_and_four_trailers(self):
        self.assertEqual(self.run_check(), (9, 2321, 1184))

    def test_plan_drift(self):
        with self.assertRaises(ValueError):
            self.run_check("0" * 64)

    def test_changed_order(self):
        path = self.folder / "fallback.jsonl"
        path.write_bytes(b"".join(reversed(path.read_bytes().splitlines(keepends=True))))
        with self.assertRaises(ValueError):
            self.run_check()

    def test_duplicate_surface_group(self):
        self.write("fallback", line(["a"*64, 0, [["x"]]]) * 2)
        with self.assertRaises(ValueError):
            self.run_check()

    def test_boolean_in_summary(self):
        self.write("mini_native", line(["x", [0, [[1]]]]) * 488 + line([488, True, 1]))
        with self.assertRaises(ValueError):
            self.run_check()

    def test_extra_row_even_when_committed(self):
        self.write("fallback", b"".join(line([digest(line(i)), 0, []]) for i in range(3)))
        with self.assertRaises(ValueError):
            self.run_check()

    def test_duplicate_json_property(self):
        with self.assertRaises(ValueError):
            intake._line(b'{"a":1,"a":1}\n')

    def test_guard_midstream(self):
        calls = 0

        def stop():
            nonlocal calls
            calls += 1
            if calls > 6:
                raise InterruptedError

        with self.assertRaises(InterruptedError):
            self.run_check(guard=stop)
