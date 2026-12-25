#!/usr/bin/env python3
"""Bounded public Lean-process scaling instrumentation; never production evidence.

One work item is one isolated invocation of a verified relative copy of the
public dependency fixture and its toolchain file. The same input is deliberately
repeated for calibration, so receipts count process
completions but always report zero distinct verified matches and zero eligible
pairs. Worker slots are persistent asyncio coroutines for continuous arms and
batch-scoped for batch arms; every Lean invocation is a fresh process group.
"""

import asyncio
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
import time

CUTOFF = datetime.fromisoformat("2026-12-26T00:35:11+00:00")
TARGET_TOOLCHAIN = "leanprover/lean4:v4.37.0-rc2"
PARTITION_COMMIT = "359e4e67dc8a463ac0fadf028a36e049d11bb739"
FIXTURE = "tests/fixtures/formalmath_dependency.lean"
FIXTURE_SHA256 = "3b7f4d7c4dec5cfed8e0e3d4cfa81205d4b13e85ded9093b54da3d82ad6a2c98"
TOOLCHAIN_SHA256 = "55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea"
EXPECTED_STDOUT_SHA256 = "448578134076325639e5e83f7b0e7783af38104002d2383d10e2d17bfbeebdfc"
NAMES = [
    "EFastIIDependencyFixture.first",
    "EFastIIDependencyFixture.second",
    "EFastIIDependencyFixture.Box",
    "EFastIIDependencyFixture.Box.rec",
    "EFastIIDependencyFixture.Box.mk",
]
STAGE = "start"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode()


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else canonical(value)).hexdigest()


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def utc(seconds=None):
    return datetime.fromtimestamp(seconds if seconds is not None else time.time(),
                                  timezone.utc).isoformat()


def percentile(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(fraction * len(ordered)) - 1)]


def duration_summary(values):
    return {"median": percentile(values, 0.5), "p95": percentile(values, 0.95),
            "p99": percentile(values, 0.99), "max": max(values) if values else None}


