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
