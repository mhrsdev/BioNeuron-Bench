from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import subprocess
import time
from unittest.mock import Mock

from bioneuron_bench import nec_meter as m


class MeterTests(unittest.TestCase):
    def test_arithmetic(self):
        ready = dict(t=1,rss=100,cpu=[.125,.25],io=[10,30],hwm=None)
        end = dict(t=5,rss=200,cpu=[.25,.25],io=[20,100],hwm=320)
        values = m.metrics(0,ready,2,[dict(t=4,rss=300),end],6,7,0)
        self.assertEqual(values["growth"],200)
        self.assertEqual(values["end_rss"],200)
        self.assertEqual(values["os_hwm"],320)
        self.assertEqual(values["read_bytes"],10)
        self.assertEqual(values["write_bytes"],70)
        self.assertEqual(values["cpu_s"],.125)
        self.assertEqual(m.delta(None,[0,1]),[None,None])
        self.assertRaises(ValueError,m.delta,[2,3],[1,4])
        for invalid in ([],[dict(end,t=1)],[dict(end,rss=m.CAP)],[dict(end,cpu=None)]):
            self.assertRaises(ValueError,m.metrics,0,ready,2,invalid,6,7,0)

    def test_observer(self):
        probe = Mock()
        probe.memory_info.return_value.rss = 42
        probe.children.return_value = [object()]
        self.assertRaises(ValueError,m.snapshot,probe)
        probe.children.return_value = []
        probe.memory_info.return_value.rss = m.CAP
        self.assertRaises(ValueError,m.snapshot,probe)

    def test_calibration(self):
        records = [dict(block=i,name=k,receipt=k,activity={},cpu_s=.125 if k=="cpu" else 0,
                        growth=24*m.MIB if k=="resident" else 0,ready_ms=1,work_ms=2,
                        launch_exit_ms=4,observer_cpu_s=0,process_peak_rss=32*m.MIB,
                        max_gap_ms=1,samples=3) for i in range(5) for k in m.order(i)]
        report = m.aggregate(records)
        self.assertTrue(report["sensitivity_pass"])
        self.assertRaises(ValueError,m.aggregate,records[1:])
        broken = deepcopy(records)
        broken[0]["receipt"] = "mismatch"
        self.assertRaises(ValueError,m.aggregate,broken)
        for row in broken:
            row["receipt"] = row["name"]
            row["cpu_s"] = 0
        self.assertFalse(m.aggregate(broken)["sensitivity_pass"])
        with TemporaryDirectory() as location:
            folder = Path(location)/"synthetic"
            m.export(dict(rows=records,rg1=None,**report),folder)
            self.assertEqual(len(list(folder.iterdir())),4)
            self.assertIn("unavailable",(folder/"report.md").read_text(encoding="utf8"))

    def test_receipt(self):
        for name,bad in (("cpu",dict(iterations=1,digest="a"*64)),
                         ("resident",dict(touched=0)),("idle",{}),
                         ("nec",dict(live=0,ticks=100)),("rg1",dict(ticks=1))):
            self.assertRaises(ValueError,m.check_work,name,bad)

    def test_single_process_identity(self):
        with TemporaryDirectory() as location:
            folder = Path(location)
            (folder/"request").write_bytes(m.canonical(["identity_only",None]))
            with subprocess.Popen(m.launch(folder),cwd=folder) as worker:
                try:
                    end = time.monotonic()+30
                    while not (folder/"ready").exists():
                        self.assertIsNone(worker.poll())
                        self.assertLess(time.monotonic(),end)
                        time.sleep(.01)
                    self.assertEqual((folder/"ready").read_bytes(),m.handshake(worker.pid))
                    self.assertEqual(m.psutil.Process(worker.pid).children(),[])
                finally:
                    (folder/"release").touch()
                self.assertEqual(worker.wait(timeout=5),0)
