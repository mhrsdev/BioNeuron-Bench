import unittest
import numpy as np

from bioneuron_bench.compute_fixed_input import Iteration, direct


class FixedInput(unittest.TestCase):
    def test_closed_form(self):
        p, r = np.eye(8), -np.ones(8)
        np.testing.assert_allclose(direct(p,r,.5), 2*r)
        m = Iteration()
        self.assertEqual(m.predict(p,r,.5,40,True), (0,True,False))
        self.assertEqual((m.spent, m.limit), (2,4))
        self.assertEqual(m.predict(p,r,.5,40,False), (0,True,False))
        self.assertEqual(m.spent,42)

    def test_rollback(self):
        class Abort:
            def __matmul__(self, v):
                raise InterruptedError()
        m = Iteration()
        with self.assertRaises(InterruptedError):
            m.predict(Abort(),np.ones(8),.92,20,True)
        self.assertEqual((m.spent,m.limit),(1,4))
        for cap in (0,-1,1.,True,41):
            with self.assertRaises(ValueError):
                m.predict(None,None,None,cap)
        self.assertEqual(m.predict(np.eye(8),np.zeros(8),.92,40,True),(0,False,True))
        self.assertEqual(m.spent,41)
