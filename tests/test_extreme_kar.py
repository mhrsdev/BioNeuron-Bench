import unittest
import numpy as np
from bioneuron_bench.extreme_kar import Bank,hidden,oracle,graph,DEPTHS


class Composition(unittest.TestCase):
    def test_reduction(self):
        tables = hidden(np.random.default_rng(77))
        for t in tables:
            for axis in range(3):
                self.assertTrue(np.all(np.sort(np.moveaxis(t,axis,-1))==np.arange(4)))
        for depth in DEPTHS:
            n,rows = graph(depth,True)
            depths = [0]*n
            used = []
            for op,a,b,c in rows:
                depths.append(max(depths[a],depths[b],depths[c])+1)
                used.extend([a,b,c])
            self.assertEqual(sorted(used),list(range(len(depths)-1)))
            self.assertEqual(depths[-1],depth)
            self.assertLessEqual(n,97)
            self.assertEqual(oracle(np.arange(n)%4,rows,tables)[1],3*n)

    def test_lifecycle(self):
        bank = Bank(100)
        ids = np.arange(200)
        bank.teach(ids,ids%4)
        tables = hidden(np.random.default_rng(82))
        for op,a,b,c in np.ndindex(2,4,4,4):
            bank.demonstrate(op,a,b,c,tables[op,a,b,c])
        n,rows = graph(32,True)
        before = bank.dump()
        self.assertEqual(bank.infer(ids[:n],rows),oracle(ids[:n]%4,rows,tables)[0])
        self.assertTrue(bank.conflict(ids,(ids+1)%4).all())
        self.assertEqual(before,bank.dump())
        self.assertEqual(Bank.restore(100,before).dump(),before)
        self.assertRaises(ValueError,Bank.restore,100,before[:-1])
