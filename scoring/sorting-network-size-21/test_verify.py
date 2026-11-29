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
        self.assert_invalid(b'x 1\n', 'decimal')

    def test_wrong_size(self):
        self.assert_invalid(b'', 'number of comparators')

    def test_property(self):
        self.assert_invalid(b'0 1\n0 2\n', 'unsorted')

    def test_range(self):
        self.assert_invalid(b'0 0\n', 'distinct')

    def test_valid(self):
        wires = 21
        # Independent bubble-sort network for the full wire count.
        rows = [f"{i} {i + 1}\n" for end in range(wires - 1, 0, -1)
                for i in range(end)]
        self.assert_valid("".join(rows).encode(), wires * (wires - 1) // 2)

    def test_baseline(self):
        best = PROBLEM["best"]
        self.assert_valid((HERE / best["baseline"]).read_bytes(), best["value"])

    def test_tiny_sorter(self):
        import runpy

        sorts = runpy.run_path(str(HERE / "verify.py"))["sorts"]
        self.assertTrue(sorts(2, [(0, 1)]))
        self.assertFalse(sorts(2, []))

    def test_missing_final_comparator(self):
        baseline = (HERE / PROBLEM["best"]["baseline"]).read_bytes().splitlines()
        self.assert_invalid(b"\n".join(baseline[:-1]), "unsorted")
