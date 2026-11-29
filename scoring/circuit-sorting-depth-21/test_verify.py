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
        self.assert_invalid(b"", "layers")

    def test_odd_pair(self):
        self.assert_invalid(b"0 1 2\n", "pairs")

    def test_reused_wire(self):
        self.assert_invalid(b"0 1 1 2\n", "twice")

    def test_out_of_range(self):
        self.assert_invalid(b"0 99\n", "range")

    def test_unsorted(self):
        self.assert_invalid(b"0 1\n", "unsorted")

    def test_tiny_sorter(self):
        self.assertEqual(verify(b"0 1\n", wire_count=2), 1)

    def test_order_matters(self):
        self.assertEqual(verify(b"0 1\n1 2\n0 1\n", wire_count=3), 3)
        with self.assertRaisesRegex(ValueError, "unsorted"):
            verify(b"1 2\n0 1\n0 1\n", wire_count=3)
