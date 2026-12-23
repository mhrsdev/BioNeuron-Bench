import unittest
import numpy as np
from bioneuron_bench.frontier_models import create, REGISTRY, WIDTHS


class TestFixtures(unittest.TestCase):
    def test_rebuild_and_delay(self):
        for make in REGISTRY.values():
            model = make()
            def trial():
                model.reset(7,40,4)
                xs = np.random.default_rng(5).integers(-1,4,(32,40),dtype=np.int16)
                xs.flags.writeable = False
                p = []
                for t,row in enumerate(xs):
                    prediction = model.predict(row)
                    self.assertIs(type(prediction),int)
                    self.assertIn(prediction,range(4))
                    p.append(prediction)
                    if t>=5:
                        model.learn(t-5,xs[t-5].copy(),(t-5)%4)
                r = model.resources()
                self.assertEqual((32,27),(r["steps"],r["feedback"]))
                self.assertIsNone(r["energy_j"])
                return p,r
            self.assertEqual(trial(),trial())

    def test_sparse_accounting(self):
        m = create("local_snn")
        m.reset(1,40,4)
        x = np.ones(40,dtype=np.int16)
        for k in (0,1,9,32):
            m.state.fill(0)
            m.project.fill(0)
            m.project[:k,0] = 4
            before = m.resources()
            p = m.predict(x)
            after = m.resources()
            self.assertEqual(after["synaptic_events"]-before["synaptic_events"],4*k)
            self.assertEqual(after["dense_macs"]-before["dense_macs"],40*32)
            m.learn(after["steps"]-1,x,(p+1)%4)
            self.assertEqual(m.updates-before["weight_updates"],2*k)
