import copy
import sys
from pathlib import Path
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.verify import verify
from bioneuron_bench.baselines import REGISTRY
from bioneuron_bench.engine import exercise, interval, run
from bioneuron_bench.tasks import Trial


class Integrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run(REGISTRY['statistical'], axes=['pattern'], levels=[1])

    def test_verified(self):
        self.assertEqual(verify(self.report), 5)

    def test_reject_rewrites(self):
        for field, value in [('data_seed', 0), ('model_seed', 0), ('index', 4),
                             ('width', 64), ('stream_hash', ''), ('quality', 1.5),
                             ('matrix', [[9, 8], [7, 6]]), ('accuracy', float('nan')),
                             ('verified_cost', True), ('status', 'failed')]:
            obj = copy.deepcopy(self.report)
            obj['results'][0][field] = value
            with self.assertRaises(ValueError, msg=field):
                verify(obj)

    def test_reject_tampering(self):
        for change in [lambda r: r['results'].pop(),
                       lambda r: r['results'][0]['rows'][0].__setitem__(3, 9),
                       lambda r: r.__setitem__('official', True),
                       lambda r: r['scores'].__setitem__('efficiency', 999),
                       lambda r: r['partial_predictive_index'].__setitem__('mean', -1)]:
            obj = copy.deepcopy(self.report)
            change(obj)
            with self.assertRaises(ValueError):
                verify(obj)

    def test_unavailable(self):
        x = run(REGISTRY['random'], axes=['biological_fidelity'], levels=[1])
        self.assertIsNone(x['partial_predictive_index'])
        self.assertEqual(verify(x), 5)

    def test_invalid_output(self):
        for bad in [True, 1.0, np.nan, -1, 2, '1', None, np.array([0])]:
            class Broken(REGISTRY['random']):
                def predict(self, x):
                    return bad

            r = run(Broken, axes=['pattern'], levels=[1])
            self.assertEqual([c['status'] for c in r['results']], ['failed']*5)
            self.assertIsNone(r['partial_predictive_index'])

    def test_one_way_channel(self):
        seen = []

        class Probe:
            def reset(self, seed, input_dim, n_classes):
                seen.clear()

            def predict(self, x):
                if x.flags.writeable or x.base is not None:
                    raise AssertionError('input not isolated')
                seen.append(('query', int(x[0])))
                # Writable copies must not change the original or future data.
                x.flags.writeable = True
                x[:] = -1.
                return 0

            def learn(self, x, y):
                seen.append(('feedback', int(x[0]), y))

        stream = [Trial(np.array([float(i)]), i, True, i == 0, 'test') for i in (0, 1)]
        exercise(Probe, stream, 13, 1)
        self.assertEqual(seen, [('query', 0), ('feedback', 0, 0), ('query', 1)])
        self.assertEqual([x.x.item() for x in stream], [0., 1.])

    def test_no_official_or_selected_seeds(self):
        with self.assertRaises(PermissionError):
            run(REGISTRY['random'], official=True)
        for n in [1, 4, True, 7., 101]:
            with self.assertRaises(ValueError):
                run(REGISTRY['random'], seeds=n)
        for vals in [[0.]*4, [0.]*4+[np.inf]]:
            with self.assertRaises(ValueError):
                interval(vals)
