"""Twin-built compact native inspector for source-module replay in shadow."""

from pathlib import Path

from ..common import file_hash, read_json, write_json
from . import compact_output, native
from .fixture import sha
from .logic import require


def driver():
    return compact_output.driver(native.module_driver())


def manifest(tools: Path, binary: Path):
    return dict(
        schema="track-e/native-module-compact-experiment-1",
        lean_sha256=file_hash(tools / "bin/lean"), driver=native.DRIVER,
        main=sha(driver()), binary=file_hash(binary),
        codec=file_hash(Path(compact_output.__file__)),
        native_builder=file_hash(Path(native.__file__)),
        implementation=file_hash(Path(__file__)), uses=[],
    )


def build_pair(tools: Path, dest: Path, lean_sha256: str, guard=None):
    require(file_hash(tools / "bin/lean") == lean_sha256, "compiler drift")
    dest.mkdir(mode=0o700, exist_ok=False)
    source = driver()
    for variant in ("first", "second"):
        if guard is not None:
            guard()
        folder = dest / variant
        folder.mkdir(mode=0o700)
        (folder / "Inspect.lean").write_text(source)
        native._compile(tools, folder)
    if guard is not None:
        guard()
    binary = dest / "first/Inspect"
    write_json(dest / "build.json", manifest(tools, binary))
    validate(tools, binary)
    return binary


def validate(tools: Path, binary: Path):
    base = binary.parent.parent
    receipt = read_json(base / "build.json")
    expected = manifest(tools, binary)
    require(
        binary == base / "first/Inspect" and not binary.is_symlink()
        and receipt == expected
        and file_hash(base / "second/Inspect") == expected["binary"]
        and all(file_hash(base / variant / "Inspect.lean") == expected["main"]
                for variant in ("first", "second")),
        "native compact inspector drift",
    )
