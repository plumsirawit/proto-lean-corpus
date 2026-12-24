from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from formalmath_natural_metadata import name_term, shadow


class NaturalMetadata(unittest.TestCase):
    def test_closed_constructors(self):
        key = [[[], 4], 'a" #eval']
        value = name_term(key)
        self.assertNotIn("#eval", value)
        self.assertIn("Name.num Name.anonymous 4", value)
        self.assertIn("Char.ofNat 34", value)

    def test_forbidden(self):
        for key in [[], [[], "test"], [[], True], [[], -1], [[], 2**64],
                    [[], "a\n"], [[], ""], [[], {}], "raw"]:
            with self.assertRaises(ValueError):
                name_term(key)

    def test_fail_on_drift(self):
        with self.assertRaises(ValueError):
            shadow("unknown worker", [[], "metadata"])
