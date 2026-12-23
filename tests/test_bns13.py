import csv
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bioneuron_bench.bns13 import (calculate,component,loads,totals,PLAN)
from bioneuron_bench.bns13_fixture import fixture,fake_review,sensitivity
from bioneuron_bench.bns13_report import fixed,export,verify


class Allocation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.perfect = fixture()

    def test_arithmetic(self):
        self.assertEqual(sum(row[0] for row in PLAN.values()),100000)
        self.assertEqual(len(fixed()["cells"]),2220)
        for v in (0,.25,.5,.75,1):
            self.assertEqual(totals(dict.fromkeys(PLAN,v))["candidate"],100000*v)
        s = sensitivity()
        self.assertEqual(s["zero_robustness"]["candidate"],0)
        self.assertEqual(s["zero_robustness"]["uncapped"],95000)
        self.assertGreater(s["zero_robustness"]["grouped_candidate"],0)
        self.assertEqual(s["zero_knowledge"]["earlier_envelope"],0)
        self.assertEqual(s["weak_robustness"]["candidate"],20000)
        self.assertEqual(s["signed_null"]["candidate"],0)

    def test_complete(self):
        result = calculate(*self.perfect)
        self.assertEqual(result["candidate"],95000)
        self.assertIsNone(result["bns"])
        self.assertFalse(result["eligible"])
        self.assertEqual(result["interval"],[95000,95000])
        self.assertEqual(result["domains"]["efficiency"]["per_1000"],500)
        self.assertIsNone(result["classes"]["network"])
        self.assertEqual(calculate(*fixture(True))["candidate"],0)

    def test_signed(self):
        submission,_,_ = deepcopy(self.perfect)
        for r in submission["rows"]:
            if r["category"]=="online":
                r["raw"]["correct"] = 175 if r["level"]<=6 else 325
        result = calculate(submission,*fake_review(submission))
        self.assertEqual(result["categories"]["online"]["points"],0)
        self.assertEqual(result["candidate"],0)

    def test_costs(self):
        reference = fixed()["cells"]
        item = next(r for r in reference if r["category"]=="resources")
        for hits in (0,250,500,1000):
            raw = dict(correct=hits,count=1000,operations=100000,mj=1,bytes=1048576)
            base = component(item,raw)
            self.assertAlmostEqual(base,(-1/3 if hits==0 else (hits-250)/1500))
            for k in ("bytes","operations","mj"):
                worse = component(item,{**raw,k:raw[k]*100})
                self.assertLessEqual(worse,base)
            for k,v in (("mj",None),("correct",True),("bytes",.5),("count",900),("classes",3)):
                self.assertRaises(ValueError,component,item,{**raw,k:v})

    def test_coverage(self):
        sub,_,_ = deepcopy(self.perfect)
        sub["rows"].pop()
        sub["rows"][0].update(status="failed",raw=None)
        sub["rows"][1].update(status="unsupported",raw=None)
        result = calculate(sub,*fake_review(sub))
        self.assertIsNone(result["candidate"])
        self.assertEqual(len(result["missing"]),1)
        self.assertEqual(result["coverage"]["unsupported"],1)
        self.assertEqual(result["coverage"]["failed"],1)
        self.assertIsNone(result["domains"]["cognitive"])
        self.assertIsNone(calculate(sub)["candidate"])
        sub["rows"].append(sub["rows"][0])
        self.assertRaises(ValueError,calculate,sub)

    def test_identity(self):
        sub,p,r = deepcopy(self.perfect)
        self.assertRaises(ValueError,loads,'{"x":1,"x":1}')
        self.assertRaises(ValueError,loads,'{"x":NaN}')
        p["policy_commitment"] = "9"*64
        self.assertRaises(ValueError,calculate,sub,p,r)
        sub["metadata"]["measurements"]["vram_peak_bytes"] = 123
        self.assertRaises(ValueError,calculate,sub,*fake_review(sub))

    def test_exports(self):
        sub,_,_ = deepcopy(self.perfect)
        sub["metadata"]["model"]["name"] = "=customer <image>"
        plan,proof = fake_review(sub)
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"synthetic"
            export(sub,plan,proof,out)
            self.assertTrue(verify(out,plan,proof))
            for name in ("index.html","result.md"):
                text=(out/name).read_text("utf8")
                self.assertIn("SYNTHETIC FIXTURE ONLY",text)
                self.assertTrue(all(line.rstrip()==line for line in text.splitlines()))
            self.assertNotIn("<image>",(out/"index.html").read_text("utf8"))
            self.assertIn("95000.0000",(out/"result.md").read_text("utf8"))
            with (out/"result.csv").open(encoding="utf8") as file:
                records = list(csv.DictReader(file))
            self.assertEqual(sum(v["section"]=="evidence" for v in records),2220)
            row = next(v for v in records if v["section"]=="candidate")
            self.assertEqual(json.loads(row["value_json"])["value"],95000)
            (out/"result.csv").write_bytes(b"")
            self.assertRaises(ValueError,verify,out,plan,proof)
