import unittest

from lean_corpus.track_e.formalmath_production import Allocation, window


class WallClock(unittest.TestCase):
    def test_concurrent_intervals(self):
        jobs = [Allocation(0, 2, 8, 2, 12), Allocation(1, 4, 5, 3, 15),
                Allocation(9, 10, 11, 1, 8, True), Allocation(11, None, None, 4, 9)]
        r = window(1, 13, jobs, verified={1, 2}, screening_ready={1, 3}, admitted={1})
        self.assertEqual(r["seconds"], dict(running=7, queued_only=4, idle=1, failed_only=1))
        self.assertEqual(r["peak_mib"], 27)
        self.assertEqual(r["peak_cpus"], 5)
        self.assertEqual(r["allocated_cpu_seconds"], 16)
        self.assertEqual(r["per_hour"], dict(verified=600, screening_ready=600, admitted=300))

    def test_no_admission_without_both_checks(self):
        with self.assertRaises(ValueError):
            window(0, 1, [], verified={2}, screening_ready={1}, admitted={1})

    def test_trim_to_window(self):
        r = window(4, 6, [Allocation(0, 1, None, 4, 9), Allocation(6, 8, None, 1, 8)],
                   verified=set(), screening_ready=set(), admitted=set())
        self.assertEqual(r["active_fraction"], 1)
        self.assertEqual(r["allocated_cpu_seconds"], 8)
