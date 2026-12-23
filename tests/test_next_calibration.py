import unittest
from bioneuron_bench.engine import outcome
from bioneuron_bench.calibration import aggregate, replay


class Calibration(unittest.TestCase):
    def test_constant(self):
        for k in (0,1):
            rate = outcome([0,1,1],[k]*3,2)["balanced_accuracy"]
            self.assertEqual(rate,.5)
            self.assertEqual(aggregate([[rate]]*5)["signed"]["mean"],0)

    def test_anchors(self):
        for b in (0.,.5,1.):
            self.assertEqual(aggregate([[b]]*5)["signed"]["mean"],2*b-1)
        case = aggregate([[.4,.6]]*5)
        self.assertAlmostEqual(case["signed"]["mean"],0)
        self.assertAlmostEqual(case["archived_partial"]["mean"],100)
        self.assertAlmostEqual(case["illustrative_only"],0)

    def test_bad_input(self):
        self.assertRaises(ValueError,replay,b"invalid")
        for b in ([[.5]]*4,[[-1]]*5,[[float("nan")]]*5):
            self.assertRaises(ValueError,aggregate,b)
