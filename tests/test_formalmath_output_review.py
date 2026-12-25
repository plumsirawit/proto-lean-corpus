"""Invented output records only."""
from copy import deepcopy
import unittest

from test_formalmath_admission import fixture, a
from lean_corpus.track_e.formalmath_output_review import output_record, review_counts


class OutputReview(unittest.TestCase):
    def setUp(self):
        rows, ledger = fixture()
        self.inputs = {}
        self.records = {}
        for i, (key, row) in enumerate(rows.items()):
            row["span"] = [10 * i, 10 * i + 4]
            decision = ledger["decisions"][key]
            decision["row"] = a.digest(row)
            origin = decision["origins"][0]
            evidence = dict(pair_id=key, family=row["family"], origins=[origin.copy()],
                            **{"class": "A"})
            origin["target_family_match"] = "unresolved"
            epoch = a.digest("epoch")
            held = dict(disposition="held", epoch=epoch, family=row["family"],
                        goal=a.digest(row["goals"]), span=row["span"], source=row["source"],
                        reasons=["dependency_output_scope", "rendered_goal_rights"])
            if i:
                held.update(origin=a.digest(evidence["origins"][0]))
            else:
                held.update(decision=a.digest(decision),
                            private_dependency=decision["checks"]["dependencies"]["evidence"])
            self.inputs[key] = dict(row=row, decision=decision, pair=a.wire(row), evidence=evidence,
                                    disposition=held, epoch=epoch, family=row["family"])
            self.records[key] = output_record(**self.inputs[key])

    def count(self):
        return review_counts(self.records, set(self.inputs), guard=lambda: None)

    def test_all_held(self):
        result = self.count()
        self.assertEqual((result["held"], result["cleared"], result["truncated"]), (2, 0, 2))
        self.assertEqual((result["context"], result["goal"], result["source_dependency_groups"]),
                         (1, 1, 2))

    def test_drift(self):
        for args in self.inputs.values():
            for field, name, value in [("pair", "goals", ["other"]), ("disposition", "reasons", []),
                                       ("evidence", "origins", []), ("disposition", "epoch", a.digest("old")),
                                       ("disposition", "private_dependency", a.digest("wrong"))]:
                changed = deepcopy(args)
                changed[field][name] = value
                with self.subTest(field=field, name=name), self.assertRaises(ValueError):
                    output_record(**changed)

    def test_family_or_origin_collision(self):
        first, second = self.records.values()
        second["family"] = a.digest("other")
        with self.assertRaisesRegex(ValueError, "family"):
            self.count()
        second["family"] = first["family"]
        second["occurrence"] = first["occurrence"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.count()

    def test_omission(self):
        self.records.popitem()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.count()
