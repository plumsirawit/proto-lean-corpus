"""Frozen, disjoint public holdout for checked dependency resolution.

These cases were not used to design the resolver. After the first successful
paired forward/reverse run, changes require a new versioned holdout and a log
entry; this file must not be edited merely to make an implementation pass.
"""

from copy import deepcopy
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_dependency import environment, resolve_support


def name(*parts):
    tree = []
    for part in parts:
        tree = [tree, part]
    return tree


def declaration(label, order, before, *, parts=None, unit=None, nonce="",
                command="holdout", module=None, kind="theorem",
                role_names=("type", "proof")):
    return {
        "name": name(*(parts or (label,))),
        "command": command,
        "unit": unit or "holdout-" + label + nonce,
        "order": order,
        "before": before,
        "identity": digest([label, nonce, "declaration"]),
        "evidence": digest([label, nonce, "kernel"]),
        "kernel_checked": True,
        "roles": {
            role: {"identity": digest([label, nonce, role, "identity"]),
                   "evidence": digest([label, nonce, role, "evidence"])}
            for role in role_names
        },
        "module": module,
        "kind": kind,
    }


def binding(row, role="proof", *, module=None):
    return [row["name"], module, True, deepcopy(row["roles"][role])]


def constant_graph(*rows):
    nodes = [["const", row["name"], []] for row in rows]
    if len(nodes) == 1:
        return [0, nodes]
    if len(nodes) != 2:
        raise ValueError("holdout helper supports one or two constants")
    nodes.append(["app", 0, 1])
    return [2, nodes]


def projection_graph(row, index):
    return [1, [["bvar", 0], ["proj", row["name"], index, 0]]]


def part(role, graph, bindings):
    return {"role": role, "graph": graph, "bindings": bindings}