def acceptance(stdout, stderr, returncode, timeout):
    result = {"acceptance_records": 0, "passed": False}
    if returncode != 0 or timeout or stderr:
        result["hold"] = "process_failure"
        return result
    try:
        lines = [line for line in stdout.splitlines() if line.startswith("EFAST_II_ACCEPT ")]
        records = [json.loads(line.removeprefix("EFAST_II_ACCEPT ")) for line in lines]
        if (len(records) != 3 or [row.get("ordinal") for row in records] != [0, 1, 2]
                or [row.get("names") for row in records]
                != [[NAMES[0]], [NAMES[1]], NAMES[2:]]):
            result["hold"] = "acceptance_shape"
            return result
        result["acceptance_records"] = len(records)
        result["inductive_members"] = len(records[2]["names"])
        result["passed"] = True
        return result
    except (AttributeError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        result["hold"] = "acceptance_shape"
        return result


def parse_timing(text):
    match = re.search(r"EOPT_TIME ([0-9.]+) ([0-9.]+) ([0-9]+)", text)
    if not match:
        raise ValueError("missing GNU time metric")
    return (round(float(match.group(1)) + float(match.group(2)), 6),
            round(int(match.group(3)) / 1024, 3))


async def run_task(config, item):
    claimed_wall = time.time()
    claimed = time.monotonic()
    index = item["index"]
    task_dir = config["job_local"] / f"task-{index:04d}"
    task_source = task_dir / FIXTURE
    task_source.parent.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(config["fixture"], task_source)
    if file_sha(task_source) != FIXTURE_SHA256:
        raise ValueError("task fixture copy drift")
    shutil.copyfile(config["toolchain"], task_dir / "lean-toolchain")
    if file_sha(task_dir / "lean-toolchain") != TOOLCHAIN_SHA256:
        raise ValueError("task toolchain copy drift")
    timing_path = task_dir / "time.txt"
    output_path = task_dir / "fixture.olean"
    command = [str(config["time_executable"]), "-f", "EOPT_TIME %U %S %M",
               "-o", str(timing_path), str(config["lean_executable"]),
               "-o", str(output_path), FIXTURE]
    record = {"index": index, "id": item["id"], "pool": item["pool"],
              "slot": item["slot"], "worker_instance": item["worker_instance"],
              "batch": item["batch"], "submitted": item["submitted"]}
    process = None
    started = time.monotonic()
    record["claimed_utc"] = utc(claimed_wall)
    record["process_started_utc"] = utc()
    record["setup_wall_seconds"] = round(started - claimed, 6)
    record["queue_wait_seconds"] = round(max(0.0, claimed - item["submitted"]), 6)
    timeout = False
    try:
        if Path(config["stop_path"]).exists() or time.time() >= config["cutoff"]:
            finished = time.monotonic()
            record.update(passed=False, hold="stop_or_cutoff", returncode=None,
                          stdout_sha256=sha(b""), stderr_sha256=sha(b""),
                          acceptance_records=0, start=claimed, finish=finished,
                          finished_utc=utc(), cpu_seconds=None, peak_rss_mib=None,
                          timing_record_passed=False,
                          wall_seconds=round(finished - started, 6),
                          service_wall_seconds=round(finished - claimed, 6))
            return record
        remaining = max(0.001, min(30.0, config["cutoff"] - time.time()))
        process = await asyncio.create_subprocess_exec(
            *command, cwd=task_dir, env=config["env"],
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            start_new_session=True)
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), remaining)
        except asyncio.TimeoutError:
            timeout = True
            os.killpg(process.pid, signal.SIGTERM)
            stdout, stderr = await process.communicate()
        returncode = process.returncode
        stdout_text = stdout.decode("utf-8", errors="replace")
        stderr_text = stderr.decode("utf-8", errors="replace")
        result = acceptance(stdout_text, stderr_text, returncode, timeout)
        stdout_hash = hashlib.sha256(stdout).hexdigest()
        if result["passed"] and stdout_hash != EXPECTED_STDOUT_SHA256:
            result = {"passed": False, "hold": "output_drift",
                      "acceptance_records": result["acceptance_records"]}
        record.update(result, returncode=returncode, timeout=timeout,
                      stdout_sha256=stdout_hash,
                      stderr_sha256=hashlib.sha256(stderr).hexdigest(),
                      stdout_lines=len(stdout_text.splitlines()),
                      stderr_lines=len(stderr_text.splitlines()))
    except (OSError, subprocess.SubprocessError) as error:
        record.update(passed=False, hold="launch_or_io", error_type=type(error).__name__,
                      returncode=None, stdout_sha256=sha(b""), stderr_sha256=sha(b""),
                      acceptance_records=0)
    finally:
        if process is not None and process.returncode is None:
            try:
                os.killpg(process.pid, signal.SIGTERM)
                await process.communicate()
            except (OSError, ProcessLookupError):
                pass
    finished = time.monotonic()
    record["start"] = claimed
    record["process_start"] = started
    record["finish"] = finished
    record["finished_utc"] = utc()
    record["wall_seconds"] = round(finished - started, 6)
    record["service_wall_seconds"] = round(finished - claimed, 6)
    try:
        record["cpu_seconds"], record["peak_rss_mib"] = parse_timing(timing_path.read_text())
        record["timing_record_passed"] = True
    except (OSError, ValueError) as error:
        record["cpu_seconds"] = None
        record["peak_rss_mib"] = None
        record["timing_record_passed"] = False
        record["timing_error_type"] = type(error).__name__
        if record.get("passed"):
            record["passed"] = False
            record["hold"] = "timing_record"
    record.setdefault("hold", None)
    return record


