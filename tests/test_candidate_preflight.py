"""Boundary tests for the build/scope/receipt join. No model runs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from audit import candidate_preflight as cp
from bioneuron_bench import nec_release as rg


class Preflight(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        plan = Path(tmp.name)/"plan.json"
        self.pins = {key: str(i)*64 for i,key in enumerate(sorted(cp.PINS))}
        raw = rg.canonical(self.pins)
        plan.write_bytes(raw)
        self.args = SimpleNamespace(plan=plan, expect=rg.sha(raw), bundle=None, trust=None)
        self.sc = Mock()
        self.sc.build.return_value = dict(lock_sha256=self.pins["scope_sha256"],
                                          required_replicate_rows=2220, verified_replicate_rows=0)
        self.build = dict(build_sha256=self.pins["build_sha256"], scope_sha256=self.pins["scope_sha256"])
        self.result = dict(scope="review", eligible=False, official=False, candidate=None, bns=None,
                           blockers=list(rg.BLOCKS), status="receipts_verified_release_blocked",
                           resources=dict(identity=self.pins["identity_sha256"]),
                           trust_sha256=self.pins["trust_sha256"],review_sha256=self.pins["review_sha256"])

    def check(self):
        with patch.object(cp.bi, "identify", return_value=self.build), \
             patch.object(rg, "execute", return_value=(3,self.result)):
            return cp.assess(self.args, None, self.sc, rg)

    def test_matched_stays_blocked(self):
        r = self.check()
        self.sc.verify.assert_called_once()
        self.assertEqual((r["adjudicated"],r["eligible"],r["blockers"]), (0,False,rg.BLOCKS))

    def test_substitutions(self):
        for obj,key,value in [(self.build,"build_sha256","e"*64),
                              (self.sc.build.return_value,"lock_sha256","e"*64),
                              (self.result,"scope","fixture"),
                              (self.result,"review_sha256","e"*64),
                              (self.result,"trust_sha256","e"*64),
                              (self.result["resources"],"identity","e"*64),
                              (self.result,"eligible",True), (self.result,"blockers",[])]:
            with self.subTest(key=key), patch.dict(obj,{key:value}):
                self.assertRaises(ValueError,self.check)

    def test_replaced_plan(self):
        self.args.plan.write_bytes(self.args.plan.read_bytes()+b" ")
        self.assertRaises(ValueError,self.check)
        self.sc.locked.assert_not_called()
