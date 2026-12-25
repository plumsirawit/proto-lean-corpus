#!/usr/bin/env python3
"""Run public synthetic dependency checks and emit an aggregate-only receipt.

The caller supplies a dedicated public clone, a pinned revision and an ignored
receipt path. Raw subprocess output is hashed but never written to the receipt.
This is a proxy correctness check, not production validation or admission.
"""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import time

CUTOFF = datetime.fromisoformat("2026-12-26T00:35:11+00:00")
TARGET_TOOLCHAIN = "leanprover/lean4:v4.37.0-rc2"
PARTITION_COMMIT = "359e4e67dc8a463ac0fadf028a36e049d11bb739"
NAMES = [
    "EFastIIDependencyFixture.first",
    "EFastIIDependencyFixture.second",
    "EFastIIDependencyFixture.Box",
    "EFastIIDependencyFixture.Box.rec",
    "EFastIIDependencyFixture.Box.mk",
]
STAGE = "start"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bytes_value(value):
    if value is None:
        return b""
    return value.encode() if isinstance(value, str) else value


def usage():
    value = resource.getrusage(resource.RUSAGE_CHILDREN)
    return value.ru_utime + value.ru_stime, value.ru_maxrss


def write_receipt(receipt, report):
    receipt.parent.mkdir(parents=True, exist_ok=True)
    temporary = receipt.with_name(receipt.name + ".tmp")
    temporary.write_text(json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n")
    os.replace(temporary, receipt)
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))


def execute(label, command, *, root, env, timeout):
    cpu_before, peak_before = usage()
    started = time.monotonic()
    try:
        completed = subprocess.run(command, cwd=root, env=env, text=True,
                                   capture_output=True, timeout=timeout)
        record = {"name": label, "returncode": completed.returncode,
                  "timeout": False, "stdout_sha256": sha(completed.stdout.encode()),
                  "stderr_sha256": sha(completed.stderr.encode()),
                  "stdout_lines": len(completed.stdout.splitlines()),
                  "stderr_lines": len(completed.stderr.splitlines())}
        output = completed
    except subprocess.TimeoutExpired as error:
        record = {"name": label, "returncode": None, "timeout": True,
                  "stdout_sha256": sha(bytes_value(error.stdout)),
                  "stderr_sha256": sha(bytes_value(error.stderr)),
                  "stdout_lines": 0, "stderr_lines": 0}
        output = None
    except (OSError, subprocess.SubprocessError) as error:
        record = {"name": label, "returncode": None, "timeout": False,
                  "error_type": type(error).__name__,
                  "stdout_sha256": sha(b""), "stderr_sha256": sha(b""),
                  "stdout_lines": 0, "stderr_lines": 0}
        output = None
    cpu_after, peak_after = usage()
    record["wall_seconds"] = round(time.monotonic() - started, 6)
    record["cpu_seconds"] = round(cpu_after - cpu_before, 6)
    record["peak_rss_mib"] = round(max(peak_before, peak_after) / 1024, 3)
    return record, output


def check_unit_output(output, expected_tests):
    if output is None or output.returncode != 0:
        return {"passed": False}
    match = re.search(r"Ran (\d+) tests?", output.stderr)
    passed = match is not None and int(match.group(1)) == expected_tests
    return {"passed": passed, "tests": int(match.group(1)) if match else 0}


