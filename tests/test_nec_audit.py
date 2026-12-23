"""The published scoring code supplies input fixtures only."""
from itertools import groupby
import csv
import io
import unittest
from audit.nec import hit, clock, measure
from bioneuron_bench.nec import evaluate
from bioneuron_bench.nec_metrics import trajectory
from bioneuron_bench.nec_world import schedule


class Reconciliation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = evaluate(schedule(117), "D",117)
        cls.report = trajectory(records)
        csv_data = io.StringIO()
        writer = csv.DictWriter(csv_data, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
        csv_data.seek(0)
        cls.trials = list(csv.DictReader(csv_data))

    def test_controls(self):
        clock(self.trials,"D")
        measure(self.trials,self.report)
        for j,part in groupby(self.trials,key=lambda r:r["stage"]):
            measure(list(part),self.report["stages"][int(j)-1])

    def test_confidence_and_choice(self):
        probe = next(r for r in self.trials if r["correct"]=="1")
        for key,x in (("confidence","nan"),("prediction",""),("target",""),
                      ("confidence","1.01"),("correct","0")):
            with self.assertRaises(ValueError):
                hit(dict(probe,**{key:x}))

    def test_reject_tampering(self):
        for key,field,value in (("rest","feedback","1"),("rest","modulation",".5"),
                                ("anchor","feedback","1"),("anchor","live_index","0")):
            forged = [dict(r,**{field:value}) if r["task"]==key else r for r in self.trials]
            with self.assertRaises(ValueError):
                clock(forged,"D")
        for name in self.report["components"]:
            values = self.report["components"].copy()
            values[name]+=1
            with self.assertRaises(ValueError):
                measure(self.trials,dict(self.report,components=values))
