import pytest
import pyarrow as pa
import pyarrow.parquet as pq
from lean_corpus.common import file_hash, write_json
from lean_corpus.track_e import fixture as f

REV = "e" * 40


@pytest.mark.parametrize(
    "field,bad",
    [
        ("input_lean", "/- outer /- inner -/ text -/"),
        ("input_lean", "-- masked prompt"),
        ("input_lean", '"-- hidden"'),
        ("input_lean", "«free text»"),
        ("input_lean", "theorem fixture_swap (P Q : Prop) (h : P ∨ Q) : Q ∧ P := "),
        ("target_lean", "by sorry"),
        ("target_lean", "by exact fixture_swap"),
        ("target_lean", "by admit"),
        ("split", "dev"),
        ("source_id", "unapproved"),
        ("receipt_sha256", "a" * 64),
        ("example_id", "duplicate"),
        ("proof_id", "orphan"),
    ],
)
def test_closed_fixture_rejects_even_rehashed_changes(tmp_path, field, bad):
    f.stage(tmp_path, REV)
    path = tmp_path / (
        "examples.parquet" if field in f.EXAMPLE.split() else "audit.parquet"
    )
    table = pq.read_table(path)
    data = table.to_pylist()
    proof = next(
        i
        for i, r in enumerate(pq.read_table(tmp_path / "examples.parquet").to_pylist())
        if r["kind"] == "proof"
    )
    data[proof][field] = data[(proof + 1) % 3][field] if bad == "duplicate" else bad
    pq.write_table(pa.Table.from_pylist(data, schema=table.schema), path)
    write_json(tmp_path / "manifest.json", f.manifest(tmp_path, REV))
    with pytest.raises(ValueError, match="fixture mismatch"):
        f.validate(tmp_path, REV, file_hash(tmp_path / "manifest.json"))


def test_corruption_and_replay(tmp_path, monkeypatch):
    # Exercise publication only. Never use a test double for a verification claim.
    monkeypatch.setattr(f, "replay", lambda _: {})
    first = f.build(tmp_path, REV, None)
    assert first == f.build(tmp_path, REV, None)
    with pytest.raises(ValueError):
        f.build(tmp_path, "f" * 40, None)
    path = tmp_path / f.BATCH
    f.validate(path, REV, first["sha256"])
    with (path / "examples.parquet").open("ab") as out:
        out.write(b"x")
    with pytest.raises(ValueError, match="manifest or shard"):
        f.validate(path, REV, first["sha256"])
    with pytest.raises(ValueError, match="manifest or shard"):
        f.build(tmp_path, REV, None)


def test_bad_paths_and_receipt(tmp_path):
    f.stage(tmp_path, REV)
    m = f.manifest(tmp_path, REV)
    m["files"][0]["path"] = "../escape"
    write_json(tmp_path / "manifest.json", m)
    with pytest.raises(ValueError):
        f.validate(tmp_path, REV, file_hash(tmp_path / "manifest.json"))
    write_json(tmp_path / "evidence.json", [])
    write_json(tmp_path / "manifest.json", f.manifest(tmp_path, REV))
    with pytest.raises(ValueError, match="receipt"):
        f.validate(tmp_path, REV, file_hash(tmp_path / "manifest.json"))


def test_failed_probe_keeps_costs(tmp_path, monkeypatch):
    from lean_corpus.track_e import cold

    def failure(command, **kwargs):
        kwargs["stdout"].write(b"failure\nRESOURCE 0.10 0.20 1024\n")
        return cold.subprocess.CompletedProcess(command, 1)

    monkeypatch.setattr(cold.subprocess, "run", failure)
    with pytest.raises(cold.CheckFailure) as exc:
        cold.run(tmp_path, "test")
    assert exc.value.cost["cpu_s"] == pytest.approx(0.3)
    assert exc.value.cost["peak_rss_kib"] == 1024


def test_explicit_checker_address_space_keeps_isolation(tmp_path, monkeypatch):
    from lean_corpus.track_e import cold

    limit = 16 * 1024**3

    def run(command, **kwargs):
        assert f"--as={limit}" in command
        assert "--unshare-net" in command and "--remount-ro" in command
        kwargs["stdout"].write(b"RESOURCE 0.10 0.20 1024\n")
        return cold.subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(cold.subprocess, "run", run)
    _, cost = cold.run(tmp_path, "test", address_space_limit=limit)
    assert cost["address_space_limit"] == limit
    with pytest.raises(ValueError):
        cold.run(tmp_path, "test", address_space_limit=64 * 1024**3)
