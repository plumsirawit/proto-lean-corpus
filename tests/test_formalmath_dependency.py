"""Public synthetic controls for checked same-command dependency receipts."""

from copy import deepcopy
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_dependency import environment, resolve_support


def name(*parts):
    tree = []
    for part in parts:
        tree = [tree, part]
    return tree


def role_evidence(label, role, nonce=""):
    return {"identity": digest([label, nonce, role, "identity"]),
            "evidence": digest([label, nonce, role, "evidence"])}


def declaration(label, order, before, *, command="cmd", unit=None, nonce="",
                role_names=("type", "proof"), kind="theorem", module=None,
                kernel_checked=True):
    return {"name": name(label), "command": command,
            "unit": unit or "unit-" + label + nonce, "order": order,
            "before": before, "identity": digest([label, nonce, "declaration"]),
            "evidence": digest([label, nonce, "kernel"]),
            "kernel_checked": kernel_checked,
            "roles": {role: role_evidence(label, role, nonce) for role in role_names},
            "kind": kind, "module": module}


def expectation(row, role="proof", *, declaration_pin=False):
    result = deepcopy(row["roles"][role])
    if declaration_pin:
        result.update(declaration=row["identity"], declaration_evidence=row["evidence"])
    return result


def binding(row, role="proof", *, module=None, with_evidence=True, declaration_pin=False):
    result = [row["name"], module, True]
    if with_evidence:
        result.append(expectation(row, role, declaration_pin=declaration_pin))
    return result


def constant_graph(row):
    return [0, [["const", row["name"], []]]]


def empty_graph():
    return [0, [["bvar", 0]]]


def projection_graph(row, index):
    return [1, [["bvar", 0], ["proj", row["name"], index, 0]]]


def part(role, graph, bindings):
    return {"role": role, "graph": graph, "bindings": bindings}


