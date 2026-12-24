from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from bioneuron_bench import participant as cx4
from bioneuron_bench import participant_streams as c


class ParticipantStreams(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.out = self.root/"test"
        for field,value in (("LEVELS",[1]),("WORLDS",[244]),("TEMP_N",30),("AUTO_N",24)):
            m = patch.object(c,field,value)
            m.start()
            self.addCleanup(m.stop)

    def cli(self,*params):
        with patch("sys.argv",["participant","streams",*map(str,params)]),redirect_stdout(StringIO()):
            return cx4.main()

    def test_dispatch(self):
        self.assertEqual(self.cli("demo",self.out),0)
        with patch.object(c,"Driven",side_effect=AssertionError), \
                patch.object(c,"Autonomous",side_effect=AssertionError):
            self.assertEqual(self.cli("verify",self.out),0)
        for key in c.NAMES:
            path = self.out/key
            raw = path.read_bytes()
            path.write_bytes(raw+b" ")
            self.assertEqual(self.cli("verify",self.out),2)
            path.write_bytes(raw)
        self.assertEqual(self.cli("demo",self.out),2)

    def test_declined(self):
        source = self.root/"model.py"
        self.assertEqual(self.cli("init",source),0)
        source.write_text("raise AssertionError()")
        digest = c.run(self.out,c.Driven,c.Decline,source=source)
        self.assertEqual(c.verify(self.out,source),digest)
        data = c.loads((self.out/"results.json").read_bytes())
        self.assertIsNone(data["ledger"][-1])
        self.assertIsNone(data["rows"][-1]["n"])
        self.assertIn("unsupported",(self.out/"index.html").read_text(encoding="utf8"))
        source.write_text("raise RuntimeError()")
        self.assertEqual(self.cli("verify",self.out,"--source",source),2)

    def test_tape(self):
        tape = c.Tape(None,{"charges":[[2,3],[1,5]],"guesses":"21"},2)
        self.assertEqual((tape.bytes(),tape.step(0),tape.step(1),tape.bytes()),(3,2,1,5))
        for runs in ([[True,3]],[[3,False]],[[2,3]],[[4,3]],[],[[1.0,3],[2,4]]):
            with self.assertRaises(ValueError):
                c.Tape(None,{"charges":runs,"guesses":"01"},2)
        for bad in ("0","04","00 ",[0,1]):
            with self.assertRaises(ValueError):
                c.Tape(None,{"charges":[[3,3]],"guesses":bad},2)

    def test_order_and_accounting(self):
        result,evidence = c.one(c.Autonomous,"AS1","fixed",1,87,False,None)
        other = c.a.evaluate(lambda g:c.a.Control(g,"ordered"),1,87,"fixed",24)
        self.assertEqual(result["predictions"],other["predictions"])
        self.assertEqual(result["correct"]+result["filler_hits"],result["transition_hits"])
        self.assertEqual(len(evidence["guesses"]),result["calls"])
        self.assertEqual(sum(r[0] for r in evidence["charges"]),result["calls"]+1)
        self.assertEqual((result,evidence),c.one(None,"AS1","fixed",1,87,True,evidence))

    def test_no_late_decline(self):
        with patch.object(c.Autonomous,"step",side_effect=c.Unsupported):
            with self.assertRaises(c.Unsupported):
                c.one(c.Autonomous,"AS1","fixed",1,87,False,None)
