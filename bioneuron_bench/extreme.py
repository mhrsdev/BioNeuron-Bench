"""X1 trusted, public, causal development harness."""
import argparse
from collections import defaultdict
import hashlib
import json
import platform
from pathlib import Path
import sys
import time

import numpy as np
import psutil

from .extreme_world import stream, count, LEVELS, TRACKS, MODEL_SEEDS
from .signed_metrics import whole_world

now = time.perf_counter_ns
proc = psutil.Process()


class Blind:
    def reset(self,seed,width,k):
        self.n = [0]*k

    def predict(self,x):
        return self.n.index(min(self.n))

    def learn(self,tick,x,label):
        self.n[label] += 1

    def resources(self):
        return {"label_counters":4}


def solve(value,program):
    for op in program:
        if op==0:
            value = (value+1)%4
        elif op==1:
            value = 3-value
        elif op==2 and value<=1:
            value = 1-value
        elif op==3 and 1<=value<=2:
            value = 3-value
    return int(value)


class Structured:
    def reset(self,seed,width,k):
        self.memory = bytearray(256)
        self.offset = 0
        self.ops = 0

    def read(self,x):
        a,b,c = int(x[2]),int(x[4]),int(x[5])
        v = a if a in (b,c) else b
        if x[0]==1:
            v = self.memory[x[1]]
        self.ops += int(x[3])
        return solve(v,x[8:8+int(x[3])])

    def predict(self,x):
        v = self.read(x)
        if x[0]==0:
            self.memory[x[1]] = v
        return (v+self.offset)%4

    def learn(self,tick,x,label):
        self.offset = (label-self.read(x))%4

    def resources(self):
        return dict(auxiliary_bytes=len(self.memory),program_operations=self.ops,offset_slots=1)


REFERENCES = {"blind":Blind,"structured":Structured}


def metrics(seq):
    if not seq:
        return None
    q = np.percentile(seq,[50,95,99])/1e6
    return dict(count=len(seq),total_ms=sum(seq)/1e6,p50_ms=q[0],p95_ms=q[1],p99_ms=q[2])


def trial(model,name,world,track,level,feedback,start,end,pending,log):
    input_hash = hashlib.sha256()
    pred_hash = hashlib.sha256()
    hits,phases = [],defaultdict(list)
    cm = np.zeros((4,4),dtype=int)
    begin,cpu = now(),time.process_time_ns()
    predict,update = [],[]
    sync = getattr(model,"synchronize",None)
    for tick,e in enumerate(stream(world,level,track,feedback),start):
        x = e.x.copy()
        x.flags.writeable = False
        t = now()
        p = model.predict(x)
        if sync:
            sync()
        predict.append(now()-t)
        if type(p) is bool or not isinstance(p,(int,np.integer)) or not 0<=p<4:
            raise ValueError("invalid prediction")
        p = int(p)
        pred_hash.update(bytes([p]))
        raw = e.x.astype("<i2",copy=False).tobytes()
        input_hash.update(raw)
        due = tick+e.delay if e.delay is not None and tick+e.delay<end else None
        input_hash.update(bytes([e.label+1,0 if due is None else due-tick+1]))
        if e.phase!="write":
            cm[e.label,p] += 1
            hits.append(int(p==e.label))
            phases[e.phase].append(hits[-1])
            item = dict(model=name,world=world,level=level,track=track,tick=tick,
                        prediction=p,label=e.label,score=True,release=due,phase=e.phase,
                        depth=int(e.x[3]),input_sha256=hashlib.sha256(raw).hexdigest())
            log.write(json.dumps(item)+"\n")
        if due is not None:
            pending[due].append((tick,e.x.copy(),e.label))
        for when,old,label in pending.pop(tick,()):
            t = now()
            model.learn(when,old,label)
            if sync:
                sync()
            update.append(now()-t)
    elapsed = (now()-begin)/1e9
    cpu_s = (time.process_time_ns()-cpu)/1e9
    if len(predict)!=count(level,track):
        raise RuntimeError("event count")
    perf = {k:sum(v)/len(v) for k,v in phases.items()}
    acc = sum(perf.values())/len(perf)
    return dict(model=name,world=world,track=track,level=level,first_tick=start,
                events=len(predict),updates=len(update),scored=len(hits),
                accuracy=acc,pooled=sum(hits)/len(hits),phases=perf,
                signed=(4*acc-1)/3,matrix=cm.tolist(),prevalence=(cm.sum(1)/len(hits)).tolist(),
                curve=[float(v.mean()) for v in np.array_split(hits,4)],
                input_sha256=input_hash.hexdigest(),predictions_sha256=pred_hash.hexdigest(),
                wall_s=elapsed,events_s=len(predict)/elapsed,cpu_s=cpu_s,rss_end=proc.memory_info().rss,
                prediction=metrics(predict),learning=metrics(update),gpu=None,energy_j=None,
                declared=getattr(model,"resources",dict)())


def run(*,models=None,tracks=TRACKS,out,feedback="partial"):
    from .extreme_reports import export
    models = REFERENCES if models is None else models
    tracks = tuple(tracks)
    if not models or not tracks or len(set(tracks))!=len(tracks) or not set(tracks)<=set(TRACKS):
        raise ValueError("models and valid distinct tracks required")
    if sum(count(l,t) for t in tracks for l in LEVELS)*5>10_000_000:
        raise ValueError("event budget")
    folder = Path(out)
    folder.mkdir(exist_ok=False,parents=True)
    rows,matched,summary = [],{},{}
    with (folder/"events.jsonl").open("x",encoding="utf8",newline="\n") as log:
        for name,factory in models.items():
            values = []
            for world,seed in enumerate(MODEL_SEEDS):
                cells = []
                for track in tracks:
                    life = sum(count(l,track) for l in LEVELS)
                    for level in LEVELS:
                        if track!="grand" or level==1:
                            obj = factory()
                            obj.reset(seed,40,4)
                            tick = 0
                            pending = defaultdict(list)
                        end = life if track=="grand" else count(level,track)
                        row = trial(obj,name,world,track,level,feedback,tick,end,pending,log)
                        tick += row["events"]
                        if tick==end and pending:
                            raise RuntimeError("missing feedback")
                        key = (world,level,track)
                        if matched.setdefault(key,row["input_sha256"])!=row["input_sha256"]:
                            raise RuntimeError("unpaired schedules")
                        if factory is Structured and track in ("memory","composition") and row["accuracy"]!=1:
                            raise RuntimeError("constructive check failed")
                        rows.append(row)
                        cells.append(row["signed"])
                values.append(sum(cells)/len(cells))
            summary[name] = whole_world(values)
    report = dict(suite="X1a",feedback=feedback,official=False,bns=None,
                  models=list(models),tracks=list(tracks),worlds=5,levels=12,
                  machine=platform.machine(),os=platform.system(),python=platform.python_version(),
                  numpy=np.__version__,model_seeds=MODEL_SEEDS,summary=summary,rows=rows)
    export(report,folder)
    return report


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--feedback",choices=("partial","full","none"),default="partial")
    args = parser.parse_args()
    print(json.dumps(run(out=args.out,feedback=args.feedback)["summary"]))
