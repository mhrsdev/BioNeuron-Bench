from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from bioneuron_bench import autonomous_stream as a


class NextSymbol(unittest.TestCase):
    def test_prior(self):
        self.assertEqual(len(a.squares()),576)
        self.assertEqual(a.squares(),tuple(sorted(a.squares())))
        for j in range(16):
            self.assertEqual(sorted(a.Counter(t[j] for t in a.squares()).values()),[144]*4)
        for table in a.squares():
            groups = {}
            for j,x in enumerate(table):
                groups.setdefault(tuple(sorted(divmod(j,4))),a.Counter())[x] += 1
            self.assertEqual(a.unordered_bound(table),sum(max(d.values()) for d in groups.values())/16)

    def test_alignment(self):
        tapes = []
        class Capture:
            def __init__(self,groups):
                self.events = []
                tapes.append(self.events)
            def step(self,x):
                self.events.append(x)
                return x
        for condition in a.TRACKS:
            r = a.evaluate(Capture,2,800,condition,23)
            tape = tapes[-1]
            self.assertEqual(r["transitions"],23*13-1)
            self.assertEqual(r["correct"],sum(tape[i-1]==tape[i] for i in range(12,len(tape),13)))
            self.assertEqual(r["transition_hits"],sum(x==y for x,y in zip(tape,tape[1:])))
        self.assertTrue(all(x==y for i,(x,y) in enumerate(zip(*tapes)) if (i+1)%13))

    def test_filter_after_response(self):
        control = a.Control(2,"consistent")
        for x in range(8):
            control.step(x%4)
        self.assertEqual(len(control.active),576)
        self.assertEqual(control.sizes,[576])
        control.step(3)
        self.assertEqual(len(control.active),144)
        for x in range(8):
            control.step(x%4)
        control.step(0)
        self.assertEqual(len(control.active),0)
        for x in range(8):
            p = control.step(x%4)
        self.assertEqual(p,0)

    def test_off_panel(self):
        result = a.cell(12,307,32)
        r = result["arms"]["fixed"]["ordered"]
        self.assertEqual(r["repeated"],r["repeated_hits"])
        self.assertEqual(r["novel"]+r["repeated"],32)
        def refuse(k):
            raise a.Unsupported()
        self.assertIsNone(a.evaluate(refuse,1,85,"fresh")["n"])
        with patch.object(a.Control,"step",return_value=True),self.assertRaises(ValueError):
            a.evaluate(lambda g:a.Control(g,"bag"),1,124,"fresh")

    def test_cli(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)/"test.json"
            out = StringIO()
            with patch.object(a,"panel",return_value={"mock":True}), \
                    patch("sys.argv",["as1",str(path)]),redirect_stdout(out):
                a.main()
            self.assertEqual(json.loads(out.getvalue())["sha256"],a.sha256(path.read_bytes()).hexdigest())
