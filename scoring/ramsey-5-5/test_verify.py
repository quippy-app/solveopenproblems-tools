"""Exercise the isolated command-line verifier and check its exact score."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
PROBLEM = json.loads((HERE / "problem.json").read_text())


class VerifierTests(unittest.TestCase):
    def run_verifier(self, submission):
        run = subprocess.run(
            [sys.executable, "-I", str(HERE / "verify.py")],
            input=submission, capture_output=True, timeout=60,
        )
        self.assertEqual(run.returncode, 0, run.stderr.decode())
        self.assertEqual(run.stderr, b"")
        self.assertEqual(len(run.stdout.splitlines()), 1)
        return json.loads(run.stdout)

    def assert_valid(self, submission, score):
        result = self.run_verifier(submission)
        self.assertIs(result["valid"], True, result)
        self.assertEqual(result["score"], score)

    def assert_invalid(self, submission, message):
        result = self.run_verifier(submission)
        self.assertIs(result["valid"], False, result)
        self.assertIsNone(result["score"])
        self.assertIn(message, result["message"])

    def test_oversized(self):
        limit = PROBLEM["submission"]["maxBytes"]
        self.assert_invalid(b"0" * (limit + 1), "byte limit")

    def test_malformed(self):
        self.assert_invalid(b'2\n0 x\n', 'decimal')

    def test_wrong_size(self):
        self.assert_invalid(b'0\n', 'out of range')

    def test_property(self):
        self.assert_invalid(b'5\n0 1\n0 2\n0 3\n0 4\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n', 'forbidden clique')

    def test_independent(self):
        self.assert_invalid(b'5\n', 'forbidden independent set')

    def test_valid(self):
        self.assert_valid(b'1\n', 1)

    def test_baseline(self):
        best = PROBLEM["best"]
        self.assert_valid((HERE / best["baseline"]).read_bytes(), best["value"])
