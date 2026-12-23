"""HR2. Trusted local model API for randomized read positions. Never imports plugins."""
from array import array
from collections import OrderedDict
import argparse
import json
from hashlib import sha256
from pathlib import Path
from random import Random
from struct import pack
from sys import getsizeof
from time import perf_counter_ns as clock, process_time_ns

import psutil

from .horizon_stream import canonical, require
from .causal_worlds import interval

LOADS = (64,128,256,512)
SCHEDULES = ("ordered","random")


class Signed:
    """Class-specific saturating counters. No key storage or read updates."""
    __slots__ = ("matrix",)

    def __init__(self, k):
        self.matrix = array("b",[0])*120

    def write(self, key, value):
        for i in range(30):
            ix = 30*value+i
            step = 1 if (key >> i)&1 else -1
            self.matrix[ix] = min(7,max(-7,self.matrix[ix]+step))

    def read(self, key):
        best, index = -211, 0
        for c in range(4):
            total = 0
            for i in range(30):
                v = self.matrix[30*c+i]
                total += v if (key >> i)&1 else -v
            if total>best:
                best, index = total,c
        return index,None

    def bytes(self):
        return getsizeof(self)+getsizeof(self.matrix)


class Table:
    __slots__ = ("table","limit","count")

    def __init__(self,k):
        self.table = OrderedDict()
        self.limit = k
        self.count = 0

    def write(self,key,value):
        if len(self.table)==self.limit:
            self.table.popitem(last=False)
        self.table[key] = value,self.count
        self.count += 1

    def read(self,key):
        return self.table.get(key,(0,None))

    def bytes(self):
        return (getsizeof(self)+56+getsizeof(self.table)
                +len(self.table)*(getsizeof((0,0))+84))


class Clock:
    __slots__ = ("buffer","put","get")

    def __init__(self,k):
        self.buffer = bytearray(k)
        self.put = self.get = 0

    def write(self,key,value):
        self.buffer[self.put] = value
        self.put = (self.put+1)%len(self.buffer)
        self.get = 0

    def read(self,key):
        value = self.buffer[self.get]
        self.get = (self.get+1)%len(self.buffer)
        return value,None

    def bytes(self):
        return getsizeof(self)+getsizeof(self.buffer)+56


class Frequency:
    __slots__ = ("hist","done")

    def __init__(self,k):
        self.hist = [0,0,0,0]
        self.done = 0

    def write(self,key,value):
        if self.done:
            self.hist = [0,0,0,0]
            self.done = 0
        self.hist[value] += 1

    def read(self,key):
        self.done = 1
        return self.hist.index(max(self.hist)),None

    def bytes(self):
        return getsizeof(self)+getsizeof(self.hist)+5*28


class Counter:
    __slots__ = ("value",)

    def __init__(self,k):
        self.value = 0

    def write(self,key,value):
        pass

    def read(self,key):
        p = self.value
        self.value = (p+1)%4
        return p,None

    def bytes(self):
        return getsizeof(self)+28


FACTORIES = dict(exact=Table,capped=lambda k:Table(min(k,128)),blank=Table,
                 learner=Signed,masked=Signed,clock=Clock,frequency=Frequency,counter=Counter)


def verify(reply, ordinal, label, retained):
    """None retention means that lookup evidence is unsupported."""
    require(type(reply) is tuple and len(reply)==2)
    prediction, source = reply
    require(type(prediction) is int and 0<=prediction<=3)
    require(source is None or type(source) is int and 0<=source<=4095)
    if retained is None:
        require(source is None)
    elif retained:
        require(source==ordinal and prediction==label)
    else:
        require(source is None and prediction==0)
    return prediction


def packets(k,seed,schedule):
    """Evaluator only. Generate one packet at a time, with a bounded key pool."""
    keys = Random(seed).sample(range(1,1<<30),8*k)
    values = Random(seed+100000)
    scoring = Random(seed+200000)
    probe = Random(seed+300000)
    for block in range(8):
        payload = tuple(values.randrange(4) for _ in range(k))
        mask = frozenset(scoring.sample(range(250),125))
        order = tuple(j%k if schedule=="ordered" else probe.randrange(k) for j in range(250))
        yield block,keys[block*k:(block+1)*k],payload,mask,order


