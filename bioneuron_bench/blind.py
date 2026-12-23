"""Post-release input-blind schedule diagnostic for development data only."""
from dataclasses import replace
from fractions import Fraction
import json
from math import comb
from pathlib import Path
from statistics import fmean

import numpy as np

from .engine import exercise,seed_pair
from .signed_metrics import paired_pp
from .tasks import AXES,generate

PANEL = ("online","continual","reversal","adaptability","efficiency","scalability",
         "short_memory","sequence_prediction")


class Blind:
    def reset(self,seed,width,classes):
        self.d = 0

    def predict(self,x):
        return int(self.d<0)

    def learn(self,x,y):
        self.d += 2*int(y)-1


def depletion(n):
    """Expected accuracy for sample without replacement and complete feedback."""
    if type(n)!=int or not 1<=n<=100:
        raise ValueError("expected 1 to 100 examples of each class")
    total = Fraction()
    for k in range(2*n):
        for j in range(max(0,k-n),min(k,n)+1):
            probability = Fraction(comb(n,j)*comb(n,k-j),comb(2*n,k))
            total += probability*Fraction(n-min(j,k-j),2*n-k)
    return total/(2*n)


def summarize(stream,seed):
    r = exercise(Blind,stream,seed,16)
    return dict(confusion=r["matrix"],feedback=len([t for t in stream if t.feedback]),
                samples=sum(t.score for t in stream),stream=r["stream_hash"],
                accuracy=r["accuracy"],balanced=r["balanced_accuracy"])


def pair(axis,level,index):
    data,model = seed_pair(axis,level,index)
    original = generate(axis,level,data)
    seq = np.random.SeedSequence([4709,AXES.index(axis),level,index])
    rng = np.random.default_rng(seq)
    altered = [replace(t,target=int(rng.integers(2))) for t in original]
    return dict(axis=axis,level=level,index=index,original=summarize(original,model),
                fair=summarize(altered,model))


def panel():
    raw,summary = [],{}
    for axis in PANEL:
        rows = [pair(axis,level,i) for level in range(1,8) for i in range(5)]
        raw.extend(rows)
        def grouped(arm,key="accuracy"):
            return {i:fmean(r[arm][key] for r in rows if r["index"]==i) for i in range(5)}
        summary[axis] = dict(
            means={arm:{k:fmean(grouped(arm,k).values()) for k in ("accuracy","balanced")}
                   for arm in ("original","fair")},
            excess_pp=paired_pp(grouped("original"),grouped("fair")))
    return dict(protocol="R3",official=False,theory={str(n):float(depletion(n)) for n in (8,24)},
                summary=summary,rows=raw)


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    result = panel()
    with args.out.open("x",encoding="utf8") as handle:
        json.dump(result,handle,allow_nan=False)
