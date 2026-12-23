from copy import deepcopy
import gzip
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bioneuron_bench import nec_disclosure as md
from bioneuron_bench.nec import evaluate, schedule
from bioneuron_bench.nec_bns_panel import arm_record


class Disclosure(unittest.TestCase):
    def setUp(self):
        checks = patch.object(md, "definition", return_value={"off_panel":True})
        checks.start()
        self.addCleanup(checks.stop)
        self.panel = dict(scope="development",model_sha256=md.reference_hash(),machine={},
                          worlds=[dict(arms=[dict(arm="B",stages=[dict(state_bytes=4096)])])])
        self.d = md.historical(self.panel)

    def test_reference(self):
        size = md.declaration(self.panel,self.d)
        self.assertEqual(size["known_bytes"],4096)
        self.assertIsNone(size["total_bytes"])
        self.assertEqual(md.pairing(self.d,self.d),"incomplete")
        for field,bad in (("slots",1),("location","external"),("teacher_in_rest",True),
                          ("fault","shared_fault"),("regime","absent"),("precision","int8")):
            with self.assertRaises(ValueError):
                md.declaration(self.panel, dict(self.d,**{field:bad}))
        bad = deepcopy(self.d)
        bad["access"]["S"]="restore"
        with self.assertRaises(ValueError):
            md.declaration(self.panel,bad)

    def test_comparison(self):
        d = dict(self.d,identity={"synthetic":True},hardware_id="fixture",
                 timing="exclusive",scalar_bytes=20)
        self.assertEqual(md.pairing(d,d),"matched_declarations_only")
        for k in ("timing","hardware_id","machine","precision","gain"):
            self.assertEqual(md.pairing(d,dict(d,**{k:None})),"unmatched")
        changed = dict(d,regime="external_exact",location="external")
        self.assertEqual(md.pairing(d,changed),"separate_regimes")
        size = md.inventory(changed)
        self.assertEqual(size["buffers"],2048)
        self.assertEqual(size["total_bytes"],4116)
        with self.assertRaises(ValueError):
            md.inventory(dict(d,slots=True))

    def test_trace_gate(self):
        events = schedule(9999)
        rows = evaluate(events,"B",9999)
        arm = arm_record(rows,"B",events)
        wire = b"".join(md.canonical(row)+b"\n" for row in rows)
        record = md.trajectory(BytesIO(wire),9999,events,arm)
        self.assertEqual(record["replay_ticks"],64)
        self.assertEqual(record["post_affected"],8)
        for key,bad in (("tick",1),("feedback",0),("world",1),("ops",999),("live_index",0)):
            tamper = dict(rows[0],**{key:bad})
            with self.assertRaises(ValueError):
                md.trajectory(BytesIO(md.canonical(tamper)+b"\n"),9999,events,arm)
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory)/"fixture.gz"
            data = dict(worlds=[dict(world=9999,arms=[arm])])
            for bad in (wire[:-1],wire+b"{}\n"):
                blob = gzip.compress(bad)
                file.write_bytes(blob)
                data["trace_sha256"] = sha256(blob).hexdigest()
                with self.assertRaises(ValueError):
                    md.replay(data,file)
            file.write_bytes(gzip.compress(wire))
            with self.assertRaises(ValueError):
                md.replay(data,file)

    def test_missing(self):
        record = md.assess(None,None,None)
        self.assertIsNone(record["candidate"])
        self.assertIsNone(record["bns"])
        self.assertTrue(record["blockers"])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/"out"
            md.export(record,folder)
            self.assertEqual(len(list(folder.iterdir())),4)
