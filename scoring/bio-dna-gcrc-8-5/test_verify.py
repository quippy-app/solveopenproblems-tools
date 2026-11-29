"""Exercise the CLI on small codebooks and malformed entries."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
VERIFIER = runpy.run_path(str(HERE / 'verify.py'))
EXAMPLE = b'AAAACCCC'
CLOSE = b'AAAACCCG'
RULE_VIOLATION = b'AACCGGTT'


class VerifierTests(unittest.TestCase):
    def run_verifier(self, data):
        result = subprocess.run([sys.executable, '-I', str(HERE / 'verify.py')],
                                input=data, capture_output=True, check=True, timeout=60)
        self.assertEqual(result.stderr, b'')
        self.assertEqual(len(result.stdout.splitlines()), 1)
        return json.loads(result.stdout)

    def test_invalid_submissions(self):
        for data, message in (
            (b'', 'nonempty'),
            (b'A' * (VERIFIER['MAX_BYTES'] + 1), 'byte limit'),
            (b'N' * VERIFIER['LENGTH'], 'letters from'),
            (b'A' * VERIFIER['LENGTH'], 'G or C'),
            (EXAMPLE + b'\n' + EXAMPLE, 'more than once'),
            (EXAMPLE + b'\n' + CLOSE, 'Hamming distance'),
            (RULE_VIOLATION, 'own reverse complement'),
        ):
            with self.subTest(message=message):
                result = self.run_verifier(data)
                self.assertIs(result['valid'], False)
                self.assertIsNone(result['score'])
                self.assertIn(message, result['message'])

    def test_tiny_codebook(self):
        result = self.run_verifier(EXAMPLE + b'\r\n')
        self.assertIs(result['valid'], True)
        self.assertEqual(result['score'], 1)

    def test_cross_reverse_complement(self):
        result = self.run_verifier(b'AAAACCCC\nGGGGTTTT')
        self.assertIs(result['valid'], False)
        self.assertIn('another word’s reverse complement', result['message'])

