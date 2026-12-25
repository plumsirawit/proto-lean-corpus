#!/usr/bin/env python3
"""Run public synthetic contribution controls and emit an aggregate receipt.

Raw subprocess output is hashed but never written to the receipt. This is a
proxy correctness check, not a Lean adapter, production validation, admission,
or eligible-throughput measurement.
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
FROZEN_HOLDOUT = "tests/test_formalmath_contribution_holdout.py"
FROZEN_HOLDOUT_SHA256 = "fd9e19f579608f1387d4c983a44f35821e1d15dd3930a8efa2672a7de31d6192"
FROZEN_HOLDOUT_V2 = "tests/test_formalmath_contribution_holdout_v2.py"
FROZEN_HOLDOUT_V2_SHA256 = "855d830abc66a0bc73a4d16223ca552940bdde8312d45d1e4122af1ae84e26d8"
EXPECTED = {"python_runner": 4, "python_development": 12, "python_holdout": 8}
COMMAND_TEXT = {
    "python_runner": "python3 -B -m unittest discover -s tests -p test_efast_ii_contribution_runner.py -v",
    "python_development": "python3 -B -m unittest discover -s tests -p test_formalmath_contribution.py -v",
    "python_holdout": "python3 -B -m unittest discover -s tests -p test_formalmath_contribution_holdout.py -v",
}
INPUT_FILES = (
    "src/lean_corpus/track_e/formalmath_contribution.py",
    "src/lean_corpus/track_e/formalmath_admission.py",
    "src/lean_corpus/track_e/formalmath_chronology.py",
    "src/lean_corpus/track_e/formalmath_goal_projection.py",
    "src/lean_corpus/track_e/formalmath_reduction.py",
    "tests/test_formalmath_contribution.py",
    FROZEN_HOLDOUT,
    "tests/test_efast_ii_contribution_runner.py",
    "scripts/efast_ii_contribution_check.py",
    "scripts/efast_ii_contribution.sbatch",
    "lean-toolchain",
)


def configuration(version):
    if version == "v1":
        return {"expected": EXPECTED, "input_files": INPUT_FILES,
                "holdout": FROZEN_HOLDOUT, "holdout_sha256": FROZEN_HOLDOUT_SHA256,
                "command_text": COMMAND_TEXT}
    if version == "v2":
        return {"expected": dict(EXPECTED, python_holdout=16),
                "input_files": INPUT_FILES + (FROZEN_HOLDOUT_V2,),
                "holdout": FROZEN_HOLDOUT_V2, "holdout_sha256": FROZEN_HOLDOUT_V2_SHA256,
                "command_text": dict(COMMAND_TEXT, python_holdout=(
                    "python3 -B -m unittest discover -s tests -p "
                    "test_formalmath_contribution_holdout_v2.py -v"))}
    raise ValueError("holdout version")


STAGE = "start"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    return sha(Path(path).read_bytes())


def bytes_value(value):
    if value is None:
        return b""
    return value.encode() if isinstance(value, str) else value


def utc(seconds=None):
    return datetime.fromtimestamp(seconds if seconds is not None else time.time(),
                                  timezone.utc).isoformat()


def usage(children=True):
    value = resource.getrusage(resource.RUSAGE_CHILDREN if children else resource.RUSAGE_SELF)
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
    match = re.search(r"Ran (\d+) tests?", output.stderr) if output is not None else None
    tests = int(match.group(1)) if match else 0
    passed = bool(output is not None and output.returncode == 0
                  and tests == expected_tests
                  and re.search(r"(?m)^OK$", output.stderr))
    return {"passed": passed, "tests": tests, "expected_tests": expected_tests}


def command_plan(order, version="v1"):
    if order not in ("forward", "reverse"):
        raise ValueError("order")
    holdout = Path(configuration(version)["holdout"]).name
    commands = [
        ("python_runner", [sys.executable, "-B", "-m", "unittest", "discover",
                           "-s", "tests", "-p", "test_efast_ii_contribution_runner.py", "-v"], 120),
        ("python_development", [sys.executable, "-B", "-m", "unittest", "discover",
                                "-s", "tests", "-p", "test_formalmath_contribution.py", "-v"], 120),
        ("python_holdout", [sys.executable, "-B", "-m", "unittest", "discover",
                            "-s", "tests", "-p", holdout, "-v"], 120),
    ]
    return list(reversed(commands)) if order == "reverse" else commands


def main():
    global STAGE
    process_started = time.time()
    monotonic_started = time.monotonic()
    cpu_start, _ = usage()
    root = Path(os.environ["EOPT_ROOT"]).resolve()
    receipt = Path(os.environ["EOPT_RECEIPT"]).resolve()
    revision = os.environ["EOPT_REVISION"]
    order = os.environ.get("EOPT_ORDER")
    version = os.environ.get("EOPT_HOLDOUT_VERSION", "v1")
    config = configuration(version)
    submitted = int(os.environ["EOPT_SUBMITTED_UTC"])
    allocated = int(os.environ["EOPT_ALLOCATION_START_UTC"])
    STAGE = "preflight"
    if (receipt.parent != (root / ".work").resolve()
            or not re.fullmatch(r"[0-9a-f]{40}", revision)
            or order not in ("forward", "reverse")
            or submitted > allocated or allocated > process_started
            or datetime.now(timezone.utc) >= CUTOFF):
        raise ValueError("invalid receipt, revision, order, timestamps or cutoff")
    if subprocess.check_output(["git", "-C", str(root), "branch", "--show-current"],
                               text=True).strip() != "lvr-formalmath-euler-opt":
        raise ValueError("branch")
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                               text=True).strip() != revision:
        raise ValueError("revision drift")
    if subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"],
                               text=True):
        raise ValueError("dirty pinned checkout")

    env = os.environ.copy()
    env.update(PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    report = {"schema": "efast-ii-contribution-receipt/v1", "revision": revision,
              "partition_commit": PARTITION_COMMIT, "proxy_only": True,
              "net_eligible_pairs": 0, "production_rate": None, "admission": "not_granted",
              "order": order, "holdout_version": version, "expected": config["expected"],
              "resource_request": {"cpus": 2, "memory_mib": 4096, "seconds": 600, "gpus": 0},
              "resource_cap": {"cpus": 64, "memory_mib": 244140},
              "target_toolchain": TARGET_TOOLCHAIN, "target_validated": False,
              "submitted_utc": utc(submitted), "allocation_started_utc": utc(allocated),
              "started_utc": utc(process_started),
              "slurm_queue_seconds": allocated - submitted,
              "wrapper_setup_seconds": round(process_started - allocated, 6),
              "stage": STAGE, "inputs": {}, "checks": [], "ok": False}
    for relative in config["input_files"]:
        report["inputs"][relative] = file_sha(root / relative)
    report["holdout_freeze_passed"] = (report["inputs"][config["holdout"]]
                                       == config["holdout_sha256"])
    report["protocol_sha256"] = sha(json.dumps(
        {"order": order, "holdout_version": version, "expected": config["expected"],
         "inputs": report["inputs"], "frozen_holdout_sha256": config["holdout_sha256"]},
        sort_keys=True, separators=(",", ":")).encode())

    STAGE = "toolchain"
    report["stage"] = STAGE
    toolchain_record, toolchain = execute("toolchain", ["lean", "--version"],
                                          root=root, env=env, timeout=30)
    toolchain_record["passed"] = bool(toolchain is not None and toolchain.returncode == 0
                                      and toolchain.stdout.strip())
    if toolchain is not None:
        report["toolchain"] = toolchain.stdout.strip()
        report["toolchain_sha256"] = sha(toolchain.stdout.encode())
        report["toolchain_matches_target"] = "4.37.0-rc2" in toolchain.stdout
    else:
        report["toolchain_matches_target"] = False
    report["toolchain_check"] = toolchain_record

    commands = command_plan(order, version)
    report["command_order"] = [row[0] for row in commands]
    report["commands"] = {row[0]: config["command_text"][row[0]] for row in commands}
    if not report["holdout_freeze_passed"] or not toolchain_record["passed"]:
        report["not_run"] = [row[0] for row in commands]
    else:
        for index, (label, command, timeout) in enumerate(commands):
            STAGE = label
            report["stage"] = STAGE
            record, output = execute(label, command, root=root, env=env, timeout=timeout)
            record.update(check_unit_output(output, config["expected"][label]))
            report["checks"].append(record)
            if not record["passed"]:
                report["not_run"] = [row[0] for row in commands[index + 1:]]
                break
    report["ok"] = (report["holdout_freeze_passed"] and toolchain_record["passed"]
                    and len(report["checks"]) == len(commands)
                    and all(row["passed"] for row in report["checks"]))
    report["stage"] = "complete" if report["ok"] else "failed"
    finished = time.monotonic()
    report["finished_utc"] = utc()
    report["elapsed_seconds"] = round(finished - monotonic_started, 6)
    report["full_submission_seconds"] = round(time.time() - submitted, 6)
    cpu_end, peak = usage()
    coordinator_cpu, _ = usage(children=False)
    report["peak_rss_mib"] = round(peak / 1024, 3)
    report["cpu_seconds"] = round(cpu_end - cpu_start, 6)
    report["coordinator_cpu_seconds"] = round(coordinator_cpu, 6)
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
            "EOPT_RECEIPT", str(root / ".work" / "eopt-contribution-unhandled.json"))).resolve()
        report = {"schema": "efast-ii-contribution-receipt/v1",
                  "revision": os.environ.get("EOPT_REVISION"),
                  "order": os.environ.get("EOPT_ORDER"),
                  "holdout_version": os.environ.get("EOPT_HOLDOUT_VERSION", "v1"),
                  "partition_commit": PARTITION_COMMIT, "proxy_only": True,
                  "net_eligible_pairs": 0, "production_rate": None, "admission": "not_granted",
                  "resource_cap": {"cpus": 64, "memory_mib": 244140},
                  "target_toolchain": TARGET_TOOLCHAIN, "target_validated": False,
                  "stage": STAGE, "error_type": type(error).__name__,
                  "finished_utc": utc(), "ok": False}
        write_receipt(receipt, report)
        return 1


if __name__ == "__main__":
    raise SystemExit(entrypoint())
