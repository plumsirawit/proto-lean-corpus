"""One fresh Linux sandbox per Lean invocation. Only named compiler library mounts, never home."""

import os
from pathlib import Path
import subprocess
import tempfile
import time


class CheckFailure(RuntimeError):
    """An unsuccessful check has costs but never implies a training negative."""

    def __init__(self, status, output, cost):
        self.cost = cost
        self.status = status
        super().__init__(f"unresolved or failed check ({status}): {output[:500]}")


def run(
    toolchain: Path,
    source: str,
    libraries: tuple[Path, ...] = (),
    *,
    compact_stack: bool = False,
    structural: bool = False,
) -> tuple[str, dict]:
    # Give Lean fresh entropy without binding any host device into the namespace.
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as log:
        task = Path(directory) / "Task.lean"
        task.write_bytes(source.encode())
        bindings, paths = [], []
        for i, library in enumerate(libraries):
            mount = f"/lib{i}_lean"
            bindings.extend(["--ro-bind", str(library.resolve(strict=True)), mount])
            paths.append(mount)
        if structural:
            driver = Path(__file__).with_name("Inspect.lean").resolve(strict=True)
            bindings.extend(["--ro-bind", str(driver), "/Inspect.lean"])
        if paths:
            bindings.extend(["--setenv", "LEAN_PATH", ":".join(paths)])
        command = [
            "/usr/bin/prlimit",
            "--as=8589934592",
            "--cpu=60",
            "--fsize=16777216",
            "--core=0",
            "--nofile=128",
            "--",
            "/usr/bin/bwrap",
            "--unshare-user",
            "--unshare-pid",
            "--unshare-net",
            "--unshare-ipc",
            "--unshare-uts",
            "--disable-userns",
            "--die-with-parent",
            "--new-session",
            "--clearenv",
            "--setenv",
            "LANG",
            "C.UTF-8",
            "--ro-bind",
            "/usr/lib",
            "/usr/lib",
            "--symlink",
            "usr/lib",
            "/lib",
            "--ro-bind",
            "/usr/lib64",
            "/usr/lib64",
            "--symlink",
            "usr/lib64",
            "/lib64",
            "--ro-bind",
            "/usr/bin/time",
            "/timer",
            "--ro-bind",
            str(toolchain.resolve(strict=True)),
            "/lean",
            "--ro-bind",
            str(task),
            "/Task.lean",
            *bindings,
            "--proc",
            "/proc",
            "--size",
            "268435456",
            "--tmpfs",
            "/tmp",
            "--ro-bind-data",
            "0",
            "/dev/urandom",
            "--remount-ro",
            "/",
            "--",
            "/timer",
            "-f",
            "RESOURCE %U %S %M",
            "/lean/bin/lean",
            "-j1",
            # Bound worker stack reservations for large module prefixes.
            # The sandbox and process address-space limits are unchanged.
            *(["-s65536"] if compact_stack else []),
            *(["--run", "/Inspect.lean"] if structural else ["/Task.lean"]),
        ]
        start = time.monotonic()
        result = subprocess.run(
            command, env={}, input=os.urandom(65536), stdout=log, stderr=log, timeout=60
        )
        log.seek(0)
        output = log.read(1024**2).decode()
        text, marker, usage = output.rpartition("RESOURCE ")
        cost = dict(wall_s=time.monotonic() - start, cpu_s=None, peak_rss_kib=None)
        if not marker or log.read(1):
            raise CheckFailure(result.returncode, output, cost)
        user, system, rss = usage.split()
        cost.update(cpu_s=float(user) + float(system), peak_rss_kib=int(rss))
        if result.returncode:
            raise CheckFailure(result.returncode, text, cost)
        return text, cost
