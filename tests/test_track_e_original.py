import pytest

from lean_corpus.common import digest
from lean_corpus.track_e import original


def test_offer_requires_pinned_receipt_and_crosswalk(monkeypatch):
    batch = "e-screen-demo"
    record = dict(
        offer=dict(batch_id=batch, roles=dict(proof_supervision=5)),
        uses=[],
        subset="a" * 64,
        retained=3,
    )
    with pytest.raises(ValueError):
        original.scope(record, "b" * 64)
    monkeypatch.setitem(original._SCOPES, batch, (digest(record), "b" * 64, 5, 4, 0, 3))
    assert original.scope(record, "b" * 64) == dict(
        strict=5, types=4, context_only=0, uses=[]
    )
    with pytest.raises(ValueError):
        original.scope(record, "c" * 64)
    with pytest.raises(ValueError):
        original.scope(dict(record, subset="f" * 64), "b" * 64)


def test_source_only_is_exact_and_auditable():
    from lean_corpus.track_e import dense, fixture

    x = dict(
        example_id="x",
        family_id="family",
        environment_id="env",
        problem_id="problem",
        proof_id="proof",
        kind="proof",
        input_lean="theorem demo (P : Prop) : P → P :=",
        target_lean=" fun p => p",
    )
    rec = dict(example_id="x", handle="handle")
    a = dict(
        example_id="x",
        result="valid",
        teacher="none",
        receipt_sha256=digest(rec),
        context_sha256="c" * 64,
        original_sha256=fixture.sha(x["input_lean"] + x["target_lean"]),
    )
    (y,), (audit,), (receipt,) = dense.project([x], [a], [rec])
    assert y["kind"] == "source" and y["target_lean"] is None
    assert y["input_lean"] == x["input_lean"] + x["target_lean"]
    assert receipt["original"] == "x" and y["example_id"] != receipt["original"]
    assert (
        audit["permitted_use"] == "source_lm"
        and digest(receipt) == audit["receipt_sha256"]
    )
    with pytest.raises(ValueError):
        dense.project([dict(x, target_lean=" by sorry")], [a], [rec])
    with pytest.raises(ValueError):
        dense.project([x, x], [a], [rec])
