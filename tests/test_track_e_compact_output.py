from pathlib import Path
from types import SimpleNamespace

import pytest

from lean_corpus.common import file_hash
from lean_corpus.track_e import cold, combined, compact_output, native, native_compact


def test_compact_decoding_preserves_exact_record_bytes():
    encoded = 'PACKED TRACK_E {"signature":"α~a~b~c~d~0"}\n'
    expected = 'TRACK_E {"signature":"α' + " " * (256 + 64 + 16 + 4) + '~"}\n'
    assert compact_output.decode_output(encoded) == expected
    assert compact_output.decode_output(encoded + 'PACKED CANDIDATE {}\n') == expected + 'CANDIDATE {}\n'


def test_compact_decoding_rejects_invalid_and_overlarge_output():
    for malformed in ('PACKED TRACK_E ~x\n', 'PACKED TRACK_E ~\n',
                      'PACKED TRACK_E {}', 'TRACK_E {}\n', 'PACKED EXTRA {}\n'):
        with pytest.raises(ValueError):
            compact_output.decode_output(malformed)
    with pytest.raises(ValueError, match="expansion exceeds limit"):
        compact_output.decode_output('PACKED TRACK_E ~a\n', record_limit=40)
    with pytest.raises(ValueError, match="expansion exceeds limit"):
        compact_output.decode_output('PACKED TRACK_E ~c\n' * 2, total_limit=30)


def test_compact_driver_preserves_full_observer_emission_sites():
    source = combined.driver(include_boundaries=True)
    packed = compact_output.driver(source)
    assert packed.count('IO.println ("PACKED " ++ tePackOutput (') == 3
    assert packed.count('private def tePackOutput') == 1
    assert packed.count('Frontend.processCommand.run') == 1
    with pytest.raises(ValueError, match="template drift"):
        compact_output.driver('fixture')


def test_compact_checker_requires_trusted_structural_driver(tmp_path):
    with pytest.raises(ValueError, match="invalid compact output observer"):
        cold.run(tmp_path, 'fixture', compact_output=True)
    with pytest.raises(ValueError, match="invalid checker output limit"):
        cold.run(tmp_path, 'fixture', observation="batch", output_limit=cold.MAX_PACKED_OUTPUT_LIMIT)


def test_native_compact_twin_pin_and_bounded_wire(tmp_path, monkeypatch):
    tools = tmp_path / "tools"
    (tools / "bin").mkdir(parents=True)
    compiler = tools / "bin/lean"
    compiler.write_bytes(b"fixture compiler")

    def compile_fixture(toolchain, dest):
        assert toolchain == tools
        binary = dest / "Inspect"
        binary.write_bytes(b"fixture packed native driver")
        return binary

    monkeypatch.setattr(native, "_compile", compile_fixture)
    binary = native_compact.build_pair(tools, tmp_path / "build", file_hash(compiler))
    module = "Mathlib.Algebra.Field.Basic"

    def run(command, **kwargs):
        assert command[-1] == "/Inspect"
        assert "--fsize=16777216" in command and "--unshare-net" in command and "--remount-ro" in command
        source = Path(command[command.index("/Task.lean") - 1])
        assert source.read_text() == module + "\nfixture"
        kwargs["stdout"].write(b"PACKED TRACK_E ~c\nRESOURCE 0.01 0.00 100\n")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(cold.subprocess, "run", run)
    result, cost = cold.run(tools, "fixture", structural=True, semantic_module=module,
                            experimental_module_native=binary, compact_output=True,
                            output_limit=cold.MAX_PACKED_OUTPUT_LIMIT)
    assert result == "TRACK_E " + " " * 16 + "\n" and cost["output_encoding"] == "space-blocks-v1"
    with pytest.raises(ValueError, match="native module inspector drift"):
        cold.run(tools, "fixture", structural=True, semantic_module=module,
                 experimental_module_native=binary)
    (binary.parent.parent / "second/Inspect").write_bytes(b"changed")
    with pytest.raises(ValueError, match="native compact inspector drift"):
        cold.run(tools, "fixture", structural=True, semantic_module=module,
                 experimental_module_native=binary, compact_output=True)
