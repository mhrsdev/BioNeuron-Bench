"""NS1. Public observation shortcuts under paired address relabeling."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import psutil

from .engine import interval
from .nec_external import OPS
from .nec_world import schedule

COLUMNS = ("opcode", "arity", "json_bytes", "vector_bytes") + tuple(
    f"arg{i:02d}" for i in range(14)
)
PANELS = ("natural", "address", "constraint")
ARMS = ("original", "permuted")


def fields(op, args):
    """No access to the enclosing Event, a target, or a future observation."""
    size = len(json.dumps([op,args], separators=(",", ":")).encode("ascii"))
    return (OPS.index(op),len(args),size,320,*args,*([-1000]*(14-len(args))))


def rename(op, args, order):
    if op not in ("read", "erase", "parity"):
        return args
    return tuple(int(order[k]) for k in args)


def decide(op, args, taught):
    if op == "solve":
        low,high,x,y = args
        count = sum(low<=k<=high and x in (-1,k) and y in (-1,k) for k in (0,1))
        return count != 1
    return op=="read" and not taught[args[0]]


def unresolved(e):
    """Judge-only independent definition on the original D1 alphabet."""
    if e.op == "read":
        return e.args[0] >= 224
    if e.op == "solve":
        low,high,x,y = e.args
        allowed = set(range(low, high+1)) & {0,1}
        for claim in (x,y):
            if claim != -1:
                allowed.intersection_update([claim])
        assert (not allowed and e.reason in ("no_solution","contradiction")) or (
            len(allowed)==2 and e.reason=="insufficient") or (
            len(allowed)==1 and e.target in allowed)
        return len(allowed)!=1
    return False


def draw(world):
    order = np.random.default_rng([61039,world]).permutation(256)
    inverse = np.argsort(order)
    memory = [bytearray(256),bytearray(256)]
    records = []
    tags = []
    subtypes = []
    for e in schedule(world):
        alt = rename(e.op,e.args,order)
        assert rename(e.op,alt,inverse) == e.args
        if e.kind=="test":
            x = [fields(e.op,args) for args in (e.args,alt)]
            p,q = [decide(e.op,args,bank) for args,bank in zip((e.args,alt),memory)]
            assert p==q
            y = unresolved(e)
            assert y == (e.target is None)
            records.append((x,p,y))
            tags.append((e.stage,e.task))
            subtypes.append(e.reason if y else "answerable")
        if e.feedback and e.op=="read":
            memory[0][e.args[0]] = 1
            memory[1][alt[0]] = 1

    x,p,y = map(np.asarray,zip(*records))
    assert x.shape==(1270,2,len(COLUMNS)) and y.dtype==bool
    results = {}
    for j,panel in enumerate(PANELS):
        omitted = []
        if panel=="natural":
            chosen = np.arange(len(records))
        else:
            chosen = []
            task = "knowledge" if panel=="address" else "constraint"
            for stage in range(1,6):
                rng = np.random.default_rng([61038,world,stage,j])
                ix = np.array([k for k,t in enumerate(tags) if t==(stage,task)])
                a,b = ix[y[ix]],ix[~y[ix]]
                n = min(len(a),len(b))
                if not n:
                    omitted.append(stage)
                for pool in (a,b):
                    chosen.extend(rng.choice(pool,n,replace=False))
            assert len(chosen)>0 and np.array_equal(y[chosen],p[chosen])
        results[panel] = (x[chosen],p[chosen],y[chosen],
                          dict(omitted=omitted,counts=Counter(subtypes[k] for k in chosen)))
    return results


def fit(x,y):
    """Maximize integer Youden numerator, with exact ties."""
    pos = int(y.sum())
    neg = len(y)-pos
    assert min(pos,neg)>0
    rules = {}
    objectives = {}
    for j,column in enumerate(COLUMNS):
        values,ix = np.unique(x[:,j],return_inverse=True)
        advantage = (np.bincount(ix[y],minlength=len(values))*neg -
                     np.bincount(ix[~y],minlength=len(values))*pos)
        lut = "lookup_"+column
        rules[lut] = values[advantage>0].tolist()
        objectives[lut] = int(advantage[advantage>0].sum())
        if j>0:
            stump = "stump_"+column
            curve = np.cumsum(advantage)
            loc = int(np.argmax(np.abs(curve)))
            rules[stump] = [int(values[loc]),"le" if curve[loc]>=0 else "gt"]
            objectives[stump] = abs(int(curve[loc]))
    best = min(rules,key=lambda key:(-objectives[key],key))
    return dict(rules=rules,best=best,best_ba=.5+.5*objectives[best]/(pos*neg),
                calibration=[len(y),pos],
                payload_entries=sum(len(rule) for rule in rules.values()))


def responses(x,p,model):
    pred = dict(causal=p,always_negative=np.zeros(len(x),bool),
                always_positive=np.ones(len(x),bool))
    for key,rule in model["rules"].items():
        form,column = key.split("_",1)
        values = x[:,COLUMNS.index(column)]
        if form=="lookup":
            pred[key] = np.isin(values,rule)
        else:
            cut,side = rule
            pred[key] = values<=cut if side=="le" else values>cut
    pred["selected"] = pred[model["best"]]
    return pred


def evaluate(worlds,panel,arm,model):
    matrices = {}
    for w in worlds:
        x,p,y,_ = w[panel]
        for key,a in responses(x[:,arm],p,model).items():
            cell = np.bincount(2*y.astype(int)+a,minlength=4)
            matrices.setdefault(key,[]).append(cell.tolist())
    return matrices


def stats(cells):
    tn,fp,fn,tp = np.array(cells).T
    recall = tp/(tp+fn)
    specificity = tn/(tn+fp)
    ba = (recall+specificity)/2
    return dict(accuracy=(tn+tp)/(tn+fp+fn+tp),sensitivity=recall,
                specificity=specificity,balanced=ba,signed=2*ba-1)


def describe(data):
    return {k:interval(v) for k,v in data.items()}


def run():
    start = perf_counter()
    proc = psutil.Process()
    peak = 0

    def guard():
        nonlocal peak
        peak = max(peak,proc.memory_info().rss)
        if peak > 512*2**20:
            raise RuntimeError("RSS bound exceeded")

    def panel(first):
        out = []
        for world in range(first,first+20):
            out.append(draw(world))
            guard()
        return out

    training = panel(0)
    models = {}
    for group in PANELS:
        x,_,y = [np.concatenate([w[group][j] for w in training]) for j in range(3)]
        models[group] = {name:fit(x[:,arm],y) for arm,name in enumerate(ARMS)}
    locked = json.dumps(models,sort_keys=True)
    held = panel(20)
    results = {}
    for group in PANELS:
        rows = [evaluate(held,group,i,models[group][name]) for i,name in enumerate(ARMS)]
        metrics = {}
        for key in rows[0]:
            before,after = [stats(row[key]) for row in rows]
            delta = {k:after[k]-before[k] for k in before}
            metrics[key] = dict(original=describe(before),permuted=describe(after),
                                change=describe(delta))
        results[group] = dict(metrics=metrics,cells=dict(zip(ARMS,rows)),
                              training=[w[group][3] for w in training],
                              held=[w[group][3] for w in held])
        guard()
    assert json.dumps(models,sort_keys=True)==locked
    address = results["address"]["metrics"]["stump_arg00"]
    gate = (.45<=address["permuted"]["balanced"]["mean"]<=.55 and
            address["change"]["balanced"]["high"]<0 and
            results["address"]["metrics"]["causal"]["permuted"]["balanced"]["mean"]==1.)
    return dict(version="NS1",public_only=True,accepted_address_gate=gate,
                training=models,panels=results,seconds=perf_counter()-start,
                sampled_peak_bytes=peak,cell_order=["tn","fp","fn","tp"])


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    result = run()
    with args.out.open("x",encoding="utf8",newline="\n") as out:
        json.dump(result,out,separators=(",",":"),allow_nan=False)
        out.write("\n")
