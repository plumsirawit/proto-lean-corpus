from hashlib import sha256
import gzip
import io
import json
import tarfile
import unittest

from lean_corpus.track_e.formalmath_trace_intake import _inspect, _trace, inspect_ordinary


def sample(path, errors=0):
    row = dict(file=path, decl_kind=None, decl=None, decl_line=1, line=2, col=1,
               goals="⊢ True", tactic="trivial", used=[], first=True)
    return dict(file=path, n_lines=2, errors=errors, tactics=[
        row, dict(row, goals=" "), dict(row, tactic=" " * 192 + "t")])


def pack(rows, *, kind=tarfile.REGTYPE):
    buf, lines = io.BytesIO(), []
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for path, obj in rows:
            data = gzip.compress(json.dumps(obj).encode(), mtime=0)
            info = tarfile.TarInfo("traces/" + path.replace("/", "__") + ".json.gz")
            info.type = kind
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
            lines.append(sha256(data).hexdigest() + "  " + info.name + "\n")
    return buf.getvalue(), "".join(lines).encode()


class TraceIntakeTest(unittest.TestCase):
    def setUp(self):
        self.paths = ["Mathlib/Sample.lean", "Mathlib/Other.lean"]
        self.rows = [(path, sample(path, i)) for i, path in enumerate(self.paths)]
        self.archive, self.register = pack(self.rows)

    def inspect(self, archive, register):
        return _inspect(archive, register, self.paths, lambda: None)

    def test_error_file_held_and_raw_length_before_strip(self):
        self.assertEqual(self.inspect(self.archive, self.register), dict(
            modules=2, files_with_errors=1, raw_actions=6,
            error_free_actions=3, nonempty_within_limit=1))

    def test_coverage_and_checksum(self):
        for register in [self.register * 2, self.register[1:], self.register.splitlines()[0],
                         self.register.replace(b"  ", b" "),
                         b"0" * 64 + self.register[64:]]:
            with self.assertRaises(ValueError):
                self.inspect(self.archive, register)
        with self.assertRaises(ValueError):
            self.inspect(pack([*self.rows, self.rows[0]])[0], self.register)

    def test_framing(self):
        with self.assertRaises(ValueError):
            self.inspect(self.archive + b"shadow", self.register)
        with self.assertRaises(ValueError):
            self.inspect(*pack(self.rows, kind=tarfile.SYMTYPE))
        with self.assertRaises(ValueError):
            self.inspect(*pack([(self.paths[0], self.rows[1][1]), self.rows[1]]))

    def test_schema(self):
        path = self.paths[0]
        bad = sample(path)
        bad["tactics"][0]["col"] = True
        for data in (gzip.compress(json.dumps(bad).encode()),
                     gzip.compress(b'{"file":1,"file":2}'),
                     gzip.compress(json.dumps(sample(path)).encode()) * 2):
            with self.assertRaises(ValueError):
                _trace(data, path)

    def test_guard_and_ordinary_size(self):
        def stopped():
            raise RuntimeError("stop")

        for guard, error in [(stopped, RuntimeError), (lambda: None, ValueError)]:
            with self.assertRaises(error):
                inspect_ordinary(self.archive, self.register, self.paths,
                                 archive_pin=sha256(self.archive).hexdigest(),
                                 register_pin=sha256(self.register).hexdigest(), guard=guard)
