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
        self.assert_invalid(b"", "number of vertices")

    def test_wrong_degree(self):
        size = 14 + 1
        self.assert_invalid(b"0\n" * size, "number of neighbors")

    def test_loops(self):
        self.assert_invalid((b"0 " * 14 + b"\n") * (14 + 1), "loop")

    def test_short_cycle(self):
        size = 14 + 1
        complete = adjacency_bytes([[v for v in range(size) if v != u] for u in range(size)])
        self.assert_invalid(complete, "shorter")

    def test_tiny_cycle_and_exact_girth(self):
        for length in (3, 4, 5, 6):
            ring = adjacency_bytes([[(i - 1) % length, (i + 1) % length] for i in range(length)])
            self.assertEqual(verify(ring, degree=2, girth=length), length)
            if length > 3:
                with self.assertRaisesRegex(ValueError, "no cycle"):
                    verify(ring, degree=2, girth=length - 1)
            with self.assertRaisesRegex(ValueError, "shorter"):
                verify(ring, degree=2, girth=length + 1)

    def test_asymmetric_graph(self):
        with self.assertRaisesRegex(ValueError, "both directions"):
            verify(b"1 2\n0 2\n1 3\n1 2\n", degree=2, girth=3)

    def test_disconnected_graph(self):
        with self.assertRaisesRegex(ValueError, "connected"):
            verify(b"1 2\n0 2\n0 1\n4 5\n3 5\n3 4\n", degree=2, girth=3)


def adjacency_bytes(graph):
    return "".join(" ".join(map(str, neighbors)) + "\n" for neighbors in graph).encode()
