import unittest

from bioneuron_bench import nonlinear_transfer as g


class TestGI2(unittest.TestCase):
    def test_disjoint(self):
        order,_,support,probes,_ = g.design(9100)
        self.assertEqual(sorted(order),list(range(8)))
        for data in support:
            self.assertEqual(len(set(data)),74)
            self.assertTrue(set(data).isdisjoint(probes))
            self.assertFalse(any(map(g.cube,data)))
        self.assertEqual(len(set(probes)),128)
        self.assertEqual(sum(map(g.cube,probes)),16)
        self.assertEqual(sum(map(g.disagreement,probes)),64)

    def test_labels_and_higher_order(self):
        _,b,s,q,_ = g.design(9101)
        for rows, differences in ((s[0],0),(s[1],2),(q,64)):
            a = [g.label(x,0,b) for x in rows]
            c = [g.label(x,1,b) for x in rows]
            self.assertEqual(sum(p!=v for p,v in zip(a,c)),differences)
            self.assertEqual(sum((g.cube(x)^p)!=p for x,p in zip(rows,a)),
                             16 if rows==q else 0)

    def test_pointwise_inference(self):
        order,bias,s,q,_ = g.design(9102)
        def permute(batch):
            return [[row[i] for i in order] for row in batch]
        for i,train in enumerate(s):
            y = [g.label(x,0,bias) for x in train]
            a,rank = g.fit(permute(train),y,permute(q))
            self.assertEqual(rank,36+i)
            b,_ = g.fit(permute(train),y,permute(q[:9]))
            self.assertEqual(a[:9],b)

    def test_delay(self):
        guess = [[0]*5]*12
        mask = [False,True]+[False]*10
        a,b = [g.delayed(guess,[v]*12,mask,0) for v in (0,1)]
        self.assertEqual(a[:5],b[:5])
        self.assertEqual(a[5],[0]*6)
        self.assertEqual(b[5],[1]*6)

    def test_trial(self):
        row = g.trial(9103)
        for condition in row["conditions"]:
            for role in condition["roles"]:
                for shift in role["shifts"]:
                    self.assertEqual(len(shift["hits"]),6)
                    self.assertEqual(len(shift["hits"][0]),11)
