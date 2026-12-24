import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from bioneuron_bench import nec_release as rg

if __package__:
    from .nec_release_fixture import build, issue, save
else:
    from nec_release_fixture import build, issue, save

try:
    rg.signatures()
    AVAILABLE = True
except ImportError:
    AVAILABLE = False


class LocalChecks(unittest.TestCase):
    def test_no_dependency(self):
        with patch.object(rg,"signatures",side_effect=ImportError):
            code, msg = rg.execute(None,None,None)
            self.assertEqual(code,2)
            self.assertEqual(msg["blockers"],["dependency"])
            self.assertIsNone(msg["bns"])

    def test_identity_resources(self):
        item = dict(primary=4,slots=0,bits=0,overhead=0,scalar_bytes=8,regime="absent",
                    location="none",source_type="none",addressing="none",fault="primary_only",
                    gain=0,access=dict.fromkeys("ABCDSZR","idle"),hardware_id="9"*64,timing="shared")
        identity = dict(model={}, machine={}, profile={"budget":{"bytes":32,"seconds":3}})
        item["identity"] = identity
        record = dict(rss=32,ops=1,ticks=3,wall_ms=10.)
        panel = dict(worlds=[{"arms":[{"stages":[record]}]}],seconds=2,scope="fixture",
                     identity=identity,machine={"joules":None})
        trust = dict(scope="fixture",reviewer={"id":"alice"})
        costs = rg.resources(panel,item,identity["profile"]["budget"])
        submission = {"metadata":dict(identity,measurements={"ram_peak_bytes":32})}

        def verify():
            return rg.crosscheck(trust,dict(start=1,finish=5),costs,panel,
                                 dict(item,custody="judge_retained"),submission,{"reviewer":"alice"})
        self.assertEqual(verify(),costs)
        with patch.dict(costs,operations=100):
            self.assertRaises(ValueError,verify)
        with patch.dict(record,rss=33):
            self.assertRaises(ValueError,verify)
        with patch.dict(item,scalar_bytes=None):
            self.assertRaises(ValueError,verify)
        with patch.dict(submission["metadata"],profile={"other":1}):
            self.assertRaises(ValueError,verify)
        with patch.dict(panel,seconds=4):
            self.assertRaises(ValueError,verify)
        with patch.dict(item,timing="exclusive"):
            self.assertRaises(ValueError,verify)


@unittest.skipUnless(AVAILABLE,"requires gate optional dependency")
class SignatureChecks(unittest.TestCase):
    def setUp(self):
        self.b = {k:b"{}" for k in rg.PRE+rg.POST}
        self.t = issue(self.b,dict(start=101,finish=102,review=103),{})

    def test_valid_authentication(self):
        times,_ = rg.authenticate(self.t,self.b)
        self.assertEqual(times["finish"],102)
        with tempfile.TemporaryDirectory() as directory:
            args = save(Path(directory),self.t,self.b)
            self.assertEqual(rg.snapshot(*args),(self.t,self.b))
            self.assertEqual(rg.execute(*args)[0],2)  # valid signatures, missing evidence
            self.assertRaises(ValueError,rg.snapshot,*args[:2],"0"*64)
            (args[0]/"unsigned.json").write_bytes(b"{}")
            self.assertRaises(ValueError,rg.snapshot,*args)

    def test_role_swap_and_pins(self):
        for k in ("key","id"):
            bad = copy.deepcopy(self.t)
            bad["reviewer"][k] = bad["registrar"][k]
            self.assertRaises(ValueError,rg.authenticate,bad,self.b)
        swap = dict(self.t,reviewer=self.t["registrar"],registrar=self.t["reviewer"])
        self.assertRaises(ValueError,rg.authenticate,swap,self.b)
        for k,v in (("run","b"*64),("scope","review"),("implementation","0"*64),
                    ("commit_sha256","1"*64)):
            self.assertRaises(ValueError,rg.authenticate,dict(self.t,**{k:v}),self.b)

    def test_bad_chronology(self):
        t = issue(self.b,dict(start=101,finish=101,review=102),{})
        self.assertRaises(ValueError,rg.authenticate,t,self.b)

    def test_substitution_and_duplicates(self):
        for name in rg.PRE + rg.POST:
            self.assertRaises(ValueError,rg.authenticate,self.t,dict(self.b,**{name:b"[]"}))
        invalid = b'{"claim":{},'+self.b["closure.json"][1:]
        self.assertRaises(ValueError,rg.authenticate,self.t,dict(self.b,**{"closure.json":invalid}))
        payload = rg.loads(self.b["closure.json"])
        payload["signature"] = "00"*64
        from cryptography.exceptions import InvalidSignature
        self.assertRaises(InvalidSignature,rg.authenticate,self.t,
                          dict(self.b,**{"closure.json":rg.canonical(payload)}))

    @unittest.skipUnless(os.environ.get("RG1_FULL_FIXTURE")=="1","opt-in full synthetic replay")
    def test_full_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            t,b = build(root)
            folder,trust,pin = save(root,t,b)
            cmd = [sys.executable,"-B","-m","bioneuron_bench.nec_release",
                   "--bundle",str(folder),"--trust",str(trust),"--pin",pin,"--out"]
            run = subprocess.run(cmd+[str(root/"report")], timeout=170)
            self.assertEqual(run.returncode,3)
            data = json.loads((root/"report/report.json").read_bytes())
            self.assertEqual(data["status"],"receipts_verified_release_blocked")
            self.assertEqual(data["resources"]["ticks"],257380)
            self.assertEqual(data["scope"],"fixture")
            self.assertIsNone(data["candidate"])
            self.assertFalse(data["eligible"])
            self.assertIn("unmetered NEC energy",data["blockers"])
            from bioneuron_bench import stable
            self.assertRaises(ValueError,stable.score,folder,trust,pin,root/"score")
            self.assertFalse((root/"score").exists())
            (folder/"memory_plan.json").write_bytes(b"{}")
            run = subprocess.run(cmd+[str(root/"tamper")],timeout=30)
            self.assertEqual(run.returncode,2)
            self.assertTrue((root/"tamper/report.md").is_file())
