"""Run the standalone verifier and check its score and rejection messages."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
PROBLEM = json.loads((HERE / "problem.json").read_text())
verify = runpy.run_path(str(HERE / "verify.py"))["verify"]


class VerifierTests(unittest.TestCase):
    def run_verifier(self, data):
        run = subprocess.run(
            [sys.executable, "-I", str(HERE / "verify.py")],
            input=data, capture_output=True, check=True, timeout=60,
        )
        self.assertEqual(run.stderr, b"")
        self.assertEqual(len(run.stdout.splitlines()), 1)
        return json.loads(run.stdout)

    def assert_invalid(self, data, message):
        result = self.run_verifier(data)
        self.assertIs(result["valid"], False, result)
        self.assertIsNone(result["score"])
        self.assertIn(message, result["message"])

    def test_oversize(self):
        self.assert_invalid(b"0" * (PROBLEM["submission"]["maxBytes"] + 1), "byte limit")

    def test_binary(self):
        self.assert_invalid(b"\xff\x00\n", "ASCII")

    def test_baseline(self):
        result = self.run_verifier((HERE / "baseline.txt").read_bytes())
        self.assertIs(result["valid"], True, result)
        self.assertEqual(result["score"], PROBLEM["best"]["value"])

    def test_empty(self):
        self.assert_invalid(b"", "number of terms")

    def test_denominator(self):
        self.assert_invalid(b"0\n1 1 1\n", "positive denominator")

    def test_missing_coefficients(self):
        self.assert_invalid(b"1\n1 1 1\n", "coefficient vectors")

    def test_huge_coefficient(self):
        count = 50
        self.assert_invalid(b"1\n" + b"9" * 13 + b" 1" * (count - 1), "invalid numerator")

    def test_zero_factor(self):
        self.assert_invalid(b"1\n" + b"0 " * 50, "zero factor")

    def test_tiny_scalar_product(self):
        self.assertEqual(verify(b"2\n4 1 2\n", shape=(1, 1, 1)), 1)
        with self.assertRaisesRegex(ValueError, "do not sum"):
            verify(b"1\n1 1 2\n", shape=(1, 1, 1))
