"""Public off-panel invariance checks."""
import unittest

from bioneuron_bench import extreme_invariance as gi


class TestGI1(unittest.TestCase):
    def test_roles_and_reversal(self):
        for level in (1,7,12):
            row = gi.cell(1001,level)
            left,right = row["arms"]
            self.assertEqual(sum(role[0][0] for role in left["hits"]),48)
            for role in right["hits"]:
                self.assertEqual(role[0][:3],[48,0,0])
                self.assertEqual(role[2][:2],[0,48])
                self.assertEqual([v[7] for v in role],[48-row["before"]]*4)

    def test_inputs_and_programs(self):
        support,probes,mask,_ = gi.generate(1002,12)
        self.assertEqual(len(mask),48)
        self.assertEqual(support[0][:48],support[1][:48])
        for training in support:
            self.assertEqual({x[0] for x,_ in training},{(0,0),(0,1),(1,0)})
            self.assertEqual({x[0] for x,_ in probes},{(1,1)})
            for x,v in training+probes:
                fg,val = gi.render(x)
                self.assertEqual(len(x[2]),32)
                self.assertEqual(val,tuple((k+sum(fg))%4 for k in v))

    def test_no_anticipation(self):
        rows = [(1,1,1,1)]*10
        mask = [False,True]+[False]*8
        for d in range(6):
            _,a = gi.probe(rows,[0]*10,1,mask,d)
            _,b = gi.probe(rows,[2]*10,1,mask,d)
            self.assertEqual(a[:2+d],b[:2+d])
            self.assertEqual(a[2+d][-2:],(0,0))
            self.assertEqual(b[2+d][-2:],(2,2))
            self.assertEqual([r[:4] for r in a],[r[:4] for r in b])

    def test_no_teaching(self):
        records = [(2,0,1,1)]*8
        _,history = gi.probe(records,[1]*8,3,[False]*8,0)
        self.assertTrue(all(row[-2:]==(2,3) for row in history))
