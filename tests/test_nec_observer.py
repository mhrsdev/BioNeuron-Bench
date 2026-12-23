from pathlib import Path
import tempfile
import unittest

from bioneuron_bench import nec_observer as em


def fixture(name):
    return [dict(name=name,pair=i,on=on,activity={},digest=em.digest({}),
                 child_ms=110 if on else 100,child_cpu_ms=80,work_ms=134,launch_exit_ms=275,
                 observer_cpu_s=.04 if on else .01,ready_ms=125,cpu_s=.08,
                 process_peak=60,os_hwm=None,ready_hwm=None,shortfall_percent=None,
                 max_gap_ms=20 if on else None,samples=5 if on else 2,
                 read_bytes=None,write_bytes=None) for i,on in em.assignments(name)]


class Observer(unittest.TestCase):
    def test_paired(self):
        for name in ("nec","rg1"):
            rows = fixture(name)
            result = em.summarize(name,rows)
            self.assertAlmostEqual(result["medians"]["percent"],10)
            self.assertEqual(result["medians"]["child_ms"],10)
            self.assertAlmostEqual(result["medians"]["observer_cpu_s"],.03)
            self.assertEqual(result["interval"] is None,name=="rg1")
            self.assertAlmostEqual(result["off_first"],result["on_first"])
            self.assertEqual(sum(on for _,on in em.assignments(name)[::2]),len(rows)//4)

    def test_reject(self):
        rows = fixture("nec")
        self.assertRaises(ValueError,em.summarize,"nec",rows[1:])
        rows[0]["activity"] = {"extra":1}
        self.assertRaises(ValueError,em.summarize,"nec",rows)
        rows[0]["digest"] = em.digest(rows[0]["activity"])
        self.assertRaises(ValueError,em.summarize,"nec",rows)

    def test_peaks(self):
        self.assertIsNone(em.gap(None,10))
        self.assertEqual(em.gap(100,110),-10)
        self.assertEqual(em.gap(100,40),60)
        self.assertRaises(ValueError,em.gap,em.m.CAP,15)

    def test_export(self):
        rows = fixture("nec")
        caps = em.capabilities(rows)
        self.assertFalse(caps["os_hwm"] or caps["process_io"] or caps["metered_energy"])
        with tempfile.TemporaryDirectory() as where:
            path = Path(where)/"example"
            em.export(dict(rows=rows,panels=dict(nec=em.summarize("nec",rows)),
                           capabilities=caps),path)
            self.assertEqual(len(list(path.iterdir())),4)
            self.assertIn("N/A",(path/"report.md").read_text(encoding="utf8"))
