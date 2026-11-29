"""Exercise the CLI and check a hand-scored cycle and altruist chain."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
INSTANCE = json.loads((HERE / 'instance.json').read_text())
VERIFY = runpy.run_path(str(HERE / 'verify.py'))['verify']


class VerifierTests(unittest.TestCase):
    def run_verifier(self, data):
        result = subprocess.run([sys.executable, '-I', str(HERE / 'verify.py')],
                                input=data, capture_output=True, check=True, timeout=60)
        self.assertEqual(result.stderr, b'')
        self.assertEqual(len(result.stdout.splitlines()), 1)
        return json.loads(result.stdout)

    def test_invalid_submissions(self):
        donors = INSTANCE['altruists']
        for data, message in (
            (b'', 'exchange rows'),
            (b'9' * 4097, 'byte limit'),
            (b'H 0 9999999999999999999', 'decimal vertex IDs'),
            (b'C 0 1', 'only patient'),
            (f'C {donors} {donors}'.encode(), 'more than once'),
            (f'H {donors} {donors + 1}'.encode(), 'start at an altruist'),
            (b'H 0 0', 'continue through pairs'),
            (b'H 0 999', 'out of range'),
        ):
            with self.subTest(message=message):
                result = self.run_verifier(data)
                self.assertIs(result['valid'], False)
                self.assertIsNone(result['score'])
                self.assertIn(message, result['message'])

    def test_actual_chain(self):
        origin, target, weight = next(arc for arc in INSTANCE['arcs'] if arc[0] < INSTANCE['altruists'])
        result = self.run_verifier(f'H {origin} {target}\r\n'.encode())
        self.assertIs(result['valid'], True)
        self.assertEqual(result['score'], weight)

    def test_tiny_exchanges(self):
        fixture = {'altruists': 1, 'pairs': 4, 'cycle_cap': 2, 'chain_cap': 2,
                   'arcs': [[0, 1, 7], [1, 2, 5], [3, 4, 9], [4, 3, 2]]}
        self.assertEqual(VERIFY(fixture, b'H 0 1 2\nC 3 4'), 23)
        with self.assertRaisesRegex(ValueError, 'absent'):
            VERIFY({**fixture, 'arcs': fixture['arcs'][:-1]}, b'C 3 4')
        with self.assertRaisesRegex(ValueError, 'more than once'):
            VERIFY(fixture, b'H 0 1\nH 0 2')
        with self.assertRaisesRegex(ValueError, 'chain cap'):
            VERIFY(fixture, b'H 0 1 2 3')