def check_lean_output(output):
    if output is None or output.returncode != 0 or output.stderr.strip():
        return {"passed": False, "acceptance_records": 0}
    try:
        lines = [line for line in output.stdout.splitlines()
                 if line.startswith("EFAST_II_ACCEPT ")]
        records = [json.loads(line.removeprefix("EFAST_II_ACCEPT ")) for line in lines]
        if len(records) != 3 or [row.get("ordinal") for row in records] != [0, 1, 2]:
            return {"passed": False, "acceptance_records": len(records)}
        expected_names = [[NAMES[0]], [NAMES[1]], NAMES[2:]]
        expected_top = [[NAMES[0]], [NAMES[1]], [NAMES[2]]]
        previous = set()
        for index, row in enumerate(records):
            before = dict(row["beforeKnown"])
            after = dict(row["afterKnown"])
            if (row["names"] != expected_names[index]
                    or row["topLevel"] != expected_top[index]
                    or set(before) != set(NAMES) or set(after) != set(NAMES)
                    or {name for name, present in before.items() if present} != previous):
                return {"passed": False, "acceptance_records": len(records)}
            previous = {name for name, present in after.items() if present}
            expected = set(NAMES[:index + 1]) if index < 2 else set(NAMES)
            if previous != expected:
                return {"passed": False, "acceptance_records": len(records)}
        return {"passed": True, "acceptance_records": len(records),
                "inductive_members": len(records[2]["names"])}
    except (AttributeError, KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        return {"passed": False, "acceptance_records": 0,
                "error_type": type(error).__name__}


def main():
    global STAGE
    cpu_start, _ = usage()
    root = Path(os.environ["EOPT_ROOT"]).resolve()
    receipt = Path(os.environ["EOPT_RECEIPT"]).resolve()
    revision = os.environ["EOPT_REVISION"]
    order = os.environ.get("EOPT_ORDER")
    STAGE = "preflight"
    if (receipt.parent != (root / ".work").resolve()
            or not re.fullmatch(r"[0-9a-f]{40}", revision)
            or order not in ("forward", "reverse")
            or datetime.now(timezone.utc) >= CUTOFF):
        raise ValueError("invalid receipt, revision, order or cutoff")
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                               text=True).strip() != revision:
        raise ValueError("revision drift")
    if subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"],
                               text=True):
        raise ValueError("dirty pinned checkout")

    env = os.environ.copy()
    env.update(PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    expected = {
        "python_dependency": {"tests": 10},
        "python_premise": {"tests": 5},
        "python_holdout": {"tests": 7},
        "lean_fixture": {"acceptance_records": 3, "inductive_members": 3},
    }
    report = {"schema": "efast-ii-dependency-receipt/v2", "revision": revision,
              "partition_commit": PARTITION_COMMIT, "proxy_only": True,
              "net_eligible_pairs": 0, "production_rate": None,
              "order": order, "expected": expected,
              "resource_request": {"cpus": 2, "memory_mib": 4096,
                                   "seconds": 600, "gpus": 0},
              "resource_cap": {"cpus": 64, "memory_mib": 244140},
              "target_toolchain": TARGET_TOOLCHAIN, "target_validated": False,
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "stage": STAGE, "inputs": {}, "checks": [], "ok": False}
    for relative in (
        "src/lean_corpus/track_e/formalmath_dependency.py",
        "src/lean_corpus/track_e/formalmath_premise_audit.py",
        "tests/test_formalmath_dependency.py",
        "tests/test_formalmath_premise_audit.py",
        "tests/test_formalmath_dependency_holdout.py",
        "tests/fixtures/formalmath_dependency.lean",
        "scripts/efast_ii_dependency_check.py",
        "scripts/efast_ii_dependency.sbatch",
        "lean-toolchain",
    ):
        report["inputs"][relative] = sha((root / relative).read_bytes())
    report["protocol_sha256"] = sha(json.dumps(
        {"order": order, "expected": expected, "inputs": report["inputs"]},
        sort_keys=True, separators=(",", ":")).encode())

    STAGE = "toolchain"
    report["stage"] = STAGE
    toolchain = subprocess.run(["lean", "--version"], cwd=root, env=env, text=True,
                               capture_output=True, timeout=30, check=True)
    report["toolchain"] = toolchain.stdout.strip()
    report["toolchain_sha256"] = sha(toolchain.stdout.encode())
    report["toolchain_matches_target"] = "4.37.0-rc2" in toolchain.stdout

    commands = [
        ("python_dependency", [sys.executable, "-B", "-m", "unittest", "discover",
                               "-s", "tests", "-p", "test_formalmath_dependency.py", "-v"], 120),
        ("python_premise", [sys.executable, "-B", "-m", "unittest", "discover",
                            "-s", "tests", "-p", "test_formalmath_premise_audit.py", "-v"], 120),
        ("python_holdout", [sys.executable, "-B", "-m", "unittest", "discover",
                            "-s", "tests", "-p", "test_formalmath_dependency_holdout.py", "-v"], 120),
        ("lean_fixture", ["lean", "-o", os.environ["EOPT_JOB_LOCAL"] + "/fixture.olean",
                          "tests/fixtures/formalmath_dependency.lean"], 180),
    ]
    if order == "reverse":
        commands.reverse()
    command_text = {
        "python_dependency": "python3 -B -m unittest discover -s tests -p test_formalmath_dependency.py -v",
        "python_premise": "python3 -B -m unittest discover -s tests -p test_formalmath_premise_audit.py -v",
        "python_holdout": "python3 -B -m unittest discover -s tests -p test_formalmath_dependency_holdout.py -v",
        "lean_fixture": "lean -o <job-local>/fixture.olean tests/fixtures/formalmath_dependency.lean",
    }
    report["command_order"] = [row[0] for row in commands]
    report["commands"] = {row[0]: command_text[row[0]] for row in commands}
    for index, (label, command, timeout) in enumerate(commands):
        STAGE = label
        report["stage"] = STAGE
        record, output = execute(label, command, root=root, env=env, timeout=timeout)
        if label == "lean_fixture":
            record.update(check_lean_output(output))
            record["passed"] = record["passed"] and all(
                record.get(key) == value for key, value in expected[label].items())
        else:
            record.update(check_unit_output(output, expected[label]["tests"]))
            record["expected_tests"] = expected[label]["tests"]
        report["checks"].append(record)
        if not record["passed"]:
            report["not_run"] = [row[0] for row in commands[index + 1:]]
            break
    report["ok"] = (len(report["checks"]) == len(commands)
                    and all(row["passed"] for row in report["checks"]))
    report["stage"] = "complete" if report["ok"] else "failed"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report["elapsed_seconds"] = round(
        (datetime.fromisoformat(report["finished_utc"]) -
         datetime.fromisoformat(report["started_utc"])).total_seconds(), 6)
    cpu_end, peak = usage()
    report["peak_rss_mib"] = round(peak / 1024, 3)
    report["cpu_seconds"] = round(cpu_end - cpu_start, 6)
    report["check_cpu_seconds"] = round(sum(row["cpu_seconds"] for row in report["checks"]), 6)
    write_receipt(receipt, report)
    return 0 if report["ok"] else 1


def entrypoint():
    global STAGE
    try:
        return main()
    except Exception as error:
        root = Path(os.environ.get("EOPT_ROOT", ".")).resolve()
        receipt = Path(os.environ.get(
            "EOPT_RECEIPT", str(root / ".work" / "eopt-dependency-unhandled.json"))).resolve()
        report = {"schema": "efast-ii-dependency-receipt/v2",
                  "revision": os.environ.get("EOPT_REVISION"),
                  "order": os.environ.get("EOPT_ORDER"),
                  "partition_commit": PARTITION_COMMIT, "proxy_only": True,
                  "net_eligible_pairs": 0, "production_rate": None,
                  "resource_cap": {"cpus": 64, "memory_mib": 244140},
                  "target_toolchain": TARGET_TOOLCHAIN, "target_validated": False,
                  "stage": STAGE, "error_type": type(error).__name__,
                  "finished_utc": datetime.now(timezone.utc).isoformat(), "ok": False}
        write_receipt(receipt, report)
        return 1


if __name__ == "__main__":
    raise SystemExit(entrypoint())
