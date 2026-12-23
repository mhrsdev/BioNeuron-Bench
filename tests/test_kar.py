import unittest
import numpy as np
from bioneuron_bench.kar import Bank, recode, restart, score, teach, world, reasoning


class KAR(unittest.TestCase):
    def test_math(self):
        r = score(dict.fromkeys("ABCDEFGHIJ",1.),.5,1.,100,110,120)
        self.assertAlmostEqual(r["total"],991+2/3)
        self.assertAlmostEqual(r["recoverable"],100)
        self.assertEqual(score(dict.fromkeys("ABCDEFGHIJ",.5),.5,.5,100,110,120)["total"],0)
        self.assertRaises(ValueError,score,{},0.,1.,100,110,120)

    def test_symbol_control(self):
        k,y,neighbors,_,_ = world(4801)
        np.testing.assert_array_equal(recode(recode(k)),k)
        self.assertEqual(len(np.unique(k)),1000000)
        self.assertTrue(np.all(neighbors%2==1))
        self.assertTrue(np.all(k%2==0))
        # Same keys support the opposite meaning when only teaching changes.
        x = k[:100]
        m = Bank("external")
        first = teach(m,x,y[:100],None)
        np.testing.assert_array_equal(first,np.zeros(100))
        np.testing.assert_array_equal(m.evaluate("B",recode(x)),y[:100])
        before = m.save()
        for row in reasoning(m,x,y[:100],4801,0).values():
            self.assertTrue(all(row[f]["correct"]==64 for f in "CDEF"))
            self.assertLess(row["observation"]["correct"],64)
        self.assertEqual(before,m.save())
        np.testing.assert_array_equal(restart(m.mode,before,x),y[:100])
        teach(m,x,1-y[:100],None)
        np.testing.assert_array_equal(m.read(x),1-y[:100])

    def test_collision(self):
        m = Bank("one")
        np.testing.assert_array_equal(teach(m,[10,20],np.array([1,0]),None),[0,1])
        self.assertEqual(m.predict(10),0)
        self.assertRaises(ValueError,Bank.restore,"one",b"")
