import unittest
from copy import deepcopy
import numpy as np
from audit.bns_oracle import GRID,DOMAINS,component,combine,discount,oracle
from bioneuron_bench import extreme_bns as candidate


def panel():
    scope = dict(revision="X1a",hardware="fixture",model="mechanical",track="arithmetic",
                 precision="double",policy="no live models")
    seen = {}
    for k in sorted(GRID):
        d,t,l,i = k
        m = {"accuracy":(i+1)/6,"classes":4}
        if d=="biological":
            m = dict(rmse_mv=l) if t=="voltage" else dict(tp=3,fn=i,fp=l)
        if t=="grand":
            m = dict(direct=.75,recall=.25,classes=4)
        if t=="continual":
            m.update(tasks=10**((l+2)//3))
        if d=="efficiency":
            m.update(ms=l,bytes=10**l,operations=5000*l,mj=.34)
        if d=="scalability":
            m.update(base_bytes=64,bytes=128,base_size=32,size=64,base_rate=5,rate=i+1)
        if d=="knowledge":
            m.update(facts=[100,100,1000,1000,10000,10000,100000,100000,
                            100000,1000000,1000000,1000000][l-1])
        seen[k] = dict(domain=d,test=t,level=l,replicate=i,scope=scope.copy(),raw=m,
                       value=component(d,t,l,m),status="tested",digest=f"{len(seen)+1:064x}")
    return scope,deepcopy(list(seen.values())),seen


class Arithmetic(unittest.TestCase):
    def test_oracle(self):
        scope,rows,manifest = panel()
        values,expected = oracle(scope,rows,manifest)
        result = candidate.calculate(scope,rows,manifest)
        self.assertAlmostEqual(result["candidate"],expected,places=8)
        self.assertIsNone(result["bns"])
        for key in values:
            self.assertAlmostEqual(values[key],result["domains"][key],places=12)

    def test_corruption(self):
        scope,rows,manifest = panel()
        for change in (dict(level=1.),dict(replicate=False),dict(status="unverified"),
                       dict(value=float("nan")),dict(digest=rows[1]["digest"]),
                       dict(value=.75),dict(scope=dict(scope,hardware="other"))):
            altered = [dict(rows[0],**change)]+rows[1:]
            with self.assertRaises(ValueError):
                oracle(scope,altered,manifest)
            self.assertIsNone(candidate.calculate(scope,altered,manifest)["candidate"])

    def test_monotone(self):
        for q in np.linspace(-1,1,61).tolist():
            values = [candidate.discount(q,c) for c in np.linspace(0,1,41).tolist()]
            self.assertEqual(values,sorted(values))
            for j,actual in enumerate(values):
                self.assertAlmostEqual(actual,discount(q,j/40))
        for row in np.random.default_rng(177).random((128,5)):
            d = dict(zip(DOMAINS,row.tolist()))
            self.assertAlmostEqual(candidate.score(d),combine(d),places=8)

    def test_four_formats(self):
        from audit.bns_exports import verify
        from bioneuron_bench.extreme_arithmetic import export_arithmetic
        from pathlib import Path
        from tempfile import TemporaryDirectory

        scope,rows,manifest = panel()
        report = candidate.calculate(scope,rows,manifest)
        with TemporaryDirectory() as root:
            out = Path(root)/"panel"
            export_arithmetic(report,out)
            verify(out,scope,rows,manifest)
            for file in sorted(out.iterdir()):
                original = file.read_bytes()
                if file.suffix==".json":
                    altered = original.replace(b'"eligible": false',b'"eligible": true')
                elif file.suffix==".csv":
                    altered = original.replace(b",False",b",True")
                else:
                    altered = original+b"false positive"
                self.assertNotEqual(original,altered)
                file.write_bytes(altered)
                with self.assertRaises(ValueError):
                    verify(out,scope,rows,manifest)
                file.write_bytes(original)
