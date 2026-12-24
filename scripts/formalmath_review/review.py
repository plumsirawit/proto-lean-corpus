#!/usr/bin/env python3
"""Review pinned Lean whole proofs. Run in the host's approved validation allocation."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
ALLOWED_AXIOMS = {"Classical.choice", "Quot.sound", "propext"}
REFERENCE_PROJECTION = "theorem-proposition-domain-v2"
SHA256 = re.compile(r"[a-f0-9]{64}")
MODULE_NAME = re.compile(r"(?:[A-Za-z_][\w']*)(?:\.[A-Za-z_][\w']*)*")
RUNTIME_END = datetime(2026, 12, 31, 22, 50, tzinfo=timezone.utc).timestamp()
COMPANION_SUFFIXES = (".olean", ".olean.private", ".olean.server", ".ir", ".ir.sig")


class ReviewError(ValueError):
    """A missing or inconsistent input or runtime receipt."""


def require(condition, message):
    if not condition:
        raise ReviewError(message)


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def canonical_hash(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON field")
    return result


def load_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_fields)


def pin_file(path, sha):
    require(path.is_file() and not path.is_symlink(), "pin is not a regular file")
    require(
        isinstance(sha, str) and SHA256.fullmatch(sha) and digest(path) == sha,
        "file content pin mismatch",
    )


def safe_path(raw):
    path = PurePosixPath(raw)
    require(
        str(path) == raw
        and path.parts
        and not path.is_absolute()
        and ".." not in path.parts,
        "unsafe runtime or source path",
    )
    return path


def checked_name(raw):
    require(isinstance(raw, str) and MODULE_NAME.fullmatch(raw), "invalid Lean name")
    return raw


def return_type_separator(signature):
    """Locate the declaration colon outside binders, comments and literals."""
    opening = {"(": ")", "[": "]", "{": "}", "⦃": "⦄", "⟨": "⟩", "«": "»"}
    closing = set(opening.values())
    stack = []
    pos = 0
    depth = 0
    while pos < len(signature):
        char = signature[pos]
        if signature.startswith("/-", pos):
            depth += 1
            pos += 2
            continue
        if depth:
            if signature.startswith("-/", pos):
                depth -= 1
                pos += 2
            else:
                pos += 1
            continue
        if signature.startswith("--", pos):
            newline = signature.find("\n", pos)
            pos = len(signature) if newline < 0 else newline
            continue
        if char == '"':
            literal = re.match(r'"(?:\\.|[^"\\])*"', signature[pos:], flags=re.S)
            require(literal, "unterminated declaration string")
            pos += literal.end()
            continue
        if char == "'":
            literal = re.match(r"'(?:\\.|[^'\\])'", signature[pos:])
            if literal:
                pos += literal.end()
                continue
        if char == "«":
            end = signature.find("»", pos + 1)
            require(end >= 0, "unterminated quoted declaration identifier")
            pos = end + 1
            continue
        if char in opening:
            stack.append(opening[char])
        elif char in closing:
            require(stack and stack.pop() == char, "unbalanced declaration binders")
        elif char == ":" and not stack:
            require(
                not signature.startswith(":=", pos), "statement return type missing"
            )
            return pos
        pos += 1
    raise ReviewError("statement return type separator missing")


def module_path(name, suffix):
    return Path(*checked_name(name).split(".")).with_suffix(suffix)


def write_json(path, value):
    temporary = path.with_name(path.name + ".partial")
    with temporary.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.link(temporary, path)
    temporary.unlink()


def check_guard(deadline, stops):
    require(
        not any(path.exists() or path.is_symlink() for path in stops), "validation STOP"
    )
    require(time.time() < deadline, "deadline reached")


@dataclass(frozen=True)
class Runtime:
    lean: Path
    libraries: tuple[Path, ...]
    bindings: dict

    @staticmethod
    def from_plan(config, root, lean, deadline, stops, external_inventory=None):
        pin_file(lean / "bin/lean", config["lean_sha256"])
        lock = root / safe_path(config["lock_path"])
        inventory = external_inventory or root / safe_path(config["inventory_path"])
        pin_file(lock, config["lock_sha256"])
        pin_file(inventory, config["inventory_sha256"])
        paths = tuple(root / safe_path(path) for path in config["libraries"])
        require(
            len(set(paths)) == len(paths) and all(path.is_dir() for path in paths),
            "invalid runtime library order",
        )
        items = load_json(inventory)
        require(isinstance(items, list), "invalid companion inventory")
        optional = {
            root / safe_path(path) for path in config.get("optional_companions", [])
        }
        missing_optional = set()
        files = {}
        for relative, size, sha in items:
            check_guard(deadline, stops)
            path = root / safe_path(relative)
            require(
                path.resolve() == path
                and path not in files
                and path not in missing_optional
                and any(path.is_relative_to(lib) for lib in paths),
                "companion is duplicated or outside runtime",
            )
            if path in optional and not path.exists():
                missing_optional.add(path)
                continue
            require(
                path.is_file() and type(size) is int and path.stat().st_size == size,
                "companion missing or size mismatch",
            )
            require(path.name.endswith(COMPANION_SUFFIXES), "unsupported companion")
            pin_file(path, sha)
            files[path] = sha
        for lib in paths:
            require(lib.resolve() == lib, "symlinked runtime library")
            for artifact in lib.rglob("*"):
                require(not artifact.is_symlink(), "symlink in runtime library")
                if artifact.is_file():
                    require(
                        not artifact.name.endswith((".so", ".dylib", ".dll", ".o")),
                        "native code in runtime library",
                    )
                    if artifact.name.endswith(COMPANION_SUFFIXES):
                        require(
                            artifact in files, "unlisted loadable runtime companion"
                        )
        require(bool(files) == bool(paths), "empty active companion inventory")
        installed = {}
        for lib in paths:
            for path in files:
                if path.is_relative_to(lib) and path.suffix == ".olean":
                    relative = path.relative_to(lib)
                    require(relative not in installed, "ambiguous runtime module")
                    installed[relative] = files[path]
        return Runtime(
            lean,
            paths,
            {
                "compiler_sha256": config["lean_sha256"],
                "lock_sha256": config["lock_sha256"],
                "inventory_sha256": config["inventory_sha256"],
                "companion_count": len(files),
                "missing_optional_companions": len(missing_optional),
                "installed_modules": tuple(
                    list(relative.parts) for relative in installed
                ),
            },
        )


class Review:
    def __init__(self, runtime, blobs, output, deadline, stops):
        self.runtime = runtime
        self.blobs = blobs
        self.output = output
        self.deadline = deadline
        self.stops = stops
        self.log_count = 0
        self.runtime_modules = {
            tuple(parts) for parts in runtime.bindings["installed_modules"]
        }

    def source(self, key):
        require(
            isinstance(key, str) and SHA256.fullmatch(key), "invalid input commitment"
        )
        path = self.blobs / f"{key}.txt"
        pin_file(path, key)
        return path.read_bytes()

    def check_stop(self):
        check_guard(self.deadline, self.stops)

    def invoke(self, step, source, deps, out, args, *, reads_artifact=False):
        self.check_stop()
        self.log_count += 1
        log = self.output / f"{self.log_count:05d}-{step}.log"
        search = ["/result", "/deps"] if reads_artifact else ["/deps"]
        libraries = []
        for i, path in enumerate(self.runtime.libraries):
            destination = f"/lib{i}_lean"
            libraries.extend(("--ro-bind", str(path), destination))
            search.append(destination)
        argv = [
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
            "--setenv",
            "LEAN_NUM_THREADS",
            "1",
            "--setenv",
            "LEAN_PATH",
            ":".join(search),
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
            str(self.runtime.lean),
            "/lean",
            "--ro-bind",
            str(source),
            "/input",
            "--ro-bind",
            str(deps),
            "/deps",
            "--ro-bind" if reads_artifact else "--bind",
            str(out),
            "/result",
            *libraries,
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
            "--trust=0",
            *args,
        ]
        started = time.monotonic()
        with log.open("xb") as handle:
            try:
                result = subprocess.run(
                    argv,
                    env={},
                    input=os.urandom(65536),
                    stdout=handle,
                    stderr=handle,
                    timeout=max(0.001, min(65, self.deadline - time.time())),
                    check=False,
                )
                status = result.returncode
            except subprocess.TimeoutExpired:
                status = "timeout"
        output = log.read_text(errors="replace")
        usage = re.findall(r"(?m)^RESOURCE ([0-9.]+) ([0-9.]+) ([0-9]+)$", output)
        return {
            "exit": status,
            "log": log.name,
            "log_sha256": digest(log),
            "wall_seconds": round(time.monotonic() - started, 3),
            "resource_cpu_user_system_seconds_and_maxrss_kib": usage,
        }, output

    def check_module_name(self, module):
        relative = module_path(module, ".olean")
        require(
            tuple(relative.parts) not in self.runtime_modules, "module shadows runtime"
        )
        return relative

    def compile(self, module, raw, case, deps, step, *, options=()):
        require(len(raw) <= 4_000_000, "source file exceeds local bound")
        require(
            not re.search(
                rb"\b(?:skipKernelTC|oldSectionVars|run_tac|run_cmd|run_elab|builtin_initialize)\b|#eval\b",
                raw,
            ),
            "source needs separate metaprogramming review",
        )
        src, out = case / "src", case / "out"
        src.mkdir(parents=True)
        out.mkdir()
        source = module_path(module, ".lean")
        artifact = self.check_module_name(module)
        (src / source).parent.mkdir(parents=True, exist_ok=True)
        (out / artifact).parent.mkdir(parents=True, exist_ok=True)
        (src / source).write_bytes(raw)
        metric, _ = self.invoke(
            step,
            src,
            deps,
            out,
            [
                *options,
                "--root=/input",
                "-o",
                f"/result/{artifact}",
                f"/input/{source}",
            ],
        )
        artifact_file = out / artifact
        if (
            metric["exit"] == 0
            and artifact_file.is_file()
            and not artifact_file.is_symlink()
        ):
            metric["olean_sha256"] = digest(artifact_file)
        return metric

    def read_result(self, module, target, kind, case, deps, step):
        source = case / "reader"
        source.mkdir()
        shutil.copyfile(HERE / "ReadType.lean", source / "ReadType.lean")
        metric, text = self.invoke(
            step,
            source,
            deps,
            case / "out",
            ["--run", "/input/ReadType.lean", module, target, kind],
            reads_artifact=True,
        )
        prefix = "RIBEIRO_REVIEW "
        rows = [
            line.removeprefix(prefix)
            for line in text.splitlines()
            if line.startswith(prefix)
        ]
        if metric["exit"] != 0 or len(rows) != 1:
            return metric, None
        try:
            result = json.loads(rows[0], object_pairs_hook=unique_fields)
            require(
                set(result) == {"type", "universes", "axioms"}, "reader result fields"
            )
            require(
                type(result["universes"]) is int
                and result["universes"] >= 0
                and isinstance(result["axioms"], list)
                and all(isinstance(a, str) for a in result["axioms"]),
                "reader result types",
            )
        except (TypeError, ValueError):
            return metric, None
        return metric, result

    def statement(self, obligation):
        raw = self.source(obligation["statement_sha256"])
        prefix, left, right, tail = (
            obligation[key]
            for key in ("prefix_end", "type_start", "type_end", "suffix_start")
        )
        require(
            all(type(n) is int for n in (prefix, left, right, tail))
            and 0 <= prefix < left < right <= tail <= len(raw),
            "invalid independent byte spans",
        )
        declaration = raw[prefix:left].decode().strip()
        require(
            re.fullmatch(r"(?:theorem|lemma)\s+[^\s():{}\[\]]+", declaration),
            "expected a statement declaration name only before the type",
        )
        context = raw[:prefix].decode()
        obligation_type = raw[left:right].decode()
        suffix = raw[tail:].decode()
        require(
            all(
                not line.strip() or re.fullmatch(r"\s*end(?:\s+[^\s]+)?\s*", line)
                for line in suffix.splitlines()
            ),
            "unexpected statement suffix",
        )
        require(
            not re.search(r"\b(?:sorry|admit|sorryAx)\b", context + obligation_type),
            "statement projection contains an admission marker",
        )
        require(
            not re.search(r"\b_ribeiroReferenceProof\b", context + obligation_type),
            "reserved reference witness occurs in input",
        )
        separator = return_type_separator(obligation_type)
        binders = obligation_type[:separator]
        proposition = obligation_type[separator + 1 :]
        require(proposition.strip(), "statement return proposition is empty")
        original_line = (
            raw[:left].decode().rsplit("\n", 1)[-1] + obligation_type[: separator + 1]
        )
        column = len(original_line.rsplit("\n", 1)[-1])
        return (
            context
            + "\ntheorem _root_.RibeiroExpectedType "
            + binders
            + ": ∀ (_ribeiroReferenceProof : ((\n"
            + " " * column
            + proposition
            + "\n) : Prop)), _root_.True :=\n  fun _ => _root_.True.intro\n"
            + "\n"
            + suffix
        ).encode()

    def publish_module(self, module, case, deps):
        artifact = module_path(module, ".olean")
        parent = case / "out" / artifact.parent
        for suffix in COMPANION_SUFFIXES:
            name = module_path(module, suffix).name
            source = parent / name
            if source.is_file() and not source.is_symlink():
                destination = deps / artifact.parent / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                require(not destination.exists(), "duplicate local artifact")
                shutil.copyfile(source, destination)

    def obligation(self, item, root, deps):
        module, target = checked_name(item["module"]), checked_name(item["target"])
        require(module != "RibeiroExpected", "reserved expected module")
        expected_source = self.statement(item)
        expected_path, proof_path = root / "expected", root / "proof"
        receipt = {
            "module": module,
            "target": target,
            "status": "inconclusive",
            "reason": "expected_compile_failed",
            "proof_sha256": item["proof_sha256"],
            "statement_sha256": item["statement_sha256"],
            "projection_sha256": hashlib.sha256(expected_source).hexdigest(),
        }
        receipt["expected_build"] = self.compile(
            "RibeiroExpected",
            expected_source,
            expected_path,
            deps,
            "expected-build",
            options=("-Dlinter.unusedSectionVars=false",),
        )
        if "olean_sha256" not in receipt["expected_build"]:
            return receipt
        receipt["proof_build"] = self.compile(
            module, self.source(item["proof_sha256"]), proof_path, deps, "proof-build"
        )
        if "olean_sha256" not in receipt["proof_build"]:
            receipt["reason"] = "proof_compile_failed"
            return receipt
        receipt["expected_read"], expected = self.read_result(
            "RibeiroExpected",
            "RibeiroExpectedType",
            "expected",
            expected_path,
            deps,
            "expected-read",
        )
        receipt["proof_read"], actual = self.read_result(
            module, target, "proof", proof_path, deps, "proof-read"
        )
        if actual is None or expected is None:
            receipt["reason"] = "compiled_reader_failed"
            return receipt
        types = [
            {key: value[key] for key in ("type", "universes")}
            for value in (expected, actual)
        ]
        receipt["expected_type_sha256"], receipt["proof_type_sha256"] = map(
            canonical_hash, types
        )
        axioms = sorted(actual["axioms"])
        receipt["axioms"] = axioms
        receipt["reference_axioms"] = sorted(expected["axioms"])
        if not set(receipt["reference_axioms"]) <= ALLOWED_AXIOMS:
            receipt["reason"] = "disallowed_reference_axiom"
        elif not set(axioms) <= ALLOWED_AXIOMS:
            receipt.update(status="invalid", reason="disallowed_transitive_axiom")
        elif types[0] != types[1]:
            receipt.update(status="invalid", reason="elaborated_type_mismatch")
        elif axioms != sorted(item["expected_axioms"]):
            receipt["reason"] = "producer_axiom_receipt_disagreement"
        else:
            receipt.update(status="valid", reason="exact_type_and_transitive_axioms")
            if item["export_dependency"]:
                self.publish_module(module, proof_path, deps)
        return receipt

    def lane(self, lane, root):
        deps = root / "dependencies"
        deps.mkdir(parents=True)
        names = set()
        receipts = []
        items = [(True, d) for d in lane["definitions"]] + [
            (False, d) for d in lane["obligations"]
        ]
        require(0 < len(items) <= 64 and lane["obligations"], "invalid lane size")
        blocked = False
        for index, (is_definition, item) in enumerate(items):
            record = {
                "module": item["module"],
                "status": "inconclusive",
                "reason": "prior_stage_failed",
            }
            if not blocked:
                try:
                    self.check_stop()
                    module = checked_name(item["module"])
                    self.check_module_name(module)
                    require(module not in names, "duplicate staged module")
                    names.add(module)
                    step = root / f"unit-{index:02d}"
                    if is_definition:
                        record["source_sha256"] = item["sha256"]
                        record["build"] = self.compile(
                            module,
                            self.source(item["sha256"]),
                            step,
                            deps,
                            "definition-build",
                        )
                        if "olean_sha256" in record["build"]:
                            self.publish_module(module, step, deps)
                            record.update(
                                status="compiled", reason="definition_build_pass"
                            )
                        else:
                            record["reason"] = "definition_build_failed"
                    else:
                        record = self.obligation(item, step, deps)
                except (KeyError, OSError, TypeError, ValueError) as error:
                    record["reason"] = (
                        str(error)
                        if isinstance(error, ReviewError)
                        else "input_or_execution_error"
                    )
            # A standalone dependency solution is an observation. Its named counterpart
            # has an independent check and is the only artifact consumed by the parent.
            if is_definition or item.get("export_dependency"):
                blocked = blocked or record["status"] not in ("compiled", "valid")
            receipts.append(record)
        statuses = [r["status"] for r in receipts if r["status"] != "compiled"]
        outcome = (
            "valid"
            if statuses and all(s == "valid" for s in statuses)
            else ("invalid" if "invalid" in statuses else "inconclusive")
        )
        return {"name": lane["name"], "status": outcome, "units": receipts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("plan_sha256")
    parser.add_argument("blobs", type=Path)
    parser.add_argument("runtime_root", type=Path)
    parser.add_argument("lean_sysroot", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--packets", type=Path, help="root of the immutable packets bound by the plan"
    )
    parser.add_argument(
        "--inventory",
        type=Path,
        help="pinned companion list outside an immutable runtime root",
    )
    parser.add_argument(
        "--case-id",
        action="append",
        help="select a subset after the required positive control",
    )
    parser.add_argument(
        "--deadline", required=True, help="existing allocation cutoff as ISO-8601 UTC"
    )
    parser.add_argument("--stop", type=Path, action="append", required=True)
    args = parser.parse_args()
    args.output = args.output.resolve()
    pin_file(args.plan, args.plan_sha256)
    plan = load_json(args.plan)
    require(
        plan["schema"] == "formalmath-private-replay-plan-v1", "unsupported plan schema"
    )
    require(
        plan.get("reference_projection") == REFERENCE_PROJECTION,
        "theorem reference projection requires an updated plan pin",
    )
    require(
        plan["training"] is plan["release"] is False
        and plan["grants"] == 0
        and plan["uses"] == [],
        "unexpected plan authority",
    )
    deadline = datetime.fromisoformat(args.deadline)
    require(
        deadline.utcoffset() == timezone.utc.utcoffset(None), "deadline must be UTC"
    )
    deadline = min(RUNTIME_END, deadline.timestamp())
    check_guard(deadline, args.stop)
    for name, sha in plan["packet_sha256"].items():
        require(args.packets is not None, "packet files are required")
        check_guard(deadline, args.stop)
        pin_file(args.packets / safe_path(name), sha)
    for name, path in (
        ("review.py", Path(__file__)),
        ("ReadType.lean", HERE / "ReadType.lean"),
    ):
        pin_file(path, plan["checker_sha256"][name])
    case_ids = [case["id"] for case in plan["cases"]]
    require(
        0 < len(case_ids) <= 64
        and all(isinstance(case_id, str) for case_id in case_ids)
        and len(set(case_ids)) == len(case_ids)
        and plan["cases"][0]["control"] is True,
        "first pinned case must be the positive control",
    )
    require(
        all(case.get("control") is False for case in plan["cases"][1:]),
        "only the first case may be the positive control",
    )
    require(not args.output.exists(), "a fresh private output directory is required")
    selection = set(args.case_id or case_ids[1:])
    require(
        selection <= set(case_ids[1:]),
        "requested case missing or is the automatically run control",
    )
    runtime = Runtime.from_plan(
        plan["runtime"],
        args.runtime_root.resolve(),
        args.lean_sysroot.resolve(),
        deadline,
        args.stop,
        args.inventory,
    )
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    runner = Review(runtime, args.blobs.resolve(), args.output, deadline, args.stop)
    control_passed = False
    for index, case in enumerate(plan["cases"]):
        if index and case["id"] not in selection:
            continue
        started = time.monotonic()
        root = args.output / f"case-{index:02d}"
        root.mkdir()
        lanes = []
        if index == 0 or control_passed:
            variants = case["lanes"]
            require(
                0 < len(variants) <= 2
                and len({variant["name"] for variant in variants}) == len(variants),
                "invalid case lanes",
            )
            for n, lane in enumerate(variants):
                try:
                    lanes.append(runner.lane(lane, root / f"lane-{n}"))
                except (KeyError, OSError, TypeError, ValueError) as error:
                    reason = (
                        str(error)
                        if isinstance(error, ReviewError)
                        else "lane_input_error"
                    )
                    lanes.append(
                        {
                            "name": lane.get("name"),
                            "status": "inconclusive",
                            "reason": reason,
                        }
                    )
        if index == 0:
            control_passed = bool(lanes) and all(
                lane["status"] == "valid" for lane in lanes
            )
        write_json(
            root / "receipt.json",
            {
                "schema": "formalmath-independent-whole-proof-v1",
                "case": case["id"],
                "index": index,
                "control": case["control"],
                "plan_sha256": args.plan_sha256,
                "input_commitments": plan["input_commitments"],
                "checker_sha256": plan["checker_sha256"],
                "runtime": {
                    k: v
                    for k, v in runtime.bindings.items()
                    if k != "installed_modules"
                },
                "lanes": lanes,
                "reason": "lane_outcomes" if lanes else "positive_control_not_valid",
                "elapsed_seconds": round(time.monotonic() - started, 3),
                "grants": 0,
                "release": False,
                "training": False,
                "uses": [],
            },
        )
    require(control_passed, "positive control did not pass; all later cases held")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ReviewError, TypeError, ValueError) as error:
        raise SystemExit(f"review stopped: {error}") from error
