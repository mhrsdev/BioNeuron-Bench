"""CX1. Bounded task interference with explicit auxiliary storage only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns as clock

import numpy as np
import psutil

from .signed_metrics import whole_world

SIZES = (10,100,1000,10000)
MODES = ("immediate","partial","none")
ARMS = ("blind","bounded","associative")


class Storage:
    def __init__(self,arm):
        if arm not in ARMS:
            raise ValueError("unknown adapter")
        self.arm = arm
        self.bank = {}
        self.writes = self.evictions = self.hits = 0

    def slot(self,key):
        return key%128 if self.arm=="bounded" else key

    def predict(self,key,symbol):
        row = self.bank.get(self.slot(key))
        if row is None or row[0]!=key or row[1][symbol]==255:
            return 0
        self.hits += 1
        return row[1][symbol]

    def learn(self,key,symbol,label):
        if self.arm=="blind":
            return
        index = self.slot(key)
        row = self.bank.get(index)
        if row is None or row[0]!=key:
            self.evictions += int(row is not None)
            self.bank[index] = row = (key,bytearray([255]*8))
        row[1][symbol] = label
        self.writes += 1


def scenario(n,world):
    if n not in SIZES or world not in range(5):
        raise ValueError("outside development grid")
    codes,rule,order,mask,late = [np.random.default_rng([94283,n,world,i]) for i in range(5)]
    keys = codes.choice(2**31,n,replace=False)
    maps = {}
    for _ in range(10*n):
        mapping = tuple(rule.permutation(8).tolist())
        maps[mapping] = None
        if len(maps)==n:
            break
    if len(maps)!=n:
        raise RuntimeError("unique mapping budget")
    first = order.permuted(np.tile(np.arange(8),(2*n,1)),axis=1)
    final = late.permuted(np.tile(np.arange(8),(n,1)),axis=1)
    tasks = late.permutation(n)
    pay = mask.random((n,8))<.5
    arrays = [keys,np.array(list(maps)),first,final,tasks,pay]
    pin = sha256(b"".join(x.astype("<i8").tobytes() for x in arrays)).hexdigest()
    return pin,tuple(a.tolist() for a in arrays)


def measure(inputs,arm,mode):
    keys,maps,early,late,order,partial = inputs
    n = len(keys)
    m = Storage(arm)
    predictions = np.zeros((3,n,8),np.uint8)
    learn_ns = predict_ns = taught = 0
    start = clock()
    def block(i,phase,symbols):
        nonlocal learn_ns,predict_ns,taught
        for symbol in symbols:
            t = clock()
            p = m.predict(keys[i],symbol)
            predict_ns += clock()-t
            predictions[phase,i,symbol] = p
            label = maps[i][symbol]
            if phase==0 and (mode=="immediate" or (mode=="partial" and partial[i][symbol])):
                t = clock()
                m.learn(keys[i],symbol,label)
                learn_ns += clock()-t
                taught += 1
    for i in range(n):
        block(i,0,early[2*i])
        block(i,1,early[2*i+1])
    for j,i in enumerate(order):
        block(i,2,late[j])
    duration = clock()-start
    hits = predictions==np.asarray(maps)
    old,new = hits[1:]
    lost = int((old&~new).sum())
    perfect = int(old.all(axis=1).sum())
    broken = int(np.count_nonzero(old.all(axis=1)&~new.all(axis=1)))
    if (mode=="none" and lost or arm=="associative" and mode=="immediate" and not new.all()
            or arm=="bounded" and mode=="immediate" and n==10000 and lost==0):
        raise RuntimeError("CX1 control failure")
    return dict(mode=mode,arm=arm,first=float(hits[0].mean()),immediate=float(old.mean()),
                final=float(new.mean()),retention=float(new.sum()/old.sum()) if old.any() else None,
                difference_pp=float(100*(old.mean()-new.mean())),
                initially_correct=int(old.sum()),lost=lost,gained=int((~old&new).sum()),
                forgotten=float(lost/old.sum()) if old.any() else None,perfect_tasks=perfect,
                broken_tasks=broken,task_forgetting=broken/perfect if perfect else None,
                by_arrival=[a.mean(axis=(1,2)).tolist() for a in np.split(hits,5,axis=1)],
                predictions=sha256(predictions.tobytes()).hexdigest(),events=n*24,updates=taught,
                hits=m.hits,writes=m.writes,evictions=m.evictions,records=len(m.bank),
                logical_bytes=12*len(m.bank),wall_ns=duration,predict_ns=predict_ns,learn_ns=learn_ns,
                rss_end=psutil.Process().memory_info().rss)


def panel():
    rows,stats = [],[]
    for n in SIZES:
        for i in range(5):
            pin,inputs = scenario(n,i)
            for arm in ARMS:
                for mode in MODES:
                    rows.append(dict(tasks=n,world=i,schedule=pin,**measure(inputs,arm,mode)))
        for arm in ARMS:
            for mode in MODES:
                subset = [r for r in rows if (r["tasks"],r["arm"],r["mode"])==(n,arm,mode)]
                summary = {}
                for key in ("first","immediate","final","forgotten","task_forgetting","difference_pp"):
                    x = [r[key] for r in subset]
                    summary[key] = None if None in x else whole_world(x)
                stats.append(dict(tasks=n,arm=arm,mode=mode,**summary))
    return dict(protocol="CX1",official=False,bns=None,rows=rows,summary=stats)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    with args.out.open("x",encoding="utf8") as file:
        json.dump(panel(),file,allow_nan=False)
