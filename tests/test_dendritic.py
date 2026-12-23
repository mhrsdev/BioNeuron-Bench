from functools import partial
import unittest
import numpy as np

from bioneuron_bench import dendritic as d
from bioneuron_bench.dendritic_starter import trace


class TestDB1(unittest.TestCase):
    def test_off_panel(self):
        model = lambda name: partial(d.simulation,mode=name)
        measured = {k:d.observe(model(k),992,check_mode=k) for k in d.ARMS}
        self.assertEqual(measured["branch_plus"],d.observe(trace,992))
        for name,result in measured.items():
            self.assertEqual(result["calls"],459)
            self.assertAlmostEqual(result["primary"],{"branch_plus":.5,"branch_minus":-.5}.get(name,0))
            if name=="alias":
                self.assertEqual(result["addressed"],12)
                even = sum(i%2==0 for i in result["other"])
                self.assertEqual(result["changed"],60+6*even)
            else:
                self.assertEqual(result["single_sha256"],measured["linear"]["single_sha256"])
                self.assertEqual(result["addressed"],24)
                self.assertEqual(result["changed"],144)
                self.assertEqual(result["isolated"],144)

    def test_duplicate_stimulus(self):
        pair = ((1,10,1.),)*2
        v = trace(6.,pair)
        self.assertEqual(v[:,20].tolist(),[0,2,0,0,2.5,0,2.5])
        for mode in ("branch_minus","pool_minus"):
            self.assertEqual(d.simulation(6.,pair,mode=mode)[6,20],1.5)

    def test_missing_or_invalid(self):
        for values in (np.zeros(121),np.zeros((6,121)),np.full((7,121),True),
                       np.full((7,121),np.nan),np.full((7,121),np.inf)):
            with self.assertRaises((ValueError,d.Unsupported)):
                d.response(lambda t,p:values,5.,())

    def test_unstable(self):
        calls = []
        def drift(t,p):
            calls.append(1)
            return trace(t,p)+len(calls)
        with self.assertRaisesRegex(ValueError,"unstable"):
            d.observe(drift,993)

    def test_reversal_and_causality(self):
        def unsorted(t,p):
            return trace(t,p[:1])
        with self.assertRaisesRegex(ValueError,"order"):
            d.observe(unsorted,994)
        def before(t,p):
            v = trace(t,p)
            if len(p)==2:
                v[0,0] += 1
            return v
        with self.assertRaisesRegex(ValueError,"past"):
            d.observe(before,995)

    def test_offset(self):
        ordinary = d.observe(trace,996)
        shifted = d.observe(lambda t,p:trace(t,p)+3.,996)
        np.testing.assert_allclose(ordinary["measurements"],shifted["measurements"],atol=1e-10)
