import unittest
import numpy as np

from bioneuron_bench.causal_streams import Ring, integration, order, sequence


class Causality(unittest.TestCase):
    def test_observe_after_decision(self):
        ring = Ring(3)
        for value in [1,0,0]:
            ring.step(value)
        self.assertEqual(ring.predict(),(1,0,0,0))
        self.assertEqual(ring.predict(),(1,0,0,0))
        ring.step(1)
        self.assertEqual(ring.predict(),(1,1,1,0))

    def test_isolation(self):
        for lag in (2,34):
            for fn in (order,sequence,integration):
                row = fn(np.random.default_rng(912),lag)
                self.assertEqual(row["hits"][fn.__name__],row["n"])
                if fn is not sequence:
                    for name,hits in row["hits"].items():
                        if name != fn.__name__:
                            self.assertEqual(hits*2,row["n"])
