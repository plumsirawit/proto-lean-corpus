#!/usr/bin/env python3
"""Deterministic public synthetic contribution microbenchmark; no admission."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import time

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_contribution import (
    assess_contribution, compare_closed, marked_use,
)

CUTOFF = datetime.fromisoformat("2026-12-26T00:35:11+00:00")
PARTITION_COMMIT = "359e4e67dc8a463ac0fadf028a36e049d11bb739"
TARGET_TOOLCHAIN = "leanprover/lean4:v4.37.0-rc2"
SOURCE = "example : True := by\n  exact lemma\n"
RAW = SOURCE.encode()
LO = RAW.index(b"exact")
HI = LO + len(b"exact lemma")
SPAN = [LO, HI]
INPUT_FILES = (
    "src/lean_corpus/track_e/formalmath_contribution.py",
    "src/lean_corpus/track_e/formalmath_admission.py",
    "src/lean_corpus/track_e/formalmath_chronology.py",
    "src/lean_corpus/track_e/formalmath_goal_projection.py",
    "src/lean_corpus/track_e/formalmath_reduction.py",
    "scripts/efast_ii_contribution_bench.py",
    "scripts/efast_ii_contribution_bench.sbatch",
    "tests/test_efast_ii_contribution_bench.py",
    "lean-toolchain",
)
STAGE = "start"


def const(name):
    return ["const", name]


def bvar(index):
    return ["bvar", index]


def app(function, argument):
    return ["app", function, argument]


def lam(name, body):
    return ["lam", name, "default", const("True"), body]


def let(name, value, body):
    return ["let", name, "default", const("True"), value, body]


def mark(marker, value):
    return ["mark", marker, value]


def make_root(depth):
    term = const("Leaf")
    for level in range(depth):
        term = let(f"v{level}", term, lam("x", app(bvar(1), bvar(0))))
    return term


def mark_deepest(term, marker):
    if term[0] == "let":
        changed = deepcopy(term)
        changed[4] = mark_deepest(changed[4], marker)
        return changed
    return mark(marker, term)


def receipt(term, reference, *, continuation, noop=False):
    complete = continuation == "complete"
    return {
        "source": SOURCE, "span": list(SPAN),
        "tactic": "skip" if noop else RAW[LO:HI].decode(),
        "prefix": RAW[:LO].decode(), "goals": [["goal", "⊢ True"]],
        "term": deepcopy(term) if complete else None,
        "reference": deepcopy(reference), "subset": "exact",
        "continuation": continuation, "holds": [],
    }


def generate_workload(roots, depth):
    if not (1 <= roots <= 64 and 1 <= depth <= 128):
        raise ValueError("workload bound")
    rows = []
    for index in range(roots):
        original = make_root(depth + index % 3)
        marker = f"assignment-{index}"
        marked = mark_deepest(original, marker)
        traced = marked_use(marked, original, marker, source=SOURCE, span=SPAN)
        if traced["status"] != "consumed":
            raise ValueError("synthetic root is not consumed")
        rows.append({"index": index, "marker": marker, "original": original,
                     "marked": marked, "traced": traced,
                     "original_receipt": receipt(original, original, continuation="complete"),
                     "failed_receipt": receipt(None, original, continuation="failed", noop=True),
                     "complete_receipt": receipt(original, original, continuation="complete", noop=True)})
    return rows


def percentile(values, fraction):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(fraction * len(ordered)) - 1)] if ordered else None


def duration(values):
    return {"median": percentile(values, 0.5), "p95": percentile(values, 0.95),
            "max": max(values) if values else None}


def run_benchmark(roots, depth, rounds):
    if not 1 <= rounds <= 512:
        raise ValueError("round bound")
    rows = generate_workload(roots, depth)
    workload_sha256 = digest([{"index": row["index"], "marker": row["marker"],
                               "original": row["original"], "marked": row["marked"],
                               "source": SOURCE, "span": SPAN} for row in rows])
    results = []
    marked_walls = []
    assessment_walls = []
    round_walls = []
    status_counts = {}
    cpu_start = time.process_time()
    wall_start = time.perf_counter()
    for round_index in range(rounds):
        round_started = time.perf_counter()
        for row in rows:
            started = time.perf_counter()
            traced = marked_use(row["marked"], row["original"], row["marker"],
                                source=SOURCE, span=SPAN)
            marked_walls.append(time.perf_counter() - started)
            results.append(["trace", row["index"], traced])
            status_counts[traced["status"]] = status_counts.get(traced["status"], 0) + 1
            if traced["status"] != "consumed" or traced != row["traced"]:
                raise ValueError("trace semantic drift")
            for label, key, expected in (("failed", "failed_receipt", "candidate"),
                                         ("complete", "complete_receipt", "redundant_noop")):
                started = time.perf_counter()
                assessed = assess_contribution(row["original_receipt"], row[key], traced)
                assessment_walls.append(time.perf_counter() - started)
                results.append(["assess", label, row["index"], assessed])
                reason = assessed.get("reason")
                status_counts[reason] = status_counts.get(reason, 0) + 1
                if assessed.get("status") != ("hold" if label == "complete" else expected) \
                        or (label == "complete" and reason != expected) \
                        or (label == "failed" and reason != "positive_use_with_failed_continuation"):
                    raise ValueError("assessment semantic drift")
        round_walls.append(time.perf_counter() - round_started)
    wall_seconds = time.perf_counter() - wall_start
    cpu_seconds = time.process_time() - cpu_start
    result_sha256 = digest(results)
    return {
        "ok": True, "workload_sha256": workload_sha256, "result_sha256": result_sha256,
        "roots": roots, "depth": depth, "rounds": rounds,
        "marked_calls": len(marked_walls), "assessment_calls": len(assessment_walls),
        "marked_wall_seconds": sum(marked_walls), "assessment_wall_seconds": sum(assessment_walls),
        "marked_call_wall_seconds": duration(marked_walls),
        "assessment_call_wall_seconds": duration(assessment_walls),
        "round_wall_seconds": duration(round_walls),
        "first_round_wall_seconds": round_walls[0],
        "steady_round_wall_seconds": duration(round_walls[1:]),
        "wall_seconds": wall_seconds, "cpu_seconds": cpu_seconds,
        "status_counts": status_counts,
    }


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_receipt(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n")
    os.replace(temporary, path)
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))


def main():
    global STAGE
    started = time.time()
    root = Path(os.environ["EOPT_ROOT"]).resolve()
    receipt_path = Path(os.environ["EOPT_RECEIPT"]).resolve()
    revision = os.environ["EOPT_REVISION"]
    rounds = int(os.environ.get("EOPT_BENCH_ROUNDS", "32"))
    roots = int(os.environ.get("EOPT_BENCH_ROOTS", "16"))
    depth = int(os.environ.get("EOPT_BENCH_DEPTH", "48"))
    STAGE = "preflight"
    if (receipt_path.parent != (root / ".work").resolve()
            or not re.fullmatch(r"[0-9a-f]{40}", revision)
            or not 1 <= rounds <= 512 or not 1 <= roots <= 64 or not 1 <= depth <= 128
            or datetime.now(timezone.utc) >= CUTOFF):
        raise ValueError("invalid benchmark request")
    if subprocess.check_output(["git", "-C", str(root), "branch", "--show-current"],
                               text=True).strip() != "lvr-formalmath-euler-opt":
        raise ValueError("branch")
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                               text=True).strip() != revision:
        raise ValueError("revision drift")
    if subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"], text=True):
        raise ValueError("dirty pinned checkout")
    env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    report = {"schema": "efast-ii-contribution-bench-receipt/v1", "revision": revision,
              "partition_commit": PARTITION_COMMIT, "proxy_only": True,
              "net_eligible_pairs": 0, "production_rate": None, "admission": "not_granted",
              "target_toolchain": TARGET_TOOLCHAIN, "target_validated": False,
              "resource_request": {"cpus": 2, "memory_mib": 4096, "seconds": 600, "gpus": 0},
              "started_utc": datetime.fromtimestamp(started, timezone.utc).isoformat(),
              "stage": STAGE, "inputs": {relative: file_sha(root / relative) for relative in INPUT_FILES},
              "ok": False}
    STAGE = "controls"
    report["stage"] = STAGE
    controls = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                               "-s", "tests", "-p", "test_efast_ii_contribution_bench.py", "-v"],
                              cwd=root, env=env, text=True, capture_output=True, timeout=120)
    match = re.search(r"Ran (\d+) tests?", controls.stderr)
    report["controls"] = {"returncode": controls.returncode,
                          "tests": int(match.group(1)) if match else 0,
                          "passed": bool(controls.returncode == 0 and match
                                         and int(match.group(1)) == 4
                                         and re.search(r"(?m)^OK$", controls.stderr)),
                          "stdout_sha256": hashlib.sha256(controls.stdout.encode()).hexdigest(),
                          "stderr_sha256": hashlib.sha256(controls.stderr.encode()).hexdigest()}
    if not report["controls"]["passed"]:
        report["stage"] = "failed"
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        write_receipt(receipt_path, report)
        return 1
    STAGE = "benchmark"
    report["stage"] = STAGE
    report.update(run_benchmark(roots, depth, rounds))
    report["stage"] = "complete"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report["full_submission_seconds"] = round(time.time() - int(os.environ["EOPT_SUBMITTED_UTC"]), 6)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    report["coordinator_cpu_seconds"] = round(usage.ru_utime + usage.ru_stime, 6)
    report["peak_rss_mib"] = round(usage.ru_maxrss / 1024, 3)
    write_receipt(receipt_path, report)
    return 0


def entrypoint():
    global STAGE
    try:
        return main()
    except Exception as error:
        root = Path(os.environ.get("EOPT_ROOT", ".")).resolve()
        path = Path(os.environ.get("EOPT_RECEIPT",
                                   str(root / ".work" / "eopt-contribution-bench-unhandled.json")))
        write_receipt(path, {"schema": "efast-ii-contribution-bench-receipt/v1",
                             "revision": os.environ.get("EOPT_REVISION"),
                             "partition_commit": PARTITION_COMMIT, "proxy_only": True,
                             "net_eligible_pairs": 0, "production_rate": None,
                             "admission": "not_granted", "target_validated": False,
                             "stage": STAGE, "error_type": type(error).__name__,
                             "finished_utc": datetime.now(timezone.utc).isoformat(), "ok": False})
        return 1


if __name__ == "__main__":
    raise SystemExit(entrypoint())
