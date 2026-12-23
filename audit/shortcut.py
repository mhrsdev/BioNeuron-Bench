"""Held-world diagnostic on development inputs only. No entrant outputs."""
import json
from pathlib import Path
import sys
import numpy as np
from bioneuron_bench.extreme_world import stream


def panel(track,level):
    index = []
    labels = []
    for w in range(5):
        events = [e for e in stream(w,level,track) if e.phase!="write"]
        index.append(np.stack([e.x for e in events]).astype(int)+16)
        labels.append([e.label for e in events])
    x,y = np.array(index),np.array(labels)
    weights = np.where(x[0,:,0]==17,96,10) if track=="grand" else np.ones(x.shape[1],int)
    x = np.concatenate([x,np.zeros((*x.shape[:2],1),int)],axis=2)
    code = x+np.arange(41)*272
    hist = np.empty((5,41*272,4),dtype=int)
    for w in range(5):
        hist[w] = np.bincount((4*code[w]+y[w,:,None]).ravel(),
                              weights=weights.repeat(41),minlength=41*272*4).reshape(-1,4)
    results = []
    total = hist.sum(0)
    for w in range(5):
        past = total-hist[w]
        counts = past[code[w]]
        pred = np.where(counts.sum(2)>0,counts.argmax(2),past[-272].argmax())
        results.append(np.average(pred==y[w,:,None],axis=0,weights=weights))
    return np.stack(results)


if __name__=="__main__":
    report = dict(official=False,bns=None,order="level, world, coordinate 0-39 then constant",tracks={})
    for track in ("composition","memory","adaptation","grand"):
        v = np.stack([panel(track,l) for l in range(1,13)])
        levels = v.mean(1)
        pooled = levels.mean(0)
        report["tracks"][track] = dict(scores=v.tolist(),means=pooled.tolist(),
            flagged=np.where((pooled>.35)|(levels.max(0)>.5))[0].tolist())
        print(track,int(pooled[:-1].argmax()),pooled[:-1].max(),levels[:,:-1].max(),
              pooled[-1],report["tracks"][track]["flagged"])
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as out:
        json.dump(report,out,allow_nan=False)
        out.write("\n")
