from dataclasses import replace
import unittest

import numpy as np

from bioneuron_bench.nec_shortcut import decide, fields, fit, rename, responses, stats
from bioneuron_bench.nec_world import Event


class Shortcut(unittest.TestCase):
    def test_observation_isolation(self):
        a = Event(1,"test","knowledge","read",(8,),0)
        b = replace(a,stage=4,task="unknown",target=None,reason="insufficient",
                    marker="probe",feedback=True)
        self.assertEqual(fields(a.op,a.args),fields(b.op,b.args))
        memory = bytearray(256)
        self.assertTrue(decide(b.op,b.args,memory))
        self.assertTrue(decide(a.op,a.args,memory))
        self.assertEqual(sum(memory),0)
        memory[8] = 1
        self.assertFalse(decide(a.op,a.args,memory))
        self.assertFalse(decide(b.op,b.args,memory))
        self.assertEqual(fields("read",(9,))[3],fields("parity",(7,4,3))[3])

    def test_matched_constraints(self):
        for args in [(0,1,0,1),(0,1,-1,-1),(1,0,-1,-1)]:
            self.assertTrue(decide("solve",args,None))
        self.assertFalse(decide("solve",(0,1,1,-1),None))
        p = np.arange(255,-1,-1)
        self.assertEqual(rename("erase",(2,9),p),(253,246))
        self.assertEqual(rename("solve",(0,1,1,-1),p),(0,1,1,-1))

    def test_training_and_ties(self):
        x = np.array([fields("read",(i,)) for i in (5,2,4,1)])
        y = np.array([True,False,True,False])
        m = fit(x,y)
        self.assertEqual(m["rules"]["stump_arg00"],[2,"gt"])
        self.assertEqual(m["rules"]["stump_arity"],[1,"le"])
        self.assertEqual(m["rules"]["lookup_arity"],[])
        pred = responses(np.array([fields("read",(3,))]),np.array([False]),m)
        self.assertTrue(pred["stump_arg00"][0])
        self.assertFalse(pred["lookup_arg00"][0])
        a = stats([[9,0,1,0]])
        self.assertEqual(a["accuracy"][0],.9)
        self.assertEqual(a["signed"][0],0.)
