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
            (b'', 'one decimal'),
            (b'-1', 'one decimal'),
            (b'1 2', 'one decimal'),
            (b'0', 'range'),
            (b'7441570001851253078325058335638671688100341854913', 'range'),
            (b'1', 'does not map'),
        )
        for raw, message in cases:
            with self.subTest(raw=raw):
                self.assert_invalid(raw, message)

    def test_tiny_construction(self):
        ns = runpy.run_path(str(HERE / "verify.py"))
        self.assertEqual(ns["verify"](b"2", (17, 2, 19, (5, 1), (6, 3))), 0)

    def test_published_points(self):
        ns = runpy.run_path(str(HERE / "verify.py"))
        prime, a, b, order = (ns[key] for key in ("FIELD", "A", "B", "ORDER"))
        self.assertNotEqual((4 * a ** 3 + 27 * b ** 2) % prime, 0)
        for point in (ns["BASE"], ns["TARGET"]):
            x, y = point
            self.assertTrue(0 <= x < prime and 0 <= y < prime)
            self.assertEqual((y * y - x ** 3 - a * x - b) % prime, 0)
            self.assertIsNone(ns["multiply"](order, point, prime, a))
