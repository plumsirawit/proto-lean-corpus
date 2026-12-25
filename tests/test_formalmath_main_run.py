import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from formalmath_main_run import compare_main, growth, ORDER


class MainRun(unittest.TestCase):
    def setUp(self):
        self.base = dict(plan="plan", counts={"match": 10}, verified=5, oracle="ok")
        self.pins = dict(reference="a"*64, indexed="b"*64, expected_result="c"*64)
        self.arms = {
            k: dict(self.base, fresh=True, eligible=0, uses=[], cpu=11,
                    wall=120 if k.startswith("R") else 110,
                    executable=("a" if k.startswith("R") else "b")*64,
                    result="c"*64, controls_passed=True, full_path_measured=True)
            for k in ORDER
        }

    def test_measured_gain_below_old_cutoff(self):
        self.assertEqual(compare_main(self.arms, self.base, **self.pins)["selected"], "b"*64)
        for wall in (120, 125):
            self.arms["AB2"]["wall"] = wall
            self.assertEqual(compare_main(self.arms, self.base, **self.pins)["selected"], "a"*64)

    def test_invalid_comparison(self):
        for change in (dict(controls_passed=False), dict(executable="a"*64),
                       dict(full_path_measured=False), dict(result="d"*64),
                       dict(oracle="drift"), dict(eligible=1), dict(wall=float("nan"))):
            arms = copy.deepcopy(self.arms)
            arms["AB1"].update(change)
            with self.assertRaises(ValueError):
                compare_main(arms, self.base, **self.pins)
        with self.assertRaises(ValueError):
            compare_main(dict(reversed(list(self.arms.items()))), self.base, **self.pins)

    def test_restoration_backlog_and_suspensions(self):
        r = growth(0, 3600, opening={1, 2, 3}, history={1, 2, 3, 4}, staged={5},
                   live={1, 4, 5, 6}, fresh_ready={5, 6, 7}, first_admitted={5, 6, 7})
        self.assertEqual((r["net"], r["live_delta"], r["other_additions"]), (-1, 1, 2))
        self.assertEqual((r["screening_ready"], r["fresh_admitted"], r["removed"]), (2, 1, 2))

    def test_six_hours_include_idle(self):
        new = set(range(60000))
        args = dict(opening=set(), history=set(), live=new, staged=set(),
                    first_admitted=new, fresh_ready=set(range(120000)))
        r = growth(0, 21600, **args)
        self.assertTrue(r["meets_rate"] and r["meets_ready_rate"])
        self.assertFalse(growth(0, 21601, **args)["meets_rate"])
        for change in (dict(history={1}), dict(live=new | {-1}), dict(opening={1})):
            with self.assertRaises(ValueError):
                growth(0, 21600, **dict(args, **change))
