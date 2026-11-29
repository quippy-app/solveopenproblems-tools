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

    def test_two_masks(self):
        self.assert_invalid(b"1 1\n", "three coefficient masks")

    def test_invalid_hex(self):
        self.assert_invalid(b"0x1 1 1\n", "hexadecimal")

    def test_invalid_range(self):
        self.assert_invalid(b"2000000000000 1 1\n", "fit the matrix")

    def test_zero_factor(self):
        self.assert_invalid(b"1 0 1\n", "nonzero")

    def test_wrong_tensor(self):
        self.assert_invalid(b"1 1 1\n", "do not sum")

    def test_tiny_product_and_cancellation(self):
        self.assertEqual(verify(b"1 1 1\n", side=1), 1)
        with self.assertRaisesRegex(ValueError, "do not sum"):
            verify(b"2 1 e\n2 1 e\n", side=2)
