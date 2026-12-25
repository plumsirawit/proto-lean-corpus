"""Lightweight controls for the public scaling driver; no Lean invocation."""

import asyncio
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "efast_ii_scaling", Path(__file__).parents[1] / "scripts" / "efast_ii_scaling.py")
scaling = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scaling)


def acceptance_line(ordinal, names):
    return "EFAST_II_ACCEPT " + json.dumps({"ordinal": ordinal, "names": names})


def fake_record(index, **changes):
    row = {"index": index, "id": f"calibration-{index:04d}", "pool": 0, "slot": 0,
           "worker_instance": "0:0", "batch": None, "submitted": 1.0,
           "start": 2.0 + index / 100, "finish": 2.1 + index / 100,
           "wall_seconds": 0.1, "queue_wait_seconds": 1.0 + index / 100,
           "passed": True, "hold": None, "stdout_sha256": "same",
           "cpu_seconds": 0.08, "peak_rss_mib": 100.0}
    row.update(changes)
    return row


class ScalingControls(unittest.TestCase):
    def test_01_acceptance_shape_and_process_failures(self):
        lines = [acceptance_line(0, [scaling.NAMES[0]]),
                 acceptance_line(1, [scaling.NAMES[1]]),
                 acceptance_line(2, scaling.NAMES[2:])]
        result = scaling.acceptance("\n".join(lines) + "\n", "", 0, False)
        self.assertTrue(result["passed"])
        self.assertEqual(result["acceptance_records"], 3)
        self.assertEqual(result["inductive_members"], 3)
        self.assertFalse(scaling.acceptance("\n".join(lines), "error", 0, False)["passed"])
        self.assertFalse(scaling.acceptance("\n".join(lines), "", 1, False)["passed"])
        self.assertFalse(scaling.acceptance(lines[0], "", 0, False)["passed"])
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "fake-lean"
            fake.write_text("""#!/bin/sh
for last; do :; done
[ "$last" = "tests/fixtures/formalmath_dependency.lean" ] || exit 7
[ -f tests/fixtures/formalmath_dependency.lean ] || exit 8
[ -f lean-toolchain ] || exit 9
printf '%s\\n' 'EFAST_II_ACCEPT {"ordinal":0,"names":["EFastIIDependencyFixture.first"]}'
printf '%s\\n' 'EFAST_II_ACCEPT {"ordinal":1,"names":["EFastIIDependencyFixture.second"]}'
printf '%s\\n' 'EFAST_II_ACCEPT {"ordinal":2,"names":["EFastIIDependencyFixture.Box","EFastIIDependencyFixture.Box.rec","EFastIIDependencyFixture.Box.mk"]}'
""")
            fake.chmod(0o755)
            project = Path(__file__).parents[1]
            config = {"job_local": root / "job", "fixture": project / scaling.FIXTURE,
                      "toolchain": project / "lean-toolchain",
                      "time_executable": Path("/usr/bin/time"), "lean_executable": fake,
                      "env": dict(os.environ), "stop_path": str(root / "STOP"),
                      "cutoff": time.time() + 60}
            (root / "job").mkdir()
            item = {"index": 0, "id": "fake", "pool": 0, "slot": 0,
                    "worker_instance": "0:0", "batch": None,
                    "submitted": time.monotonic()}
            record = asyncio.run(scaling.run_task(config, item))
            self.assertEqual(record["returncode"], 0)
            self.assertEqual(record["acceptance_records"], 3)
            self.assertEqual(record["hold"], "output_drift")
            self.assertTrue(record["timing_record_passed"])
            self.assertLessEqual(record["start"], record["process_start"])
            self.assertLessEqual(record["process_start"], record["finish"])
            self.assertGreaterEqual(record["service_wall_seconds"], record["wall_seconds"])
            self.assertEqual(scaling.file_sha(root / "job" / "task-0000" / scaling.FIXTURE),
                             scaling.FIXTURE_SHA256)

    def test_02_duration_and_logical_queue_summaries(self):
        self.assertEqual(scaling.percentile([4, 1, 3, 2], 0.95), 4)
        self.assertEqual(scaling.percentile([4, 1, 3, 2], 0.5), 2)
        rows = [fake_record(0, submitted=0.0, start=1.0, finish=2.0),
                fake_record(1, submitted=0.0, start=2.0, finish=3.0)]
        result = scaling.queue_summary(rows)
        self.assertEqual(result["logical_max"], 2)
        self.assertAlmostEqual(result["logical_mean"], 1.0)
        self.assertEqual(result["wait_seconds"]["max"], 1.01)
        self.assertEqual(scaling.parse_timing(
            "Command exited with non-zero status 1\nEOPT_TIME 1.25 2.5 2048\n"),
            (3.75, 2.0))
        with self.assertRaises(ValueError):
            scaling.parse_timing("Command exited with non-zero status 1\n")

    def test_03_continuous_replenishes_four_balanced_pools(self):
        active = 0
        maximum = 0
        lock = asyncio.Lock()

        async def runner(config, item):
            nonlocal active, maximum
            async with lock:
                active += 1
                maximum = max(maximum, active)
            await asyncio.sleep(0.002)
            async with lock:
                active -= 1
            now = time.monotonic()
            return fake_record(item["index"], pool=item["pool"], slot=item["slot"],
                               worker_instance=item["worker_instance"], submitted=item["submitted"],
                               start=now - 0.002, finish=now)

        async def run():
            return await scaling.continuous({"workers": 8, "pools": 4},
                                            [{"index": i, "id": str(i)} for i in range(32)],
                                            runner=runner)

        records, metadata = asyncio.run(run())
        self.assertEqual(len(records), 32)
        self.assertEqual({row["index"] for row in records}, set(range(32)))
        self.assertEqual([sum(row["pool"] == pool for row in records) for pool in range(4)],
                         [8, 8, 8, 8])
        self.assertLessEqual(maximum, 8)
        self.assertEqual(metadata["worker_lifetime"], "arm")

        async def failing_runner(config, item):
            if item["index"] == 0:
                raise ValueError("synthetic worker failure")
            now = time.monotonic()
            return fake_record(item["index"], submitted=item["submitted"],
                               start=now - 0.001, finish=now)

        async def fail_one():
            return await scaling.continuous({"workers": 8, "pools": 1},
                                            [{"index": i, "id": str(i)} for i in range(8)],
                                            runner=failing_runner)

        held, _ = asyncio.run(fail_one())
        self.assertEqual(len(held), 8)
        self.assertEqual(sum(row["hold"] == "worker_exception" for row in held), 1)
        summary = scaling.summarize(held, {"workers": 8, "steady_trim": 0.1},
                                    0.0, 0.0, max(row["finish"] for row in held) + 1)
        self.assertEqual(summary["holds"], {"worker_exception": 1})

    def test_04_batch_waits_at_each_barrier(self):
        active = 0
        maximum = 0
        lock = asyncio.Lock()

        async def runner(config, item):
            nonlocal active, maximum
            async with lock:
                active += 1
                maximum = max(maximum, active)
            await asyncio.sleep(0.002)
            async with lock:
                active -= 1
            now = time.monotonic()
            return fake_record(item["index"], worker_instance=item["worker_instance"],
                               batch=item["batch"], submitted=item["submitted"],
                               start=now - 0.002, finish=now)

        async def run():
            return await scaling.batch({"workers": 8, "pools": 1},
                                       [{"index": i, "id": str(i)} for i in range(16)],
                                       runner=runner)

        records, metadata = asyncio.run(run())
        self.assertEqual(metadata["batches"], 2)
        self.assertEqual(metadata["worker_lifetime"], "batch")
        self.assertLessEqual(maximum, 8)
        first = [row for row in records if row["batch"] == 0]
        second = [row for row in records if row["batch"] == 1]
        self.assertEqual((len(first), len(second)), (8, 8))
        self.assertLessEqual(max(row["finish"] for row in first),
                             min(row["start"] for row in second))

        async def partial():
            return await scaling.batch({"workers": 8, "pools": 1},
                                       [{"index": i, "id": str(i)} for i in range(10)],
                                       runner=runner)

        partial_records, partial_metadata = asyncio.run(partial())
        self.assertEqual(len(partial_records), 10)
        self.assertEqual(partial_metadata["batch_sizes"], [8, 2])
        self.assertEqual(partial_metadata["final_batch_size"], 2)

    def test_05_proxy_counts_never_become_eligible_rates(self):
        rows = [fake_record(i, start=2.0 + i, finish=2.5 + i,
                            submitted=1.0 + i / 10) for i in range(8)]
        result = scaling.summarize(rows, {"workers": 8, "steady_trim": 0.1},
                                   0.0, 1.0, 11.0)
        self.assertEqual(result["completed_executions"], 8)
        self.assertEqual(result["unique_input_identities"], 1)
        self.assertEqual(result["distinct_verified_matches"], 0)
        self.assertEqual(result["net_eligible_pairs"], 0)
        self.assertIsNone(result["production_rate"])
        self.assertTrue(result["output_parity"])
        self.assertEqual(result["steady_state"]["proxy_process_completions_per_hour"], 3840.0)
        self.assertEqual(result["steady_state"]["rate_basis"], "trimmed_service_interval")
        self.assertEqual(result["steady_state"]["trim_fraction_each_end"], 0.1)
        self.assertTrue(result["steady_state"]["common_window_complete"])
        self.assertTrue(result["sustained_requirement_met"])
        self.assertEqual(result["steady_state"]["distinct_verified_matches_per_hour"], 0)

        window_rows = []
        for index in range(8):
            start = 1.0 + index * 30.0
            window_rows.append(fake_record(index, submitted=0.0, start=start,
                                           finish=start + 1.0, wall_seconds=1.0,
                                           service_wall_seconds=1.0))
        window_config = {"workers": 8, "steady_trim": 0.1, "sustained_seconds": 210,
                         "steady_start_seconds": 15, "steady_window_seconds": 180}
        windowed = scaling.summarize(window_rows, window_config, 0.0, 0.0, 213.0)
        self.assertEqual(windowed["execution_seconds"], 211.0)
        self.assertTrue(windowed["sustained_requirement_met"])
        self.assertEqual(windowed["steady_state"]["rate_basis"], "fixed_completion_window")
        self.assertIsNone(windowed["steady_state"]["trim_fraction_each_end"])
        self.assertEqual(windowed["steady_state"]["window_start_offset_seconds"], 15)
        self.assertEqual(windowed["steady_state"]["window_seconds"], 180.0)
        self.assertEqual(windowed["steady_state"]["completion_count"], 6)
        self.assertEqual(windowed["steady_state"]["proxy_process_completions_per_hour"], 120.0)
        self.assertTrue(windowed["steady_state"]["common_window_complete"])
        incomplete = scaling.summarize(window_rows[:2], window_config, 0.0, 0.0, 33.0)
        self.assertFalse(incomplete["sustained_requirement_met"])
        self.assertFalse(incomplete["steady_state"]["common_window_complete"])
        self.assertIsNone(incomplete["steady_state"]["proxy_process_completions_per_hour"])

    def test_06_config_rejects_imbalance_and_accounting_drift(self):
        revision = "a" * 40
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / ".work").mkdir()
            env = {"EOPT_ROOT": str(root), "EOPT_REVISION": revision,
                   "EOPT_RECEIPT": str(root / ".work" / "receipt.json"),
                   "EOPT_JOB_LOCAL": str(root / ".work" / "job"), "EOPT_WORKERS": "8",
                   "EOPT_SCHEDULE": "continuous", "EOPT_TASKS": "16", "EOPT_POOLS": "1",
                   "EOPT_ARM": "strong-8", "EOPT_ROUND": "forward",
                   "EOPT_SUBMITTED_UTC": str(int(time.time()) - 2),
                   "EOPT_ALLOCATION_START_UTC": str(int(time.time()) - 1),
                   "SLURM_CPUS_PER_TASK": "9"}

            def output(command, **kwargs):
                if "branch" in command:
                    return "lvr-formalmath-euler-opt\n"
                if "rev-parse" in command:
                    return revision + "\n"
                if "status" in command:
                    return ""
                raise AssertionError(command)

            with patch.object(scaling.subprocess, "check_output", side_effect=output):
                self.assertEqual(scaling.validate_config(env)[2:], (8, 16, 1))
                sustained = dict(env, EOPT_TASKS="3072", EOPT_SUSTAINED_SECONDS="210",
                                 EOPT_STEADY_START_SECONDS="15", EOPT_STEADY_WINDOW_SECONDS="180")
                self.assertEqual(scaling.validate_config(sustained)[2:], (8, 3072, 1))
                weak = dict(env, EOPT_TASKS="6144", EOPT_WORKERS="32",
                            SLURM_CPUS_PER_TASK="33")
                self.assertEqual(scaling.validate_config(weak)[2:], (32, 6144, 1))
                for key, value in (("EOPT_TASKS", "7"), ("EOPT_TASKS", "8193"),
                                   ("EOPT_WORKERS", "4"), ("SLURM_CPUS_PER_TASK", "8"),
                                   ("EOPT_STEADY_START_SECONDS", "15"),
                                   ("EOPT_JOB_LOCAL", str(root / "job"))):
                    with self.subTest(key=key):
                        changed = dict(env, **{key: value})
                        with self.assertRaises(ValueError):
                            scaling.validate_config(changed)
                for key, value in (("EOPT_SUSTAINED_SECONDS", "194"),
                                   ("EOPT_SUSTAINED_SECONDS", "-1"),
                                   ("EOPT_SUSTAINED_SECONDS", "1801"),
                                   ("EOPT_STEADY_START_SECONDS", "31"),
                                   ("EOPT_STEADY_WINDOW_SECONDS", "0")):
                    with self.subTest(sustained_key=key, value=value):
                        changed = dict(sustained, **{key: value})
                        with self.assertRaises(ValueError):
                            scaling.validate_config(changed)


if __name__ == "__main__":
    unittest.main()
