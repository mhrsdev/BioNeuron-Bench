"""Paired synthetic sensitivity stress. No participant observations or model fitting."""
import argparse
import json
from pathlib import Path

import numpy as np

from .bns13 import PLAN,DOMAINS,must


def methods(x):
    must(x.ndim==2 and x.shape[1]==len(PLAN) and np.all((x>=0)&(x<=1)))
    w = np.array([v[0] for v in PLAN.values()])
    additive = (w*x).sum(axis=1)
    membership = np.array([DOMAINS.index(v[1]) for v in PLAN.values()])
    grouped = []
    for i in range(len(DOMAINS)):
        subset = membership==i
        grouped.append((x[:,subset]*w[subset]).sum(axis=1)/w[subset].sum())
    grouped = np.stack(grouped)
    bound = 200000*grouped.min(axis=0)
    return dict(additive=additive,category=np.minimum(additive,200000*x.min(axis=1)),
                domain=np.minimum(additive,bound),
                earlier=np.minimum(100000*np.prod(grouped,axis=0)**.2,bound))


def describe(before,after,changed,sign):
    differences = sign*(after[changed]-before[changed])
    must(len(differences)>0 and np.all(differences>=-1e-8))
    delta = np.abs(differences)
    return dict(eligible=len(delta),unchanged=float((delta<=1e-8).mean()),
                median=float(np.median(delta)),p95=float(np.percentile(delta,95)))


def stress(j):
    n = 5000
    rng = np.random.default_rng([17813,j])
    x = rng.uniform(.2,.8,(n,len(PLAN)))
    i = np.arange(n)
    if j==1:
        x[i,rng.integers(len(PLAN),size=n)] = 0
    elif j==2:
        x[rng.random(x.shape)<.2] = 0
    slot = rng.integers(len(PLAN),size=n)
    base = methods(x)
    plus,minus,stronger = x.copy(),x.copy(),x.copy()
    plus[i,slot] += .02
    minus[i,slot] = np.maximum(0.,minus[i,slot]-.02)
    stronger[i,x.argmax(1)] += .10
    inc,dec,improve = map(methods,(plus,minus,stronger))
    scores = {}
    for key,v in base.items():
        count = int((v==0).sum())
        ok = improve[key]-v
        must(np.all(ok>=-1e-8))
        scores[key] = dict(mean=float(v.mean()),zeros=count,share_zero=count/n,
                           pairs_tied_zero=count*(count-1)/(n*(n-1)),
                           stronger_increased=float((ok>1e-8).mean()),
                           plus=describe(v,inc[key],(plus!=x).any(1),1),
                           minus=describe(v,dec[key],(minus!=x).any(1),-1))
    return scores


def run():
    return dict(study="S1",official=False,per_stratum=5000,synthetic=True,
                profiles={k:stress(i) for i,k in enumerate(("interior","single_zero","sparse"))})


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    opts = parser.parse_args()
    with opts.out.open("x",encoding="utf8",newline="\n") as f:
        json.dump(run(),f,indent=2,allow_nan=False)
        f.write("\n")
