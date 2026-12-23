"""Installed adapter path, off-panel fixtures only."""
from pathlib import Path
import tempfile
import unittest

from bioneuron_bench import nec_custom as cx
from bioneuron_bench.nec_starter import Learner, MEMORY
from bioneuron_bench import nec_bns_panel as p


class TestCustom(unittest.TestCase):
    def test_export_only(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)/"adapter.py"
            self.assertEqual(cx.init(path),cx.source_hash(path))
            with self.assertRaises(FileExistsError):
                cx.init(path)
            with self.assertRaises(ValueError):
                cx.init(path.with_suffix(".json"))
            path.write_text("raise AssertionError('never execute')",encoding="utf8")
            self.assertEqual(len(cx.source_hash(path)),64)

    def test_manifest_integrity(self):
        with tempfile.TemporaryDirectory() as name:
            source = Path(name)/"adapter.py"
            source.write_text("raise AssertionError('not executed')",encoding="utf8")
            out = Path(name)/"test"
            out.mkdir()
            for k in cx.CONTENTS:
                (out/k).write_bytes(b"placeholder")
            cx.save(out/"manifest.json",cx.manifest(out,source,MEMORY))
            source.write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError,"Manifest mismatch"):
                cx.verify(out,source)
            (out/"extra").write_bytes(b"extra")
            with self.assertRaisesRegex(ValueError,"inventory"):
                cx.verify(out,source)

    def test_unsupported(self):
        for key,value in (("modulation",False),("lifetime",1),("sham",1),("hidden",{})):
            def broken(sham):
                obj = Learner(sham=sham)
                setattr(obj,key,value)
                return obj
            with self.assertRaises(cx.Unsupported):
                cx.checked(broken,MEMORY,True)
        for cfg in (dict(MEMORY, gain=True),dict(MEMORY,fault="skip"),
                    dict(MEMORY,regime="absent"),dict(MEMORY,scalar_fields=["lifetime"])):
            with self.assertRaises(ValueError):
                cx.validate_config(cfg)

    def test_feedback(self):
        for sham in (True,False):
            obj = cx.checked(Learner,MEMORY,sham)
            self.assertIsNone(obj.observe("read",(2,),64)[0])
            self.assertFalse(obj.trace.any())
            obj.update("read",(2,),1,.5)
            self.assertEqual(obj.observe("read",(2,),64)[:2],(1,.875))
            obj.internal("fault",(2,))
            self.assertIsNone(obj.observe("read",(2,),64)[0])
            self.assertEqual(obj.internal("rest",(0,)),(64,0. if sham else .125))
            self.assertEqual(obj.observe("read",(2,),64)[0],None if sham else 1)

    def test_continuous_off_panel(self):
        world = 9999
        events = p.schedule(world)
        arms = {}
        for arm in "ABCDS":
            def build():
                return cx.checked(Learner,MEMORY,arm=="S")
            rows = p.evaluate(events,p.schedule_arm(arm),world,build)
            record = p.arm_record(rows,arm,events)
            self.assertEqual(len(record["stages"]),5)
            for i,s in enumerate(record["stages"]):
                p.validate_stage(s,arm,i,p.expected(world)[1][i])
            arms[arm] = record["live_sha256"]
        self.assertEqual(arms["A"],arms["S"])
        self.assertNotEqual(arms["A"],arms["B"])
        self.assertNotEqual(arms["A"],arms["C"])
