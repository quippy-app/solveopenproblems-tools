"""Exercise the CLI, including rejection and independently scored small walks."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
VERIFIER = runpy.run_path(str(HERE / 'verify.py'))
MOVES = len(VERIFIER['SEQUENCE']) - 1


class VerifierTests(unittest.TestCase):
    def run_verifier(self, data):
        result = subprocess.run([sys.executable, '-I', str(HERE / 'verify.py')],
                                input=data, capture_output=True, check=True, timeout=60)
        self.assertEqual(result.stderr, b'')
        self.assertEqual(len(result.stdout.splitlines()), 1)
        return json.loads(result.stdout)

    def test_invalid_submissions(self):
        for data, message in (
            (b'', 'one move'),
            (b'R' * (MOVES + 3), 'byte limit'),
            (b'?' + b'R' * (MOVES - 1), 'unknown move'),
            (b'RL' + b'R' * (MOVES - 2), 'revisits'),
            (b'R' * (MOVES - 1) + b'\xff', 'unknown move'),
        ):
            with self.subTest(message=message):
                result = self.run_verifier(data)
                self.assertIs(result['valid'], False)
                self.assertIsNone(result['score'])
                self.assertIn(message, result['message'])

    def test_straight_walk(self):
        result = self.run_verifier(b'R' * MOVES + b'\r\n')
        self.assertIs(result['valid'], True)
        self.assertEqual(result['score'], 0)

    def test_tiny_walk(self):
        energy = VERIFIER['energy']
        self.assertEqual(energy('HPPH', b'RFL', 2), -1)
        self.assertEqual(energy('HPPH', b'RUL', 3), -1)
        self.assertEqual(energy('HHHP', b'RFL', 2), 0)
