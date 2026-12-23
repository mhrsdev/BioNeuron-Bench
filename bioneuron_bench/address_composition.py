"""AX1. Role-separated current facts and public program syntax."""
import argparse
from itertools import product
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from .engine import interval
from .extreme_kar import Bank, hidden

CELLS = tuple(product(range(2), repeat=3))
SIZES = (16,64,256)
MODELS = ("latest","recent32","stale","masked","lookup","zero")


def target(tables, ops, chain, values):
    a,b,c,d,e,f,g = values
    i,j,k = ops
    u = tables[i,a,b,c]
    if chain:
        return tables[k,tables[j,u,d,e],f,g]
    return tables[k,u,tables[j,d,e,f],g]


def syntax(ops, chain):
    i,j,k = ops
    return [(i,0,1,2),(j,7,3,4),(k,8,5,6)] if chain else [
        (i,0,1,2),(j,3,4,5),(k,7,8,6)]


def choose_tables(rng):
    inputs = np.indices((4,)*7,dtype=np.uint8).reshape(7,-1)
    for rejected in range(100):
        tables = hidden(rng)
        forms = {target(tables,ops,shape,inputs).tobytes()
                 for ops in CELLS for shape in (0,1)}
        if len(forms)==16:
            return tables, rejected
    raise ValueError("functional collision limit")


def programs(rng, marked, other, variant):
    items, seen = [], set()
    for _ in range(1000):
        keys = rng.choice(other,6,replace=False).tolist()
        keys.insert(int(rng.integers(7)),int(rng.choice(marked)))
        if tuple(keys) not in seen:
            items.append(keys)
            seen.add(tuple(keys))
        if len(items)==128:
            break
    assert len(items)==128
    pairs = [(a,b,a^b^variant) for a,b in product(range(2),repeat=2)]*16
    rng.shuffle(pairs)
    return np.array(items).reshape(2,64,7), np.array(pairs)


class Recent(Bank):
    """32 ordered address/value slots. Last writes move to the end."""
    def __init__(self):
        self.operations = np.full((2,4,4,4),255,np.uint8)
        self.values = np.full((32,2),65535,np.uint16)

    def teach(self, keys, values):
        for k,v in zip(keys, values):
            matches = np.flatnonzero(self.values[:,0] == k)
            start = int(matches[0]) if len(matches) else 0
            self.values[start:-1] = self.values[start+1:]
            self.values[-1] = k,v

    def read(self, keys):
        match = self.values[:,0,None] == keys
        return np.where(match.any(0), self.values[np.argmax(match,0),1], 0)


def train(bank,tables,order,values):
    for idx in np.ndindex(tables.shape):
        bank.demonstrate(*idx,tables[idx])
    bank.teach(order,values[order])
    return bank


def lookup(rows,keys,ops,chain):
    if chain:
        return 0
    match = np.flatnonzero(np.all(rows[:,:10]==(*keys,*ops),axis=1))
    return int(rows[match[0],10]) if len(match) else 0


def run_one(variant,index,size):
    table_rng,write_rng,key_rng = (np.random.default_rng([24108,variant,index,size,n])
                                   for n in range(3))
    tables, rejected = choose_tables(table_rng)
    values = write_rng.integers(4,size=size,dtype=np.uint8)
    order = write_rng.permutation(size)
    marked, other = np.split(write_rng.permutation(size),[size//4])
    changed = values.copy()
    changed[marked] = (values[marked]+write_rng.integers(1,4,len(marked)))%4
    tuples, triples = programs(key_rng, marked, other, variant)
    memo = np.array([[*keys,*ops,target(tables,ops,0,values[keys])]
                     for keys,ops in zip(tuples[0],triples)],dtype=np.uint8)
    stale = train(Bank(size),tables,order,values)
    hits, changes, both = [], [], []
    previous = []
    for rewrite, assigned in enumerate((values, changed)):
        latest = train(Bank(size),tables,order,values)
        cache = train(Recent(),tables,order,values)
        for bank in (latest,cache):
            bank.teach(marked,assigned[marked])
        arm = []
        for case,(fresh,held,chain) in enumerate(CELLS):
            answers = []
            ops = triples.copy()
            ops[:,2] ^= held
            inputs = assigned[tuples[fresh]].T
            gold = target(tables,ops.T,chain,inputs)
            for leaf in range(7):
                for offset in range(1,4):
                    altered = inputs.copy()
                    altered[leaf] = (altered[leaf]+offset)%4
                    assert np.all(target(tables,ops.T,chain,altered)!=gold)
            for keys,op in zip(tuples[fresh],ops):
                code = syntax(op,chain)
                answers.append([latest.infer(keys,code), cache.infer(keys,code),
                                stale.infer(keys,code), latest.infer(keys,code,mask=0),
                                lookup(memo,keys,op,chain), 0])
            a = np.array(answers)
            assert np.array_equal(a[:,0], gold)
            if size <= 32:
                assert np.array_equal(a[:,1],gold)
            arm.append((a==gold[:,None]).sum(0).tolist())
            if rewrite:
                delta = (a != previous[case]).sum(0)
                assert delta[0]==64 and delta[2]==0 and delta[4]==0
                changes.append(delta.tolist())
                ok = (a==gold[:,None]) & (previous[case]==previous[case][:,:1])
                both.append(ok.sum(0).tolist())
            else:
                previous.append(a)
        hits.append(arm)
    assert hits[0][0][4]==64 and hits[1][0][4]==0
    return dict(hits=hits,changed=changes,both_correct=both,rejections=rejected,
                table_bytes=len(latest.dump()), recent_bytes=len(cache.dump()),
                lookup_bytes=memo.nbytes)


def estimates(a):
    raw = interval(a)
    return [round(raw[k],8) for k in ("mean","low","high")]


def run():
    start = perf_counter()
    result = {}
    for variant,size in product(range(2),SIZES):
        worlds = [run_one(variant,i,size) for i in range(20)]
        measures = {}
        for key in ("hits","changed","both_correct"):
            a = np.array([w[key] for w in worlds])/64
            records = [estimates(a[(slice(None),)+idx]) for idx in np.ndindex(a.shape[1:])]
            measures[key] = np.array(records).reshape(*a.shape[1:],3).tolist()
        result[f"{variant}/{size}"] = dict(worlds=worlds, summary=measures)
    return dict(seconds=perf_counter()-start,results=result, models=MODELS, cells=CELLS,
                intervals=["mean","low","high"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    report = run()
    with args.out.open("x",encoding="utf8",newline="\n") as file:
        json.dump(report,file,separators=(",", ":"),allow_nan=False)
        file.write("\n")
