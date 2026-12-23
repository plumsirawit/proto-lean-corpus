"""Synthetic and static controls only. No Lean invocation or training grants."""

from hashlib import sha256
import json
import unittest

from lean_corpus.track_e.formalmath_reduction import (
    Occurrence, Step, audit_reports, check_chain, compare_occurrences,
    diagnostic_counts, literal_id,
)


def observation(d, g, t, color="GREEN"):
    return Occurrence(d, g, t, literal_id(g, t), color)


class DiagnosticTest(unittest.TestCase):
    def test_literal(self):
        goal = "⊢ True → True"
        self.assertEqual(literal_id(goal, "intro h")[:12], "231c3b56c586")
        self.assertNotEqual(literal_id(goal, "intro h"), literal_id(goal, "intro h "))
        self.assertNotEqual(literal_id("é", "t"), literal_id("e\u0301", "t"))

    def test_connected_closure(self):
        # y links to z via a second occurrence of b. The hold reaches x via a.
        rows = [observation("x", "a", "u"), observation("y", "a", "v"),
                observation("y", "b", "w"), observation("z", "b", "w", "YELLOW"),
                observation("other", "c" * 1201, " t ")]
        counts = diagnostic_counts(rows)
        self.assertEqual(counts, diagnostic_counts(reversed(rows)))
        self.assertEqual([counts[k] for k in ("occurrences", "literal", "direct_holds",
                         "extra_hold", "distinct", "components", "truncated", "labels")],
                         [5, 4, 1, 2, 1, 1, 1, 2])

    def test_bad_bindings(self):
        row = observation("d", "g", "t")
        for invalid in ([], [Occurrence("d", "g", "t", "wrong", "GREEN")],
                        [row, observation("d", "g", "t ")],
                        [row, observation("d", "h", "x", "RED")],
                        [observation("d", "g", "t", "unknown")]):
            with self.assertRaises(ValueError):
                diagnostic_counts(invalid)

    def test_occurrence_comparison(self):
        row = dict(occurrence="a", goal="g", tactic="t", uid=literal_id("g", "t"),
                   declaration="d", source="s", family=None, outcome="hold",
                   reasons=["branch"], evidence={"source": "fixture"}, split=None)
        other = dict(row, occurrence="b")
        self.assertEqual(compare_occurrences([row, other], [other, row])["changed"], 0)
        result = compare_occurrences([row, other], [dict(row, split="train", reasons=[]),
                                                     dict(other, occurrence="c")])
        self.assertEqual((result["missing"], result["extra"], result["changed"]), (1, 1, 1))
        self.assertEqual(result["fields"]["split"], 1)
        self.assertEqual(result["fields"]["reasons"], 1)
        for bad in ([row, row], [dict(row, goal="altered")], [dict(row, evidence={})],
                    [{k: v for k, v in row.items() if k != "split"}], []):
            with self.assertRaises(ValueError):
                compare_occurrences([row], bad)


class ReferenceControls(unittest.TestCase):
    def test_reference_blocks(self):
        # Zahedi chain_batch.controls at 29650272. The observations are
        # constructed for this test, not extracted from a live Lean process.
        src = "example : True → True := by\n  intro h\n  exact h\nexample : True := by trivial\n"
        a, b, c = (src.encode().index(k) for k in (b"intro", b"exact", b"trivial"))
        g, h, t = "⊢ True → True", "h : True\n⊢ True", "⊢ True"
        first, second, third = (g, (a, a+7)), (h, (b, b+7)), (t, (c, c+7))
        observations = {first[1]: [Step((1,), (2,), g, h)],
                        second[1]: [Step((2,), (), h, "")],
                        third[1]: [Step((3,), (), t, "")]}
        queries = [[first, second], [first], [second, first],
                   [first, ("⊢ False", second[1])], [third]]
        self.assertEqual([check_chain(src, q, observations) for q in queries],
                         ["replay_pending", "recorded_open", "continuation",
                          "trace", "replay_pending"])
        observations[second[1]] = [Step((4,), (), h, "")]
        self.assertEqual(check_chain(src, queries[0], observations), "continuation")
        observations[first[1]] *= 2
        self.assertEqual(check_chain(src, queries[0], observations), "node")

    def test_failed_alternatives(self):
        # Reference control_sample.controls. A discarded local match and a
        # discarded error both stay excluded even when the outer tactic closes.
        rows = []
        for inner, outcome in [("exact 0", "error"), ("exact h", "match")]:
            outer = f"first | ({inner}; fail) | exact h"
            goal = "h : True\n⊢ True"
            for tactic, result in [(outer, "match"), (inner, outcome)]:
                rows.append(dict(occurrence=str(len(rows)), goal=goal, tactic=tactic,
                                 uid=literal_id(goal, tactic), declaration=outer,
                                 source="Sample.lean", family=None, split=None,
                                 evidence={"outer": outer}, outcome=result,
                                 reasons=["discarded_branch"] if tactic == inner else []))
        changed = [*rows[:-1], dict(rows[-1], reasons=[], split="train")]
        self.assertEqual(compare_occurrences(rows, changed)["changed"], 1)


