"""CX3 off-panel fixtures. No submitted programs are executed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bioneuron_bench import nec_repeat as c
from bioneuron_bench import nec_bns_panel as p
from bioneuron_bench.nec_starter import Learner


def example():
    data = dict.fromkeys(c.FIELDS)
    data.update(arm="A", world=9999, stage=1, tick=0, kind="test", task="anchor",
                action="answer", ram_bytes=1024, state_bytes=4096, latency_ms=1.,
                duration_ms=1., prediction=1, target=1, correct=1,
                answerable_seen=1, cumulative=1., moving=1.)
    return data


class TestRepeat(unittest.TestCase):
    def test_timing_only(self):
        x = example()
        y = dict(x, duration_ms=5., latency_ms=5., ram_bytes=4096)
        a,b = [c.Counters().check(row) for row in (x,y)]
        self.assertEqual(c.compare_rows([a],[b])["mismatches"],0)
        diff = c.compare_rows([a],[dict(b,action="never echo",ops=2)])
        self.assertEqual(diff["first"]["fields"],["action","ops"])
        self.assertNotIn("never echo",str(diff))
        with self.assertRaises(ValueError):
            c.compare_rows([a],[])

    def test_counters(self):
        track = c.Counters()
        for i in range(1,34):
            row = dict(example(),duration_ms=float(i),tick=i-1,answerable_seen=i)
            if i>=32:
                row["retention"] = 1.
            if i==33:
                row.update(prediction=0,correct=0,cumulative=32/33,moving=31/32)
            track.check(row)
        with self.assertRaises(ValueError):
            track.check(dict(row, duration_ms=34.,answerable_seen=34, tick=33,
                             cumulative=32/34,moving=32/34))

    def test_truncated(self):
        for key in c.FIELDS:
            row = example()
            del row[key]
            with self.assertRaises(ValueError):
                c.Counters().check(row)
        for k, bad in (("retention",0.),("energy_j",0),("moving",0.),("state_bytes",1),
                       ("cumulative",True),("duration_ms",1.5),("answerable_seen",True)):
            with self.assertRaises(ValueError):
                c.Counters().check(dict(example(),**{k:bad}))

    def test_source_bytes_only(self):
        with TemporaryDirectory() as name:
            path = Path(name)/"source.py"
            path.write_bytes(b"")
            with self.assertRaises(ValueError):
                c.cx.source_hash(path)
            path.write_bytes(b"raise AssertionError('do not execute')")
            self.assertEqual(len(c.cx.source_hash(path)),64)
            root = Path(name)
            (root/"manifest.json").write_bytes(b'{"files":')
            for k in c.cx.CONTENTS:
                (root/k).write_bytes(b"empty")
            with self.assertRaises(ValueError):
                c.receipt(root,path)

    def test_compatibility(self):
        a = dict(source_sha256="a",package_sha256="b",trace_sha256="c",disclosure="d")
        b = dict(a,trace_sha256="e")
        c.pair(a,b)
        with self.assertRaises(ValueError):
            c.pair(a,a)
        for k in ("source_sha256","package_sha256","disclosure"):
            with self.assertRaises(ValueError):
                c.pair(a,dict(b,**{k:"changed"}))

    def test_off_panel(self):
        for arm in "ABCDSZR":
            def factory():
                if arm in "ZR":
                    return (p.Constant if arm=="Z" else p.Reject)()
                return Learner(sham=arm=="S")
            check = c.Counters()
            for row in p.evaluate(p.schedule(9999),p.schedule_arm(arm),9999,factory):
                check.check(row)
            self.assertEqual(check.anchors,288)
