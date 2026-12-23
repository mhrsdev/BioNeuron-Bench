from copy import deepcopy
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bioneuron_bench import nec_bns as d2
from bioneuron_bench import nec_bns_panel as panel
from bioneuron_bench.bns13_fixture import fixture
from bioneuron_bench.nec_bns_report import export


class Arithmetic(unittest.TestCase):
    def test_balance(self):
        raw = dict(zero=80, one=20, unknown=4, correct0=80, correct1=0,
                   reject0=0, reject1=0, detected=0, brier_sum=26)
        self.assertEqual(panel.normalize(raw)["accuracy"], .8)
        self.assertEqual(panel.normalize(raw)["signed"], 0)
        raw.update(correct0=20, correct1=5)
        self.assertEqual(panel.normalize(raw)["signed"], -.5)
        raw.update(correct0=80, correct1=20, detected=4, brier_sum=0)
        self.assertEqual(panel.normalize(raw)["signed"], 1)
        raw.update(reject1=20)
        with self.assertRaises(ValueError):
            panel.normalize(raw)
        raw.update(correct0=0, correct1=0, reject0=80)
        self.assertEqual(panel.normalize(raw)["signed"], -1)
        raw.update(reject0=True)
        with self.assertRaises(ValueError):
            panel.normalize(raw)

    def test_discount(self):
        raw = dict(zero=3, one=3, unknown=1, correct0=3, correct1=3,
                   reject0=0, reject1=0, detected=0, brier_sum=0)
        self.assertEqual(panel.normalize(raw)["signed"], .75)
        raw.update(brier_sum=7)
        self.assertEqual(panel.normalize(raw)["signed"], .5)

    def test_sensitivity(self):
        rows = d2.sensitivity()
        self.assertEqual(len(rows),25)
        self.assertEqual(rows[-1]["candidate"],10000)
        self.assertEqual(rows[4]["candidate"],0)
        self.assertEqual(d2.blend([.5]*5,[-1]*5),[-.25]*5)


class OffPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # One off-panel schedule replayed for structural tests only.
        events = panel.schedule(9999)
        hash_schedule, specs = panel.expected(9999)
        arms = []
        for name in panel.ARMS:
            factory = {"S":panel.Sham, "Z":panel.Constant, "R":panel.Reject}.get(name, panel.Adapter)
            trace = panel.evaluate(events,panel.schedule_arm(name),9999,factory)
            arms.append(panel.arm_record(trace,name,events))
        cls.plan = (hash_schedule, specs)
        cls.d1 = fixture()
        cls.synthetic = dict(version=panel.VERSION, scope="fixture", seconds=1,
                             identity={k:deepcopy(cls.d1[0]["metadata"][k])
                                       for k in ("model","machine","profile")},
                             machine=dict(cpu="synthetic",os="fixture",python="fixture",numpy="fixture",
                                          gpu=None,joules=None),
                             trace_sha256="f"*64, model_sha256="2"*64,
                             worlds=[dict(world=i,schedule=hash_schedule,arms=deepcopy(arms))
                                     for i in panel.WORLDS])

    def setUp(self):
        replacement = patch.object(panel,"expected",return_value=self.plan)
        replacement.start()
        self.addCleanup(replacement.stop)
        self.sample = deepcopy(self.synthetic)

    def test_integrated(self):
        raw,pre,review = self.d1
        plan = d2.link(pre,self.sample)
        proof = d2.receipt(plan,self.sample,raw,review)
        result = d2.calculate(self.sample,self.d1,plan,proof)
        self.assertIsNone(result["bns"])
        self.assertFalse(result["eligible"])
        self.assertTrue(0 < result["candidate"] <= 100000)
        self.assertEqual(sum(row["weight"] for row in result["categories"].values()),100000)
        groups = result["nec"]["groups"]
        self.assertEqual(result["categories"]["grand"]["worlds"],d2.blend([1]*5,groups))
        self.assertEqual(result["nec"]["contrasts"]["S-A"]["mean"],0)
        self.assertEqual(result["nec"]["arms"]["R"]["signed"]["mean"],-1)
        self.assertEqual(result["nec"]["arms"]["Z"]["signed"]["mean"],0)
        proof["trace_sha256"] = "9"*64
        with self.assertRaises(ValueError):
            d2.calculate(self.sample,self.d1,plan,proof)

    def test_blocks(self):
        self.assertIsNone(d2.calculate()["candidate"])
        for key in ("unsupported","failed"):
            self.assertIsNone(d2.calculate({key: True})["candidate"])
        self.sample["scope"] = "development"
        self.sample.pop("identity")
        self.assertIsNone(d2.calculate(self.sample)["candidate"])
        record = self.sample["worlds"][0]
        record["arms"][0]["stages"].pop()
        self.assertIsNone(d2.calculate(self.sample)["nec"])
        record["arms"].pop()
        self.assertIn("missing NEC arms",d2.coverage(self.sample))
        self.sample["worlds"].pop()
        self.assertIn("missing NEC worlds",d2.coverage(self.sample))

    def test_corrupt(self):
        for key,value in (("stage",True),("first",33),("ticks",0),("rest_ops",0),
                          ("state_bytes",0),("ops",10**8),("wall_ms",float("nan"))):
            bad = deepcopy(self.sample)
            bad["worlds"][0]["arms"][1]["stages"][0][key] = value
            with self.assertRaises(ValueError):
                panel.validate(bad)
        sham = self.sample["worlds"][0]["arms"][4]
        sham["live_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            panel.validate(self.sample)

    def test_reports(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            result = d2.calculate(self.sample)
            export(result,path)
            self.assertEqual(result,json.loads((path/"summary.json").read_bytes()))
            with (path/"stages.csv").open(encoding="utf8") as file:
                self.assertEqual(len(list(csv.DictReader(file))),35)
            for name in ("index.html","report.md"):
                text = (path/name).read_text(encoding="utf8")
                self.assertIn("Official BNS unavailable",text)
                self.assertIn("Synthetic arithmetic only",text)
                self.assertNotIn("<script",text)

    def test_machine_disagreement(self):
        for field in ("cpu", "os"):
            sample = deepcopy(self.synthetic)
            sample["machine"][field] = "different"
            with self.assertRaises(ValueError):
                panel.validate(sample)

    def test_rebound_review_cannot_hide_mismatch(self):
        raw, pre, review = self.d1
        for key,field in (("model","class"), ("profile","track"), ("machine","precision")):
            sample = deepcopy(self.synthetic)
            sample["identity"][key][field] = "network" if field == "class" else "different"
            plan = d2.link(pre, sample)
            proof = d2.receipt(plan, sample, raw, review)
            with self.assertRaises(ValueError):
                d2.calculate(sample, self.d1, plan, proof)
