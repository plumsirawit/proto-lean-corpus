import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from formalmath_profile import instrument, phases
from formalmath_variants import context_key


class ProfileTest(unittest.TestCase):
    def test_repeated_phases(self):
        self.assertEqual(phases([("entry", 10), ("lookup", 11), ("lookup", 13),
                                 ("write", 15)]), {"lookup": 3, "write": 2})

    def test_invalid_times(self):
        for sample in [[], [("entry", 5)], [("entry", 5), ("write", 4)]]:
            with self.assertRaises(ValueError):
                phases(sample)

    def test_unknown_driver(self):
        with self.assertRaises(ValueError):
            instrument("no such driver")

    def test_cache_invalidation(self):
        fields = dict(compiler="a", imports="b", module="c", source="d", options=["e"], checker="f")
        key = context_key(**fields)
        self.assertEqual(key, context_key(**dict(reversed(fields.items()))))
        for field in fields:
            self.assertNotEqual(key, context_key(**{**fields, field: "changed"}))
            with self.assertRaises(ValueError):
                context_key(**{**fields, field: ""})
