import unittest
from pathlib import Path

import numpy as np

from bioneuron_bench.nec_external import OPS,encode,evaluate,verified
from bioneuron_bench.nec_world import schedule


class Bridge(unittest.TestCase):
    def test_receipts(self):
        with self.assertRaises(ValueError):
            verified(Path(__file__))
        path = Path(__file__).resolve().parents[1]/"docs/nec-example/worlds.json"
        hashes = verified(path)
        for i in range(20):
            for e in schedule(i):
                if e.kind in ("fault","boundary"):
                    continue
                x = encode(e.op,e.args)
                self.assertEqual(OPS[x[:13].argmax()],e.op)
                count = round(float(x[27])*14)
                self.assertEqual(tuple(np.rint(255*x[13:13+count]).astype(int)),e.args)
                self.assertFalse(x.flags.writeable)
                self.assertIsNone(x.base)
        with self.assertRaises(ValueError):
            evaluate(None,0,hashes[1])

    def test_prediction_first(self):
        class Probe:
            def reset(self,seed,d,k):
                assert (d,k)==(40,2)
                self.count = 0

            def predict(self,x):
                self.current = x
                self.count += 1
                return 0

            def learn(self,x,y):
                assert self.count>0 and self.current is not x
                np.testing.assert_array_equal(x,self.current)

        path = Path(__file__).resolve().parents[1]/"docs/nec-example/worlds.json"
        info,rows = evaluate(Probe,0,verified(path)[0])
        self.assertEqual(info["tests"],1270)
        self.assertEqual(info["updates"],280)
        self.assertEqual(len(rows),1810)