async def worker(config, queue, records, pool, slot, instance, batch, runner):
    while True:
        item = await queue.get()
        try:
            if item is None:
                return
            item = dict(item, pool=pool, slot=slot, worker_instance=instance, batch=batch)
            records.append(await runner(config, item))
        except Exception as error:
            finished = time.monotonic()
            submitted = item.get("submitted", finished) if isinstance(item, dict) else finished
            records.append({
                "index": item.get("index", -1) if isinstance(item, dict) else -1,
                "id": item.get("id", "unknown") if isinstance(item, dict) else "unknown",
                "pool": pool, "slot": slot, "worker_instance": instance,
                "batch": batch, "submitted": submitted, "start": finished,
                "process_start": finished, "finish": finished,
                "claimed_utc": utc(), "process_started_utc": utc(), "finished_utc": utc(),
                "setup_wall_seconds": 0.0, "wall_seconds": 0.0,
                "service_wall_seconds": 0.0,
                "queue_wait_seconds": round(max(0.0, finished - submitted), 6),
                "passed": False, "hold": "worker_exception",
                "error_type": type(error).__name__, "returncode": None, "timeout": False,
                "stdout_sha256": sha(b""), "stderr_sha256": sha(b""),
                "stdout_lines": 0, "stderr_lines": 0, "acceptance_records": 0,
                "cpu_seconds": None, "peak_rss_mib": None, "timing_record_passed": False})
        finally:
            queue.task_done()


async def continuous(config, items, runner=run_task):
    pools = config["pools"]
    slots = config["workers"] // pools
    queues = [asyncio.Queue() for _ in range(pools)]
    for item in items:
        pool = item["index"] % pools
        queues[pool].put_nowait(dict(item, submitted=time.monotonic()))
    records = []
    workers = [asyncio.create_task(worker(config, queues[pool], records, pool, slot,
                                          f"{pool}:{slot}", None, runner))
               for pool in range(pools) for slot in range(slots)]
    await asyncio.gather(*(queue.join() for queue in queues))
    for queue in queues:
        for _ in range(slots):
            queue.put_nowait(None)
    await asyncio.gather(*workers)
    return records, {"worker_lifetime": "arm", "batches": 0, "batch_sizes": [],
                     "final_batch_size": None, "barrier": "none"}


async def batch(config, items, runner=run_task):
    if config["pools"] != 1:
        raise ValueError("batch proxy supports one shared pool")
    records = []
    size = config["workers"]
    batches = 0
    batch_sizes = []
    for start in range(0, len(items), size):
        queue = asyncio.Queue()
        submitted = time.monotonic()
        for item in items[start:start + size]:
            queue.put_nowait(dict(item, submitted=submitted))
        workers = [asyncio.create_task(worker(config, queue, records, 0, slot,
                                              f"{batches}:{slot}", batches, runner))
                   for slot in range(size)]
        await queue.join()
        for _ in range(size):
            queue.put_nowait(None)
        await asyncio.gather(*workers)
        batches += 1
        batch_sizes.append(len(items[start:start + size]))
    return records, {"worker_lifetime": "batch", "batches": batches,
                     "batch_sizes": batch_sizes, "final_batch_size": batch_sizes[-1],
                     "barrier": "all_workers_each_batch"}


def queue_summary(records):
    events = {}
    for row in records:
        for key, delta in (("submitted", 1), ("start", -1)):
            stamp = row.get(key)
            if stamp is not None:
                events[stamp] = events.get(stamp, 0) + delta
    ready = 0
    maximum = 0
    area = 0.0
    previous = None
    for stamp in sorted(events):
        if previous is not None:
            area += ready * max(0.0, stamp - previous)
        ready += events[stamp]
        maximum = max(maximum, ready)
        previous = stamp
    elapsed = (max(row["finish"] for row in records)
               - min(row["submitted"] for row in records)) if records else 0.0
    return {"logical_max": maximum,
            "logical_mean": area / elapsed if elapsed > 0 else 0.0,
            "wait_seconds": duration_summary([row.get("queue_wait_seconds", 0.0)
                                               for row in records])}


