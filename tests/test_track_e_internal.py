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
            "legacy_module": None,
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


def test_legacy_driver_binds_tool_and_module(tmp_path, monkeypatch):
    from lean_corpus.track_e import legacy

    (tmp_path / "bin").mkdir()
    compiler = tmp_path / "bin/lean"
    compiler.write_text("demo")
    module = "Init.Data.List.Range"
    with pytest.raises(ValueError):
        legacy.driver(tmp_path, module)
    monkeypatch.setattr(legacy, "LEAN", file_hash(compiler))
    code = legacy.driver(tmp_path, module)
    assert "mainModule := `" + module in code
    assert "let (axioms, _) ← (collectAxioms key : CoreM _).toIO\n" in code
    assert '"Init/Data/List/Range.lean"' in code
    for bad in ("Init.Data../X", "Mathlib.X", "Init.Data.B\n#eval"):
        with pytest.raises(ValueError):
            legacy.driver(tmp_path, bad)
    with pytest.raises(ValueError):
        cold.run(tmp_path, "", legacy_module=module)


def test_import_closure_never_accepts_denied_foundations(monkeypatch):
    data = dict(
        qualified="N.demo",
        end=4,
        proof_refs=["covered"],
        type_refs=[],
        signature="t",
        universe_count=0,
        axioms=[],
    )

    def run(*args, **kwargs):
        assert kwargs["legacy_module"] == "Init.Data.Test"
        return "TRACK_E " + json.dumps(data) + "\n", {}

    monkeypatch.setattr(cold, "run", run)

    def check():
        return internal.inspect(None, "test", "demo", legacy_module="Init.Data.Test")

    with pytest.raises(ValueError, match="missing import audit"):
        check()
    data.update(interface_axioms=["covered"])
    assert check()["interface_axioms"] == ["covered"]
    data.update(axioms=["unsupported"])
    with pytest.raises(ValueError, match="denied axiom"):
        check()
