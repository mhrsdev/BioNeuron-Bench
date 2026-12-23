"""Offline Studio validation. No network or private fixtures."""
import csv
from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bioneuron_bench import studio as s

FIXTURE=Path(__file__).resolve().parents[1]/"docs"/"bns13"/"sample"
ROW=dict(name="One",version="1",axis="A",accuracy=.8,level=1)


class TestStudio(unittest.TestCase):
    def test_fields(self):
        for bad in (dict(accuracy=1.5),dict(accuracy=float("nan")),dict(level=2.2),
                    dict(name="=2"),dict(version="@review"),dict(candidate=95000),
                    dict(official=True),dict(p95_ms=10,p99_ms=9),dict(ops=1.25)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                s.manual([{**ROW,**bad}],"Manual")
        with self.assertRaises(ValueError):
            s.manual([ROW,ROW],"Manual")

    def test_compare(self):
        data=s.manual([ROW,{**ROW,"version":"2","accuracy":.4}],"Manual")
        self.assertEqual([round(s.finish(m)["metrics"]["error_rate"],3) for m in data],[.2,.6])
        self.assertTrue(all(m["score"] is None and not m["official"] for m in data))

    def test_headers(self):
        with TemporaryDirectory() as td:
            p=Path(td)/"a.csv"
            p.write_text("x,x\n1,1\n",encoding="utf8")
            with self.assertRaises(ValueError):
                list(s.csvrows(p))
            p.write_text('{"v":1,"v":2}',encoding="utf8")
            with self.assertRaises(ValueError):
                s.load(p)

    @unittest.skipUnless(FIXTURE.is_dir(),"requires repository fixtures")
    def test_report(self):
        m=s.finish(s.reviewed(FIXTURE,FIXTURE/"precommit.json",FIXTURE/"review.json"))
        self.assertEqual(m["candidate"],95000)
        self.assertIsNone(m["score"])
        self.assertIn("Synthetic",m["source"])
        self.assertEqual(len(m["categories"]),13)

    def test_escaping(self):
        with TemporaryDirectory() as td:
            m=s.finish(s.manual([{**ROW,"name":"<script>"}],"Manual")[0])
            p=Path(td)
            s.export(p,[m],["summary"])
            self.assertNotIn("<script>",(p/"index.html").read_text(encoding="utf8"))
            self.assertIn("&lt;script&gt;",(p/"index.html").read_text(encoding="utf8"))
            with (p/"rows.csv").open(encoding="utf8") as f:
                self.assertEqual(next(csv.DictReader(f))["name"],"<script>")

    @unittest.skipUnless(find_spec("matplotlib"),"graphics option")
    def test_render(self):
        from bioneuron_bench.studio_charts import render
        with TemporaryDirectory() as td:
            p=Path(td)
            models=[s.finish(s.manual([ROW],"Manual")[0])]
            pages=render(p,models,None)
            s.export(p,models,pages)
            self.assertGreaterEqual(len(pages),4)
            for k in ("report.pdf","summary.svg","summary.png","report.json","rows.csv",
                      "index.html","notes.txt","report.md"):
                self.assertGreater((p/k).stat().st_size,30)
            self.assertIsNone(s.load(p/"report.json")["models"][0]["score"])
