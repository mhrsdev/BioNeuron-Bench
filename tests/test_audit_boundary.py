"""Defensive tests against synthetic errors only. No participant code."""
from pathlib import Path
import importlib.util
import subprocess
import sys
import unittest

from bioneuron_bench.baselines import READOUT_CONTROLS
from bioneuron_bench.engine import outcome, run
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class Boundary(unittest.TestCase):
    def test_known_cli_only(self):
        result = subprocess.run(
            [sys.executable, '-B', '-m', 'bioneuron_bench', 'run',
             '--model', 'not-a-model', '--out', 'unused'],
            cwd=ROOT, capture_output=True, timeout=15, stdin=subprocess.DEVNULL)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'invalid choice', result.stderr)

    def test_profile(self):
        spec = importlib.util.spec_from_file_location('local_profile', ROOT/'docker/profile.py')
        p = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(p)
        for bad in ['default:latest', '--privileged', 'sha256:x', 'x'*64]:
            with self.assertRaises(ValueError):
                p.command(bad)
        values = p.command('sha256:'+'1'*64)
        for item in ('--network=none', '--pull=never', '--read-only', '--cap-drop=ALL',
                     '--pids-limit=32', '--memory=768m', '--cpus=1', '--user=65532:65532'):
            self.assertIn(item, values)
        self.assertFalse(any(v.startswith(('--volume', '--mount', '--privileged')) for v in values))

    def test_class_bounds(self):
        for classes in [[1, 2], [True, 1], [-1, 1], [0, 1.5]]:
            with self.assertRaises(ValueError):
                outcome([0, 1], classes, 2)

    def test_same_learning(self):
        a, b = (f() for f in READOUT_CONTROLS.values())
        for m in (a, b):
            m.reset(53, 16, 3)
        for i, x in enumerate(np.random.default_rng(73).uniform(-1, 1, (40, 16))):
            for m in (a, b):
                self.assertIn(m.predict(x), (0, 1, 2))
                m.learn(x, i % 3)
            np.testing.assert_array_equal(a.mu, b.mu)

    def test_declared_resource_fails_closed(self):
        class Invalid(READOUT_CONTROLS['plain']):
            def resources(self):
                return {'operations': -4}
        report = run(Invalid, axes=['logical'], levels=[1])
        self.assertTrue(all(c['status'] == 'failed' for c in report['results']))
        self.assertIsNone(report['partial_predictive_index'])
