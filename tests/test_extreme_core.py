from collections import defaultdict
from copy import deepcopy
import io
import json
import unittest

import numpy as np

from bioneuron_bench.extreme import trial,solve,Structured
from bioneuron_bench.extreme_world import count,stream
from bioneuron_bench.extreme_bns import score,DOMAINS,COVERAGE,discount,component,calculate


def fixture():
    scope = dict(revision="X1a",model="toy",hardware="simulated",precision="double",
                 policy="fixture",track="syntax")
    rows = []
    for i,(d,t,l,r) in enumerate(sorted(COVERAGE)):
        raw = dict(accuracy=1.,classes=4)
        if d=="biological":
            raw = dict(rmse_mv=0) if t=="voltage" else dict(tp=1,fn=0,fp=0)
        if d=="efficiency":
            raw.update(ms=1,bytes=1048576,operations=100000,mj=1)
        if d=="scalability":
            raw.update(base_rate=1,rate=1,base_bytes=1,bytes=1,base_size=1,size=2)
        if t=="grand":
            raw = dict(direct=1,recall=1,classes=4)
        if t=="continual":
            raw["tasks"] = [10,100,1000,10000][(l-1)//3]
        if d=="knowledge":
            raw["facts"] = 10**(2+sum(l>cut for cut in (2,4,6,9)))
        rows.append(dict(domain=d,test=t,level=l,replicate=r,status="tested",scope=scope.copy(),
                         value=.5 if d=="efficiency" else 1,raw=raw,digest=f"{i+1:064x}"))
    review = {k:deepcopy(v) for k,v in zip(sorted(COVERAGE),rows)}
    return scope,rows,review


class Candidate(unittest.TestCase):
    def test_complete(self):
        scope,rows,review = fixture()
        self.assertEqual(len(rows),1320)
        out = calculate(scope,rows,review)
        self.assertFalse(out["official"])
        self.assertIsNone(out["bns"])
        self.assertAlmostEqual(out["candidate"],100000*.5**.2)
        self.assertIsNone(calculate(scope,rows,None)["candidate"])
        for corrupt in (rows[:-1],rows[:-1]+rows[:1],[dict(rows[0],value=.1)]+rows[1:]):
            self.assertIsNone(calculate(scope,corrupt,review)["candidate"])
        for change in (dict(status="failed"),dict(digest=rows[1]["digest"]),
                       dict(scope={}),dict(value=1.1),dict(level=True),dict(raw={})):
            bad = dict(rows[0],**change)
            checked = review.copy()
            checked[sorted(COVERAGE)[0]] = deepcopy(bad)
            self.assertIsNone(calculate(scope,[bad]+rows[1:],checked)["candidate"])

    def test_formula(self):
        values = dict.fromkeys(DOMAINS,1.)
        self.assertEqual(score(values),100000)
        values["biological"] = .1
        self.assertEqual(score(values),20000)
        values["knowledge"] = 0
        self.assertEqual(score(values),0)
        self.assertAlmostEqual(score(dict.fromkeys(DOMAINS,.5)),50000)
        for q in (-1,-.1,0,.1,1):
            ys = [discount(q,d) for d in (0,.01,.1,.5,1)]
            self.assertEqual(ys,sorted(ys))
            if q<=0:
                self.assertEqual(ys,[q]*5)
        for acc in (0.,.5,1.):
            raw = dict(classes=4,accuracy=acc,ms=1,bytes=1,operations=1,mj=1)
            f = lambda r:component("efficiency","learning",1,r)
            for k in ("ms","bytes","operations","mj"):
                self.assertLessEqual(f(dict(raw,**{k:1000})),f(raw))
        self.assertRaises(ValueError,component,"biological","events",1,dict(tp=0,fp=1,fn=0))
        self.assertRaises(ValueError,component,"knowledge","direct",10,dict(accuracy=1,classes=2,facts=100))


class Stream(unittest.TestCase):
    def test_oracle(self):
        self.assertNotEqual(solve(0,[0,1]),solve(0,[1,0]))
        for level in (1,4,7):
            model = Structured()
            model.reset(1,40,4)
            for t,event in enumerate(stream(0,level,"memory")):
                p = model.predict(event.x)
                if event.phase=="recall":
                    self.assertEqual(p,event.label)
            self.assertEqual(t+1,count(level,"memory"))

    def test_feedback(self):
        calls = []
        class Spy:
            def predict(self,x):
                if x.base is not None or x.flags.writeable:
                    raise ValueError("buffer")
                calls.append("predict")
                return 0

            def learn(self,tick,x,label):
                if x.base is not None:
                    raise ValueError("buffer")
                calls.append(tick)

        seen = []
        for arm in ("full","partial","none"):
            calls.clear()
            log = io.StringIO()
            r = trial(Spy(),"spy",3,"adaptation",12,arm,0,96,defaultdict(list),log)
            seen.append([(e["input_sha256"],e["label"]) for e in map(json.loads,log.getvalue().splitlines())])
            if arm=="full":
                self.assertEqual(calls[:7],["predict"]*6+[0])
                self.assertEqual(r["updates"],91)
            if arm=="none":
                self.assertEqual(r["updates"],0)
        self.assertEqual(seen[0],seen[1])
        self.assertEqual(seen[1],seen[2])
