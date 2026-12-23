import unittest
import numpy as np

from bioneuron_bench.alignment import quartet, compare


class Alignment(unittest.TestCase):
    def test_foreknowledge(self):
        xs = list(quartet(7,1,222))
        self.assertEqual(sorted(r[2] for r in xs),[0,0,1,1])
        for x,y,target in xs:
            self.assertEqual(compare(x,y)[0],target)
            self.assertEqual(compare(x[:80],y[:1]),(1,0,0))
            with self.assertRaises(ValueError):
                compare(x[:81],y[:1])
        for i in (0,1):
            left,right = (sorted(r[i].tobytes() for r in xs if r[2]==k) for k in (0,1))
            self.assertEqual(left,right)

    def test_no_activation_boundaries(self):
        x,y = np.zeros(160),np.zeros((2,8,8))
        x[79] = y[1,0,0] = .5
        self.assertEqual(compare(x,y),(1,0,0))
        x[79] = y[1,0,0] = .51
        self.assertEqual(compare(x,y),(0,1,1))
        x[79],x[80] = 0,1
        self.assertEqual(compare(x,y),(1,1,1))