class ReceiptTest(unittest.TestCase):
    def test_links(self):
        stages = ["union", "surface", "parents", "source", "rights", "group"]
        code = {k: k.encode() for k in stages}
        reports = {}

        def add(key, previous=None, **kw):
            d = dict(implementation=sha256(code[key]).hexdigest(),
                     grants=0, training=False, release=False, uses=[], **kw)
            if previous:
                d["parent"] = sha256(reports[previous]).hexdigest()
            reports[key] = json.dumps(d).encode()

        add("union", distinct_literal_pairs=1, excluded_ranges={"114": {"scheduled": 50}},
            counts=dict(modules=8693, matched_steps=2, matched_blocks=1,
                        within_group_repeats=1, cross_group_repeats=0))
        add("surface", "union", counts=dict(literal=1, distinct=1, goals=1, strip_repeats=0))
        counts = dict(steps=2, single=0, nonfinal=1, closing=1, declarations=1,
                      modules_with_matches=1, pairs=1, goals=1)
        add("parents", "union", counts=counts)
        add("source", "parents", counts=counts)
        add("rights", "source", occurrences={"GREEN": 2}, declarations={"GREEN": 1},
            files={"GREEN": 1}, distinct_pairs={"GREEN": 1})
        add("group", "rights", distinct=1, extra_hold=0, truncated=0)
        self.assertEqual(audit_reports(reports, code)["provisional"], 1)
        for bad in (dict(reports, source=reports["source"] + b" "),
                    dict(reports, group=reports["group"].replace(b'"grants": 0', b'"grants": 1')),
                    dict(reports, group=reports["group"].replace(b'"distinct": 1', b'"distinct": 2'))):
            with self.assertRaises(ValueError):
                audit_reports(bad, code)
        with self.assertRaises(ValueError):
            audit_reports(reports, dict(code, parents=b"edited"))


class PortableComparison(unittest.TestCase):
    def test_control_projection(self):
        from lean_corpus.track_e.formalmath_controls import (
            GOAL, SIMPLE, branch, compare, project,
        )

        def query(src, goal, tactic):
            start = src.encode().index(tactic.encode())
            return [goal, [start, start + len(tactic.encode())]]

        first = query(SIMPLE, "⊢ True → True", "intro h")
        second = query(SIMPLE, GOAL, "exact h")
        third = query(SIMPLE, "⊢ True", "trivial")
        blocks = [[first, second], [first], [second, first],
                  [first, ["⊢ False", second[1]]], [third]]
        inputs = [["batch", [SIMPLE, ["Sample.lean", blocks]]]]
        for inner in ("exact 0", "exact h"):
            src = branch(inner)
            whole = query(src, GOAL, src.split("by ")[1].strip())
            inputs.append(["container", [src, ["Sample.lean", [whole]]]])
            inputs.append(["inner", [src, ["Sample.lean", query(src, GOAL, inner)]]])
        doc, rows = project(inputs)
        self.assertEqual(len(rows), 12)
        self.assertEqual([r["result"] for r in doc["cases"]],
                         ["match", "recorded_open", "continuation", "trace", "match",
                          "match", "error", "match", "match"])
        self.assertEqual([r["disposition"] for r in doc["cases"][5:]],
                         ["container_hold", "inner_hold"] * 2)
        self.assertTrue(all(r["split"] is None and r["grants"] == 0 for r in doc["cases"]))
        context = dict(occurrences=rows, grants=0, training=False, release=False,
                       assignment="diagnostic-only", goal_sep="\n")
        self.assertEqual(compare(doc, rows, doc, context)["changed"], 0)
        mutated = [dict(rows[0], family="wrong"), *rows[1:]]
        self.assertEqual(compare(doc, mutated, doc, context)["changed"], 1)
        self.assertFalse(compare(doc, rows, dict(doc, training=True), context)
                         ["same_ordered_outcomes"])
        with self.assertRaises(ValueError):
            compare(doc, rows + rows[:1], doc, context)
        with self.assertRaises(ValueError):
            project(inputs[:-1])
