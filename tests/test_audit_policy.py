import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DraftPolicy(unittest.TestCase):
    def test_license(self):
        self.assertEqual(hashlib.sha256((ROOT / 'LICENSE').read_bytes()).hexdigest(),
                         'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30')

    def test_tables(self):
        spec = (ROOT / 'SPECIFICATION.md').read_text('utf8')
        rules = (ROOT / 'RULES.md').read_text('utf8')
        self.assertEqual(re.findall(r'^\| (\d+) \|', spec, re.M), list(map(str, range(1, 17))))
        self.assertEqual(re.findall(r'^\| ([A-H]) ·', rules, re.M), list('ABCDEFGH'))
