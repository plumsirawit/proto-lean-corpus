import unittest

from lean_corpus.track_e.formalmath_proof_prefix import first_visible


class PrefixTest(unittest.TestCase):
    def test_first_and_late(self):
        for step in range(1, 6):
            trace = [i >= step for i in range(6)]
            self.assertEqual(first_visible(trace, trace, steps=5, final_match=True), step)

    def test_unresolved(self):
        for t in ([True, True], [False, False], [False, True, False, True]):
            self.assertIsNone(first_visible(t, t, steps=len(t)-1, final_match=True))
        t = [False, True, True]
        self.assertIsNone(first_visible(t, [False, False, True], steps=2, final_match=True))
        self.assertIsNone(first_visible(t, t, steps=2, final_match=False))

    def test_no_inference_from_missing_data(self):
        for t in ([False], [False, 1], [False, None]):
            with self.assertRaises(ValueError):
                first_visible(t, t, steps=1, final_match=True)
