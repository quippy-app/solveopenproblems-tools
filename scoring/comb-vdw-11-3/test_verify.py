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
        self.assert_invalid(b"", "length")

    def test_unknown_color(self):
        self.assert_invalid(b"aA\n", "alphabet")

    def test_multiline(self):
        self.assert_invalid(b"a\nb\n", "alphabet")

    def test_forbidden_pattern(self):
        self.assert_invalid(b"aaa\n", "equally spaced")

    def test_tiny_coloring(self):
        result = self.run_verifier(b"ab\n")
        self.assertIs(result["valid"], True, result)
        self.assertEqual(result["score"], 2)

    def test_nonconsecutive_progression(self):
        self.assert_invalid(b"abaca\n", "equally spaced")
