import unittest

from lean_corpus.track_e.formalmath_edge_origins import attribute


class EdgeOrigins(unittest.TestCase):
    def setUp(self):
        self.args = dict(
            names=dict(parent="X", first="A", sibling="A", downstream="B"),
            projected={
                1: ("A", "first", ["foreign", "parent"], [1]),
                2: ("A", "sibling", ["first", "parent"], [2, 3]),
                3: ("B", "downstream", ["first"], [4]),
            },
            observed={
                1: ("first", ["parent", "foreign"], []),
                2: ("sibling", ["first"], ["parent"]),
                3: ("downstream", [], ["first"]),
            },
            incoming=[("X", "A"), ("A", "B")], external=[("X", "A")],
            guard=lambda: None,
        )

    def test_sibling_aliases_and_overlapping_kinds(self):
        weights, reasons, paths = attribute(**self.args)
        self.assertEqual(weights, {"A": 3, "B": 1})
        self.assertEqual(reasons, {("X", "A"): {"proof", "statement"},
                                   ("A", "B"): {"statement"}})
        self.assertEqual(paths, {"A": None, "B": "A"})

    def test_missing_foreign_reference(self):
        self.args["observed"][1] = ("first", ["parent"], [])
        with self.assertRaises(ValueError):
            attribute(**self.args)

    def test_missing_declaration(self):
        del self.args["observed"][2]
        with self.assertRaises(ValueError):
            attribute(**self.args)

    def test_split_or_duplicated_pair(self):
        self.args["projected"][3] = ("B", "downstream", ["first"], [1])
        with self.assertRaises(ValueError):
            attribute(**self.args)

    def test_stale_graph_or_boundary(self):
        for field in ("incoming", "external"):
            with self.assertRaises(ValueError):
                attribute(**dict(self.args, **{field: []}))
            with self.assertRaises(ValueError):
                attribute(**dict(self.args, **{field: self.args[field] * 2}))

    def test_cross_cohort_subset_is_not_the_full_boundary(self):
        # A current parent reaches A. An older parent also reaches B directly.
        # B is one hop downstream of the current parent’s entry point.
        from lean_corpus.track_e.formalmath_hold_origins import witnesses

        self.args["names"]["older"] = "H"
        self.args["projected"][3] = ("B", "downstream", ["first", "older"], [4])
        self.args["observed"][3] = ("downstream", ["older"], ["first"])
        self.args["incoming"].append(("H", "B"))
        with self.assertRaisesRegex(ValueError, "edge mismatch"):
            attribute(**self.args)
        cross = set(self.args["external"])
        self.args["external"].append(("H", "B"))
        weights, reasons, paths = attribute(**self.args)
        self.assertEqual(paths, {"A": None, "B": None})
        current = witnesses(set(weights), reasons.keys() - set(self.args["external"]),
                            {q for _, q in cross}, guard=self.args["guard"])
        self.assertEqual(current, {"A": None, "B": "A"})

    def test_orphan_family(self):
        self.args["projected"][3] = ("B", "downstream", [], [4])
        self.args["observed"][3] = ("downstream", [], [])
        self.args["incoming"].pop()
        with self.assertRaisesRegex(ValueError, "unexplained"):
            attribute(**self.args)

    def test_stop(self):
        def stop():
            raise RuntimeError
        with self.assertRaises(RuntimeError):
            attribute(**dict(self.args, guard=stop))