def summarize(records, config, setup_started, scheduler_started, finished):
    ordered = sorted(records, key=lambda row: row["index"])
    starts = [row["start"] for row in ordered]
    finishes = [row["finish"] for row in ordered]
    walls = [row.get("service_wall_seconds", row["wall_seconds"]) for row in ordered]
    process_walls = [row["wall_seconds"] for row in ordered]
    first, last = min(starts), max(finishes)
    execution = max(0.0, last - first)
    temporal = sorted(ordered, key=lambda row: (row["start"], row["index"]))
    steady_window = config.get("steady_window_seconds", 0)
    steady_start_offset = config.get("steady_start_seconds", 0)
    if steady_window:
        window_start = first + steady_start_offset
        window_finish = window_start + steady_window
        steady = [row for row in temporal if window_start <= row["finish"] < window_finish]
        steady_seconds = float(steady_window)
        common_window_complete = last >= window_finish
    else:
        trim = int(len(ordered) * config["steady_trim"])
        steady = temporal[trim:len(temporal) - trim] if trim else temporal
        steady_start = min(row["start"] for row in steady)
        steady_finish = max(row["finish"] for row in steady)
        steady_seconds = max(0.0, steady_finish - steady_start)
        common_window_complete = True
    by_worker = {}
    for row in ordered:
        by_worker.setdefault(row["worker_instance"], []).append(row)
    busy = []
    for rows in by_worker.values():
        interval = max(row["finish"] for row in rows) - min(row["start"] for row in rows)
        if interval > 0:
            busy.append(sum(row.get("service_wall_seconds", row["wall_seconds"])
                            for row in rows) / interval)
    passed = [row for row in ordered if row.get("passed")]
    holds = {}
    for row in ordered:
        if not row.get("passed"):
            reason = row.get("hold") or "unknown"
            holds[reason] = holds.get(reason, 0) + 1
    cpu_values = [row["cpu_seconds"] for row in ordered if row["cpu_seconds"] is not None]
    rss_values = [row["peak_rss_mib"] for row in ordered if row["peak_rss_mib"] is not None]
    return {
        "requested_executions": len(ordered), "attempted_executions": len(ordered),
        "completed_executions": len(ordered), "passed_executions": len(passed),
        "acceptance_records": sum(row.get("acceptance_records", 0) for row in passed),
        "unique_input_identities": 1, "distinct_verified_matches": 0,
        "net_eligible_pairs": 0, "production_rate": None,
        "output_parity": bool(passed) and len(passed) == len(ordered)
                         and len({row["stdout_sha256"] for row in passed}) == 1,
        "holds": holds, "task_wall_seconds": duration_summary(walls),
        "task_process_wall_seconds": duration_summary(process_walls),
        "task_setup_wall_seconds": duration_summary(
            [row.get("setup_wall_seconds", 0.0) for row in ordered]),
        "task_cpu_seconds": duration_summary(cpu_values),
        "queue": queue_summary(ordered),
        "worker_busy_fraction": {"mean": sum(busy) / len(busy) if busy else None,
                                 "min": min(busy) if busy else None,
                                 "max": max(busy) if busy else None},
        "worker_idle_fraction": {"mean": 1 - sum(busy) / len(busy) if busy else None},
        "allocated_busy_fraction": sum(walls) / (config["workers"] * execution)
                                   if execution else None,
        "execution_seconds": execution,
        "sustained_requirement_met": (execution >= config.get("sustained_seconds", 0)
                                      and common_window_complete),
        "setup_seconds": scheduler_started - setup_started,
        "startup_dispatch_seconds": first - scheduler_started,
        "drain_seconds": finished - last,
        "steady_state": {"trim_fraction_each_end": None if steady_window else config["steady_trim"],
                         "rate_basis": "fixed_completion_window" if steady_window else "trimmed_service_interval",
                         "seconds": steady_seconds,
                         "window_start_offset_seconds": steady_start_offset if steady_window else None,
                         "window_seconds": steady_seconds if steady_window else None,
                         "common_window_complete": common_window_complete,
                         "completion_count": len(steady),
                         "proxy_process_completions_per_hour":
                             len(steady) / steady_seconds * 3600
                             if steady_seconds and common_window_complete else None,
                         "distinct_verified_matches_per_hour": 0},
        "peak_rss_mib": max(rss_values) if rss_values else None,
        "child_cpu_seconds": sum(cpu_values),
        "unpriced_calls": len(ordered) - len(cpu_values),
        "slowest_worker_finish_offset": max(finishes) - first,
    }


