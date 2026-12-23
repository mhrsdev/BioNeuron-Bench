import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
from hashlib import sha256

from bioneuron_bench import horizon_random as h


class HorizonRandom(unittest.TestCase):
    def test_cli_completion(self):
        # Off-panel stub exercises both receipt writing and terminal telemetry.
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"result.json"
            stream = StringIO()
            with patch.object(h,"panel",return_value={"mock":True}), \
                    patch("sys.argv",["hr2",str(path)]),redirect_stdout(stream):
                h.main()
            receipt = path.read_bytes()
            self.assertEqual(json.loads(receipt),{"mock":True})
            self.assertEqual(json.loads(stream.getvalue())["sha256"],sha256(receipt).hexdigest())

    def test_bad_receipts(self):
        for bad in [(False,None),(0.0,None),(1,False),(1,1.0),(3,-1),
                    (0,4096),(),[1,0],None,(0,1),(1,None),(1,0)]:
            with self.assertRaises(ValueError):
                h.verify(bad,1,1,True)
        for retained in (False,None):
            with self.assertRaises(ValueError):
                h.verify((1,1),1,1,retained)
        with self.assertRaises(ValueError):
            h.verify((2,None),1,2,False)
        self.assertEqual(h.verify((1,1),1,1,True),1)
        self.assertEqual(h.verify((1,None),1,1,None),1)

    def test_timing_and_roles(self):
        out = h.cell(64,722)
        ordered, random = (out["trials"][s] for s in h.SCHEDULES)
        for trial in (ordered,random):
            exp = trial["exposure"]
            self.assertEqual(sum(exp["ages"]),1000)
            self.assertEqual(sum(exp["positions"]),1000)
            self.assertEqual(trial["results"]["capped"]["hits"],1000)
        self.assertEqual(ordered["exposure"]["slots"],random["exposure"]["slots"])
        self.assertNotEqual(ordered["exposure"]["joint"],random["exposure"]["joint"])
        self.assertEqual(ordered["results"]["clock"]["correct"],1000)

    def test_signed_bounds(self):
        model = h.Signed(64)
        self.assertEqual(model.read(1),(0,None))
        for _ in range(30):
            model.write(1,3)
        self.assertEqual(max(model.matrix),7)
        self.assertEqual(min(model.matrix),-7)
        self.assertEqual(model.read(1),(3,None))
        self.assertEqual(model.matrix.itemsize*len(model.matrix),120)

    def test_generic_adapter(self):
        class Example:
            def __init__(self,k):
                self.n = 0
            def write(self,key,label):
                self.n += 1
            def read(self,key):
                return self.n%4,None
            def bytes(self):
                return 56
        _,r = h.evaluate(Example,64,996,"random")
        self.assertEqual((r["reads"],r["writes"]),(2000,512))
        self.assertIsNone(r["hits"])
        for size in (0,1.1,True,-1):
            Example.bytes = lambda self:size
            with self.assertRaises(ValueError):
                h.evaluate(Example,64,996,"random")

    def test_stale(self):
        with self.assertRaises(ValueError):
            h.evaluate(lambda k:h.Table(16),64,996,"ordered",capacity=64)
        exp,row = h.evaluate(lambda k:h.Table(128),256,996,"random",capacity=128)
        self.assertEqual(row["hits"],sum(exp["positions"][128:]))
        self.assertEqual(row["correct"]-row["hits"],row["correct_defaults"])
