import unittest
import numpy as np

from bioneuron_bench import Unsupported
from bioneuron_bench.mechanisms import (adjusted_rand, replay, Edit, structure, organization,
                                        Coactivity, Prototypes, overlap)


class Evidence(unittest.TestCase):
    def test_numeric(self):
        a = [0,0,1,1]
        self.assertEqual(adjusted_rand(a,[4,4,8,8]),1.)
        self.assertEqual(adjusted_rand(a,[1,1,1,1]),0.)
        self.assertEqual(adjusted_rand(a,[0,1,0,1]),-.5)
        self.assertRaises(ValueError,adjusted_rand,a,[0,1])
        self.assertRaises(ValueError,adjusted_rand,[1,1],[0,0])
        self.assertRaises(ValueError,adjusted_rand,a,[True,False,1,2])

    def test_integrity(self):
        a = np.zeros((3,3))
        b = a.copy()
        b[0,1] = .5
        e = Edit(0,1,0.,.5)
        self.assertEqual(replay(a,b,[e])["births"],1)
        self.assertRaises(ValueError,replay,a,b,[])
        self.assertRaises(ValueError,replay,a,b,[e,e])
        for bad in [Edit(1,1,0.,1.),Edit(-1,2,0.,.1),Edit(2,1,0.,np.nan)]:
            self.assertRaises(ValueError,replay,a,b,[bad])
        result = replay(a,a,[e,Edit(0,1,.5,.2),Edit(0,1,.2,0.)])
        self.assertEqual(result,dict(births=1,deaths=1,reweighted=1,peak=1))
        self.assertIsNone(overlap(a,b)["precision"])

    def test_calibration(self):
        self.assertRaises(Unsupported,structure,object(),99)
        self.assertRaises(Unsupported,organization,object(),99)
        self.assertEqual(organization(Prototypes(),99)["initial"]["ari"],0.)
        trial = structure(Coactivity(),99)
        self.assertEqual(trial[0]["births"],48)
        self.assertEqual(trial[1]["surviving"],0)
        self.assertEqual(trial[1]["turnover"],96)
