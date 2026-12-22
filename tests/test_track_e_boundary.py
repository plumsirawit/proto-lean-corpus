import json

import pytest

from lean_corpus.track_e import boundary as b

# Offsets returned by Boundary.lean under 4.37.0-rc2, measured in UTF-8 bytes.
RAW = """def ignored : Nat := 0
set_option pp.all true in
theorem first (α : Type) (x : α) : (let y := x; y = x) := by rfl
theorem second : True := by
  have h : True := True.intro
  exact h
theorem eqn : ∀ _ : Nat, True
  | _ => by have := True.intro; exact this""".encode()
SPANS = [[49, 106, 108, 109, 115], [116, 138, 140, 141, 183], [184, 258]]


def observed(spans=SPANS):
    return b.parse(RAW, "BOUNDARIES " + json.dumps(spans) + "\n")


def candidate(start, stop, after):
    text = RAW[start:stop].decode()
    return dict(
        offsets=[start, stop],
        source_bytes=stop - start,
        declaration=b.sha(text),
        key=b.sha(text),
        name=text.split()[1],
        body=b.sha(RAW[after:stop].decode()),
        body_bytes=stop - after,
    )


def test_nested_assignments_and_utf8():
    for start, assign, after, term, stop in SPANS[:2]:
        row = candidate(start, stop, after)
        out = b.reconcile(RAW, row, observed())
        assert out["statement"] == [start, assign]
        assert out["assignment"] == [assign, after]
        assert out["proof"] == [after, stop]
        assert out["term"] == [term, stop] and not out["uses"]
        with pytest.raises(ValueError, match="body mismatch"):
            b.reconcile(
                RAW, candidate(start, stop, 95 if start == 49 else 162), observed()
            )


def test_lemma_outer_assignment():
    raw = "private lemma fixture (α : Type) (x : α) : (let y := x; y = x) := by rfl".encode()
    start = raw.index(b"lemma")
    assign = raw.rindex(b":=")
    term = raw.index(b"by rfl")
    stop = len(raw)
    output = "BOUNDARIES " + json.dumps([[start, assign, assign + 2, term, stop]]) + "\n"
    [proposal] = b.outer_proposals(raw, "Fixture", output)
    row = dict(proposal, offsets=[start, stop], key=proposal["declaration"])
    receipt = b.reconcile(raw, row, b.parse(raw, output))
    assert proposal["name"] == "fixture"
    assert receipt["statement"] == [start, assign]
    assert receipt["proof"] == [assign + 2, stop]


def test_local_assignment_in_equation_is_not_a_proof_boundary():
    with pytest.raises(ValueError, match="equation"):
        b.reconcile(RAW, candidate(184, 258, 235), observed())


@pytest.mark.parametrize(
    "bad",
    [
        [49, 93, 108, 109, 115],
        [49, 106, 108, 109, 259],
        [True, 106, 108, 109, 115],
        [49, 106, 108, 109],
        [184, 300],
    ],
)
def test_corrupt_report_rejected(bad):
    with pytest.raises(ValueError):
        observed([bad])


def test_unexpected_output_or_overlap():
    with pytest.raises(ValueError):
        observed(SPANS + SPANS)
    with pytest.raises(ValueError):
        b.parse(RAW, "diagnostic\nBOUNDARIES []\n")
    with pytest.raises(ValueError):
        b.cold.run(None, "", boundaries=True, structural=True)
