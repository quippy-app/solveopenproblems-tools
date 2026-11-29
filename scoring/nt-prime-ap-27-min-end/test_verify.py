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
            (b'', 'first line'),
            (b'x 2', 'decimal'),
            (b'3 0', 'step must be positive'),
            (b'3 3', 'composite'),
            (b'13407807929942597099574024998205846127479365820592393377723561443721764030073546976801874298166903427690031858186486050853753882811946569946433649006084096 2', '512'),
        )
        for raw, message in cases:
            with self.subTest(raw=raw):
                self.assert_invalid(raw, message)

    def test_tiny_construction(self):
        ns = runpy.run_path(str(HERE / "verify.py"))
        self.assertEqual(ns["verify"](b"3 2", length=3), 7)

    def test_published_baseline(self):
        best = PROBLEM["best"]
        result = self.run_verifier((HERE / best["baseline"]).read_bytes())
        self.assertIs(result["valid"], True, result)
        self.assertEqual(result["score"], int(best["value"]))

    def test_exact_prime_proofs(self):
        ns = runpy.run_path(str(HERE / "verify.py"))
        proof = ns["certified_primes"]
        # A Proth prime with a single prime power bigger than its square root.
        n = 461168601842738790401
        self.assertEqual(proof([f"{n} 3 2^64".encode()], n), {n})
        for row, message in (
            (f"{n} 2 2^64", "congruences"),
            (f"{n} 3 2^63", "exactly"),
            (f"{n} 3 5^2", "square root"),
            (f"{n} 3 25^1", "proven prime"),
            (f"{n} 3 2^9999", "out of range"),
        ):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, message):
                    proof([row.encode()], n)
        self.assertFalse(ns["is_prime64"](3825123056546413051))

    def test_prime_proof_dependency(self):
        ns = runpy.run_path(str(HERE / "verify.py"))
        q = 461168601842738790401
        n = 8301034833169298227219
        first = f"{q} 3 2^64".encode()
        second = f"{n} 2 {q}^1".encode()
        self.assertEqual(ns["certified_primes"]([first, second], n), {q, n})
        with self.assertRaisesRegex(ValueError, "already proven prime"):
            ns["certified_primes"]([second], n)
