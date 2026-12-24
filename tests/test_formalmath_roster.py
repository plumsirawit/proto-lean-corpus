from hashlib import sha1, sha256
import io
import json
import tarfile
import unittest

from lean_corpus.track_e.formalmath_roster import module_list, source_tree


def h(data):
    return sha256(data).hexdigest()


class Roster(unittest.TestCase):
    def setUp(self):
        self.rev = "a" * 40
        self.blob = sha1(b"blob 1\0x", usedforsecurity=False).hexdigest()
        names = ["Mathlib/Fixture" + str(i) + ".lean" for i in range(200)]
        def held(n):
            return int(sha1(n.encode(), usedforsecurity=False).hexdigest(), 16) % 100 >= 90
        self.first, self.second = [n for n in names if not held(n)][:2]
        self.third = next(n for n in names if held(n))
        self.paths = [self.second, self.third, self.first]
        self.raw = (self.third[:-5].replace("/", ".") + "\n").encode()
        self.rows = [[n, self.blob, h(n.encode())] for n in (self.second, self.first)]

    def tree(self, names=None):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            for name in names or self.paths:
                info = tarfile.TarInfo("mathlib4-" + self.rev + "/" + name)
                info.size = 1
                tar.addfile(info, io.BytesIO(b"x"))
        raw = buf.getvalue()
        return source_tree(raw, archive_pin=h(raw), revision=self.rev,
                           count=3, guard=lambda: None)

    def check(self, rows, **overrides):
        raw = json.dumps(rows).encode()
        args = dict(assignment_pin=h(raw), modules_pin=h(self.raw),
                    assigned_count=2, reference_count=1, guard=lambda: None)
        return module_list(self.tree(), raw, **{**args, **overrides})

    def test_exact_and_reordered(self):
        self.assertEqual(self.check(self.rows), self.raw)
        with self.assertRaisesRegex(ValueError, "assignment pin"):
            self.check(self.rows[::-1], assignment_pin=h(json.dumps(self.rows).encode()))
        with self.assertRaisesRegex(ValueError, "reference commitment"):
            self.check(self.rows, modules_pin=h(self.raw.strip()))

    def test_resealed_bad_membership(self):
        for rows in ([self.rows[0]]*2, self.rows[:1],
                     [self.rows[0], [self.third, self.blob, h(b"x")]],
                     [self.rows[0], [self.first, "0"*40, h(b"x")]]):
            with self.assertRaises(ValueError):
                self.check(rows)

    def test_archive_controls(self):
        for names in (self.paths[:2], self.paths + self.paths, self.paths[:2] + ["Mathlib/../x.lean"]):
            with self.assertRaises(ValueError):
                self.tree(names)

    def test_stop(self):
        def stop():
            raise RuntimeError("stop")
        with self.assertRaisesRegex(RuntimeError, "stop"):
            self.check(self.rows, guard=stop)
