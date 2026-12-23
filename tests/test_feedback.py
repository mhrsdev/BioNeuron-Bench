from fractions import Fraction
from itertools import combinations
import unittest

from bioneuron_bench.blind import Blind,depletion


class Control(unittest.TestCase):
    def test_enumeration(self):
        for n in range(1,6):
            hits = count = 0
            for positions in combinations(range(2*n),n):
                obj = Blind()
                obj.reset(None,None,None)
                for k in range(2*n):
                    bit = obj.predict(None)
                    y = int(k in positions)
                    hits += int(bit==y)
                    count += 1
                    obj.learn(None,y)
                self.assertEqual(obj.d,0)
            self.assertEqual(depletion(n),Fraction(hits,count))

    def test_teacher_only(self):
        obj = Blind()
        obj.reset(None,None,None)
        self.assertEqual(obj.predict(None),0)
        obj.learn(None,0)
        self.assertEqual(obj.predict(None),1)
        self.assertEqual(obj.predict(object()),1)
        obj.learn(None,1)
        self.assertEqual(obj.predict(None),0)

    def test_timing(self):
        from bioneuron_bench.blind import PANEL
        from bioneuron_bench.engine import seed_pair
        from bioneuron_bench.tasks import generate
        for axis in PANEL:
            data,_ = seed_pair(axis,4,2)
            stream = generate(axis,4,data)
            scored = [x for x in stream if x.score]
            if axis in ("short_memory","sequence_prediction"):
                self.assertFalse(any(x.feedback for x in scored))
            else:
                blocks = [x.target for x in scored if x.feedback]
                length = 16 if axis=="continual" else 48
                self.assertTrue(len(blocks)>0 and len(blocks)%length==0)
                for t in range(0,len(blocks),length):
                    self.assertEqual(sum(blocks[t:t+length]),length//2)
