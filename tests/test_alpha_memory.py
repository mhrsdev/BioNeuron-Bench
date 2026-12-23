"""Construction tests on public Alpha streams and independent follow-ups."""
from pathlib import Path
import csv
import json
import unittest

from audit.memory_alpha import OneBit, AXES
from audit.memory_addresses import trial
from bioneuron_bench.tasks import generate
from bioneuron_bench.engine import exercise,seed_pair

ROOT = Path(__file__).resolve().parents[1]/"docs"


class AlphaChecks(unittest.TestCase):
    def test_memory(self):
        for axis in AXES:
            for level in (1,7):
                data,init = seed_pair(axis,level,0)
                stream = generate(axis,level,data)
                for mode,accuracy in (("cue",1),("erase",.5),("uncorrected",int(level!=7))):
                    result = exercise(lambda:OneBit(mode),stream,init,16)
                    self.assertEqual(result["balanced_accuracy"],accuracy)

    def test_addresses(self):
        for gap in (1,112):
            for k in range(8):
                rows = [(-.5,i,-1) for i in range(8)]
                rows += [(-.5,i,1 if i==k else -1) for i in range(8)]
                rows += [(-1,0,0)]*gap+[(1,k,0)]
                self.assertEqual(trial(rows,8),dict(cue=int(k==7),first=0,last=1,erased=0))
        payload = json.loads((ROOT/"memory-addresses.json").read_bytes())
        self.assertEqual(len(payload["results"]),40)
        for r in payload["results"]:
            c = r["counts"]
            self.assertEqual(c["last"],512)
            self.assertEqual(c["first"],512*int(not r["overwrite"]))
            if r["slots"]==8:
                self.assertLess(c["cue"]/512,.65)
            else:
                self.assertEqual(c["cue"],512)

    def test_single_environment(self):
        with (ROOT/"paired.csv").open(encoding="utf8") as f:
            original = {(r["model"],int(r["level"]),int(r["index"])):r for r in csv.DictReader(f)
                        if r["axis"]=="generalization"}
        checked = set()
        for r in json.loads((ROOT/"generalization-audit.json").read_bytes())["rows"]:
            if r["arm"]=="original":
                self.assertEqual(r["correct"]+r["twin_correct"],48)
                k = (r["model"],r["level"],r["index"])
                if k in original:
                    self.assertEqual(original[k]["predictions_sha256"],r["prediction_sha256"])
                    checked.add(k)
        self.assertEqual(len(checked),140)

    def test_multiple_environments(self):
        rows = json.loads((ROOT/"generalization-mitigation.json").read_bytes())["rows"]
        panel = {(r["model"],r["level"],r["index"],r["varied"],r["inverted"]):r for r in rows}
        self.assertEqual(len(panel),420)
        for (model,l,i,v,b),r in panel.items():
            other = panel[model,l,i,v,1-b]
            if not v:
                self.assertEqual(r["prediction_sha256"],other["prediction_sha256"])
                self.assertEqual(r["hits"]+other["hits"],48)
            if model=="sign":
                if v:
                    self.assertEqual(r["hits"],48)
                    self.assertEqual(r["fits"]+other["fits"],7)
                else:
                    self.assertEqual(r["fits"],7)
