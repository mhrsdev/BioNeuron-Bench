import copy
from dataclasses import replace
import unittest
import numpy as np

from bioneuron_bench.next_world import (PUBLIC, DIM, contrasts, designs, orientation, role_checks,
                                       rotation, world)
from bioneuron_bench.signed_metrics import signed_binary, paired_pp


class Separation(unittest.TestCase):
    def test_roles(self):
        for p in PUBLIC:
            order,early = orientation(p.order)
            times = np.argsort(order)
            np.testing.assert_array_equal(np.sort(order),np.arange(256))
            self.assertTrue(np.all(times[early]<times[early^128]))
            q = rotation(p.view)
            for name,x in designs(p.words).items():
                distance = np.count_nonzero(x[:128]!=x[128:],axis=1)
                self.assertTrue(np.all(distance==(1 if name=="near" else 15)))
                self.assertEqual(len(np.unique(x,axis=0)),256)
                for indexes in (early,early^128,np.arange(128),np.arange(128,256)):
                    self.assertTrue(np.all(x[indexes].sum(0)==0))
                    self.assertEqual(np.prod(x[indexes],axis=1).sum(),0)
                np.testing.assert_allclose(x@x.T,(x@q)@(x@q).T,atol=1e-10)
                bad = x.copy()
                bad[:128,0] = 1
                bad[128:,0] = -1
                self.assertRaises(ValueError,role_checks,bad,early)

    def test_only_stimulus(self):
        seen = []
        p = PUBLIC[0]

        class Audit:
            def reset(self,seed,d,k):
                if (seed,d,k)!=(p.model,DIM,2):
                    raise AssertionError("unexpected input")
                self.last = None

            def predict(self,x):
                if x.flags.writeable or x.base is not None or x.shape!=(DIM,):
                    raise AssertionError("observation exposed backing storage")
                self.last = x.copy()
                return 1

            def learn(self,x,y):
                np.testing.assert_array_equal(x,self.last)
                seen.append(y)
                x[:] = -1

        a = world(p,{"audit":Audit})
        self.assertEqual(seen,a["online_labels"]*4)
        b = world(replace(p,labels=175),{"audit":Audit})
        self.assertNotEqual(a["online_labels"],b["online_labels"])
        self.assertEqual([r["stimulus"] for r in a["rows"]],[r["stimulus"] for r in b["rows"]])
        self.assertRaises(ValueError,replace,p,labels=p.model)
        bad = copy.deepcopy(a)
        bad["rows"].pop()
        self.assertRaises(ValueError,contrasts,[a,b,a,b,bad],"audit")

    def test_signed(self):
        low = signed_binary([0]*5,[0,0,1,1,1])
        high = signed_binary([0]*5,[0,0,0,1,1])
        self.assertAlmostEqual(low["signed"],-.2)
        self.assertEqual(low["signed"]+high["signed"],0)
        self.assertRaises(ValueError,signed_binary,[0],[True])
        self.assertRaises(ValueError,paired_pp,{0:.5},{1:.5})
