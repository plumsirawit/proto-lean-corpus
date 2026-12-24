import hashlib
import json
import unittest
from unittest.mock import Mock, patch

from lean_corpus.track_e import formalmath_reference_normalize as audit


def h(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


class NormalizationTests(unittest.TestCase):
    def test_short_surface_nfc(self):
        self.assertEqual(audit.surface(["e\u0301", "α"]), [h(["é", "α"]), [h(["é", "α"])]])

    def test_overlapping_windows_and_repetition(self):
        tokens = ["a", "b", "a", "b", "a", "b", "a"]
        self.assertEqual(audit.surface(tokens), [h(tokens), sorted([h(tokens[:5]), h(tokens[1:6])])])

    def test_repeated_nodes(self):
        little = ["app", ["n", 2], ["n", 3]]
        root = ["app", little, little]
        self.assertEqual(audit.structural([0, root]), [h([0, root]), sorted([h(little), h(root)])])

    def test_exact_subtree_boundaries(self):
        node = ["n", 0]
        expected = []
        for size in range(2, 35):
            node = ["proj", [None, "C"], 0, node]
            if 3 <= size <= 32:
                expected.append(h(node))
            self.assertEqual(audit.structural([0, node])[1], sorted(expected))

    def test_binders_levels_and_let(self):
        level = ["imax", ["s", "zero"], ["p", [None, 0]]]
        ty = ["forall", "default", ["sort", level],
              ["let", ["const", [None, "T"], [level]], ["b", 0],
               ["lam", "implicit", ["b", 1], ["b", 2]], False]]
        self.assertEqual(audit.structural([1, ty])[0], h([1, ty]))

    def test_invalid_expressions(self):
        for node in (["b", 0], ["sort", ["p", [None, 0]]], ["str", 0], ["n", True],
                     ["lam", "default", ["b", 0], ["b", 0]], ["app", ["n", 2]],
                     ["const", [None, False], []], ["mvar", 0], ["n", 1, 2]):
            with self.assertRaises(ValueError):
                audit.structural([0, node])

    def test_open_term_rejected_before_primary(self):
        with self.assertRaises(ValueError):
            audit.structural([0, ["let", ["sort", "zero"], ["b", 0], ["b", 0], True]])

    def test_unsafe_surface(self):
        for tokens in ([""], [], ["by"], ["a\0"], [True]):
            with self.assertRaises(ValueError):
                audit.surface(tokens)

    def test_unbound_inventory(self):
        with self.assertRaises(ValueError):
            audit.compare(".", b"", plan_pin="1"*64, inventory={}, inventory_pin="2"*64,
                          primary=None, key=b"x"*32, guard=lambda: None)

    def test_guard_precedes_io(self):
        with patch.object(audit, "intake") as reader:
            with self.assertRaises(InterruptedError):
                audit.compare(".", b"", plan_pin="", inventory={}, inventory_pin="",
                              primary=None, key=b"", guard=Mock(side_effect=InterruptedError))
            reader.assert_not_called()
