from hashlib import sha256
import unittest

from lean_corpus.track_e.formalmath_admission import digest, frame
from lean_corpus.track_e.formalmath_handoff import inventory, match_commitment


def checksum(data):
    return sha256(data).hexdigest()


class Procedure(unittest.TestCase):
    def check(self, members, *, data=b"fixture", raw=None):
        index = frame(dict(batch="fixture", issued_unix=5, files=members,
                           schema="zahedi-screen-handoff-inventory-v1"))
        manifest = frame(dict(batch="fixture", authority="zahedi", issued_unix=5,
                              scope="custody-handoff-procedure-only", returns_bound=["sample"],
                              schema="zahedi-screen-handoff-v1", inventory_bytes=len(index),
                              inventory_sha256=checksum(index), file_count=1, commitment_sha256={}))
        files = {"manifest.json": raw or manifest, "inventory.json": index, "procedure": data}
        return inventory(files, expected={"procedure"}, batch="fixture", returns=["sample"],
                         manifest_pin=checksum(files["manifest.json"]), guard=lambda: None)

    def test_exact_inventory(self):
        row = dict(path="procedure", bytes=7, sha256=checksum(b"fixture"))
        self.assertEqual(self.check([row]), {})
        for entries in ([], [row, row], [dict(row, path="../procedure")]):
            with self.assertRaises(ValueError):
                self.check(entries)
        with self.assertRaisesRegex(ValueError, "member drift"):
            self.check([row], data=b"altered")
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            self.check([row], raw=b'{"batch":1,"batch":2}')

    def test_match(self):
        fields = {k: digest(k) for k in ("request", "staging", "epoch", "policy")}
        doc = dict(fields, generation=2, issued=1, expires=20)
        status = frame(doc)
        signed = dict(fields, issued=2, expires=18)
        record = dict(doc, rev="a"*40, withdrawals_sha256=checksum(status))

        def check(item, reply=signed, now=3):
            raw = frame(item)
            match_commitment(raw, commitment_pin=checksum(raw), status=status,
                             signed=reply, now=now, revision="a"*40)

        check(record)
        for field in record:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(dict(record, **{field: "changed"}))
        for field in fields:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(record, dict(signed, **{field: digest("other")}))
        for now in (1, 18, 20):
            with self.assertRaises(ValueError):
                check(record, now=now)
