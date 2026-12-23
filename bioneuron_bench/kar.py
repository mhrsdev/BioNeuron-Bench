"""Open Knowledge Acquisition and Retention fixtures, first public draft."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
import psutil

from .engine import interval

STAGES = (100,1000,10000,100000,1000000)
MODES = ("frozen","shuffled","one","small","large","external")
LIMITS = dict(frozen=1,shuffled=32768,one=1,small=1024,large=32768)
MASK = (1<<14)-1
WEIGHTS = (150,150,150,150,100,100,100,100)


def world(seed):
    """Generate the same nested stream regardless of the requested stopping stage."""
    rng = np.random.default_rng(seed)
    while True:
        keys = rng.choice(1<<27,size=STAGES[-1],replace=False).astype(np.int32)*2
        nearby = np.stack([keys[10:20]^(2*i+1) for i in range(5)])
        if np.unique(nearby).size==50:
            break
    values = rng.integers(2,size=len(keys),dtype=np.int8)
    distractors = rng.integers(2,size=(5,10),dtype=np.int8)
    changes = rng.integers(2,size=(5,10),dtype=np.int8)
    return keys,values,nearby,distractors,changes


def recode(key):
    """Swap two equal-width attributes, then complement both. An involution."""
    return (((key&MASK)<<14)|(key>>14))^((1<<28)-1)


class Bank:
    """Last-write-wins associative units or a disclosed external dictionary."""

    def __init__(self,mode):
        self.mode = mode
        if mode=="external":
            self.memory = {}
        else:
            self.memory = np.zeros(LIMITS[mode],dtype=np.int8)

    def address(self,key):
        return ((key&MASK)^(3*(key>>14)))%LIMITS[self.mode]

    def predict(self,key):
        if self.mode=="external":
            return self.memory.get(key,0)
        return int(self.memory[self.address(key)])

    def learn(self,key,y):
        if self.mode=="external":
            self.memory[key] = y
        elif self.mode!="frozen":
            self.memory[self.address(key)] = y

    def read(self,keys):
        if self.mode=="external":
            return np.fromiter((self.memory.get(int(k),0) for k in keys.flat),
                               dtype=np.int8,count=keys.size).reshape(keys.shape)
        return self.memory[self.address(keys)]

    def evaluate(self,op,keys,args=None):
        if op=="B":
            return self.read(recode(keys))
        x = self.read(keys)
        parity = np.bitwise_xor.reduce
        if op=="C":
            return parity(x,axis=1)
        if op=="D":
            u,intervention = args
            return x[:,-1]^u^(parity(x[:,:-1],axis=1)&intervention)
        if op=="E":
            return parity(x,axis=1)^args
        if op=="F":
            return x[:,0]^parity(x[:,1:]&args,axis=1)
        raise ValueError(op)

    def save(self):
        if self.mode=="external":
            pairs = np.empty(len(self.memory),dtype=[("key","<i4"),("value","i1")])
            pairs["key"] = np.fromiter(self.memory,dtype="<i4")
            pairs["value"] = np.fromiter(self.memory.values(),dtype="i1")
            return pairs.tobytes()
        return self.memory.tobytes()

    @classmethod
    def restore(cls,mode,raw):
        m = cls(mode)
        if mode=="external":
            pairs = np.frombuffer(raw,dtype=[("key","<i4"),("value","i1")])
            m.memory = dict(zip(pairs["key"].tolist(),pairs["value"].tolist()))
        else:
            if len(raw)!=LIMITS[mode]:
                raise ValueError("bad snapshot")
            m.memory[:] = np.frombuffer(raw,dtype=np.int8)
        if m.save()!=raw:
            raise ValueError("state mismatch")
        return m

def restart(mode,raw,keys):
    with TemporaryDirectory() as root:
        p = Path(root)
        (p/"state").write_bytes(raw)
        (p/"probe").write_bytes(keys.astype("<i4").tobytes())
        subprocess.run([sys.executable,"-B","-m","bioneuron_bench.kar",
                        "--restart",mode,root],check=True,timeout=60)
        return np.frombuffer((p/"pred").read_bytes(),dtype=np.int8)


def test(p,y):
    if p.shape!=y.shape or not len(y) or not np.isin(p,[0,1]).all():
        raise ValueError("nonbinary or malformed output")
    return dict(n=len(y),correct=int((p==y).sum()),accuracy=float((p==y).mean()),
                prediction_sha=sha256(p.astype(np.int8).tobytes()).hexdigest(),
                target_sha=sha256(y.astype(np.int8).tobytes()).hexdigest())


def reasoning(bank,keys,values,seed,index):
    rng = np.random.default_rng([seed,143,index])
    rows = {}
    for d in (2,3,4):
        positions = np.array([rng.choice(len(keys)-30,d,replace=False)+30 for _ in range(64)])
        items = keys[positions]
        facts = values[positions]
        parity = facts.sum(axis=1)%2
        u = rng.integers(2,size=64,dtype=np.int8)
        effect = facts[:,:-1].sum(axis=1)%2
        intercept = facts[:,-1]
        proposed = rng.integers(2,size=64,dtype=np.int8)
        args = ((rng.integers(1,1<<(d-1),size=(64,1))>>np.arange(d-1))&1).astype(np.int8)
        outcome = (intercept+u+effect*(1-u))%2
        rows[str(d)] = dict(
            C=test(bank.evaluate("C",items),parity),
            D=test(bank.evaluate("D",items,(u,1-u)),outcome),
            observation=test((intercept+u+effect*u)%2,outcome),
            E=test(bank.evaluate("E",items,proposed),parity!=proposed),
            F=test(bank.evaluate("F",items,args),(facts[:,0]+(facts[:,1:]*args).sum(axis=1))%2))
    return rows


def score(values,b,z,n,r,p):
    if set(values)!=set("ABCDEFGHIJ") or not 0<n<=r<=p:
        raise ValueError("incomplete evidence")
    if not all(0<=x<=1 for x in [*values.values(),b,z]):
        raise ValueError("invalid accuracy")
    def q(x):
        return max(0.,2*x-1)
    def mean(group):
        return sum(q(values[i]) for i in group)/len(group)
    terms = [min(1.,max(0.,(z-b)/max(1-b,1/n))),mean("AB"),mean("HIJ"),mean("CDE"),
             mean("F"),mean("G"),q(z)*r/p,mean("J")]
    points = [float(w*v) for w,v in zip(WEIGHTS,terms)]
    return dict(components=points,total=sum(points),recoverable=n*mean("J"))


def teach(bank,keys,bits,shuffle):
    """Iterate updates rather than assigning a batch of repeated addresses."""
    y = shuffle.permutation(bits) if shuffle is not None else bits
    pred = np.empty(len(bits),dtype=np.int8)
    for j,k in enumerate(keys):
        key = int(k)
        pred[j] = bank.predict(key)
        bank.learn(key,int(y[j]))
    return pred


def stages(mode,seed,last):
    keys,y,nearby,noise,revisions = world(seed)
    model_seed = seed+4300
    shuffle = np.random.default_rng(model_seed) if mode=="shuffled" else None
    bank = Bank(mode)
    prior = 0
    elapsed = 0.
    for index,n in enumerate(STAGES):
        current,truth = keys[:n],y[:n]
        new = slice(prior,n)
        shadow = Bank.restore(mode,bank.save())
        before = shadow.read(keys[new])
        cold = test(before,y[new])
        before_all = test(shadow.read(current),truth)
        del shadow
        t = perf_counter()
        if not prior:
            p0 = teach(bank,keys[:30],y[:30],shuffle)
            initial = test(bank.read(keys[:10]),y[:10])
            online = np.r_[p0,teach(bank,keys[30:n],y[30:n],shuffle)]
        else:
            online = teach(bank,keys[new],y[new],shuffle)
        learn_time = perf_counter()-t
        shadow = Bank.restore(mode,bank.save())
        preds = shadow.read(current)
        a = test(preds,truth)
        z = test(preds[new],y[new])
        prequential = test(online,y[new])
        b = test(shadow.evaluate("B",recode(current)),truth)
        reason = reasoning(shadow,current,truth,seed,index)
        del shadow
        h0 = test(bank.read(keys[10:20]),y[10:20])
        t = perf_counter()
        teach(bank,nearby[index],noise[index],shuffle)
        learn_time += perf_counter()-t
        h = test(bank.read(keys[10:20]),y[10:20])
        old = y[20:30].copy()
        changed = old!=revisions[index]
        t = perf_counter()
        teach(bank,keys[20:30],revisions[index],shuffle)
        learn_time += perf_counter()-t
        elapsed += learn_time
        y[20:30] = revisions[index]
        gp = bank.read(keys[20:30])
        g = test(gp,y[20:30])
        g["changed"] = int(changed.sum())
        g["stale"] = int(((gp==old)&changed).sum())
        g["unchanged_correct"] = int(((gp==old)&~changed).sum())
        i = test(bank.read(keys[:10]),y[:10])
        live = bank.read(current)
        raw = bank.save()
        del bank
        t = perf_counter()
        restored = restart(mode,raw,current)
        if not np.array_equal(live,restored):
            raise ValueError("process restore disagreement")
        bank = Bank.restore(mode,raw)
        restart_s = perf_counter()-t
        j = test(restored,truth)
        probes = dict(A=a,B=b,G=g,H=h,I=i,J=j)
        values = {k:v["accuracy"] for k,v in probes.items()}
        for k in "CDEF":
            values[k] = sum(v[k]["correct"] for v in reason.values())/192
        r,p = n+10*(index+1),n+20*(index+1)
        yield dict(mode=mode,seed=seed,model_seed=model_seed,n=n,new=n-prior,
                   unique=r,presentations=p,revisions=p-r,initial=initial,prequential=prequential,
                   cold=cold,before_all=before_all,new_after=z,prior_h=h0,probes=probes,
                   reasoning=reason,accuracy=values,train_s=learn_time,cumulative_s=elapsed,
                   state_bytes=len(raw),state_sha=sha256(raw).hexdigest(),
                   rss_bytes=psutil.Process().memory_info().rss,energy_J=None,hardware_ops=None,
                   writes=0 if mode=="frozen" else p,restart_s=restart_s,
                   **score(values,cold["accuracy"],z["accuracy"],n,r,p))
        if n==last:
            return
        prior = n


def panel(directory,last=1000000):
    root = Path(directory)
    root.mkdir(parents=True,exist_ok=False)
    start = perf_counter()
    summary = {}
    rows = []
    with (root/"runs.jsonl").open("x",encoding="utf8",newline="\n") as f:
        for mode in MODES:
            totals = []
            for seed in range(4801,4806):
                run = []
                for obj in stages(mode,seed,last):
                    f.write(json.dumps(obj,allow_nan=False)+"\n")
                    f.flush()
                    rows.append(obj)
                    run.append(obj["total"])
                    if perf_counter()-start>900:
                        raise TimeoutError("public panel time cap")
                totals.append(float(np.mean(run)))
            summary[mode] = dict(seeds=totals,sd=float(np.std(totals,ddof=1)),**interval(totals))
            print(mode,summary[mode]["mean"],flush=True)
    result = dict(status="public draft",official=False,complete=last==STAGES[-1],
                  results=summary,elapsed_s=perf_counter()-start)
    (root/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    from .kar_report import write
    write(root,rows,result)

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    branch = parser.add_mutually_exclusive_group(required=True)
    branch.add_argument("--out")
    branch.add_argument("--restart",nargs=2,help=argparse.SUPPRESS)
    parser.add_argument("--last",type=int,choices=STAGES,default=STAGES[-1])
    args = parser.parse_args()
    if args.restart:
        mode,root = args.restart
        p = Path(root)
        model = Bank.restore(mode,(p/"state").read_bytes())
        probe = np.frombuffer((p/"probe").read_bytes(),dtype="<i4")
        with (p/"pred").open("xb") as output:
            output.write(model.read(probe).tobytes())
    else:
        panel(args.out,args.last)
