import json
import re

import pytest

from lean_corpus.track_e import definitions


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
