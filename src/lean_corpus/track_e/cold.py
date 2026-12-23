"""One fresh Linux sandbox per Lean invocation. Only named compiler library mounts, never home."""

import os
from pathlib import Path
import re
import subprocess
import tempfile
import time


DEFAULT_ADDRESS_SPACE = 8 * 1024**3
MAX_ADDRESS_SPACE = 32 * 1024**3
DEFAULT_OUTPUT_LIMIT = 1024**2
MAX_BATCH_OUTPUT_LIMIT = 8 * 1024**2
MAX_PACKED_OUTPUT_LIMIT = 12 * 1024**2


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
    boundaries: bool = False,
    observation: str | None = None,
    native_binary: Path | None = None,
    experimental_module_native: Path | None = None,
    project_module: str | None = None,
    stdin: bool = False,
    legacy_module: str | None = None,
    semantic_module: str | None = None,
    address_space_limit: int = DEFAULT_ADDRESS_SPACE,
    output_limit: int = DEFAULT_OUTPUT_LIMIT,
    compact_output: bool = False,
) -> tuple[str, dict]:
    if (
        type(address_space_limit) is not int
        or not DEFAULT_ADDRESS_SPACE <= address_space_limit <= MAX_ADDRESS_SPACE
    ):
        raise ValueError("invalid checker address-space limit")
    if (
        type(output_limit) is not int
        or not DEFAULT_OUTPUT_LIMIT <= output_limit <= (
            MAX_PACKED_OUTPUT_LIMIT if compact_output else MAX_BATCH_OUTPUT_LIMIT
        )
        or (
            output_limit != DEFAULT_OUTPUT_LIMIT
            and observation not in ("batch", "combined", "combined_full", "candidate")
            and not compact_output
        )
    ):
        raise ValueError("invalid checker output limit")
    if observation is not None:
        if (
            observation not in ("prefix", "candidate", "definitions", "batch", "combined", "combined_full")
            or structural
            or boundaries
            or legacy_module is not None
            or native_binary is not None
        ):
            raise ValueError("incompatible observation mode")
        structural = True
    if boundaries:
        if structural or legacy_module is not None or native_binary is not None:
            raise ValueError("incompatible boundary mode")
        structural = True
    if legacy_module is not None and (not structural or native_binary is not None):
        raise ValueError("legacy mode requires the interpreted inspector")
    if compact_output and (
        not structural or native_binary is not None
        or legacy_module is not None or project_module is not None
        or observation not in (None, "batch", "combined", "combined_full", "candidate")
    ):
        raise ValueError("invalid compact output observer")
    if project_module is not None:
        if (
            structural
            or native_binary is not None
            or not re.fullmatch(
                r"[a-zA-Z_][a-zA-Z_0-9]*(?:\.[a-zA-Z_][a-zA-Z_0-9]*)*", project_module
            )
        ):
            raise ValueError("invalid project module")
    elif stdin:
        raise ValueError("stdin requires a project comparison")
    if semantic_module is not None:
        from .bridge import COMPILED_MODULES

        if (
            not structural
            or native_binary is not None
            or legacy_module is not None
            or project_module is not None
            or semantic_module not in COMPILED_MODULES
            or not re.fullmatch(
                r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*",
                semantic_module,
            )
        ):
            raise ValueError("invalid structural main module")
    if experimental_module_native is not None:
        if (
            not structural or semantic_module is None or compact_stack
            or native_binary is not None or observation is not None
            or boundaries or legacy_module is not None or project_module is not None
        ):
            raise ValueError("invalid experimental module inspector")
        if compact_output:
            from .native_compact import validate

            validate(toolchain, experimental_module_native)
        else:
            from .native import validate_module_binary

            validate_module_binary(toolchain, experimental_module_native)
        source = semantic_module + "\n" + source
    # Give Lean fresh entropy without binding any host device into the namespace.
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as log:
        task = Path(directory) / "Task.lean"
        task.write_bytes(source.encode())
        target = "/Task.lean"
        entropy = os.urandom(65536)
        device = ["--ro-bind-data", "0", "/dev/urandom"]
        payload = entropy
        if project_module is not None:
            target = "/project/" + project_module.replace(".", "/") + ".lean"
            if stdin:
                # Keep the entropy input separate from the Lean input channel.
                random = Path(directory) / "entropy"
                random.write_bytes(entropy)
                device = ["--ro-bind", str(random), "/dev/urandom"]
                payload = source.encode()
        bindings, paths = [], []
        for i, library in enumerate(libraries):
            mount = f"/lib{i}_lean"
            bindings.extend(["--ro-bind", str(library.resolve(strict=True)), mount])
            paths.append(mount)
        if native_binary is not None:
            from .native import BINARY, DRIVER, PINS
            from ..common import file_hash

            if (
                not structural
                or compact_stack
                or file_hash(toolchain / "bin/lean") != PINS["lean_sha256"]
                or native_binary.is_symlink()
                or file_hash(native_binary) != BINARY
                or file_hash(Path(__file__).with_name("Inspect.lean")) != DRIVER
            ):
                raise ValueError("native inspector drift")
            bindings.extend(
                [
                    "--setenv",
                    "LEAN_SYSROOT",
                    "/lean",
                    "--setenv",
                    "LEAN_NUM_THREADS",
                    "1",
                    "--ro-bind",
                    str(native_binary.resolve(strict=True)),
                    "/Inspect",
                ]
            )
        elif experimental_module_native is not None:
            bindings.extend([
                "--setenv", "LEAN_SYSROOT", "/lean",
                "--setenv", "LEAN_NUM_THREADS", "1",
                "--ro-bind", str(experimental_module_native.resolve(strict=True)), "/Inspect",
            ])
        elif structural:
            driver = (
                Path(__file__)
                .with_name("Boundary.lean" if boundaries else "Inspect.lean")
                .resolve(strict=True)
            )
            if observation == "prefix":
                driver = Path(__file__).with_name("Prefix.lean").resolve(strict=True)
            if observation in ("candidate", "definitions"):
                base = Path(__file__).resolve().parent
                template = (
                    base / ("Candidate.lean" if observation == "candidate" else "Definitions.lean")
                ).read_text()
                encoder = (
                    (base / "Tagged.lean.inc")
                    .read_text()
                    .replace("private meta ", "private ")
                )
                driver = Path(directory) / "Inspect.lean"
                driver.write_text(template.replace("-- INSERT TAGGED ENCODER", encoder))
            if observation == "batch":
                base = Path(__file__).resolve().parent
                original = (base / "Inspect.lean").read_text()
                marker = "\nunsafe def main : IO Unit := do\n"
                if original.count(marker) != 1:
                    raise ValueError("structural collector mismatch")
                driver = Path(directory) / "BatchInspect.lean"
                driver.write_text(
                    original.split(marker, 1)[0] + "\n"
                    + (base / "BatchInspectMain.lean.inc").read_text()
                )
            if observation in ("combined", "combined_full"):
                from .combined import driver as combined_driver

                driver = Path(directory) / "CombinedInspect.lean"
                driver.write_text(combined_driver(include_boundaries=observation == "combined_full"))
            if legacy_module is not None:
                from .legacy import driver as expand

                driver = Path(directory) / "Inspect.lean"
                driver.write_text(expand(toolchain, legacy_module))
            if semantic_module is not None:
                # Keep the actual module identity for private declarations.
                # Only the trusted driver is generated, using the exact
                # allowlisted module name. The source mount and isolation
                # policy remain identical to the ordinary structural check.
                text = driver.read_text()
                marker = "(mainModule := `Task)"
                if text.count(marker) != 1:
                    raise ValueError("main module driver mismatch")
                driver = Path(directory) / "ModuleInspect.lean"
                driver.write_text(
                    text.replace(marker, f"(mainModule := `{semantic_module})", 1)
                )
            if compact_output:
                from .compact_output import driver as compact_driver

                text = driver.read_text()
                driver = Path(directory) / "CompactInspect.lean"
                driver.write_text(compact_driver(text))
            bindings.extend(["--ro-bind", str(driver), "/Inspect.lean"])
        if paths:
            bindings.extend(["--setenv", "LEAN_PATH", ":".join(paths)])
        command = [
            "/usr/bin/prlimit",
            f"--as={address_space_limit}",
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
            *(["--dir", "/project"] if stdin else ["--ro-bind", str(task), target]),
            *(["--chdir", "/project"] if project_module else []),
            *bindings,
            "--proc",
            "/proc",
            "--size",
            "268435456",
            "--tmpfs",
            "/tmp",
            *device,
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
            *(
                ["--run", "/Inspect.lean"]
                if structural
                else ["--stdin" if stdin else target]
            ),
        ]
        if native_binary is not None or experimental_module_native is not None:
            command = command[: command.index("/lean/bin/lean")] + ["/Inspect"]
        start = time.monotonic()
        result = subprocess.run(
            command, env={}, input=payload, stdout=log, stderr=log, timeout=60
        )
        output_size = os.fstat(log.fileno()).st_size
        log.seek(0)
        cost = dict(wall_s=time.monotonic() - start, cpu_s=None, peak_rss_kib=None)
        if address_space_limit != DEFAULT_ADDRESS_SPACE:
            cost["address_space_limit"] = address_space_limit
        if output_size > output_limit:
            # The process file-size and time limits remain unchanged. Preserve
            # the measured cost of a truncated observer without parsing it.
            prefix = log.read(500).decode(errors="replace")
            log.seek(max(0, output_size - 4096))
            tail = log.read(4096).decode(errors="replace")
            _, marker, usage = tail.rpartition("RESOURCE ")
            if marker and re.fullmatch(r"\d+(?:\.\d+)? \d+(?:\.\d+)? \d+\s*", usage):
                user, system, rss = usage.split()
                cost.update(cpu_s=float(user) + float(system), peak_rss_kib=int(rss))
            cost.update(output_bytes=output_size, output_limit=output_limit, output_truncated=True)
            raise CheckFailure(result.returncode, prefix, cost)
        output = log.read(output_limit).decode()
        text, marker, usage = output.rpartition("RESOURCE ")
        if output_limit != DEFAULT_OUTPUT_LIMIT:
            cost.update(output_bytes=output_size, output_limit=output_limit)
        if not marker or log.read(1):
            raise CheckFailure(result.returncode, output, cost)
        user, system, rss = usage.split()
        cost.update(cpu_s=float(user) + float(system), peak_rss_kib=int(rss))
        if result.returncode:
            raise CheckFailure(result.returncode, text, cost)
        if compact_output:
            from .compact_output import decode_output

            decode_start = time.monotonic()
            decode_cpu = time.thread_time()
            try:
                decoded = decode_output(text)
            except ValueError as exc:
                raise CheckFailure(result.returncode, str(exc), cost) from exc
            cost.update(output_encoding="space-blocks-v1", encoded_output_bytes=len(text.encode()),
                        decoded_output_bytes=len(decoded.encode()),
                        decode_wall_s=time.monotonic() - decode_start,
                        decode_cpu_s=time.thread_time() - decode_cpu)
            text = decoded
        return text, cost