def evaluate(factory,k,world,schedule,*,capacity=None,blank=False):
    """Explicit trusted call only. Unverified learners leave capacity unset."""
    require(type(k) is int and k in LOADS and type(world) is int and world>=0)
    require(schedule in SCHEDULES and type(blank) is bool)
    require(capacity is None or type(capacity) is int and 0<capacity<=k)
    require(getsizeof(0)==getsizeof((1<<30)-1)==28)
    seed = 824000+1000*world+k
    adapter = factory(k)
    events, actual, receipts, joint = (sha256() for _ in range(4))
    confusion = [[0]*4 for _ in range(4)]
    slots,positions,ages = [0]*250,[0]*k,[0]*(k+249)
    ceiling,peak,elapsed,reads,writes = 0,0,0,0,0
    hits,defaults = 0,0
    for block,keys,values,mask,order in packets(k,seed,schedule):
        ceiling += max(values.count(c) for c in range(4))
        for key,value in zip(keys,values):
            raw = pack(">BIB",0,key,value)
            events.update(raw)
            actual.update(raw)
            begin = clock()
            result = adapter.write(key,value)
            elapsed += clock()-begin
            require(result is None)
            writes += 1
            size = adapter.bytes()
            require(type(size) is int and size>0)
            peak = max(size,peak)
        for j,i in enumerate(order):
            key = 0 if blank else keys[i]
            events.update(pack(">BI",1,keys[i]))
            actual.update(pack(">BI",1,key))
            begin = clock()
            reply = adapter.read(key)
            elapsed += clock()-begin
            reads += 1
            keep = None if capacity is None else not blank and i>=k-capacity
            guess = verify(reply,block*k+i,values[i],keep)
            size = adapter.bytes()
            require(type(size) is int and size>0)
            peak = max(size,peak)
            receipts.update(pack(">Bi",guess,-1 if reply[1] is None else reply[1]))
            age = k-1-i+j
            joint.update(pack(">BHHHB",block,j,i,age,int(j in mask)))
            if j in mask:
                slots[j] += 1
                positions[i] += 1
                ages[age] += 1
                confusion[values[i]][guess] += 1
                if keep is not None:
                    hits += int(keep)
                    defaults += int(not keep and guess==values[i])
    require(reads==2000 and writes==8*k and sum(ages)==1000)
    seen = [i for i,x in enumerate(ages) if x]
    exposure = dict(k=k,world=world,seed=seed,schedule=schedule,inputs=events.hexdigest(),
                    joint=joint.hexdigest(),slots=slots,positions=positions,ages=ages,
                    minimum=min(seen),maximum=max(seen),blind_expectation=ceiling/(8*k))
    result = dict(actual=actual.hexdigest(),predictions=receipts.hexdigest(),n=sum(ages),
                  correct=sum(confusion[i][i] for i in range(4)),confusion=confusion,
                  reads=reads,writes=writes,charged_peak_bytes=peak,call_ns=elapsed,
                  hits=None,misses=None,correct_defaults=None)
    if capacity is not None:
        result.update(hits=hits,misses=1000-hits,correct_defaults=defaults)
        require(result["correct"]==hits+defaults)
    return exposure,result


def cell(k,world):
    order = [(s,a) for s in SCHEDULES for a in FACTORIES]
    Random(1224000+1000*world+k).shuffle(order)
    trials = {}
    for schedule,arm in order:
        limit = dict(exact=k,capped=min(128,k),blank=k).get(arm)
        exposure,r = evaluate(FACTORIES[arm],k,world,schedule,capacity=limit,
                              blank=arm in ("blank","masked"))
        trial = trials.setdefault(schedule,dict(exposure=exposure,results={}))
        require(exposure==trial["exposure"])
        trial["results"][arm] = r
    for s,g in trials.items():
        data = g["results"]
        require(data["exact"]["hits"]==1000 and data["blank"]["hits"]==0)
        require(data["learner"]["actual"]==g["exposure"]["inputs"])
        require(data["masked"]["actual"]==data["blank"]["actual"])
        if s=="ordered":
            require(data["clock"]["correct"]==1000)
    return dict(world=world,k=k,order=order,trials=trials)


def summary(cells):
    def acc(c,s,a):
        return c["trials"][s]["results"][a]["correct"]/1000
    stats = {}
    for a in FACTORIES:
        stats[a] = {s:interval(acc(c,s,a) for c in cells) for s in SCHEDULES}
        stats[a]["change"] = interval(acc(c,"random",a)-acc(c,"ordered",a) for c in cells)
    for a,b in (("learner","masked"),("clock","frequency"),("capped","exact"),("exact","blank")):
        stats[a+"-"+b] = interval(acc(c,"random",a)-acc(c,"random",b) for c in cells)
    return stats


def panel():
    rows = []
    for k in LOADS:
        cells = [cell(k,w) for w in range(5)]
        rows.append(dict(k=k,cells=cells,statistics=summary(cells)))
    return dict(version="HR2",official=False,score=None,eligible=False,joules=None,
                interval=["mean","lower","upper"],loads=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink() or args.output.suffix!=".json":
        parser.error("Use a fresh .json file")
    start,cpu = clock(),process_time_ns()
    raw = canonical(panel())+b"\n"
    with args.output.open("xb") as f:
        f.write(raw)
    print(json.dumps(dict(sha256=sha256(raw).hexdigest(),wall_ns=clock()-start,
                          cpu_ns=process_time_ns()-cpu,
                          peak_wset_bytes=getattr(psutil.Process().memory_info(),"peak_wset",None))))


if __name__=="__main__":
    main()
