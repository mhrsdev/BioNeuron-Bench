"""Scalar S1 replay with independent category assignments. Run via python -m audit.s1."""
import json
from math import fsum, isclose
from pathlib import Path
from statistics import geometric_mean, quantiles

import numpy as np

from .bns13 import WEIGHTS,GROUPS,digest,require,verify_bundle

W = list(map(int,WEIGHTS))


def score(row):
    groups = [fsum(row[i]*W[i] for i in ix)/sum(W[i] for i in ix) for ix in GROUPS.values()]
    overall = fsum(v*w for v,w in zip(row,W))
    floor = min(groups)*200000
    return [overall,min(overall,min(row)*200000),min(overall,floor),
            min(100000*geometric_mean(groups),floor) if floor else 0.]


def stress(root):
    data = json.loads((root/"stress.json").read_bytes())
    require(data["synthetic"] and not data["official"] and data["per_stratum"]==5000)
    for j,stratum in enumerate(("interior","single_zero","sparse")):
        rng = np.random.default_rng([17813,j])
        n = 5000
        rows = rng.uniform(.2,.8,size=(n,13))
        if j==1:
            for row,k in zip(rows,rng.integers(13,size=n)):
                row[k] = 0
        elif j==2:
            rows[rng.random((n,13))<.2] = 0
        samples = []
        for row,k in zip(rows.tolist(),rng.integers(13,size=n)):
            base = score(row)
            strong = row.copy()
            strong[row.index(max(row))] += .1
            plus,minus = row.copy(),row.copy()
            plus[k] += .02
            minus[k] = max(0.,minus[k]-.02)
            samples.append((base,score(strong),score(plus),score(minus) if row[k] else None))
        def check(record,**kw):
            require(all(isclose(record[k],v,abs_tol=1e-8,rel_tol=1e-12) for k,v in kw.items()))
        for i,label in enumerate(("additive","category","domain","earlier")):
            r = data["profiles"][stratum][label]
            vals = [x[0][i] for x in samples]
            n0 = vals.count(0.)
            check(r,mean=fsum(vals)/n,zeros=n0,share_zero=n0/n,pairs_tied_zero=n0*(n0-1)/(n*(n-1)),
                  stronger_increased=sum(x[1][i]-x[0][i]>1e-8 for x in samples)/n)
            for idx,op,sign in [(2,"plus",1),(3,"minus",-1)]:
                changes = [(x[idx][i]-x[0][i])*sign for x in samples if x[idx] is not None]
                require(min(changes)>=-1e-8)
                q = quantiles(list(map(abs,changes)),n=20,method="inclusive")
                check(r[op],eligible=len(changes),median=q[9],p95=q[18],
                      unchanged=sum(v<=1e-8 for v in changes)/len(changes))
            if label=="category":
                print(stratum,n0,r["stronger_increased"])


if __name__=="__main__":
    folder = Path(__file__).resolve().parents[1]/"docs"/"bns13"
    require(digest(json.loads((folder/"reference.json").read_bytes()))==
            "4ca953ec91accd825fe265103a61b7efd4a48eeeed7f593230f35f77cc2de427")
    print("Synthetic fixture",verify_bundle(folder/"sample"))
    stress(folder)
