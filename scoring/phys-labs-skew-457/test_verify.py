"""Exercise the CLI and check independent scores for a small and a full sequence."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
PROBLEM = json.loads((HERE / "problem.json").read_text())
LENGTH = PROBLEM["submission"]["maxBytes"] - 2


class VerifierTests(unittest.TestCase):
    def run_verifier(self, data):
        result = subprocess.run([sys.executable, "-I", str(HERE / "verify.py")],
                                input=data, capture_output=True, check=True, timeout=60)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(len(result.stdout.splitlines()), 1)
        return json.loads(result.stdout)

    def test_invalid_submissions(self):
        for data, message in (
            (b"", "exactly"),
            (b"1" * (LENGTH - 1), "exactly"),
            (b"1" * (LENGTH + 3), "byte limit"),
            (b"1" * (LENGTH - 1) + b"\x00", "must be 0 or 1"),
            (b"1" * (LENGTH - 2) + b"\n1", "must be 0 or 1"),
        ):
            with self.subTest(data=data):
                result = self.run_verifier(data)
                self.assertIs(result["valid"], False)
                self.assertIsNone(result["score"])
                self.assertIn(message, result["message"])

    def test_reject_non_skew_sequence(self):
        result = self.run_verifier(b"1" * LENGTH)
        self.assertIs(result["valid"], False)
        self.assertIsNone(result["score"])
        self.assertIn("skew-symmetry", result["message"])

    def test_tiny_sequence(self):
        energy = runpy.run_path(str(HERE / "verify.py"))["energy"]
        self.assertEqual(energy([1, 1, -1]), 1)

    def test_baseline(self):
        best = PROBLEM["best"]
        result = self.run_verifier((HERE / best["baseline"]).read_bytes())
        self.assertIs(result["valid"], True)
        self.assertEqual(result["score"], best["value"])
