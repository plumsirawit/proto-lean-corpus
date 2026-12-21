import pytest

from lean_corpus import lean, verify


def test_explicit_sandbox_and_cache_partition(monkeypatch):
    problem = dict(
        id="demo", formal_statement="theorem demo : True := trivial", target_name="demo"
    )
    monkeypatch.delenv("LEAN_CORPUS_SANDBOX", raising=False)
    assert lean.sandbox_command({})[0] == "unshare"
    original = verify.cache_key(problem, None, {})
    monkeypatch.setenv("LEAN_CORPUS_SANDBOX", "bwrap")
    assert verify.cache_key(problem, None, {}) != original
    monkeypatch.setenv("LEAN_CORPUS_SANDBOX", "local")
    with pytest.raises(lean.LeanFailure, match="unknown sandbox"):
        lean.sandbox_command({})


@pytest.mark.parametrize("worker", [False, True])
def test_bwrap_scope(monkeypatch, tmp_path, worker):
    monkeypatch.setenv("LEAN_CORPUS_SANDBOX", "bwrap")
    root = tmp_path / "tools"
    task = tmp_path / "input"
    command = [str(root / "bin/lean"), "-j1", "--run", str(lean.HELPER)]
    command += ["corpus-worker"] if worker else [str(task), "verify", "demo"]
    spec = dict(
        command=command,
        env={"LEAN_SYSROOT": str(root)},
        cwd=str(lean.HELPER.parent),
        worker=worker,
        write=str(tmp_path),
    )
    args = lean.sandbox_command(spec)
    assert args[0] == "/usr/bin/bwrap"
    for opt in (
        "--unshare-user",
        "--disable-userns",
        "--unshare-net",
        "--unshare-pid",
        "--die-with-parent",
        "--clearenv",
        "--remount-ro",
    ):
        assert opt in args
    assert not {"--bind", "--dev-bind", "--share-net"}.intersection(args)
    assert args[args.index("--remount-ro") + 1] == "/"
    assert (tmp_path / "entropy").stat().st_size == 65536
    assert ("/tmp/Task.lean" in args) is not worker
    assert ("corpus-worker" in args) == worker
    assert "/tmp/Task.lean" not in command
