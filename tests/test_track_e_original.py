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
