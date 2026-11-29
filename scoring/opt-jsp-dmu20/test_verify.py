"""Exercise the isolated verifier and independently check its scoring rule."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


HERE = Path(__file__).resolve().parent
PROBLEM = json.loads((HERE / "problem.json").read_text())
score = runpy.run_path(str(HERE / "verify.py"))["score"]


class VerifierTests(unittest.TestCase):
    def run_verifier(self, data):
        run = subprocess.run(
            [sys.executable, "-I", str(HERE / "verify.py")],
            input=data, capture_output=True, check=True, timeout=60,
        )
        self.assertEqual(run.stderr, b"")
        self.assertEqual(len(run.stdout.splitlines()), 1)
        return json.loads(run.stdout)

    def assert_invalid(self, submission, reason):
        result = self.run_verifier(submission)
        self.assertIs(result["valid"], False)
        self.assertIsNone(result["score"])
        self.assertIn(reason, result["message"])

    def test_baseline(self):
        baseline = PROBLEM["best"]["baseline"]
        if baseline is None:
            self.assertFalse((HERE / "baseline.txt").exists())
            return
        result = self.run_verifier((HERE / baseline).read_bytes())
        self.assertIs(result["valid"], True)
        self.assertEqual(result["score"], PROBLEM["best"]["value"])

    def test_oversize(self):
        self.assert_invalid(b"0" * (PROBLEM["submission"]["maxBytes"] + 1), "byte limit")

    def test_binary(self):
        self.assert_invalid(b"\xff", "ASCII")

    def test_empty(self):
        self.assert_invalid(b"", "one row per operation")

    def test_negative_start(self):
        instance = json.loads((HERE / "instance.json").read_text())
        self.assert_invalid(b"0 -1\n" + b"0 0\n" * (len(instance["operations"]) - 1), "nonnegative")

    def test_missing_machine_option(self):
        instance = json.loads((HERE / "instance.json").read_text())
        self.assert_invalid(b"99999 0\n" + b"0 0\n" * (len(instance["operations"]) - 1), "unavailable")

    def test_tiny_schedule(self):
        instance = {"operations": [[[0, 3]], [[1, 2], [0, 1]], [[0, 4]]],
                    "precedences": [[0, 1]]}
        self.assertEqual(score(instance, [b"0 0", b"0 3", b"0 3"]), 7)
        self.assertEqual(score(instance, [b"0 4", b"1 7", b"0 0"]), 8)
        with self.assertRaisesRegex(ValueError, "predecessor"):
            score(instance, [b"0 0", b"0 2", b"0 3"])
        with self.assertRaisesRegex(ValueError, "overlap"):
            score(instance, [b"0 0", b"0 3", b"0 2"])
