import unittest
import tempfile
import json
from pathlib import Path

from bioneuron_bench.bns13 import calculate
from bioneuron_bench.bns13_fixture import fixture, fake_review
from bioneuron_bench.bns13_report import export
from audit.bns13 import verify,verify_bundle,metric,digest


class TestIndependentD1(unittest.TestCase):
    def test_endpoint(self):
        for chance,value in [(True,0),(False,95000)]:
            args = fixture(chance)
            result = calculate(*args)
            self.assertEqual(verify(*args,result),value)
            result["domains"]["efficiency"]["interval"][1] += .001
            with self.assertRaises(ValueError):
                verify(*args,result)

    def test_nonuniform_worlds(self):
        sub,_,_ = fixture()
        for row in sub["rows"]:
            d = row["raw"]
            if type(d.get("correct")) is int:
                d["correct"] = int(d["count"]*(row["replicate"]+row["level"]%3)/6)
                row["receipt"] = digest(["asymmetric fixture",row])
        args = sub,*fake_review(sub)
        report = calculate(*args)
        self.assertTrue(0<verify(*args,report)<95000)
        self.assertLess(report["interval"][0], report["interval"][1])

    def test_weakest(self):
        for category in ["knowledge","robustness"]:
            sub,_,_ = fixture()
            for r in sub["rows"]:
                if r["category"]==category:
                    raw = r["raw"]
                    raw["correct"] = raw["count"]*37//100
                    r["receipt"] = digest(["cap sample",r])
            args = sub,*fake_review(sub)
            self.assertAlmostEqual(verify(*args,calculate(*args)),32000.)

    def test_discount(self):
        for correct in [0,100,250,760,1000]:
            w = [metric("speed","ready",1,dict(count=1000,correct=correct,ms=t)) for t in [.01,1,100]]
            self.assertEqual(w,sorted(w,reverse=True))
            if correct<=250:
                self.assertEqual(len(set(w)),1)

    def test_four_formats(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/"trial"
            sub,plan,proof = fixture()
            export(sub,plan,proof,root)
            for k,v in (("review",proof),("precommit",plan)):
                (root/(k+".json")).write_text(json.dumps(v),encoding="utf8")
            self.assertEqual(verify_bundle(root),95000)
            for f in ("result.json","result.csv","index.html","result.md"):
                path = root/f
                src = path.read_bytes()
                altered = src.replace(b"95000",b"95001")
                self.assertNotEqual(src,altered)
                path.write_bytes(altered)
                with self.assertRaises(ValueError):
                    verify_bundle(root)
                path.write_bytes(src)