class DisjointDependencyHoldout(unittest.TestCase):
    def setUp(self):
        self.before = environment([])
        self.pin = self.before["digest"]

    def resolve(self, parts, current, rows, *, before=None, roles=("proof",)):
        return resolve_support(parts, current, rows, before or self.before,
                               expected_roles=roles)

    def test_01_numeric_and_literal_dotted_names_stay_distinct(self):
        numeric = declaration("numeric", 0, self.pin, parts=("A", 3))
        literal = declaration("literal", 1, self.pin, parts=("A.3",))
        current = declaration("current", 2, self.pin)
        result = self.resolve(
            [part("proof", constant_graph(numeric, literal),
                  [binding(numeric), binding(literal)])],
            current, [numeric, literal, current])
        self.assertEqual(result["local"]["proof"], {
            ("A", 3): "holdout-numeric",
            ("A.3",): "holdout-literal",
        })
        self.assertFalse(result["holds"]["proof"])

    def test_02_receipt_list_order_does_not_replace_kernel_order(self):
        first = declaration("first", 0, self.pin)
        second = declaration("second", 1, self.pin)
        current = declaration("current", 2, self.pin)
        parts = [part("proof", constant_graph(first, second),
                      [binding(first), binding(second)])]
        forward = self.resolve(parts, current, [first, second, current])
        reverse = self.resolve(parts, current, [current, second, first])
        self.assertEqual(forward, reverse)
        self.assertEqual(reverse["local"]["proof"], {
            ("first",): "holdout-first",
            ("second",): "holdout-second",
        })

    def test_03_type_evidence_cannot_mask_proof_constant_evidence(self):
        earlier = declaration("earlier", 0, self.pin)
        current = declaration("current", 1, self.pin)
        wrong = deepcopy(earlier["roles"]["proof"])
        wrong["evidence"] = digest("holdout-wrong-proof-evidence")
        for label, proof_binding, reason in (
            ("wrong", [earlier["name"], None, True, wrong],
             "identity_or_evidence_mismatch"),
            ("missing", [earlier["name"], None, True], "missing_evidence"),
        ):
            with self.subTest(label=label):
                result = self.resolve([
                    part("type", constant_graph(earlier), [binding(earlier, "type")]),
                    part("proof", constant_graph(earlier), [proof_binding]),
                ], current, [earlier, current], roles=("type", "proof"))
                self.assertEqual(result["local"]["type"],
                                 {("earlier",): "holdout-earlier"})
                self.assertEqual(result["holds"]["proof"],
                                 {("earlier",): reason})

    def test_04_imported_identity_cannot_authenticate_a_stale_local_name(self):
        imported = declaration("shared", 0, digest("imported-before"),
                               command="imported", module="Public", nonce="imported")
        before = environment([imported])
        local = declaration("shared", 0, before["digest"], nonce="local")
        current = declaration("current", 1, before["digest"])
        stale = self.resolve([part("proof", constant_graph(local), [binding(imported)])],
                             current, [local, current], before=before)
        self.assertEqual(stale["holds"]["proof"],
                         {("shared",): "identity_or_evidence_mismatch"})
        valid = self.resolve([part("proof", constant_graph(local), [binding(local)])],
                             current, [local, current], before=before)
        self.assertEqual(valid["local"]["proof"], {("shared",): "holdout-sharedlocal"})

    def test_05_projection_indices_reject_booleans_and_receipt_drift(self):
        structure = declaration("structure", 0, self.pin, kind="structure")
        structure["projection"] = {"structure": structure["name"], "fields": 2,
                                   "index": 1}
        current = declaration("current", 1, self.pin)
        rows = [structure, current]
        for invalid in (True, False, -1, 1.0, "1"):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ValueError, "projection shape"):
                    self.resolve([part("proof", projection_graph(structure, invalid),
                                       [binding(structure)])], current, rows)
        valid = self.resolve([part("proof", projection_graph(structure, 1),
                                   [binding(structure)])], current, rows)
        self.assertEqual(valid["projections"]["proof"], {(("structure",), 1)})
        drifted = self.resolve([part("proof", projection_graph(structure, 0),
                                     [binding(structure)])], current, rows)
        self.assertEqual(drifted["projection_holds"]["proof"],
                         {(("structure",), 0): "invalid_projection_index"})

    def test_06_inductive_block_evidence_must_match_in_any_list_order(self):
        type_row = declaration("Box", 0, self.pin, unit="block", kind="inductive")
        recursor = declaration("Box.rec", 0, self.pin, unit="block", kind="recursor")
        constructor = declaration("Box.mk", 0, self.pin, unit="block", kind="constructor")
        block = {"kind": "inductive", "identity": digest("holdout-box-block"),
                 "evidence": digest("holdout-box-kernel"),
                 "members": [type_row["name"], recursor["name"], constructor["name"]]}
        rows = []
        for row in (type_row, recursor, constructor):
            row["block"] = deepcopy(block)
            rows.append(row)
        parts = [part("proof", constant_graph(constructor), [binding(constructor)])]
        valid = self.resolve(parts, recursor, list(reversed(rows)))
        self.assertEqual(valid["local"]["proof"], {("Box.mk",): "block"})
        mismatched = deepcopy(rows)
        mismatched[2]["block"]["evidence"] = digest("holdout-different-kernel")
        with self.assertRaisesRegex(ValueError, "kernel unit receipt drift"):
            self.resolve(parts, recursor, mismatched)

    def test_07_imported_snapshot_tampering_invalidates_the_digest(self):
        imported = declaration("imported", 0, digest("old-before"),
                               command="old", module="Public")
        before = environment([imported])
        current = declaration("current", 0, before["digest"])
        tampered = deepcopy(before)
        tampered["declarations"][0]["module"] = "Other"
        with self.assertRaisesRegex(ValueError, "pre-command digest"):
            self.resolve([part("proof", constant_graph(imported),
                               [binding(imported, module="Public")])],
                         current, [current], before=tampered)


if __name__ == "__main__":
    unittest.main()
