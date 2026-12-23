"""Independent NS2 mathematical controls. Uses only permutations and the evidence JSON."""
from itertools import combinations,permutations,product
from collections import Counter
import json, hashlib
from pathlib import Path
import sys
import numpy as np

PERMS=list(permutations(range(4)))
BITS=np.array([sum(x>y for x,y in combinations(p,2))%2 for p in PERMS])
FIND={v:k for k,v in enumerate(PERMS)}

def generate(world):
    # Alternate *return-map pools* first. Invert the relation by brute search over all triples.
    split=int(world>=60)
    rng=np.random.default_rng([61040,world])
    fixed=[tuple(k for k,z in enumerate(row) if k==z) for row in PERMS]
    unique=[[k for k,z in enumerate(fixed) if z==(a,)][split] for a in range(4)]
    der=[[k for k,z in enumerate(fixed) if not z and BITS[k]==s][split::2] for s in (1,0)]
    other=[k for k,z in enumerate(fixed) if len(z)==2][split::2]
    choices=unique+[int(rng.choice(v)) for v in der]+list(rng.choice(other,2,replace=False))
    triples = np.empty((8,24,24),int)
    triples.fill(-1)
    for a,b,c in product(range(24),repeat=3):
        p,q,r=PERMS[a],PERMS[b],PERMS[c]
        m=FIND[tuple(r[q[p[i]]] for i in range(4))]
        if m in choices:
            loc=choices.index(m)
            assert triples[loc,a,b]==-1
            triples[loc,a,b]=c
    assert triples.min()>=0
    rows=np.array([(i,j,triples[t,i,j]) for t,i,j in product(range(8),range(24),range(24))])
    lengths=np.array([len(fixed[k]) for k in choices]).repeat(576)
    assert lengths.tolist()==[1]*2304+[0]*1152+[2]*1152
    for i,j in combinations(range(3),2):
        key=24*rows[:,i]+rows[:,j]
        for family in (0,1,2):
            cnt=np.bincount(key[lengths==family],minlength=576)
            assert len(cnt)==576 and (cnt==cnt[0]).all()
    assert len(set(map(tuple,rows)))==4608
    odd=BITS[rows].sum(axis=1)%2
    assert (odd[lengths==1]==0).all() and odd[lengths==2].sum()==1152
    assert odd[lengths==0].sum()==576
    assert np.mean(odd==(lengths!=1))==.875
    idx=rng.permutation(len(rows))
    return rows[idx]+10, lengths[idx]

def features(k,row):
    a,b,c=row
    fixed=tuple(sum(v==j for j,v in enumerate(PERMS[t-10])) for t in row)
    def compare(i,j):
        return 0 if i==j else 1 if i>j else -1
    return dict(opcode=1,bytes=20,arity=3,p=a,q=b,r=c,pq=(a,b),pr=(a,c),qr=(b,c),
                order=(compare(a,b),compare(a,c),compare(b,c)),bag=tuple(sorted(row)),
                ordered=row,fixed=fixed,parity=int(sum(BITS[t-10] for t in row)%2),
                tick=k,tick_mod8=k%8)


def audit(path):
    result=json.loads(path.read_bytes())
    fit=Counter()
    prior=set()
    held=set()
    ba={}
    for w in range(40,80):
        x,y=generate(w)
        triples=list(map(tuple,x.tolist()))
        wire=b"".join(('["cycle",[%d,%d,%d]]'%r).encode("ascii") for r in triples)
        assert hashlib.sha256(wire).hexdigest()==result["wire_sha256"][str(w)]
        if w<60:
            prior.update(triples)
            for i,r in enumerate(triples):
                for item in features(i,r).items():
                    fit[item]+=1 if y[i]!=1 else -1
            continue
        held.update(triples)
        assert not prior.intersection(held)
        counts=Counter()
        paired=Counter()
        z=result["worlds"][w-60]
        assert z["world"]==w
        for i,r in enumerate(triples):
            for item in features(i,r).items():
                name=item[0]
                if (fit[item]>0)==(y[i]!=1):
                    counts[name,int(y[i])]+=1
                    paired[name,r[:2],bool(y[i]==1)]+=1
        for name in features(0,triples[0]):
            row=z["results"][name]
            assert [counts[name,j] for j in (1,0,2)]==[row[k] for k in ("unique","inconsistent","two")]
            n=sum(paired[name,p,True]*paired[name,p,False] for p in set(r[:2] for r in triples))
            assert n==row["paired"]
            ba.setdefault(name,[]).append(sum(counts[name,j] for j in range(3))/4608)
        assert z["results"]["solver"]["paired"]==9216
    assert len(held)==result["distinct_check"]
    flags=set()
    for name,v in ba.items():
        assert abs(np.mean(v)-result["summary"][name]["ba"]["mean"])<1e-12
        if not .45<np.mean(v)<.55:
            flags.add(name)
            print(name,np.mean(v))
    assert flags==set(result["flags"])
    print(len(prior),len(held),"distinct fitting and check triples, no overlap")


if __name__=="__main__":
    audit(Path(sys.argv[1]))
