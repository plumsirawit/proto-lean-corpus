import json
from pathlib import Path
from types import SimpleNamespace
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


def test_structural_main_module_keeps_isolated_driver(tmp_path, monkeypatch):
    module = "Mathlib.Algebra.Field.Basic"
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        assert "--unshare-net" in command and "--remount-ro" in command
        driver = Path(command[command.index("/Inspect.lean") - 1])
        assert "(mainModule := `" + module + ")" in driver.read_text()
        kwargs["stdout"].write(b"fixture\nRESOURCE 0.01 0.00 100\n")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(cold.subprocess, "run", run)
    output, _ = cold.run(tmp_path, "fixture", structural=True, semantic_module=module)
    assert output == "fixture\n" and len(calls) == 1
    for bad in ("Other.Module", module + "\n#eval"):
        with pytest.raises(ValueError, match="invalid structural main module"):
            cold.run(tmp_path, "fixture", structural=True, semantic_module=bad)
    with pytest.raises(ValueError, match="invalid structural main module"):
        cold.run(tmp_path, "fixture", semantic_module=module)
    assert len(calls) == 1


def test_experimental_native_module_pin_and_request(tmp_path, monkeypatch):
    tools = tmp_path / "tools"
    (tools / "bin").mkdir(parents=True)
    lean = tools / "bin/lean"
    lean.write_bytes(b"fixture compiler")

    def compile_fixture(toolchain, destination):
        assert toolchain == tools
        binary = destination / "Inspect"
        binary.write_bytes(b"fixture native driver")
        return binary

    monkeypatch.setattr(native, "_compile", compile_fixture)
    binary = native.build_module_pair(tools, tmp_path / "build", file_hash(lean))
    module = "Mathlib.Algebra.Field.Basic"

    def run(command, **kwargs):
        assert "--unshare-net" in command and "--remount-ro" in command
        assert command[-1] == "/Inspect"
        source = Path(command[command.index("/Task.lean") - 1])
        assert source.read_text() == module + "\nfixture"
        kwargs["stdout"].write(b"result\nRESOURCE 0.01 0.00 100\n")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(cold.subprocess, "run", run)
    output, _ = cold.run(tools, "fixture", structural=True, semantic_module=module,
                         experimental_module_native=binary)
    assert output == "result\n"
    with pytest.raises(ValueError, match="invalid experimental module inspector"):
        cold.run(tools, "fixture", structural=True, experimental_module_native=binary)
    (binary.parent.parent / "second/Inspect").write_bytes(b"mutated fixture")
    with pytest.raises(ValueError, match="native module inspector drift"):
        cold.run(tools, "fixture", structural=True, semantic_module=module,
                 experimental_module_native=binary)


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
