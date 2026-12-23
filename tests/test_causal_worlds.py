from itertools import product
from random import Random
import unittest

from bioneuron_bench import causal_worlds as cr


class Causal(unittest.TestCase):
    def test_equations(self):
        for a, b, side, root in product(range(2),repeat=4):
            xy = (a,b)
            got = cr.replace(xy,root,side)
            self.assertEqual(got[side],1-xy[side])
            self.assertEqual(got[1-side],xy[1-side] ^ (side==root))

    def test_nonidentifiability(self):
        for size in range(1,13):
            scene = cr.task(Random(9917+size),size)
            self.assertEqual(cr.siblings(scene),[1,2,4])
            view, answer = cr.expose(scene)
            self.assertEqual(len(view),3)
            before, current, requests = view
            self.assertEqual(len(before),2*size)
            self.assertEqual(len(set(i for i,_ in requests)),2)
            for retained in (0,1):
                rows = cr.masked(view,retained)[0]
                self.assertEqual(sum(x[-1] is not None for x in rows),retained)
            for i, arm in requests:
                self.assertEqual([row[1] for row in before if row[0]==i],[1-arm])
            permuted = (before[::-1],current[::-1],requests)
            self.assertEqual(cr.controls(view,Random(42)),cr.controls(permuted,Random(42)))
            self.assertEqual(cr.infer(permuted),answer)

    def test_wrong_join(self):
        scene = cr.task(Random(913),1)
        shifted = []
        for roots in product(range(2), repeat=2):
            v, label = cr.expose(scene,roots)
            shifted.append(cr.infer(v,"shift")==label)
            self.assertEqual(cr.infer(v,"reuse"),label ^ 3)
        self.assertEqual(sum(shifted),2)

    def test_replay(self):
        row = cr.cell(5,1003,13)
        self.assertEqual(row,cr.cell(5,1003,13))
        self.assertEqual(row["sibling_hits"],[13,26,52])
        self.assertEqual(cr.interval([.5]*5),[.5]*3)
        self.assertEqual(cr.interval([-1]*5),[-1]*3)
        for m in row["confusion"].values():
            self.assertEqual(sum(map(sum,m)),13)
