import json
import pytest
from lean_corpus.track_e import cold, internal, native
from lean_corpus.common import file_hash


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
        assert kwargs == {
            "structural": True,
            "compact_stack": True,
            "native_binary": None,
        }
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


def test_native_pin_fails_before_execution(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected subprocess")

    monkeypatch.setattr(cold.subprocess, "run", forbidden)
    (tmp_path / "bin").mkdir()
    lean = tmp_path / "bin/lean"
    lean.write_bytes(b"fake")
    binary = tmp_path / "Inspect"
    binary.write_bytes(b"invalid")
    with pytest.raises(ValueError, match="native inspector drift"):
        internal.inspect(tmp_path, "test", "a", native_binary=binary)
    monkeypatch.setitem(native.PINS, "lean_sha256", file_hash(lean))
    with pytest.raises(ValueError, match="native inspector drift"):
        internal.inspect(tmp_path, "test", "a", native_binary=binary)
    monkeypatch.setattr(native, "BINARY", file_hash(binary))
    link = tmp_path / "link"
    link.symlink_to(binary)
    with pytest.raises(ValueError, match="native inspector drift"):
        internal.inspect(tmp_path, "test", "a", native_binary=link)
    with pytest.raises(ValueError, match="native inspector drift"):
        cold.run(tmp_path, "test", native_binary=binary)
    with pytest.raises(ValueError, match="native inspector drift"):
        cold.run(
            tmp_path, "test", native_binary=binary, structural=True, compact_stack=True
        )
