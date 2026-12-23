import unittest

from bioneuron_bench.nec_world import schedule
from bioneuron_bench.nec_adapter import Adapter, Reject, Standard
from bioneuron_bench.nec import digest, evaluate
from bioneuron_bench.nec_metrics import parts, trajectory


class Endurance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = schedule(95)
        cls.runs = {a:evaluate(cls.plan,a,95) for a in "ABCD"}

    def test_arithmetic(self):
        def outcome(a):
            return sum(parts(a,0,1,1,1,1,1,1,0,0,12,4096).values())
        self.assertEqual(outcome(.5),0)
        self.assertEqual(outcome(.4),0)
        self.assertEqual(outcome(1),100000)
        self.assertRaises(ValueError,outcome,1.01)
        r = trajectory(evaluate(self.plan,"A",95,Reject))
        self.assertEqual(r["candidate"],0)
        self.assertIsNone(r["answered_brier"])
        self.assertEqual(r["coverage"],0)

    def test_matched(self):
        self.assertEqual(digest(self.plan),digest(schedule(95)))
        self.assertNotEqual(digest(self.plan),digest(schedule(96)))
        columns = ("stage","task","target","solvable","kind","reason","marker","feedback")
        projections = []
        for arm,rows in self.runs.items():
            projections.append([tuple(r[c] for c in columns) for r in rows
                                if r["kind"]!="rest"])
            self.assertEqual(sum(r["kind"]=="rest" for r in rows),64 if arm in "BD" else 0)
            self.assertEqual(sum(r["modulation"] for r in rows),48 if arm in "CD" else 0)
            self.assertTrue(all(0<=r["ops"]<=r["budget"] for r in rows))
            self.assertEqual([r["tick"] for r in rows],list(range(len(rows))))
        self.assertTrue(all(p==projections[0] for p in projections))

    def test_constraints(self):
        reader = Adapter()
        for args in ((0,1,-1,-1),(0,1,0,1),(1,0,-1,-1)):
            self.assertIsNone(reader.observe("solve",args,16)[0])
        self.assertEqual(reader.observe("solve",(0,1,0,-1),16)[0],0)
        self.assertEqual(reader.observe("parity",tuple(range(9)),16)[3],"limit")
        self.assertEqual(reader.observe("xor_plain",(9,10),12)[0],1)
        for row in self.runs["A"]:
            reason = row["reason"]
            if reason in ("budget","hard","ood"):
                self.assertEqual(row["solvable"],1)
            if reason in ("contradiction","insufficient","no_solution","outside"):
                self.assertEqual(row["solvable"],0)

    def test_continuity(self):
        class Reset(Adapter):
            def observe(self,op,args,budget):
                if self.lifetime>100:
                    self.__init__()
                return super().observe(op,args,budget)
        self.assertRaises(ValueError,evaluate,self.plan,"A",95,Reset)
        self.assertRaises(ValueError,evaluate,self.plan,"A",95,lambda:AdapterWithNaN())
        self.assertRaises(ValueError,evaluate,self.plan[:-2],"A",95)
        self.assertRaises(ValueError,evaluate,self.plan[1:],"A",95)
        self.assertRaises(ValueError,evaluate,self.plan,"C",95,Standard)
        for arm in "AB":
            alt = evaluate(self.plan,arm,95,Standard)
            self.assertEqual([r["prediction"] for r in alt],
                             [r["prediction"] for r in self.runs[arm]])


class AdapterWithNaN(Adapter):
    def __init__(self):
        super().__init__()
        self.weights[12] = float("nan")
