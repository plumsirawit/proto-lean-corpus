"""Reproducible build of the producer-owned structural probe only.

Use an empty private destination. No upstream scripts, write access to source
trees, home directory, credentials or network in the compiler namespace.
"""

from pathlib import Path
import subprocess

from ..common import file_hash, write_json
from .fixture import PINS
from .logic import require

DRIVER = "c622149e8e846afe3650ed6d34ea24722b642c7eb3a55a22e94bb8a540fe5627"
MAIN = "0e2bf48237637250239d0eee69b5c8ddccef7587e559acd21b9da8d931bdf00e"
BINARY = "ce429d462635eb1593cc05eb19ffd58ac52e46e8ebfd03e2d0937d324bb5d2d3"


def build(tools: Path, dest: Path):
    source = Path(__file__).with_name("Inspect.lean")
    require(
        file_hash(source) == DRIVER
        and file_hash(tools / "bin/lean") == PINS["lean_sha256"],
        "pin drift",
    )
    dest.mkdir(mode=0o700, exist_ok=False)
    main = dest / "Inspect.lean"
    main.write_text(
        source.read_text().replace(
            "unsafe def main : IO Unit := do\n",
            'unsafe def main : IO Unit := do\n  Lean.initSearchPath "/lean"\n',
        )
    )
    require(file_hash(main) == MAIN, "expanded source drift")
    cmd = [
        "/usr/bin/prlimit",
        "--as=8589934592",
        "--cpu=120",
        "--fsize=536870912",
        "--core=0",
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
        "--setenv",
        "LEAN_NUM_THREADS",
        "1",
        "--setenv",
        "HOME",
        "/tmp",
        "--setenv",
        "PATH",
        "/lean/bin:/usr/bin:/bin",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib64",
        "/lib64",
        "--symlink",
        "usr/bin",
        "/bin",
        "--ro-bind",
        str(tools.resolve(strict=True)),
        "/lean",
        "--bind",
        str(dest.resolve(strict=True)),
        "/build",
        "--proc",
        "/proc",
        "--size",
        "268435456",
        "--tmpfs",
        "/tmp",
        "--dev",
        "/dev",
        "--chdir",
        "/build",
        "--remount-ro",
        "/",
        "--",
        "/usr/bin/time",
        "-f",
        "CPU %U %S %M",
        "/bin/sh",
        "-c",
        "/lean/bin/lean -j1 -s65536 -c Inspect.c Inspect.lean && /lean/bin/leanc -O2 -rdynamic -o Inspect Inspect.c",
    ]
    subprocess.run(cmd, env={}, timeout=120, check=True)
    binary = dest / "Inspect"
    require(
        file_hash(main) == MAIN and file_hash(binary) == BINARY, "native binary drift"
    )
    write_json(
        dest / "build.json",
        dict(
            toolchain=PINS,
            driver=DRIVER,
            main=MAIN,
            binary=BINARY,
            implementation=file_hash(Path(__file__)),
        ),
    )
    return binary
