"""X2 state damage and gradual contextual drift. Trusted development exercise."""
import argparse
from collections import defaultdict
from hashlib import sha256
import itertools
import json
from pathlib import Path
from time import perf_counter,process_time

import numpy as np
import psutil

from .signed_metrics import paired_pp

MIX = (0,0,0,.25,.5,.75,1,1,.75,.5,.25,0)
SEEDS = (1411,3037,5723,6121,8701)
TEACHERS = ("full","partial","none")
PROC = psutil.Process()


class Lookup:
    """Two learned tables and a short explicit register file. No generator input."""
    def reset(self,seed):
        self.data = bytearray([255]*64)

    def snapshot(self):
        return bytes(self.data)

    def replace(self,data):
        if type(data)!=bytes or len(data)!=64:
            raise ValueError("expected fixed-size byte state")
        self.data[:] = data

    def predict(self,x):
        kind,context,_,slot,value,*ops = x
        if kind==0:
            self.data[32+slot] = value
            return 0
        if kind==1:
            value = self.data[32+slot]
        for op in ops:
            value = self.data[context*16+op*4+value]
            if value>=4:
                value = 0
        return value

    def learn(self,original_tick,x,y):
        kind,context,_,_,value,op = x
        if kind!=2:
            raise ValueError("only direct demonstrations")
        self.data[16*context+4*op+value] = y


def intervene(adapter,edits,damaged):
    before = adapter.snapshot()
    if len(before)!=64 or len(set(index for index,_ in edits))!=8:
        raise ValueError("invalid fault contract")
    after = bytearray(before)
    for index,bit in edits:
        if not 0<=index<16 or bit not in (0,1):
            raise ValueError("invalid bit")
        if damaged:
            after[index] ^= 1<<bit
    adapter.replace(bytes(after))
    if adapter.snapshot()!=bytes(after):
        raise RuntimeError("state replacement failed")
    return dict(before=before.hex(),after=bytes(after).hex(),edits=edits)


def generate(world):
    op,rng,mask,fault = [np.random.default_rng([72819,world,i]) for i in range(4)]
    permutations = list(itertools.permutations(range(4)))
    maps = [permutations[i] for i in op.permutation(24)[:8]]
    edits = list(zip(fault.choice(16,8,replace=False).tolist(),fault.integers(0,2,8).tolist()))
    for stage,p in enumerate(MIX):
        rows = []
        memory = rng.integers(4,size=32).tolist()
        def push(kind,slot,value,ops,phase):
            b = int(rng.random()<p)
            noise = int(rng.integers(-16,17))
            x = (kind,b,noise,slot,value,*ops)
            label = memory[slot] if kind==1 else value
            for opcode in ops:
                label = maps[b*4+opcode][label]
            a,c = mask.random(2)
            rows.append((phase,x,label if kind else None,bool(a<.7),bool(c<.2)))
        for key in rng.permutation(32).tolist():
            push(0,key,memory[key],(),"write")
        for _ in range(4):
            for i in rng.permutation(np.repeat(np.arange(4),16)).tolist():
                push(2,-1,int(rng.integers(4)),(i,),"practice")
        length = (2,4,8)[stage%3]
        for key in rng.permutation(32).tolist():
            push(1,key,-1,rng.integers(4,size=length).tolist(),"recall")
        for _ in range(64):
            push(2,-1,int(rng.integers(4)),rng.integers(4,size=length).tolist(),"direct")
        yield stage,rows,edits


def lifetime(schedule,world,teacher,damaged,factory=Lookup):
    if teacher not in TEACHERS or type(damaged)!=bool:
        raise ValueError("invalid condition")
    model = factory()
    start,cpu = perf_counter(),process_time()
    model.reset(SEEDS[world])
    history = sha256()
    inputs = sha256()
    tick = peak = 0
    pending = {}
    stages = []
    lesion = None
    for stage,rows,edits in schedule:
        results = defaultdict(list)
        selected = lost = delivered = 0
        for j,(phase,x,y,allow,drop) in enumerate(rows):
            if stage==2 and j==320:
                if pending:
                    raise RuntimeError("unconsumed teacher labels")
                lesion = intervene(model,edits,damaged)
                lesion.update(tick=tick,pre=history.hexdigest())
            p = model.predict(x)
            if type(p)!=int or p not in range(4):
                raise ValueError("invalid response")
            history.update(bytes([p]))
            if y is not None:
                results[phase].append(int(y==p))
            release = False
            if phase=="practice" and (teacher=="full" or teacher=="partial" and allow):
                selected += 1
                if teacher=="partial" and drop:
                    lost += 1
                else:
                    pending[tick+3] = (tick,x,y)
                    release = True
            inputs.update(json.dumps([x,y,release],separators=(",",":")).encode())
            if len(pending)>4:
                raise RuntimeError("queue overflow")
            if tick in pending:
                model.learn(*pending.pop(tick))
                delivered += 1
            tick += 1
        rss = PROC.memory_info().rss
        peak = max(peak,rss)
        if (pending or selected-lost!=delivered or len(model.snapshot())!=64 or rss>400*2**20
                or tick>4608 or perf_counter()-start>60):
            raise RuntimeError("lifetime budget or feedback mismatch")
        stages.append(dict(stage=stage+1,selected=selected,lost=lost,delivered=delivered,
                           state=sha256(model.snapshot()).hexdigest(),
                           accuracy={k:sum(v)/len(v) for k,v in results.items()}))
    if tick!=4608 or lesion is None:
        raise RuntimeError("incomplete schedule")
    return dict(world=world,teacher=teacher,damaged=damaged,intervention=lesion,events=tick,
                observations=inputs.hexdigest(),predictions=history.hexdigest(),stages=stages,
                cpu_s=process_time()-cpu,wall_s=perf_counter()-start,peak_sampled=peak,
                payload=64,energy_j=None,gpu=None,operations=None)


def panel():
    rows = []
    for w in range(5):
        schedule = tuple(generate(w))
        for mode in TEACHERS:
            a,b = (lifetime(schedule,w,mode,fault) for fault in (False,True))
            if (a["observations"]!=b["observations"] or
                    any(a["intervention"][k]!=b["intervention"][k] for k in ("pre","before","tick","edits"))):
                raise RuntimeError("unpaired schedules")
            rows.extend([a,b])
    stats = {}
    for mode in TEACHERS:
        def paired(i):
            def group(flag):
                return {r["world"]:r["stages"][i]["accuracy"]["direct"] for r in rows
                        if r["teacher"]==mode and r["damaged"]==flag}
            return paired_pp(group(False),group(True))
        stats[mode] = [paired(i) for i in range(12)]
    return dict(protocol="X2",official=False,bns=None,energy_eligible=False,rows=rows,
                direct_gap_pp=stats,impaired=stats["partial"][2]["mean"]>0)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    result = panel()
    with args.out.open("x",encoding="utf8") as f:
        json.dump(result,f,allow_nan=False)
