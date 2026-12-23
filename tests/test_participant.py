from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from bioneuron_bench import participant as p


class Participant(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder = Path(d.name).resolve()
        self.out = self.folder/"panel"
        for mod,key,value in ((p,"LEVELS",[1]),(p,"WORLDS",[88]),(p,"COUNT",4),
                              (p.hr,"LOADS",[64]),(p.hr,"SCHEDULES",["random"])):
            mock = patch.object(mod,key,value)
            mock.start()
            self.addCleanup(mock.stop)

    def cli(self,*params):
        with patch("sys.argv",["participant",*map(str,params)]),redirect_stdout(StringIO()):
            return p.main()

    def test_demo_and_receipts(self):
        self.assertEqual(self.cli("demo",self.out),0)
        self.assertEqual(self.cli("demo",self.out),2)
        with patch.object(p.Passive,"predict",side_effect=AssertionError), \
                patch.object(p.hr.Signed,"write",side_effect=AssertionError):
            self.assertEqual(self.cli("verify",self.out),0)
        data = p.loads((self.out/"results.json").read_bytes())
        self.assertFalse(data["eligible"])
        self.assertEqual([len(t) for t in data["ledger"]],[4,2513])
        self.assertEqual([r["hits"] for r in data["rows"]],[None,None])
        for name in p.NAMES:
            file = self.out/name
            raw = file.read_bytes()
            file.write_bytes(raw+b" ")
            self.assertEqual(self.cli("verify",self.out),2)
            file.write_bytes(raw)
        (self.out/"extra.txt").write_text("extra")
        self.assertEqual(self.cli("verify",self.out),2)

    def test_source_no_import(self):
        script = self.folder/"custom.py"
        self.assertEqual(self.cli("init",script),0)
        self.assertEqual(script.read_bytes(),p.TEMPLATE)
        self.assertEqual(self.cli("init",script),2)
        script.write_text("raise AssertionError()")
        value = p.run(self.out,p.Passive,p.hr.Table,source=script,lookup="full")
        self.assertEqual(p.verify(self.out,script),value)
        self.assertEqual(self.cli("verify",self.out),2)
        script.write_text("raise RuntimeError()")
        self.assertEqual(self.cli("verify",self.out,"--source",script),2)

    def test_malformed(self):
        for tape in ([],[[1,True,1]]*4,[[1,3,0]]*4):
            with self.assertRaises(ValueError):
                p.causal(None,1,99,tape)
        for invalid in (0,-1,False,3.5,2**53):
            with self.assertRaises(ValueError):
                p.charge(invalid)
        with self.assertRaises(ValueError):
            p.Recorder(None,64,[[True]]*2513)

    def test_stale_and_truncated(self):
        row,tape = p.stream(p.hr.Table,64,302,"random",None,"full")
        self.assertEqual(row["hits"],1000)
        with self.assertRaises(ValueError):
            p.stream(None,64,302,"random",tape[:-1],"full")
        tape[65][1] = None
        with self.assertRaises(ValueError):
            p.stream(None,64,302,"random",tape,"full")

    def test_missing_capability(self):
        class Bad(p.Passive):
            def predict(self,view):
                return 1.0
        with self.assertRaises(ValueError):
            p.causal(Bad,1,777,None)
        with self.assertRaises(ValueError):
            p.evaluate(None,None,"test","unverified")