class DependencyResolution(unittest.TestCase):
    def setUp(self):
        self.before = environment([])
        self.pin = self.before["digest"]
        self.a = declaration("A", 0, self.pin)
        self.b = declaration("B", 1, self.pin)
        self.rows = [self.a, self.b]

    def resolve(self, parts, current=None, rows=None, before=None, roles=("proof",)):
        return resolve_support(parts, current or self.b, rows or self.rows,
                               before or self.before, expected_roles=roles)

    def test_earlier_sibling_and_precommand_binding(self):
        result = self.resolve([part("proof", constant_graph(self.a), [binding(self.a)])])
        self.assertEqual(result["local"]["proof"], {("A",): "unit-A"})
        self.assertFalse(result["holds"]["proof"])

        old = declaration("Old", 0, digest("old-before"), command="old", nonce="old")
        before = environment([old])
        current = declaration("Current", 0, before["digest"])
        result = self.resolve([part("proof", constant_graph(old), [binding(old)])],
                              current=current, rows=[current], before=before)
        self.assertEqual(result["local"]["proof"], {("Old",): "unit-Oldold"})

    def test_forward_self_and_circular_references_hold(self):
        forward = self.resolve([part("proof", constant_graph(self.b), [binding(self.b)])],
                               current=self.a)
        self.assertEqual(forward["holds"]["proof"], {("B",): "forward_reference"})
        self.assertFalse(forward["local"]["proof"])

        self_reference = self.resolve([part("proof", constant_graph(self.b), [binding(self.b)])])
        self.assertEqual(self_reference["holds"]["proof"], {("B",): "self_reference"})

        reverse = self.resolve([part("proof", constant_graph(self.a), [binding(self.a)])])
        self.assertEqual(reverse["local"]["proof"], {("A",): "unit-A"})
        self.assertEqual(forward["holds"]["proof"], {("B",): "forward_reference"})

    def test_stale_and_ambiguous_local_names_hold(self):
        old = declaration("A", 0, digest("old-before"), command="old", nonce="old")
        before = environment([old])
        new = declaration("A", 0, before["digest"], nonce="new")
        current = declaration("B", 1, before["digest"])
        result = self.resolve([part("proof", constant_graph(old), [binding(old)])],
                              current=current, rows=[new, current], before=before)
        self.assertEqual(result["holds"]["proof"], {("A",): "ambiguous_local_name"})

        forward = declaration("A", 2, before["digest"], nonce="forward")
        result = self.resolve([part("proof", constant_graph(old), [binding(old)])],
                              current=current, rows=[forward, current], before=before)
        self.assertEqual(result["holds"]["proof"], {("A",): "forward_reference"})

        first = declaration("A", 0, self.pin, nonce="first")
        second = declaration("A", 1, self.pin, nonce="second")
        current = declaration("B", 2, self.pin)
        result = self.resolve([part("proof", constant_graph(first), [binding(first)])],
                              current=current, rows=[first, second, current])
        self.assertEqual(result["holds"]["proof"], {("A",): "ambiguous_local_name"})

    def test_missing_and_mismatched_evidence(self):
        missing = self.resolve([part("proof", constant_graph(self.a),
                                     [binding(self.a, with_evidence=False)])])
        self.assertEqual(missing["holds"]["proof"], {("A",): "missing_evidence"})

        wrong = deepcopy(expectation(self.a))
        wrong["identity"] = digest("wrong")
        mismatch = self.resolve([
            part("proof", constant_graph(self.a),
                 [[self.a["name"], None, True, wrong]])
        ])
        self.assertEqual(mismatch["holds"]["proof"],
                         {("A",): "identity_or_evidence_mismatch"})

        wrong_declaration = expectation(self.a, declaration_pin=True)
        wrong_declaration["declaration"] = digest("wrong-declaration")
        mismatch = self.resolve([
            part("proof", constant_graph(self.a),
                 [[self.a["name"], None, True, wrong_declaration]])
        ])
        self.assertEqual(mismatch["holds"]["proof"],
                         {("A",): "declaration_identity_mismatch"})

        no_proof = declaration("A", 0, self.pin, role_names=("type",))
        current = declaration("B", 1, self.pin)
        missing_role = self.resolve([part("proof", constant_graph(no_proof),
                                         [binding(no_proof, "type")])],
                                    current=current, rows=[no_proof, current])
        self.assertEqual(missing_role["holds"]["proof"], {("A",): "missing_role_evidence"})

        unchecked = declaration("A", 0, self.pin, kernel_checked=False)
        with self.assertRaisesRegex(ValueError, "kernel acceptance evidence"):
            self.resolve([part("proof", constant_graph(unchecked), [binding(unchecked)])],
                         rows=[unchecked, self.b])
        with self.assertRaisesRegex(ValueError, "current acceptance evidence"):
            self.resolve([part("proof", constant_graph(self.a), [binding(self.a)])],
                         rows=[self.a])

    def test_projection_structure_and_field_index(self):
        structure = declaration("S", 0, self.pin, kind="structure")
        structure["projection"] = {"structure": structure["name"], "fields": 2}
        current = declaration("B", 1, self.pin)
        rows = [structure, current]
        valid = self.resolve([part("proof", projection_graph(structure, 1),
                                   [binding(structure)])], current=current, rows=rows)
        self.assertEqual(valid["projections"]["proof"], {(('S',), 1)})
        self.assertFalse(valid["projection_holds"]["proof"])

        invalid = self.resolve([part("proof", projection_graph(structure, 2),
                                     [binding(structure)])], current=current, rows=rows)
        self.assertEqual(invalid["projection_holds"]["proof"],
                         {(('S',), 2): "invalid_projection_index"})

        wrong_structure = deepcopy(structure)
        wrong_structure["projection"]["structure"] = name("Other")
        invalid = self.resolve([part("proof", projection_graph(structure, 0),
                                     [binding(structure)])],
                               current=current, rows=[wrong_structure, current])
        self.assertEqual(invalid["projection_holds"]["proof"],
                         {(('S',), 0): "invalid_projection_structure"})

        missing = self.resolve([part("proof", projection_graph(structure, 0), [])],
                               current=current, rows=rows)
        self.assertEqual(missing["projection_holds"]["proof"],
                         {(('S',), 0): "missing_projection_evidence"})

    def test_imported_projection_uses_the_pinned_environment(self):
        old = declaration("S", 0, digest("old-before"), command="old", module="Public")
        old["projection"] = {"structure": old["name"], "fields": 1}
        before = environment([old])
        current = declaration("B", 0, before["digest"])
        imported = [old["name"], "Public", True, expectation(old)]
        valid = self.resolve([part("proof", projection_graph(old, 0), [imported])],
                             current=current, rows=[current], before=before)
        self.assertEqual(valid["projections"]["proof"], {(('S',), 0)})
        invalid = self.resolve([part("proof", projection_graph(old, 1), [imported])],
                               current=current, rows=[current], before=before)
        self.assertEqual(invalid["projection_holds"]["proof"],
                         {(('S',), 1): "invalid_projection_index"})

    def test_cross_role_evidence_never_masks_a_projection_hold(self):
        structure = declaration("S", 0, self.pin, kind="structure")
        structure["projection"] = {"structure": structure["name"], "fields": 1}
        current = declaration("B", 1, self.pin)
        rows = [structure, current]
        parts = [part("type", constant_graph(structure), [binding(structure, "type")]),
                 part("proof", projection_graph(structure, 0), [])]
        result = self.resolve(parts, current=current, rows=rows, roles=("type", "proof"))
        self.assertEqual(result["local"]["type"], {("S",): "unit-S"})
        self.assertEqual(result["projection_holds"]["proof"],
                         {(('S',), 0): "missing_projection_evidence"})

    def test_inductive_block_is_one_kernel_checked_unit(self):
        type_row = declaration("Box", 0, self.pin, unit="block", kind="inductive")
        recursor = declaration("Box.rec", 0, self.pin, unit="block", kind="recursor")
        constructor = declaration("Box.mk", 0, self.pin, unit="block", kind="constructor")
        block = {"kind": "inductive", "identity": digest("box-block"),
                 "evidence": digest("box-kernel"),
                 "members": [type_row["name"], recursor["name"], constructor["name"]]}
        for row in (type_row, recursor, constructor):
            row["block"] = deepcopy(block)
        rows = [type_row, recursor, constructor]
        result = self.resolve([part("proof", constant_graph(constructor),
                                   [binding(constructor)])], current=recursor, rows=rows)
        self.assertEqual(result["local"]["proof"], {("Box.mk",): "block"})
        self.assertFalse(result["holds"]["proof"])

        current = declaration("After", 1, self.pin)
        result = self.resolve([part("proof", constant_graph(constructor),
                                   [binding(constructor)])],
                              current=current, rows=rows + [current])
        self.assertEqual(result["local"]["proof"], {("Box.mk",): "block"})

        with self.assertRaisesRegex(ValueError, "incomplete kernel block"):
            self.resolve([part("proof", constant_graph(constructor),
                               [binding(constructor)])],
                         current=recursor, rows=[type_row, recursor])

    def test_role_inventory_and_empty_parts(self):
        empty = self.resolve([], roles=())
        self.assertEqual(empty["local"], {})
        with self.assertRaisesRegex(ValueError, "role coverage"):
            self.resolve([])
        with self.assertRaisesRegex(ValueError, "repeated role"):
            self.resolve([part("proof", empty_graph(), []),
                          part("proof", empty_graph(), [])])
        with self.assertRaisesRegex(ValueError, "role coverage"):
            self.resolve([part("proof", empty_graph(), [])], roles=("type", "proof"))

    def test_acceptance_order_collision_and_stale_snapshot(self):
        collision = declaration("A", 1, self.pin, unit="other")
        with self.assertRaisesRegex(ValueError, "acceptance order collision"):
            self.resolve([part("proof", constant_graph(self.a), [binding(self.a)])],
                         rows=[self.a, collision, self.b])
        changed = environment([self.a])
        with self.assertRaisesRegex(ValueError, "pre-command digest"):
            self.resolve([part("proof", constant_graph(self.a), [binding(self.a)])],
                         before=changed)


if __name__ == "__main__":
    unittest.main()
