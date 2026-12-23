from types import SimpleNamespace

import pytest

from lean_corpus.track_e import cold


def test_truncated_multi_observer_preserves_resource_cost_and_explicit_cap(tmp_path, monkeypatch):
    payload = b"TRACK_E " + b"x" * cold.DEFAULT_OUTPUT_LIMIT + b"\nRESOURCE 1.25 0.75 12345\n"

    def fake_run(_command, *, stdout, **_kwargs):
        stdout.write(payload)
        stdout.flush()
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(cold.subprocess, "run", fake_run)
    with pytest.raises(cold.CheckFailure) as error:
        cold.run(tmp_path, "1:fixture\n", observation="batch")
    assert error.value.status == 0
    assert error.value.cost["output_truncated"]
    assert error.value.cost["output_bytes"] == len(payload)
    assert error.value.cost["cpu_s"] == 2.0
    assert error.value.cost["peak_rss_kib"] == 12345
    result, cost = cold.run(
        tmp_path, "1:fixture\n", observation="batch", output_limit=2 * cold.DEFAULT_OUTPUT_LIMIT
    )
    assert result.encode() == payload.partition(b"RESOURCE ")[0]
    assert cost["cpu_s"] == 2.0
    assert cost["output_bytes"] == len(payload)


def test_larger_output_limit_is_restricted_to_trusted_multi_observers(tmp_path):
    with pytest.raises(ValueError, match="checker output limit"):
        cold.run(tmp_path, "fixture", output_limit=2 * cold.DEFAULT_OUTPUT_LIMIT)