def validate_config(env):
    required = ("EOPT_ROOT", "EOPT_REVISION", "EOPT_RECEIPT", "EOPT_JOB_LOCAL",
                "EOPT_WORKERS", "EOPT_SCHEDULE", "EOPT_TASKS", "EOPT_POOLS",
                "EOPT_ARM", "EOPT_ROUND", "EOPT_SUBMITTED_UTC",
                "EOPT_ALLOCATION_START_UTC")
    for key in required:
        if not env.get(key):
            raise ValueError("missing " + key)
    workers, tasks, pools = (int(env[key]) for key in
                             ("EOPT_WORKERS", "EOPT_TASKS", "EOPT_POOLS"))
    if (workers not in (8, 16, 32) or pools not in (1, 2, 4)
            or workers % pools or tasks < workers or tasks > 4096
            or tasks % pools):
        raise ValueError("unbalanced or unbounded scaling request")
    if env["EOPT_SCHEDULE"] not in ("continuous", "batch"):
        raise ValueError("schedule")
    if env["EOPT_SCHEDULE"] == "batch" and pools != 1:
        raise ValueError("batch pool shape")
    if env["EOPT_ROUND"] not in ("forward", "reverse"):
        raise ValueError("round")
    sustained_seconds = int(env.get("EOPT_SUSTAINED_SECONDS", "0"))
    steady_start_seconds = int(env.get("EOPT_STEADY_START_SECONDS", "0"))
    steady_window_seconds = int(env.get("EOPT_STEADY_WINDOW_SECONDS", "0"))
    if (min(sustained_seconds, steady_start_seconds, steady_window_seconds) < 0
            or max(sustained_seconds, steady_start_seconds, steady_window_seconds) > 1800):
        raise ValueError("sustained timing bound")
    if steady_window_seconds:
        if sustained_seconds < steady_start_seconds + steady_window_seconds:
            raise ValueError("common window exceeds sustained span")
    elif steady_start_seconds:
        raise ValueError("steady start without a common window")
    if not re.fullmatch(r"[a-z0-9-]+", env["EOPT_ARM"]):
        raise ValueError("arm")
    if not re.fullmatch(r"[0-9a-f]{40}", env["EOPT_REVISION"]):
        raise ValueError("revision")
    root = Path(env["EOPT_ROOT"]).resolve()
    receipt = Path(env["EOPT_RECEIPT"]).resolve()
    if receipt.parent != (root / ".work").resolve():
        raise ValueError("receipt location")
    if not Path(env["EOPT_JOB_LOCAL"]).resolve().is_relative_to((root / ".work").resolve()):
        raise ValueError("job-local location")
    if subprocess.check_output(["git", "-C", str(root), "branch", "--show-current"],
                               text=True).strip() != "lvr-formalmath-euler-opt":
        raise ValueError("branch")
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                               text=True).strip() != env["EOPT_REVISION"]:
        raise ValueError("revision drift")
    if subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"],
                               text=True):
        raise ValueError("dirty checkout")
    if int(env["SLURM_CPUS_PER_TASK"]) != workers + 1:
        raise ValueError("coordinator CPU accounting")
    if env.get("SLURM_GPUS") or env.get("SLURM_JOB_GPUS"):
        raise ValueError("GPU request")
    if datetime.now(timezone.utc) >= CUTOFF:
        raise ValueError("cutoff")
    return root, receipt, workers, tasks, pools


def write_receipt(path, report):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n")
    os.replace(temporary, path)
    summary = {key: value for key, value in report.items() if key != "tasks"}
    print(json.dumps(summary, sort_keys=True, separators=(",", ":")))


async def execute(config, items):
    if config["schedule"] == "continuous":
        return await continuous(config, items)
    return await batch(config, items)


