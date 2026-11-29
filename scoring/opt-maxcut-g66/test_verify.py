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
        self.assert_invalid(b"", "one bit per vertex")

    def test_non_bit(self):
        vertices = json.loads((HERE / "instance.json").read_text())["vertices"]
        self.assert_invalid(b"2" * vertices, "0 or 1")

    def test_tiny_signed_graph(self):
        edges = [(1, 2, 4), (2, 3, 1), (1, 3, -2)]
        self.assertEqual(score(3, edges, b"011"), 2)
        self.assertEqual(score(3, edges, b"101"), 5)
        self.assertEqual(score(3, edges, b"000"), 0)
