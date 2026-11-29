"""Exercise isolated execution, hostile input and exact scoring."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
PROBLEM = json.loads((HERE / "problem.json").read_text())


class VerifyTests(unittest.TestCase):
    def run_verifier(self, raw):
        result = subprocess.run(
            [sys.executable, "-I", str(HERE / "verify.py")],
            input=raw, capture_output=True, check=True, timeout=60,
        )
        self.assertEqual(result.stderr, b"")
        self.assertEqual(len(result.stdout.splitlines()), 1)
        return json.loads(result.stdout)

    def assert_invalid(self, raw, message):
        result = self.run_verifier(raw)
        self.assertIs(result["valid"], False, result)
        self.assertIsNone(result["score"])
        self.assertIn(message, result["message"])

    def test_oversize(self):
        self.assert_invalid(b"0" * (PROBLEM["submission"]["maxBytes"] + 1), "byte limit")

    def test_binary(self):
        self.assert_invalid(b"\xff\x00\n", "ASCII")

    def test_invalid_constructions(self):
        cases = (
            (b'', 'exactly'),
            (b'x 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n', 'base integers'),
            (b'0 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n', 'nonzero'),
            (b'1 12\n12 1\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n', 'distinct'),
            (b'1 12\n1 2\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n1 12\n', 'same sum'),
        )
        for raw, message in cases:
            with self.subTest(raw=raw):
                self.assert_invalid(raw, message)

    def test_tiny_construction(self):
        ns = runpy.run_path(str(HERE / "verify.py"))
        self.assertEqual(ns["verify"](b"1 12\n9 10", 2), 1729)

    def test_published_baseline(self):
        best = PROBLEM["best"]
        result = self.run_verifier((HERE / best["baseline"]).read_bytes())
        self.assertIs(result["valid"], True, result)
        self.assertEqual(result["score"], int(best["value"]))
