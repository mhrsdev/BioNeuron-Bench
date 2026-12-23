import unittest

import numpy as np

from bioneuron_bench.margin_controls import DelayLine, Tensor, REFERENCES, evaluate


class Validation(unittest.TestCase):
    def test_hard_margin(self):
        for factory in REFERENCES.values():
            m = factory()
            m.reset(0,3,2)
            x = np.array([1.,2.,3.])
            self.assertEqual(m.predict(x),0)
            m.learn(x,1)
            self.assertAlmostEqual(float(m.w @ m.phi),1.)
            self.assertRaises(ValueError,m.learn,x,0)

    def test_kernel(self):
        m = Tensor()
        m.reset(0,2,2)
        x,y = np.array([.5,1.]),np.array([2.,-1.])
        m.predict(x)
        old = m.phi.copy()
        m.predict(y)
        self.assertAlmostEqual(float(old @ m.phi),(1+float(x@y))**2)

    def test_delay_wrap(self):
        m = DelayLine()
        m.reset(1,1,2)
        size = m.resources()["state_bytes"]
        for n in range(1,300):
            m.predict(np.array([float(n)]))
            np.testing.assert_array_equal(m.phi[2:],np.maximum(0,n-2**np.arange(8)))
        self.assertEqual(m.resources()["state_bytes"],size)

    def test_off_panel(self):
        hits,n,events,feedback,_ = evaluate("long_memory",7,77)
        self.assertEqual(n,32)
        self.assertEqual(feedback,32)
        self.assertEqual(events,32+32*(2+112))
        for name in REFERENCES:
            self.assertEqual(hits[name+"_none"],16)
