import unittest

from test_formalmath_admission import a, fixture
from lean_corpus.track_e.formalmath_outer import outer_chain


class Outer(unittest.TestCase):
    def setUp(self):
        self.rows, ledger = fixture()
        self.ds = ledger["decisions"]
        for old in list(self.rows):
            row = self.rows.pop(old)
            row["goals"] = ["⊢ True"]
            key = a.literal_id(row["goals"], row["tactic"])
            row["pair_id"] = key
            self.rows[key] = row
            self.ds[key] = self.ds.pop(old)
        self.keys = list(self.rows)
        self.pin = a.digest("verified")
        self.steps = []
        for i, (key, row) in enumerate(self.rows.items()):
            row.update(declaration=a.digest("parent"), step=i, span=[4+i,5+i],
                       declaration_span=[0,6])
            self.ds[key].update(row=a.digest(row))
            self.ds[key]["checks"]["verification"]["evidence"] = self.pin
            self.steps.append(dict(pair_id=key, span=row["span"], address=[i], kind="outer",
                                   ids_before=[i], ids_after=[1] if i == 0 else [],
                                   before=row["goals"], after=row["goals"] if i == 0 else []))
        self.binding = dict(steps=self.steps, parent=[0,6,2,6], by_span=[4,6],
                            declaration=row["declaration"], source_sha256=row["source"])

    def project(self):
        return outer_chain(self.binding, self.keys, self.rows, self.ds, self.pin)

    def test_open_and_closing(self):
        first, last = self.project().values()
        self.assertEqual((first["label"], first["following"]), ("C", self.keys[1]))
        self.assertEqual((last["label"], last["following"]), ("A", None))

    def test_same_text_wrong_goal(self):
        self.steps[0]["ids_after"] = [99]
        with self.assertRaises(ValueError):
            self.project()

    def test_open_end(self):
        self.steps[1]["ids_after"] = [2]
        with self.assertRaises(ValueError):
            self.project()

    def test_missing_verification(self):
        self.ds[self.keys[0]]["checks"]["verification"]["status"] = "awaiting_evidence"
        with self.assertRaises(ValueError):
            self.project()
