"""Reproducible build of the producer-owned structural probe only.

Use an empty private destination. No upstream scripts, write access to source
trees, home directory, credentials or network in the compiler namespace.
"""

from pathlib import Path
import subprocess

from ..common import file_hash, read_json, write_json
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
    binary = _compile(tools, dest)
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


def _compile(tools: Path, dest: Path):
    """Isolate the build of an exclusively producer-owned driver."""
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
    return dest / "Inspect"


def module_driver():
    """Compiled experiment with the original, explicitly supplied module name."""
    source = Path(__file__).with_name("Inspect.lean")
    require(file_hash(source) == DRIVER, "inspector source drift")
    text = source.read_text()
    main = "unsafe def main : IO Unit := do\n"
    split = '  let name :: lines := text.splitOn "\\n" | throw (IO.userError "invalid request")\n'
    module = "(mainModule := `Task)"
    require(all(text.count(marker) == 1 for marker in (main, split, module)), "inspector template drift")
    return (
        text.replace(main, main + '  Lean.initSearchPath "/lean"\n')
        .replace(split, '  let moduleName :: name :: lines := text.splitOn "\\n" | throw (IO.userError "invalid request")\n'
                        '  let mainModule := (moduleName.splitOn ".").foldl Name.str Name.anonymous\n')
        .replace(module, "(mainModule := mainModule)")
    )


def build_module_pair(tools: Path, dest: Path, lean_sha256: str, guard=None):
    """Build twice independently and bind a reproducible experimental binary."""
    require(file_hash(tools / "bin/lean") == lean_sha256, "compiler drift")
    dest.mkdir(mode=0o700, exist_ok=False)
    binaries = []
    for variant in ("first", "second"):
        if guard is not None:
            guard()
        folder = dest / variant
        folder.mkdir(mode=0o700)
        (folder / "Inspect.lean").write_text(module_driver())
        binaries.append(_compile(tools, folder))
    if guard is not None:
        guard()
    sha = file_hash(binaries[0])
    require(sha == file_hash(binaries[1]), "native module build disagreement")
    write_json(dest / "build.json", dict(
        schema="track-e/native-module-experiment-1", lean_sha256=lean_sha256,
        driver=DRIVER, main=file_hash(dest / "first/Inspect.lean"),
        binary=sha, implementation=file_hash(Path(__file__)), uses=[],
    ))
    return binaries[0]


def validate_module_binary(tools: Path, binary: Path):
    """Admit only the exact twin-built local experimental artifact to the sandbox."""
    from .fixture import sha

    base = binary.parent.parent
    receipt = read_json(base / "build.json")
    expected = dict(
        schema="track-e/native-module-experiment-1", lean_sha256=file_hash(tools / "bin/lean"),
        driver=DRIVER, main=sha(module_driver()), binary=file_hash(binary),
        implementation=file_hash(Path(__file__)), uses=[],
    )
    require(
        binary == base / "first/Inspect" and not binary.is_symlink()
        and receipt == expected and file_hash(base / "second/Inspect") == expected["binary"]
        and all(file_hash(base / part / "Inspect.lean") == expected["main"] for part in ("first", "second")),
        "native module inspector drift",
    )