def main():
    global STAGE
    process_started = time.time()
    monotonic_started = time.monotonic()
    setup_child_cpu_start = resource.getrusage(resource.RUSAGE_CHILDREN)
    env = os.environ.copy()
    root, receipt, workers, tasks, pools = validate_config(env)
    config = {"workers": workers, "pools": pools, "tasks": tasks,
              "schedule": env["EOPT_SCHEDULE"], "steady_trim": 0.1,
              "sustained_seconds": int(env.get("EOPT_SUSTAINED_SECONDS", "0")),
              "steady_start_seconds": int(env.get("EOPT_STEADY_START_SECONDS", "0")),
              "steady_window_seconds": int(env.get("EOPT_STEADY_WINDOW_SECONDS", "0")),
              "cutoff": CUTOFF.timestamp(), "stop_path": str(root / ".work" / "STOP"),
              "job_local": Path(env["EOPT_JOB_LOCAL"]).resolve()}
    config["job_local"].mkdir(parents=True, exist_ok=True)
    if os.stat(config["job_local"]).st_dev != os.stat(root).st_dev:
        raise ValueError("job-local filesystem")
    fixture = root / FIXTURE
    toolchain = root / "lean-toolchain"
    if file_sha(fixture) != FIXTURE_SHA256 or file_sha(toolchain) != TOOLCHAIN_SHA256:
        raise ValueError("fixture or toolchain drift")
    launcher = Path(shutil.which("lean") or "").resolve()
    lean = Path(subprocess.check_output(["elan", "which", "lean"], cwd=root, env=env,
                                        text=True, timeout=30).strip()).resolve()
    gnu_time = Path("/usr/bin/time").resolve()
    if not launcher.is_file() or not lean.is_file() or not gnu_time.is_file():
        raise ValueError("missing executable")
    config.update(fixture=fixture, toolchain=toolchain,
                  lean_executable=lean, time_executable=gnu_time)
    config["env"] = dict(env, LEAN_NUM_THREADS="1", OMP_NUM_THREADS="1",
                         OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    STAGE = "toolchain"
    version = subprocess.run([str(lean), "--version"], cwd=root, env=config["env"],
                             text=True, capture_output=True, timeout=30, check=True)
    STAGE = "unit_controls"
    unit = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                           "-s", "tests", "-p", "test_efast_ii_scaling.py", "-v"],
                          cwd=root, env=dict(config["env"], PYTHONPATH=str(root / "src")),
                          text=True, capture_output=True, timeout=120)
    match = re.search(r"Ran (\d+) tests?", unit.stderr)
    unit_passed = unit.returncode == 0 and match and int(match.group(1)) == 6
    inputs = {relative: file_sha(root / relative) for relative in (
        FIXTURE, "scripts/efast_ii_scaling.py", "scripts/efast_ii_scaling.sbatch",
        "tests/test_efast_ii_scaling.py", "lean-toolchain")}
    inputs["lean_executable"] = file_sha(lean)
    inputs["lean_launcher"] = file_sha(launcher)
    inputs["gnu_time_executable"] = file_sha(gnu_time)
    protocol = {"arm": env["EOPT_ARM"], "round": env["EOPT_ROUND"],
                "workers": workers, "pools": pools, "tasks": tasks,
                "schedule": env["EOPT_SCHEDULE"], "steady_trim": 0.1,
                "sustained_seconds": config["sustained_seconds"],
                "steady_start_seconds": config["steady_start_seconds"],
                "steady_window_seconds": config["steady_window_seconds"],
                "inputs": inputs, "expected_stdout_sha256": EXPECTED_STDOUT_SHA256}
    report = {"schema": "efast-ii-scaling-receipt/v2", "revision": env["EOPT_REVISION"],
              "partition_commit": PARTITION_COMMIT, "proxy_only": True,
              "instrumentation_only": True, "target_validated": False,
              "target_toolchain": TARGET_TOOLCHAIN,
              "toolchain_matches_target": "4.37.0-rc2" in version.stdout,
              "toolchain": version.stdout.strip(), "arm": env["EOPT_ARM"],
              "lean_launcher_equals_executable": launcher == lean,
              "job_local_same_device_as_root": True,
              "round": env["EOPT_ROUND"], "workers": workers, "pools": pools,
              "schedule": env["EOPT_SCHEDULE"], "coordinator_cpus": 1,
              "sustained_minimum_seconds": config["sustained_seconds"],
              "steady_start_seconds": config["steady_start_seconds"],
              "steady_window_seconds": config["steady_window_seconds"],
              "allocated_cpus": workers + 1, "memory_mib_per_cpu": 2048,
              "allocated_memory_mib": (workers + 1) * 2048,
              "dispatch_unit": "one fresh Lean process group per isolated relative fixture copy",
              "worker_unit": "persistent asyncio slot per arm" if env["EOPT_SCHEDULE"] == "continuous"
                             else "asyncio slot per batch",
              "submitted_utc": utc(int(env["EOPT_SUBMITTED_UTC"])),
              "allocation_started_utc": utc(int(env["EOPT_ALLOCATION_START_UTC"])),
              "driver_started_utc": utc(process_started),
              "slurm_queue_seconds": max(0, int(env["EOPT_ALLOCATION_START_UTC"])
                                          - int(env["EOPT_SUBMITTED_UTC"])),
              "wrapper_setup_seconds": max(0.0, process_started
                                            - int(env["EOPT_ALLOCATION_START_UTC"])),
              "inputs": inputs, "protocol_sha256": sha(protocol),
              "unit_controls": {"passed": bool(unit_passed),
                                "tests": int(match.group(1)) if match else 0,
                                "returncode": unit.returncode,
                                "stdout_sha256": hashlib.sha256(unit.stdout.encode()).hexdigest(),
                                "stderr_sha256": hashlib.sha256(unit.stderr.encode()).hexdigest()},
              "ok": False, "stage": STAGE}
    if not unit_passed:
        report["stage"] = "failed"
        report["finished_utc"] = utc()
        write_receipt(receipt, report)
        return 1
    STAGE = "scheduler"
    scheduler_started = time.monotonic()
    setup_child_cpu_end = resource.getrusage(resource.RUSAGE_CHILDREN)
    report["setup_child_cpu_seconds"] = round(
        setup_child_cpu_end.ru_utime + setup_child_cpu_end.ru_stime
        - setup_child_cpu_start.ru_utime - setup_child_cpu_start.ru_stime, 6)
    items = [{"index": index, "id": f"calibration-{index:04d}"} for index in range(tasks)]
    records, scheduler = asyncio.run(execute(config, items))
    finished = time.monotonic()
    STAGE = "reconciliation"
    records.sort(key=lambda row: row["index"])
    if [row["index"] for row in records] != list(range(tasks)):
        raise ValueError("work item coverage")
    report.update(scheduler)
    report.update(summarize(records, config, monotonic_started, scheduler_started, finished))
    report["tasks"] = [dict({key: value for key, value in row.items()
                             if key not in ("submitted", "start", "process_start", "finish")},
                            submitted_offset=round(row["submitted"] - monotonic_started, 6),
                            start_offset=round(row["start"] - monotonic_started, 6),
                            process_start_offset=round(row.get("process_start", row["start"])
                                                       - monotonic_started, 6),
                            finish_offset=round(row["finish"] - monotonic_started, 6))
                       for row in records]
    report["ok"] = (report["passed_executions"] == tasks and report["output_parity"]
                    and not report["holds"] and report["sustained_requirement_met"])
    report["stage"] = "complete" if report["ok"] else "failed"
    reconciled = time.monotonic()
    report["reconciliation_seconds"] = round(reconciled - finished, 6)
    report["finished_utc"] = utc()
    report["elapsed_seconds"] = round(reconciled - monotonic_started, 6)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    report["coordinator_cpu_seconds"] = round(usage.ru_utime + usage.ru_stime, 6)
    write_receipt(receipt, report)
    return 0 if report["ok"] else 1


def entrypoint():
    global STAGE
    try:
        return main()
    except Exception as error:
        root = Path(os.environ.get("EOPT_ROOT", ".")).resolve()
        receipt = Path(os.environ.get("EOPT_RECEIPT",
                                      str(root / ".work" / "eopt-scaling-unhandled.json")))
        report = {"schema": "efast-ii-scaling-receipt/v2",
                  "revision": os.environ.get("EOPT_REVISION"),
                  "partition_commit": PARTITION_COMMIT, "proxy_only": True,
                  "instrumentation_only": True, "target_validated": False,
                  "distinct_verified_matches": 0, "net_eligible_pairs": 0,
                  "production_rate": None, "stage": STAGE,
                  "error_type": type(error).__name__, "finished_utc": utc(), "ok": False}
        write_receipt(receipt, report)
        return 1


if __name__ == "__main__":
    raise SystemExit(entrypoint())
