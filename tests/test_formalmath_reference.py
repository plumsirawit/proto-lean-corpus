import copy
from hashlib import sha256
import unittest

from lean_corpus.track_e import formalmath_reference as ref
from lean_corpus.track_e.formalmath_admission import digest, frame


def sha(data):
    return sha256(data).hexdigest()


def noop():
    pass


def fixture():
    surface = {p+"_"+k: 1 for p in ("math", "mini", "putnam")
               for k in ("files", "signatures", "diagnostic_files", "unresolved_files")}
    return dict(schema="zahedi-aggregate-identity-v1", surface_counts=surface,
                receipt=dict(schema="answer-free-index/2", manual_pairs=0,
                             student=False, scoring=False,
                             counts=dict(surface, absent_modules=0, loaded_modules=1, typed=3),
                             pins={k: "a"*40 for k in ("math", "mini", "putnam")},
                             files={k: digest(k) for k in ("modules", "positive", "surface", "types")}),
                benchmark_type_rows={k: dict(rows=2, distinct_names=1,
                                             sorted_names_sha256=digest(k),
                                             sorted_row_digests_sha256=digest([k]))
                                     for k in ("mini_native", "putnam_native",
                                               "mini_common", "putnam_common")})


class Reference(unittest.TestCase):
    def test_summary_is_not_a_type(self):
        rows = [["a", [0, ["sort", "zero"]]], ["a", [1, ["sort", "zero"]]]]
        def parse(items):
            return ref.split_type_stream(map(frame, items), expected_modules=1, guard=noop)
        self.assertEqual(parse(rows + [[2, 1, 1]]), rows)
        for invalid in (rows, rows + [[1, 1, 1]], rows + [[2, 0, 1]], rows + [[2, 1, 1]]*2,
                        rows + [[2, 1, 1], rows[0]], [[False, 1, 1]], [["a", [1, []]]]):
            with self.assertRaises(ValueError):
                parse(invalid)

    def test_records_and_names_are_different_counts(self):
        self.assertEqual(ref.type_counts(fixture(), audited_rows=8), 8)
        with self.assertRaisesRegex(ValueError, "type audit coverage"):
            ref.type_counts(fixture(), audited_rows=4)

    def test_compare_different_keys(self):
        a = fixture()
        b = copy.deepcopy(a)
        def compare(audited=8):
            ref.compare_aggregates(a, b, expected_pin=digest(a), local_pin=digest(b),
                                   audited_rows=audited, guard=noop)
        for name in ("surface", "types"):
            b["receipt"]["files"][name] = digest("local")
        compare()
        with self.assertRaisesRegex(ValueError, "type audit coverage"):
            compare(4)
        for name in ("modules", "positive"):
            b["receipt"]["files"][name] = digest("changed")
            with self.assertRaisesRegex(ValueError, "reference drift"):
                compare()
            b["receipt"]["files"][name] = digest(name)
        b["benchmark_type_rows"]["mini_native"]["sorted_row_digests_sha256"] = digest(9)
        with self.assertRaisesRegex(ValueError, "reference drift"):
            compare()

    def test_independent_lock(self):
        tool = b"leanprover/lean4:v4.0\n"
        lib = dict(type="git", name="example", rev="a"*40)
        def check(entries):
            data = frame(dict(packages=entries))
            lock = dict(head="b"*40, lean_toolchain_sha256=sha(tool), lake_manifest_sha256=sha(data))
            return ref.check_environment(lock, revision="b"*40, toolchain=tool,
                                         manifest=data, version="4.0")
        self.assertEqual(check([lib]), 1)
        for items in ([], [lib, lib], [dict(lib, rev="main")]):
            with self.assertRaises(ValueError):
                check(items)

    def test_supplement_link(self):
        old = dict(schema="zahedi-screen-handoff-v1", authority="zahedi",
                   scope="custody-handoff-procedure-only", batch="old", issued_unix=5,
                   returns_bound=["one"])
        entry = dict(path="fixture", bytes=1, sha256=sha(b"x"))
        index = frame(dict(schema="zahedi-screen-handoff-inventory-v1", batch="new",
                           supplements="old", issued_unix=6, files=[entry]))
        def check(**changes):
            m = dict(old, batch="new", supplements="old", issued_unix=6, responds_to="request",
                     inventory_sha256=sha(index), inventory_bytes=len(index), file_count=1)
            m.update(changes)
            ref.supplement({"manifest.json": frame(m), "inventory.json": index, "fixture": b"x"},
                           expected={"fixture"}, manifest_pin=sha(frame(m)),
                           predecessor=frame(old), predecessor_pin=sha(frame(old)),
                           request="request", batch="new", guard=noop)
        check()
        for changes in (dict(supplements="other"), dict(returns_bound=["two"]), dict(issued_unix=4)):
            with self.assertRaises(ValueError):
                check(**changes)
