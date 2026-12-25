"""Lightweight controls for the deterministic public contribution benchmark."""

from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location(
    "efast_ii_contribution_bench",
    Path(__file__).parents[1] / "scripts" / "efast_ii_contribution_bench.py")
bench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)


class ContributionBenchControls(unittest.TestCase):
    def test_01_semantics_and_result_determinism(self):
        first = bench.run_benchmark(roots=2, depth=8, rounds=2)
        second = bench.run_benchmark(roots=2, depth=8, rounds=2)
        self.assertTrue(first["ok"])
        self.assertEqual(first["workload_sha256"], second["workload_sha256"])
        self.assertEqual(first["result_sha256"], second["result_sha256"])
        self.assertEqual(first["marked_calls"], 4)
        self.assertEqual(first["assessment_calls"], 8)
        self.assertEqual(first["status_counts"], {
            "consumed": 4,
            "positive_use_with_failed_continuation": 4,
            "redundant_noop": 4,
        })
        self.assertGreater(first["wall_seconds"], 0)
        self.assertGreater(first["cpu_seconds"], 0)

    def test_02_inputs_and_returned_records_are_not_aliases(self):
        row = bench.generate_workload(roots=1, depth=8)[0]
        snapshot = deepcopy(row)
        traced = bench.marked_use(row["marked"], row["original"], row["marker"],
                                  source=bench.SOURCE, span=bench.SPAN)
        self.assertEqual(traced, row["traced"])
        traced["visible_markers"].append("forged")
        repeated = bench.marked_use(row["marked"], row["original"], row["marker"],
                                    source=bench.SOURCE, span=bench.SPAN)
        self.assertEqual(repeated, row["traced"])
        failed = bench.assess_contribution(row["original_receipt"],
                                           row["failed_receipt"], repeated)
        complete = bench.assess_contribution(row["original_receipt"],
                                             row["complete_receipt"], repeated)
        self.assertEqual(failed["status"], "candidate")
        self.assertEqual(complete["reason"], "redundant_noop")
        self.assertEqual(row, snapshot)

    def test_03_negative_roots_holds_and_exact_alpha_stay_closed(self):
        row = bench.generate_workload(roots=1, depth=8)[0]
        wrong = bench.marked_use(row["marked"], row["original"], "other",
                                 source=bench.SOURCE, span=bench.SPAN)
        self.assertEqual(wrong["status"], "hold")
        held_receipt = deepcopy(row["original_receipt"])
        held_receipt["holds"] = ["rights-review"]
        held = bench.assess_contribution(held_receipt, row["failed_receipt"], row["traced"])
        self.assertEqual(held["status"], "hold")
        self.assertEqual(held["reason"], "inherited_hold")
        self.assertEqual(held["holds"], ["rights-review"])
        left = bench.lam("a", bench.bvar(0))
        right = bench.lam("b", bench.bvar(0))
        self.assertEqual(bench.compare_closed(left, left)["classification"], "exact")
        self.assertEqual(bench.compare_closed(left, right)["classification"], "alpha_verified")

    def test_04_bounds_and_percentiles(self):
        for roots, depth in ((0, 8), (65, 8), (1, 0), (1, 129)):
            with self.subTest(roots=roots, depth=depth):
                with self.assertRaises(ValueError):
                    bench.generate_workload(roots, depth)
        for rounds in (0, 513):
            with self.subTest(rounds=rounds):
                with self.assertRaises(ValueError):
                    bench.run_benchmark(roots=1, depth=8, rounds=rounds)
        wrapper = (Path(__file__).parents[1] / "scripts" / "efast_ii_contribution_bench.sbatch").read_text()
        self.assertIn('export PYTHONPATH="$EOPT_ROOT/src', wrapper)
        self.assertEqual(bench.percentile([1, 2, 3], 0.95), 3)
        self.assertEqual(bench.percentile([4, 1, 3, 2], 0.5), 2)
        self.assertIsNone(bench.percentile([], 0.95))


if __name__ == "__main__":
    unittest.main()
