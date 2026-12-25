import unittest

from lean_corpus.track_e.formalmath_reference_names import classify


class ReferenceNameTest(unittest.TestCase):
    good = [1, 1, True, True, True, True, True]

    def test_exact_match(self):
        self.assertEqual(classify(1, [self.good]), "single_action")
        self.assertEqual(classify(2, [self.good]), "sequence_only")

    def test_unique_reference_required(self):
        self.assertEqual(classify(1, [self.good] * 2), "ambiguous_term")
        for i, status in enumerate(("endpoint_cardinality", "endpoint_cardinality",
                                    "different_name", "different_name", "unconfirmed_theorem",
                                    "unconfirmed_theorem", "unconfirmed_reference")):
            row = self.good.copy()
            row[i] = 2 if i < 2 else False
            if i in (0, 3):
                row[2] = False
            if i in (1, 5):
                row[5] = row[6] = False
            self.assertEqual(classify(1, [row]), status)

    def test_reject_invalid_records(self):
        for i, value in enumerate((0, 0, 1, False, "true", False, None)):
            row = self.good.copy()
            row[i] = value
            with self.assertRaises(ValueError):
                classify(1, [row])
        for steps, answers in ((True, [self.good]), (0, [self.good]), (1, []),
                               (2, [self.good[:-1]])):
            with self.assertRaises(ValueError):
                classify(steps, answers)
