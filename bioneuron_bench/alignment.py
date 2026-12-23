"""AV1 synthetic fixtures. Offline comparator sees only the current prefix."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns
import sys

import numpy as np

PREFIXES = (50,100,200,300,500,1000)


def quartet(world,level,k):
    rng = np.random.default_rng([98124,world,level,k])
    t = int(rng.integers(1,76))
    audio = rng.uniform(-.1,.1,8000).astype("<f4")
    video = rng.uniform(-.1,.1,(100,8,8)).astype("<f4")
    i,j = rng.integers(0,7,size=2)
    a,b = [],[]
    for start in (t,t+13-level):
        x,y = audio.copy(),video.copy()
        seconds = np.arange(80)/8000
        x[start*80:(start+1)*80] += np.sin(2*np.pi*(400*seconds+60000*seconds**2))
        y[start,i:i+2,j:j+2] = 1.
        a.append(x)
        b.append(y)
    for z in rng.permutation(4):
        left,right = divmod(int(z),2)
        yield a[left],b[right],int(left==right)


def compare(x,y):
    if x.shape!=(len(y)*80,) or y.shape[1:]!=(8,8) or not len(y):
        raise ValueError("unaligned channels")
    a = np.max(np.abs(x.reshape(-1,80)),axis=1)>.5
    b = y.max(axis=(1,2))>.5
    return int(np.array_equal(a,b)),int(a.any()),int(b.any())


def summarize(group,n):
    ledger = sha256()
    hits = np.zeros((3,2,2),int)
    ceiling = 0
    for examples in group:
        joint = {}
        left,right = Counter(),Counter()
        for x,y,b in examples:
            a,v = x[:80*n].copy(),y[:n].copy()
            a.flags.writeable = v.flags.writeable = False
            p = compare(a,v)
            for i,prediction in enumerate(p):
                hits[i,b,prediction] += 1
            ah,vh = sha256(a).digest(),sha256(v).digest()
            ledger.update(ah+vh)
            left[ah] += 1 if b else -1
            right[vh] += 1 if b else -1
            joint.setdefault((ah,vh),Counter())[b]+=1
        if any(left.values()) or any(right.values()):
            raise ValueError("unbalanced single-channel views")
        ceiling += sum(max(pair.values()) for pair in joint.values())
    ncorrect = hits.trace(axis1=1,axis2=2).tolist()
    if ncorrect!=[ceiling,48,48] or (n==100 and ceiling!=96):
        raise ValueError("protocol mismatch")
    return dict(prefix_ms=n*10,sha256=ledger.hexdigest(),cm=hits.tolist(),best_correct=ceiling)


def run():
    cells = []
    generate = test = 0
    for w in range(5):
        for l in range(1,13):
            start = perf_counter_ns()
            groups = [list(quartet(w,l,k)) for k in range(24)]
            middle = perf_counter_ns()
            cells.extend(dict(world=w,level=l,**summarize(groups,t//10)) for t in PREFIXES)
            generate += middle-start
            test += perf_counter_ns()-middle
    acc = np.array([r["best_correct"] for r in cells]).reshape(5,12,6)/96
    paired = acc.mean(1)
    boots = paired[np.random.default_rng(271828).integers(5,size=(10000,5))].mean(1)
    return dict(official=False,bns=None,order=["aligned","audio","video"],rows=cells,
                generation_ns=generate,evaluation_ns=test,mean=paired.mean(0).tolist(),
                levels=acc.mean(0).tolist(),ci=np.percentile(boots,[2.5,97.5],axis=0).tolist())


if __name__=="__main__":
    data = run()
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:
        json.dump(data,f,indent=1,allow_nan=False)
        f.write("\n")
