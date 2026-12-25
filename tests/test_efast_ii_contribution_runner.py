"""Lightweight negative controls for the public contribution receipt runner."""

import hashlib
import importlib.util
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

SPEC = importlib.util.spec_from_file_location(
    "efast_ii_contribution_check",
    Path(__file__).parents[1] / "scripts" / "efast_ii_contribution_check.py")
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class ContributionRunnerControls(unittest.TestCase):
    def test_01_unit_parser_fails_closed(self):
        passed = SimpleNamespace(returncode=0, stderr="Ran 12 tests in 0.1s\n\nOK\n")
        self.assertEqual(runner.check_unit_output(passed, 12),
                         {"passed": True, "tests": 12, "expected_tests": 12})
        for output, expected in (
            (SimpleNamespace(returncode=1, stderr="Ran 12 tests\nFAILED\n"), 12),
            (SimpleNamespace(returncode=0, stderr="Ran 11 tests\nOK\n"), 12),
            (SimpleNamespace(returncode=0, stderr="Ran 12 tests\n"), 12),
            (None, 12),
        ):
            with self.subTest(output=output):
                self.assertFalse(runner.check_unit_output(output, expected)["passed"])

    def test_02_execute_preserves_status_and_hashes_without_raw_output(self):
        root = Path(__file__).parents[1]
        command = [sys.executable, "-B", "-c",
                   "import sys; print('public'); print('diagnostic', file=sys.stderr)"]
        record, output = runner.execute("synthetic", command, root=root,
                                        env=dict(os.environ), timeout=30)
        self.assertEqual(record["returncode"], 0)
        self.assertFalse(record["timeout"])
        self.assertEqual(record["stdout_sha256"], hashlib.sha256(b"public\n").hexdigest())
        self.assertEqual(record["stderr_sha256"], hashlib.sha256(b"diagnostic\n").hexdigest())
        self.assertNotIn("public", str(record))
        self.assertNotIn("diagnostic", str(record))
        self.assertEqual(output.returncode, 0)
        failed, _ = runner.execute("synthetic-failure",
                                   [sys.executable, "-B", "-c", "raise SystemExit(3)"],
                                   root=root, env=dict(os.environ), timeout=30)
        self.assertEqual(failed["returncode"], 3)

    def test_03_command_order_is_exact_and_reversible(self):
        forward = runner.command_plan("forward")
        reverse = runner.command_plan("reverse")
        labels = ["python_runner", "python_development", "python_holdout"]
        self.assertEqual([row[0] for row in forward], labels)
        self.assertEqual([row[0] for row in reverse], list(reversed(labels)))
        self.assertEqual([row[1] for row in reverse], list(reversed([row[1] for row in forward])))
        self.assertEqual(set(runner.COMMAND_TEXT), set(labels))
        forward_v2 = runner.command_plan("forward", "v2")
        reverse_v2 = runner.command_plan("reverse", "v2")
        self.assertIn("test_formalmath_contribution_holdout_v2.py", forward_v2[-1][1])
        self.assertEqual([row[1] for row in reverse_v2],
                         list(reversed([row[1] for row in forward_v2])))
        with self.assertRaises(ValueError):
            runner.command_plan("sideways")
        with self.assertRaises(ValueError):
            runner.command_plan("forward", "v3")

    def test_04_frozen_holdout_and_input_inventory(self):
        root = Path(__file__).parents[1]
        self.assertEqual(runner.EXPECTED,
                         {"python_runner": 4, "python_development": 12, "python_holdout": 8})
        self.assertEqual(runner.file_sha(root / runner.FROZEN_HOLDOUT),
                         runner.FROZEN_HOLDOUT_SHA256)
        self.assertEqual(len(runner.INPUT_FILES), len(set(runner.INPUT_FILES)))
        for relative in runner.INPUT_FILES:
            with self.subTest(relative=relative):
                self.assertTrue((root / relative).is_file())
        config = runner.configuration("v2")
        self.assertEqual(config["expected"]["python_holdout"], 16)
        self.assertEqual(config["holdout"], runner.FROZEN_HOLDOUT_V2)
        self.assertEqual(runner.file_sha(root / config["holdout"]), config["holdout_sha256"])
        self.assertIn(runner.FROZEN_HOLDOUT, config["input_files"])
        self.assertIn(runner.FROZEN_HOLDOUT_V2, config["input_files"])
        self.assertEqual(len(config["input_files"]), len(set(config["input_files"])))
        for relative in config["input_files"]:
            with self.subTest(v2_relative=relative):
                self.assertTrue((root / relative).is_file())
        with self.assertRaises(ValueError):
            runner.configuration("v3")


if __name__ == "__main__":
    unittest.main()
