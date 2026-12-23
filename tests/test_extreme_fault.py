import unittest

from bioneuron_bench.extreme_fault import Lookup,intervene,lifetime,generate


class StateOnly(unittest.TestCase):
    def test_changed_bytes(self):
        obj = Lookup()
        obj.reset(0)
        edits = [(i,i%2) for i in range(8)]
        for i in range(16):
            obj.learn(i,(2,0,0,-1,i%4,i//4),i%4)
        original = obj.snapshot()
        intervene(obj,edits,False)
        self.assertEqual(original,obj.snapshot())
        intervene(obj,edits,True)
        self.assertEqual([x^y for x,y in zip(original,obj.snapshot())],[1,2]*4+[0]*56)
        self.assertRaises(ValueError,intervene,obj,[(0,1)]*8,True)

    def test_unreleased(self):
        class Spy(Lookup):
            def __init__(self):
                self.tick = 0

            def predict(self,x):
                self.tick += 1
                return super().predict(x)

            def learn(self,t,x,y):
                if self.tick!=t+4:
                    raise AssertionError("feedback order")
                super().learn(t,x,y)

        case = lifetime(tuple(generate(273)),0,"full",False,Spy)
        self.assertEqual(case["intervention"]["tick"],1088)
        self.assertEqual(sum(t["delivered"] for t in case["stages"]),3072)
        self.assertEqual(case["payload"],64)
        self.assertEqual(case["events"],4608)
