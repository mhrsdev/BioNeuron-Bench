import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bioneuron_bench import streaming_time as ts


class Streams(unittest.TestCase):
    def test_true_next(self):
        logs = {}
        class Capture:
            def __init__(self,track,d):
                self.rows = logs[track] = []
            def step(self,x,u):
                self.rows.append((x,u))
                return 0
            def bytes(self):
                return 8
        for track in ts.TRACKS:
            ts.evaluate(Capture,track,5,102,80)
        tape = logs["sequence"]
        self.assertEqual(len(tape),90)
        self.assertTrue(all(u is None for x,u in logs["temporal"]))
        self.assertEqual([x for x,u in tape],[x for x,u in logs["temporal"]])
        for j,(x,u) in enumerate(tape):
            if 9<=j<89:
                self.assertEqual((x-tape[j-9][0]+u)%4,tape[j+1][0])
            else:
                self.assertIsNone(u)

    def test_symmetry(self):
        self.assertEqual(ts.symmetry()["best_unordered"],48)
        for level in (1,12):
            result = ts.cell(level,202,40)
            for trial in result["tracks"].values():
                self.assertEqual(trial["ring"]["correct"],40)
                self.assertEqual(trial["ring"]["calls"],41+ts.LAGS[level-1])

    def test_online_estimate(self):
        m = ts.Estimate("sequence",3)
        self.assertEqual(m.step(2,2),0)
        self.assertEqual(sum(m.counts),0)
        m.step(3,None)
        self.assertEqual(m.step(2,2),3)
        self.assertEqual(sum(m.counts),1)

    def test_rejections(self):
        def refuse(track,d):
            raise ts.Unsupported()
        row = ts.evaluate(refuse,"temporal",12,123)
        self.assertEqual(row["status"],"unsupported")
        self.assertIsNone(row["correct"])
        for output in (True,2.0,5,None):
            with patch.object(ts.Reader,"step",return_value=output),self.assertRaises(ValueError):
                ts.evaluate(ts.factory("ring"),"temporal",1,201,10)

    def test_cli(self):
        with TemporaryDirectory() as folder:
            f = Path(folder)/"demo.json"
            text = StringIO()
            with patch("sys.argv",["ts",str(f)]), patch.object(ts,"panel",return_value={"mock":1}), \
                    redirect_stdout(text):
                ts.main()
            self.assertEqual(json.loads(text.getvalue())["sha256"],ts.sha256(f.read_bytes()).hexdigest())
