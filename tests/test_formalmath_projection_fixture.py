"""Public, invented transport controls. No proof execution or corpus reads."""

from hashlib import sha256
import json
import unittest

from lean_corpus.track_e.formalmath_projection_fixture import (
    EVIDENCE, MANIFEST, PAIRS, check_fixture, fixture,
)

PIN = "f8e92c10fa7bfc5706e5ec26b37e7e495d51757b6bd99175f9dcfefabc7cd184"


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()


def reseal(files):
    manifest = json.loads(files[MANIFEST])
    manifest["files"] = {k: sha256(files[k]).hexdigest() for k in (PAIRS, EVIDENCE)}
    files[MANIFEST] = encode(manifest)
    return sha256(files[MANIFEST]).hexdigest()


class ProjectionFixtureTest(unittest.TestCase):
    def test_reproduce(self):
        self.assertEqual(check_fixture(fixture(), PIN), dict(
            pairs=4, origins=5, families=2, sources=2, classes=dict(A=2, B=1, C=1)))

    def test_bad_protocol_even_when_repinned(self):
        for field, value in (("lean", "other"), ("mathlib", "0" * 40), ("lock", "0" * 64),
                             ("schema", "programme-a/train-projection-v1"),
                             ("split", "train"), ("eligibility", "GREEN-F2-human-eval-v2"),
                             ("count", True)):
            with self.subTest(field=field):
                files = fixture()
                m = json.loads(files[MANIFEST])
                (m["target"] if field in m["target"] else m)[field] = value
                files[MANIFEST] = encode(m)
                with self.assertRaises(ValueError):
                    check_fixture(files, reseal(files))

    def test_mismatches_even_with_new_pins(self):
        for reason, change in (
            ("occurrence order", lambda a: a[1]["origins"].reverse()),
            ("occurrence order", lambda a: a[3]["origins"].__setitem__(0, a[0]["origins"][0])),
            ("counts", lambda a: a[1]["origins"].pop()),
            ("family conflict", lambda a: a[2].update(family=a[3]["family"])),
            ("family conflict", lambda a: a[0].update(family=a[3]["family"])),
            ("migration", lambda a: a[2]["origins"][0].update(patch=None)),
            ("origin fields", lambda a: a[2]["origins"][0].pop("environment")),
            ("pair join", lambda a: a.reverse()),
            ("fixture bytes", lambda a: a[0]["origins"][0].update(environment="0" * 64)),
        ):
            with self.subTest(reason=reason):
                files = fixture()
                rows = [json.loads(line) for line in files[EVIDENCE].splitlines()]
                change(rows)
                files[EVIDENCE] = b"".join(map(encode, rows))
                with self.assertRaisesRegex(ValueError, reason):
                    check_fixture(files, reseal(files))

    def test_byte_and_inventory_controls(self):
        files = fixture()
        with self.assertRaisesRegex(ValueError, "inventory"):
            check_fixture(dict(files, extra=b""), PIN)
        with self.assertRaisesRegex(ValueError, "manifest pin"):
            check_fixture(files, "0" * 64)
        files[PAIRS] += b"\n"
        with self.assertRaisesRegex(ValueError, "payload pin"):
            check_fixture(files, PIN)
        payload = fixture()[PAIRS]
        for malformed in (payload[:-1], payload.replace(b"\n", b"\r\n"),
                          payload.replace(b"{", b'{"goal":"fake",', 1)):
            files[PAIRS] = malformed
            with self.assertRaises(ValueError):
                check_fixture(files, reseal(files))
