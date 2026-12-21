import json
import pytest
from lean_corpus.track_e import internal


def test_internal_binding(monkeypatch):
    data = dict(
        qualified="Test.a",
        end=2,
        proof_refs=[],
        type_refs=[],
        signature="repr",
        universe_count=0,
        axioms=[],
    )

    def run(*args, **kwargs):
        assert kwargs == {"structural": True, "compact_stack": True}
        return "TRACK_E " + json.dumps(data) + "\n", {}

    monkeypatch.setattr(internal.cold, "run", run)
    a = internal.inspect(None, "α", "a")
    with pytest.raises(ValueError):
        internal.inspect(None, "α", "b")
    with pytest.raises(ValueError):
        internal.inspect(None, "α ", "a")
    data.update(qualified="Test.b")
    assert internal.paired(a, internal.inspect(None, "β", "b"))
    data.update(universe_count=1)
    assert not internal.paired(a, internal.inspect(None, "β", "b"))
    data.update(axioms=["sorryAx"])
    with pytest.raises(ValueError):
        internal.inspect(None, "β", "b")
