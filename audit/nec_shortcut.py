"""Independent NS1 checks. No detector code imports."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import numpy as np
from bioneuron_bench.nec_world import schedule


def draw(w):
    mapping = np.random.default_rng([61039,w]).permutation(256)
    bank = set()
    cases = []
    for e in schedule(w):
        read = e.op == "read"
        if e.kind=="test":
            unknown = int(e.target is None)
            if read:
                reject = int(e.args[0] not in bank)
                assert unknown == (e.args[0]>=224)
            elif e.op=="solve":
                a,b,c,d = e.args
                feasible = {k for k in [0,1] if a<=k<=b}
                for v in (c,d):
                    if v!=-1:
                        feasible &= {v}
                reject = int(len(feasible)!=1)
                assert unknown==reject
            else:
                reject = 0
                assert not unknown
            if e.task=='knowledge':
                assert read
            key = e.args[0] if read else 0
            cases.append((e.stage,e.task,unknown,reject,key,int(mapping[key])))
        if read and e.feedback:
            bank.add(e.args[0])
    assert len(cases)==1270
    subsets=[cases]
    for index,name in enumerate(("knowledge","constraint"),1):
        subset=[]
        for stage in range(1,6):
            rng = np.random.default_rng([61038,w,stage,index])
            choices=[[z for z in cases if z[:3]==(stage,name,k)] for k in (1,0)]
            size=min(map(len,choices))
            for c in choices:
                subset.extend(c[i] for i in rng.choice(len(c),size,replace=False))
        assert subset and all(z[2]==z[3] for z in subset)
        subsets.append(subset)
    return subsets

def cells(rows,pred):
    v=[0]*4
    for r in rows:
        v[2*r[2]+pred(r)] += 1
    return v


def audit(result):
    training = [z for w in range(20) for z in draw(w)[1]]
    splits = {}
    for col,name in enumerate(("original","permuted"),4):
        values = sorted(set(x[col] for x in training))
        rules=[(v,side) for v in values for side in ("le","gt")]
        def hits(rule):
            v,side=rule
            return sum(((x[col]<=v)==(side=="le"))==x[2] for x in training)
        splits[name] = max(rules,key=hits)
        assert list(splits[name])==result["training"]["address"][name]["rules"]["stump_arg00"]
    estimates = []
    for i in range(20):
        sections = draw(i+20)
        row = []
        for col,name in enumerate(("original","permuted"),4):
            for j,group in enumerate(("natural","address","constraint")):
                control=result["panels"][group]["cells"][name]
                assert control["causal"][i]==cells(sections[j],lambda z:z[3])
                assert all(sum(x[i])==len(sections[j]) for x in control.values())
            v,side=splits[name]
            table=cells(sections[1],lambda z:(z[col]<=v)==(side=="le"))
            assert table==result["panels"]["address"]["cells"][name]["stump_arg00"][i]
            row.append((table[0]+table[3])/sum(table))
        estimates.append(row)
    a,b=np.array(estimates).T
    resampled=np.random.default_rng(271828).integers(20,size=(10000,20))
    for key,values in (("original",a),("permuted",b),("change",b-a)):
        record=result["panels"]["address"]["metrics"]["stump_arg00"][key]["balanced"]
        ci=np.percentile(values[resampled].mean(1),[2.5,97.5])
        np.testing.assert_allclose([record[x] for x in ("mean","low","high")],[values.mean(),*ci],
                                   rtol=0,atol=1e-12)
        print(key,values.mean(),ci)
    assert result["accepted_address_gate"] == (.45<=b.mean()<=.55 and ci[1]<0)


if __name__ == "__main__":
    audit(json.loads(Path(sys.argv[1]).read_bytes()))
