import unittest

import numpy as np

from bioneuron_bench.baselines import REGISTRY


class AdapterTests(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(len(REGISTRY), 7)
        for cls in REGISTRY.values():
            obj = cls()
            for d, k in ((16, 2), (64, 3), (256, 10)):
                rows = np.random.default_rng(54).uniform(-1, 1, (14, d))
                rows.flags.writeable = False

                def replay():
                    obj.reset(12, d, k)
                    got = []
                    for i, x in enumerate(rows):
                        result = obj.predict(x)
                        self.assertIs(type(result), int)
                        self.assertTrue(0 <= result < k)
                        got.append(result)
                        obj.learn(x, i % k)
                    self.assertGreater(obj.resources()['state_bytes'], 0)
                    return got

                self.assertEqual(replay(), replay(), cls.__name__)

    def test_average(self):
        obj = REGISTRY['statistical']()
        obj.reset(1, 2, 2)
        obj.learn(np.array([.6, 0]), 1)
        obj.learn(np.array([.2, 0]), 1)
        np.testing.assert_allclose(obj.mu[1], [.4, 0])

    def test_rest_and_increasing_drive(self):
        obj = REGISTRY['biophysical']()
        obj.reset(43, 3, 2)
        values = obj.features(np.array([0., .5, 1.]))
        self.assertEqual(values[0], 0)
        self.assertTrue(0 < values[1] < values[2] < 1)
        self.assertEqual(values[3:].sum(), 0)

    def test_adaptation(self):
        x = np.ones(2)
        a = REGISTRY['lif']()
        b = REGISTRY['adaptive']()
        self.assertLess(b.features(x).sum(), a.features(x).sum())
