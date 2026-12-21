import json

import pytest

from lean_corpus.track_e.structure import groups, parse, query


def test_immutable_probe():
    assert '["Foo.bar"]' in query("List.Count", ["Foo.bar"])
    for module, names in [
        ("List.Count", []),
        ("List.Count", ["A", "A"]),
        ("List.Count", ["A\n#eval 1"]),
        ("Other", ["A"]),
    ]:
        with pytest.raises(ValueError):
            query(module, names)


def test_bound_evidence():
    item = dict(
        name="Foo.bar",
        owner="Batteries.Data.List.Count",
        proof=["Foo.a"],
        refs=["Foo.b"],
        type="expr",
        aux=[],
        axioms=[],
    )

    def probe(**changes):
        return "AUDIT " + json.dumps({**item, **changes}) + "\n"

    def check(output):
        return parse(output, "List.Count", {"Foo.bar": {"axioms": []}})

    assert check(probe())[0]["proof"] == ["Foo.a"]
    for text in [
        probe(name="Foo.c"),
        probe(owner="Other"),
        probe(axioms=["sorryAx"]),
        probe(proof=["Foo.bar"]),
        probe(type="…"),
        "",
        probe() * 2,
        "warning\n" + probe(),
    ]:
        with pytest.raises(ValueError):
            check(text)


def test_groups_transitive_and_permutation_stable():
    # First and third share only 3/5 of their union, linked through second.
    items = [
        dict(key=k, normalized=t, refs=list(s))
        for k, t, s in [
            ("a", "A", "1234"),
            ("b", "B", "12345"),
            ("c", "C", "2345"),
            ("d", "D", "6789"),
            ("e", "C", "x"),
            ("f", "F", ""),
        ]
    ]
    assert groups(items) == groups(items[::-1]) == [["a", "b", "c", "e"], ["d"], ["f"]]


def test_prefix_index_matches_exhaustive_components():
    from itertools import combinations
    from random import Random

    rng = Random(2917)
    universe = [str(i) for i in range(37)]
    for trial in range(20):
        items = []
        for i in range(48):
            refs = rng.sample(universe, rng.randrange(25))
            if i and i % 3 == 0:
                refs = items[i - 1]["refs"] + [rng.choice(universe)]
            items.append(dict(key=i, normalized=rng.randrange(45), refs=refs))
        expected = [{i} for i in range(len(items))]
        for a, b in combinations(items, 2):
            x, y = set(a["refs"]), set(b["refs"])
            if a["normalized"] == b["normalized"] or 5 * len(x & y) >= 4 * len(x | y):
                merged = expected[a["key"]] | expected[b["key"]]
                for member in merged:
                    expected[member] = merged
        answer = sorted([list(t) for t in {tuple(sorted(v)) for v in expected}])
        assert groups(items) == answer
        rng.shuffle(items)
        assert groups(items) == answer


def test_prefix_boundary_including_empty():
    # At the threshold the shorter set can miss one prefix element of
    # the larger set. Empty supports coalesce without any posting.
    rows = [
        dict(key=i, normalized=i, refs=list(s))
        for i, s in enumerate(["abcd", "xabcd", "abcdy", "", "", "q"])
    ]
    assert groups(rows) == [[0, 1, 2], [3, 4], [5]]
