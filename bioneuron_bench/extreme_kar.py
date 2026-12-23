"""KX1. Explicit auxiliary storage upper control. No hidden judge material."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from .signed_metrics import whole_world

SIZES = (100,1000,10000,100000,1000000)
DEPTHS = (1,2,4,8,16,32)


class Bank:
    """No RNG, world, evaluation oracle or case ID. 255 denotes an empty slot."""
    def __init__(self,n):
        self.values = np.full(2*n,255,np.uint8)
        self.operations = np.full((2,4,4,4),255,np.uint8)

    def teach(self,keys,values):
        self.values[keys] = values

    def demonstrate(self,table,i,j,k,label):
        self.operations[table,i,j,k] = label

    def conflict(self,keys,values):
        return self.values[keys]!=values

    def read(self,keys):
        x = self.values[keys]
        return np.where(x==255,0,x).astype(np.uint8)

    def infer(self,keys,rows,mask=None):
        a = self.read(keys).tolist()
        if mask is not None:
            a[mask] = 0
        for op,i,j,k in rows:
            v = int(self.operations[op,a[i],a[j],a[k]])
            a.append(0 if v==255 else v)
        return a[-1]

    def dump(self):
        return self.values.tobytes()+self.operations.tobytes()

    @classmethod
    def restore(cls,n,raw):
        if n not in SIZES or len(raw)!=2*n+128:
            raise ValueError("snapshot size")
        obj = cls(n)
        payload = np.frombuffer(raw,dtype=np.uint8)
        if np.any(payload>3):
            raise ValueError("incomplete or invalid snapshot")
        obj.values[:] = payload[:2*n]
        obj.operations[:] = payload[2*n:].reshape(2,4,4,4)
        return obj


def latin(rng):
    a,b,c = (rng.permutation(4) for _ in range(3))
    return c[(a[:,None]+b)%4]


def hidden(rng):
    def table():
        t,u = latin(rng),latin(rng)
        return u[t].astype(np.uint8)
    a = table()
    for _ in range(100):
        b = table()
        if not np.array_equal(a,b):
            return np.stack((a,b))
    raise RuntimeError("operator collision")


def graph(depth,transfer):
    """A ternary rooted tree, indexed leaves first. No subexpression expansion."""
    if depth not in DEPTHS:
        raise ValueError("invalid depth")
    leaves = 1+2*depth+2*(depth//2)
    current,pos = 0,1
    rows = []
    def node(i,j,k):
        rows.append((len(rows)%2 if transfer else 0,i,j,k))
        return leaves+len(rows)-1
    for step in range(1,depth+1):
        if step%2==0:
            branch = node(pos,pos+1,pos+2)
            pos += 3
        else:
            branch = pos
            pos += 1
        current = node(current,branch,pos)
        pos += 1
    if pos!=leaves:
        raise RuntimeError("invalid graph")
    return leaves,rows


def oracle(values,rows,tables):
    n = len(values)
    counter = np.tile(values,(3*n+1,1))
    idx = np.arange(3*n)
    counter[idx+1,idx//3] = (counter[idx+1,idx//3]+idx%3+1)%4
    scratch = list(counter.T)
    for op,i,j,k in rows:
        scratch.append(tables[op,scratch[i],scratch[j],scratch[k]])
    root = scratch[-1]
    if np.any(root[1:]==root[0]):
        raise RuntimeError("leaf intervention failed")
    return int(root[0]),3*n


def outcome(y,p):
    y,p = np.asarray(y),np.asarray(p)
    m = np.bincount(4*y+p,minlength=16).reshape(4,4)
    return dict(n=len(y),correct=int(m.trace()),matrix=m.tolist(),accuracy=float(m.trace()/len(y)))


def programs(bank,y,tables,rng):
    used = set()
    details = []
    for depth in DEPTHS:
        for transfer in (False,True):
            if transfer and depth==1:
                continue
            leaves,rows = graph(depth,transfer)
            count = 0
            targets = []
            pred = {k:[] for k in ("auxiliary","blind","one_leaf","missing","untaught")}
            design = sha256()
            for _ in range(32):
                for retry in range(100):
                    keys = rng.choice(len(y),leaves,replace=False)
                    sig = keys.astype("<u4").tobytes()
                    if sig not in used:
                        used.add(sig)
                        break
                else:
                    raise RuntimeError("duplicate key tuple")
                mask = int(rng.integers(leaves))
                label,n = oracle(y[keys],rows,tables)
                design.update(sig+bytes([mask]))
                targets.append(label)
                count += n
                pred["auxiliary"].append(bank.infer(keys,rows))
                pred["missing"].append(bank.infer(keys,rows,mask))
                pred["one_leaf"].append(int(bank.read(keys[:1])[0]))
                pred["blind"].append(0)
                # An entirely untaught operator outputs zero at the root.
                pred["untaught"].append(0)
            if pred["auxiliary"]!=targets:
                raise RuntimeError("solver mismatch")
            details.append(dict(task="transfer" if transfer else "reasoning",depth=depth,leaves=leaves,
                                gates=len(rows),interventions=count,design=design.hexdigest(),
                                outcomes={k:outcome(targets,p) for k,p in pred.items()}))
    return details


def replay(folder):
    restored = {}
    for file in sorted(folder.glob("*.bin")):
        n = int(file.stem.split("-")[0])
        if (file.is_symlink() or n not in SIZES or file.stat().st_size!=2*n+128 or
                file.name not in {f"{n}-{i}.bin" for i in range(5)}):
            raise ValueError("invalid artifact")
        bank = Bank.restore(n,file.read_bytes())
        observed = bank.read(np.arange(2*n)).tobytes()+bank.operations.tobytes()
        restored[file.name] = sha256(observed).hexdigest()
    return restored


def world(n,index,folder):
    start = perf_counter()
    bits,addr,rule,design,extra = [np.random.default_rng([62947,n,index,j]) for j in range(5)]
    y = bits.integers(4,size=n,dtype=np.uint8)
    order = addr.permutation(n)
    bank = Bank(n)
    outcomes = {"cold":outcome(y[order],bank.read(order))}
    t = perf_counter()
    bank.teach(order,y[order])
    teach_s = perf_counter()-t
    outcomes["acquisition"] = outcome(y[order],bank.read(order))
    targets = order[::-1]
    outcomes["direct"] = outcome(y[targets],bank.read(targets))
    tables = hidden(rule)
    for op,a,b,c in np.ndindex(2,4,4,4):
        bank.demonstrate(op,a,b,c,int(tables[op,a,b,c]))
    reasoning = programs(bank,y,tables,design)
    other = extra.integers(4,size=n,dtype=np.uint8)
    keys = np.arange(n)
    bank.teach(keys+n,other)
    outcomes["interference"] = outcome(other,bank.read(keys+n))
    outcomes["delayed"] = outcome(y,bank.read(keys))
    changed,stable = np.split(order,[n//10])
    update = (y[changed]+extra.integers(1,4,size=n//10,dtype=np.uint8))%4
    rejected = bank.conflict(changed,update)
    outcomes["contradiction"] = outcome(np.ones(len(changed),dtype=int),rejected.astype(int))
    outcomes["protected"] = outcome(y,bank.read(keys))
    bank.teach(changed,update)
    outcomes["correction"] = outcome(update,bank.read(changed))
    outcomes["unchanged"] = outcome(y[stable],bank.read(stable))
    expected = np.concatenate([y,other])
    expected[changed] = update
    payload = bank.dump()
    name = f"{n}-{index}.bin"
    with (folder/name).open("xb") as f:
        f.write(payload)
    digest = sha256(expected.tobytes()+tables.tobytes()).hexdigest()
    if any(r["accuracy"]!=1 for k,r in outcomes.items() if k!="cold"):
        raise RuntimeError("invalid retrieval")
    return dict(n=n,world=index,nominal_label_bits=2*n,auxiliary_bytes=len(payload),
                order=sha256(order.astype("<u4").tobytes()).hexdigest(),payload=digest,
                labels=sha256(y.tobytes()).hexdigest(),schema_counts=[n//4]*4,
                outcomes=outcomes,programs=reasoning,teach_s=teach_s,elapsed_s=perf_counter()-start)


def summarize(rows):
    def acc(r):
        return whole_world([m["accuracy"] for m in r])
    out = {}
    for n in SIZES:
        group = [r for r in rows if r["n"]==n]
        tasks = {k:acc([r["outcomes"][k] for r in group]) for k in group[0]["outcomes"]}
        details = {}
        for j,cell in enumerate(group[0]["programs"]):
            details[cell["task"]+str(cell["depth"])] = {
                k:acc([r["programs"][j]["outcomes"][k] for r in group])
                for k in cell["outcomes"]}
        out[n] = dict(tasks=tasks,programs=details)
    return out


def panel():
    start = perf_counter()
    with TemporaryDirectory() as path:
        folder = Path(path)
        rows = [world(n,i,folder) for n in SIZES for i in range(5)]
        proc = subprocess.run([sys.executable,"-B","-m","bioneuron_bench.extreme_kar","--restore",path],
                              check=True,timeout=60,capture_output=True,text=True)
        verify = json.loads(proc.stdout)
        if verify!={f"{r['n']}-{r['world']}.bin":r["payload"] for r in rows}:
            raise RuntimeError("fresh process integrity failure")
    return dict(protocol="KX1",official=False,bns=None,rows=rows,summary=summarize(rows),
                restored=verify,elapsed_s=perf_counter()-start)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--restore",type=Path)
    target.add_argument("--out",type=Path)
    args = parser.parse_args()
    if args.restore:
        print(json.dumps(replay(args.restore)))
    else:
        result = panel()
        with args.out.open("x",encoding="utf8") as file:
            json.dump(result,file,allow_nan=False)
        print(result["elapsed_s"])
