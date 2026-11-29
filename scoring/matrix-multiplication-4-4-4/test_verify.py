"""Exercise the isolated command-line verifier and check its exact score."""

from itertools import product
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
        self.assert_invalid(b'1\nx 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1\n', 'invalid numerator')

    def test_wrong_size(self):
        self.assert_invalid(b'1\n1 1\n', 'coefficient vectors')

    def naive_algorithm(self):
        m, n, p = 4, 4, 4
        # One term per scalar product in the textbook triple loop.
        rows = ["1"]
        for i, j, k in product(range(m), range(n), range(p)):
            term = [0] * (m*n + n*p + m*p)
            term[i*n + j] = 1
            term[m*n + j*p + k] = 1
            term[m*n + n*p + i*p + k] = 1
            rows.append(" ".join(map(str, term)))
        return ("\n".join(rows) + "\n").encode()

    def test_property(self):
        changed = self.naive_algorithm().replace(b"1 0", b"2 0", 1)
        self.assert_invalid(changed, "do not sum")

    def test_zero_factor(self):
        self.assert_invalid(b'1\n0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n', 'zero factor')

    def test_valid(self):
        self.assert_valid(self.naive_algorithm(), 64)

    def test_baseline(self):
        best = PROBLEM["best"]
        self.assert_valid((HERE / best["baseline"]).read_bytes(), best["value"])

    def test_tiny_tensor(self):
        import runpy

        check_tensor = runpy.run_path(str(HERE / "verify.py"))["check_tensor"]
        terms = [[[(0, (0, 1))], [(0, (0, -1))], [(0, (1, 0))]]]
        self.assertTrue(check_tensor(1, 1, 1, 1, terms))
        self.assertFalse(check_tensor(1, 1, 1, 2, terms))
