import json
import re

import pytest

from lean_corpus.track_e import definitions
from lean_corpus.track_e.library import sha


def test_definition_spans_require_exact_bytes_and_formal_surface():
    raw = b'def fixture (x : Nat) := x\ndef text := "prose"\n'
    rows = []
    for start, end, name in [(0, 26, "fixture"), (27, len(raw) - 1, "text")]:
        a = raw.index(name.encode(), start)
        assignment = raw.index(b":=", a, end)
        def ranges(lo, hi):
            return [[lo + x.start(), lo + x.end()] for x in re.finditer(rb"\S+", raw[lo:hi])]
        rows.append(dict(
            start=start, stop=end, name_start=a, name_end=a + len(name), name=name,
            assignment=assignment, after_assignment=assignment + 2,
            signature_ranges=ranges(a + len(name), assignment),
            header_ranges=ranges(start, assignment), body_ranges=ranges(assignment + 2, end),
        ))
    output = "\n".join("DEFINITION " + json.dumps(row) for row in rows)
    result = list(definitions.spans(raw, output))
    assert len(result) == 1
    assert result[0]["name"] == "fixture"
    assert result[0]["signature_tokens"][:2] == ["def", "fixture"]
    assert result[0]["body_tokens"] == ["x"]
    with pytest.raises(ValueError):
        list(definitions.spans(raw, output.replace('"name_start": 4', '"name_start": 5')))


def test_definition_replay_keeps_original_module(monkeypatch):
    raw = b"def fixture : Nat := 1"
    row = dict(
        start=0, stop=len(raw), name_start=4, name_end=11, name="fixture",
        declaration=sha(raw.decode()), prefix=sha(""),
    )
    checked = []

    def run(tools, source, libraries, **options):
        checked.append(options["semantic_module"])
        name = "fixture" if len(checked) == 1 else "teDefinition_" + row["declaration"][:24]
        receipt = dict(
            qualified="Fixture." + name,
            type=[0, ["const", "Nat", []]], value=[0, ["n", 1]],
            type_refs=["Nat"], value_refs=[], dependencies=["Nat"], axioms=[],
        )
        return "DEFINITION " + json.dumps(receipt), {}

    monkeypatch.setattr(definitions.cold, "run", run)
    info = definitions.inspect(None, raw, row, semantic_module="Fixture.Scope")
    assert checked == ["Fixture.Scope", "Fixture.Scope"]
    assert info["semantic_module"] == "Fixture.Scope"


def test_definition_parser_ranges_are_canonicalized_without_hiding_overlaps():
    raw = b"def fixture : Nat := (1 + 2)"
    assignment = raw.index(b":=")
    after = assignment + 2
    header = [[0, 3], [4, 11], [12, 13], [14, 17]]
    body = [[21, 22], [22, 23], [24, 25], [26, 27], [27, 28]]
    row = dict(
        start=0, stop=len(raw), name_start=4, name_end=11, name="fixture",
        assignment=assignment, after_assignment=after, signature_ranges=header[2:],
        header_ranges=[header[2], *header, header[2]],
        body_ranges=[body[-1], *body, body[1]],
    )
    [span] = definitions.spans(raw, "DEFINITION " + json.dumps(row))
    assert span["header_ranges"] == header
    assert span["body_ranges"] == body
    assert span["signature_tokens"] == ["def", "fixture", ":", "Nat"]
    assert span["body_tokens"] == ["(", "1", "+", "2", ")"]
    row["body_ranges"].append([21, 23])
    assert list(definitions.spans(raw, "DEFINITION " + json.dumps(row))) == []
