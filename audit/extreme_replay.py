"""Independent X1a stream and decision checks; no runner or adapter imports."""
import hashlib
import json
from pathlib import Path
from collections import Counter
import sys
import numpy as np
from bioneuron_bench.extreme_world import stream


def check(cond, reason):
    if not cond:
        raise ValueError(reason)


def solve(x, bank):
    k,j,u,n,v,w = map(int,x[:6])
    if k==1:
        check(u==v==w==-1 and j in bank,"missing write")
        a = bank[j]
    else:
        a,count = Counter((u,v,w)).most_common(1)[0]
        check(count>=2 and 0<=a<4,"replicas")
        if k==0:
            bank[j] = a
    for op in x[8:8+n]:
        if op==0:
            a = (a+1)&3
        elif op==1:
            a ^= 3
        elif op==2:
            a ^= int(a<2)
        elif op==3:
            a ^= 3*int(a in (1,2))
        else:
            raise ValueError("opcode")
    return a


GAPS = [10]*3+[100]*3+[1000]*3+[10000]*2+[100000]

def reference(world, track, feedback):
    grand = track=="grand"
    end = sum(GAPS)+12*107 if grand else 0
    for level,gap in enumerate(GAPS,1):
        if level==1 or not grand:
            start,bank,seen,pending,guess = 0,{},[0]*4,{},0
        memory = track in ("memory","grand")
        adaptive = track in ("adaptation","grand")
        length = (gap+11 if memory else 0)+(96 if track!="memory" else 0)
        h,blind,solver = (hashlib.sha256() for _ in range(3))
        direct,taught,total = 0,0,0
        offsets,graded,addresses = [],[],{}
        for t,e in enumerate(stream(world,level,track,feedback),start):
            total += 1
            x = e.x
            raw = x.astype("<i2",copy=False).tobytes()
            z = solve(x,bank)
            straight = (z+guess)%4
            baseline = seen.index(min(seen))
            solver.update(bytes((straight,)))
            blind.update(bytes((baseline,)))
            due = None
            if e.phase=="write":
                addresses[int(x[1])] = t
                check(e.label==-1 and e.delay is None,"taught write")
            else:
                off = (e.label-z)%4
                if e.phase=="direct":
                    if direct%24==0:
                        if adaptive and offsets:
                            check(off!=offsets[-1],"no switch")
                        offsets.append(off)
                    direct+=1
                else:
                    check(t-addresses[int(x[1])]-1==gap,"memory distance")
                check(off==(offsets[-1] if adaptive else 0),"invalid composition")
                if e.delay is not None:
                    check(adaptive and e.phase=="direct" and feedback!="none","invalid feedback")
                    check(e.delay==(level-1)//2,"latency")
                    if t+e.delay<(end if grand else length):
                        due = t+e.delay
                        pending.setdefault(due,[]).append((off,e.label))
                elif feedback=="full" and adaptive and e.phase=="direct":
                    raise ValueError("missing teacher")
                graded.append((t,e.phase,e.label,due,hashlib.sha256(raw).hexdigest(),baseline,straight))
            h.update(raw+bytes((1+e.label,1+due-t if due is not None else 0)))
            for guess,y in pending.pop(t,()):
                taught += 1
                seen[y]+=1
        check(total==length,"length")
        yield start,total,taught,h.hexdigest(),blind.hexdigest(),solver.hexdigest(),graded
        start+=length


def verify(folder,models,tracks,feedback="partial"):
    d = json.loads((folder/"report.json").read_bytes())
    check(d["official"] is False and d["bns"] is None and d["suite"]=="X1a","scope")
    check((d["models"],d["tracks"],d["feedback"])==(models,tracks,feedback),"inventory")
    lookup = {(w,t,l):ref for t in tracks for w in range(5)
              for l,ref in enumerate(reference(w,t,feedback),1)}
    rows = iter(d["rows"])
    with (folder/"events.jsonl").open(encoding="utf8") as file:
        for model in models:
            worlds = []
            for w in range(5):
                cells = []
                for t in tracks:
                    for l in range(1,13):
                        start,total,taught,digest,b,s,events = lookup[w,t,l]
                        r = next(rows)
                        key = dict(model=model,world=w,track=t,level=l)
                        for k,v in dict(key,first_tick=start,events=total,updates=taught,scored=len(events),input_sha256=digest).items():
                            check(r[k]==v,k)
                        cm = np.zeros((4,4),int)
                        seen = {}
                        ph = hashlib.sha256()
                        for tick,phase,y,due,sha,blind,solver in events:
                            recorded = json.loads(next(file))
                            p = recorded["prediction"]
                            check(type(p) is int and 0<=p<=3,"class")
                            check(recorded==dict(key,tick=tick,phase=phase,label=y,score=True,
                                depth=2**((l-1)//2),prediction=p,release=due,input_sha256=sha),"event")
                            check(p=={"blind":blind,"structured":solver}.get(model,p),"causal decision")
                            seen.setdefault(phase,[]).append(y==p)
                            cm[y,p]+=1
                            ph.update(bytes([p]))
                        expected = {"blind":b,"structured":s}.get(model,ph.hexdigest())
                        check(expected==r["predictions_sha256"],"prediction digest")
                        check(cm.tolist()==r["matrix"],"matrix")
                        accuracy = np.mean([np.mean(v) for v in seen.values()])
                        signed = (accuracy-.25)/.75
                        check(abs(accuracy-r["accuracy"])<1e-12 and abs(signed-r["signed"])<1e-12,"score")
                        cells.append(signed)
                worlds.append(np.mean(cells))
            a = np.array(worlds)
            interval = a[np.random.default_rng(271828).integers(0,5,(10000,5))].mean(1)
            v = d["summary"][model]
            check(np.allclose([a.mean(),*np.percentile(interval,[2.5,97.5])],
                  [v["mean"],v["low"],v["high"]],rtol=0,atol=1e-12),"interval")
        check(next(rows,None) is None and not file.read(),"extra rows")
    print(feedback,len(models)*len(lookup),"cells checked")


if __name__=="__main__":
    names = "random linear lif adaptive_lif mlp recurrent associative local_snn biophysical".split()
    if sys.argv[1]=="frontier":
        verify(Path(sys.argv[2]),names,["composition","adaptation"])
    elif sys.argv[1]=="core":
        verify(Path(sys.argv[2]),["blind","structured"],["composition","memory","adaptation","grand"],
               sys.argv[3] if len(sys.argv)==4 else "partial")
    else:
        raise ValueError("expected frontier or core")
