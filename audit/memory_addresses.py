"""MA2. Public synthetic construction tests, no benchmark credit."""
from collections import Counter
import json
from pathlib import Path
import sys
from time import perf_counter
import numpy as np
from audit.memory_alpha import OneBit


def trial(rows, slots):
    bit = OneBit("cue")
    bit.reset(0,16,2)
    first = {}
    last = {}
    x = np.zeros(16)
    for op,k,val in rows:
        x[10],x[1],x[0] = op,k/8,val
        answer = bit.predict(x)
        address = int(x[1]*8)
        if x[10]==-.5:
            value = int(x[0]>0)
            first.setdefault(address,value)
            last[address] = value
        if x[10]==1:
            assert len(last)==slots and x[0]==0
            return dict(cue=answer,first=first[address],last=last[address],erased=0)
    raise ValueError("missing recall")


def run():
    start = perf_counter()
    records = []
    for seed in range(30301,30306):
        for size in (1,8):
            rng = np.random.default_rng([seed,size])
            totals = {(g,b):Counter() for g in (1,112) for b in (False,True)}
            for _ in range(512):
                values = rng.integers(2,size=size).tolist()
                k = int(rng.integers(size))
                early = [(-.5,i,1-2*values[i]) for i in rng.permutation(size)]
                late = [(-.5,i,2*values[i]-1) for i in rng.permutation(size)]
                for (gap,overwrite),counts in totals.items():
                    stream = (early if overwrite else [])+late+[(-1,0,0)]*gap+[(1,k,0)]
                    for name,answer in trial(stream,size).items():
                        counts[name] += int(answer==values[k])
            if perf_counter()-start>60:
                raise TimeoutError
            for (gap,overwrite),counts in totals.items():
                records.append(dict(seed=seed,slots=size,delay=gap,overwrite=overwrite,n=512,
                                    counts=counts,accuracy={k:v/512 for k,v in counts.items()}))
    gates = {
        "one":all(r["accuracy"]["cue"]==1 for r in records if r["slots"]==1),
        "many":all(sum(r["counts"]["cue"] for r in records if r["slots"]==8 and
                       r["delay"]==g)/(10*512)<.65 for g in [1,112]),
        "last":all(r["accuracy"]["last"]==1 for r in records),
        "first":all(r["accuracy"]["first"]==0 for r in records if r["overwrite"]),
        "erased":.45<sum(r["counts"]["erased"] for r in records)/(40*512)<.55,
    }
    return dict(results=records,gates=gates,seconds=perf_counter()-start,official=False)


if __name__=="__main__":
    data = run()
    with Path(sys.argv[1]).open("x",encoding="ascii",newline="\n") as dest:
        json.dump(data,dest,separators=(",",":"))
        dest.write("\n")
    if not all(data["gates"].values()):
        raise ValueError("construction gate failed")
