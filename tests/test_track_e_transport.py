import json

import pytest

from lean_corpus.track_e import cold, transport


def test_bind_scope_and_position():
    rec = dict(
        module="P.Q",
        name="A.demo",
        pos=[2, 8, 2, 40],
        type="t",
        params=[],
        type_refs=[],
        proof_refs=["rfl"],
        axioms=[],
    )

    def evidence(**changes):
        line = "TE_SCOPE " + json.dumps({**rec, **changes})
        return transport.evidence(line, "P.Q", "demo", rec["pos"])

    assert transport.position("α\n𐐀x") == [2, 2]
    assert evidence()["qualified"] == "A.demo"
    for invalid in (
        dict(name="demodemo"),
        dict(pos=[1, 8, 1, 40]),
        dict(module="_stdin"),
        dict(axioms=["sorryAx"]),
    ):
        with pytest.raises(ValueError):
            evidence(**invalid)

    a = dict(module="P.Q", source="a", evidence=evidence())
    b = dict(
        module="P.Q", source="b", evidence={**evidence(), "qualified": "A.renamed"}
    )

    def compare():
        return transport.compare(a, b, "demo", "renamed")

    assert compare() == "matched"
    b["evidence"].update(proof_refs=["other"])
    assert compare() == "support_difference"
    b["evidence"].update(type_sha256="changed")
    assert compare() == "signature_difference"
    b["evidence"].update(qualified="B.renamed")
    with pytest.raises(ValueError):
        compare()


@pytest.mark.parametrize("bad", ["", "../a", "Test/Path", ".Test", "A..test", "--help"])
def test_invalid_project_module(bad):
    with pytest.raises(ValueError):
        cold.run(None, "", project_module=bad)
