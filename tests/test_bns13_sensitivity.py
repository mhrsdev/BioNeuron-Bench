import unittest
import numpy as np
from bioneuron_bench.bns13 import PLAN,totals
from bioneuron_bench.bns13_sensitivity import methods,describe


class Stress(unittest.TestCase):
    def test_link(self):
        rows = np.array([np.arange(1,14)/14,np.full(13,.5),np.ones(13)])
        outputs = methods(rows)
        for i,row in enumerate(rows):
            result = totals(dict(zip(PLAN,row.tolist())))
            self.assertAlmostEqual(result["candidate"],outputs["category"][i])
            self.assertAlmostEqual(result["uncapped"],outputs["additive"][i])
        self.assertTrue(np.all(outputs["domain"]>=outputs["category"]))
        self.assertTrue(np.all(outputs["additive"]>=outputs["domain"]))
        self.assertAlmostEqual(outputs["earlier"][1],50000)

    def test_direction(self):
        old = np.array([10,20])
        worse = np.array([5,20])
        self.assertRaises(ValueError,describe,old,worse,old>0,1)
        self.assertEqual(describe(old,worse,old>0,-1)["unchanged"],.5)
