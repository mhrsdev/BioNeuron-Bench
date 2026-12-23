"""Independently verify NS3 from its receipt, without importing the experiment."""
import json
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import numpy as np

NAMES = ('opcode bytes arity a b c ab ac bc ordered bag family tick tick8 '
         'rank rank_parity flat_parity sum_parity list_parities perm_parities '
         'occurrences union patterns').split()
# Signs for a, b, a+b, and nuisance c on the binary cube.
BASE = 240, 204, 60
FLIP = 170


def masks(f, t):
    return tuple(sum(1 << obj for i,obj in enumerate(f)
                     if (base ^ (FLIP if t & (4>>k) else 0)) & (1<<i))
                 for k,base in enumerate(BASE))


def family(m):
    return tuple(sorted(v if v < 128 else 255^v for v in m))


def frames():
    all_frames = list(permutations(range(8)))
    order = np.random.default_rng(81630).permutation(len(all_frames))
    keep, seen = [], set()
    for i in order:
        f = all_frames[i]
        key = {family(masks(f,t)) for t in range(8)}
        assert len(key)==8
        if not seen.intersection(key):
            seen.update(key)
            keep.append(f)
            if len(keep)==12:
                return keep
    raise AssertionError('insufficient families')


def parity(seq):
    return sum(x>y for x,y in combinations(seq,2)) % 2


def decode(v):
    return tuple(x for x in range(8) if v & (1<<x))


def enumerate_block(f):
    rows, unique = [], Counter()
    fields = [Counter() for _ in range(3)]
    for t in range(8):
        for want in range(8):
            clues = [v if want & (4>>k) else v^255 for k,v in enumerate(masks(f,t))]
            for m in permutations(clues):
                a,b,c = m
                assert all((u&v).bit_count()==2 for u,v in combinations(m,2))
                n = (a&b&c).bit_count()
                assert n == (a|b|c).bit_count()-6
                assert n== (1 if t.bit_count()%2 else (0 if want.bit_count()%2 else 2))
                if n==1:
                    unique[a&b&c] += 1
                for pair in combinations(range(3),2):
                    fields[n][pair,tuple(m[j] for j in pair)] += 1
                lists = tuple(map(decode,m))
                wire = ('["pick",'+str(list(map(list,lists))).replace(' ','')+']').encode()
                flat = sum(lists,())
                order = tuple(lists.index(v) for v in sorted(lists))
                counts = tuple(sorted(flat.count(i) for i in range(8)))
                patterns = len({tuple(v>>i&1 for v in m) for i in range(8)})
                values = ('pick',len(wire),3,a,b,c,(a,b),(a,c),(b,c),m,tuple(sorted(m)),
                          family(m),None,None,order,parity(order),parity(flat),sum(flat)%2,
                          tuple(sum(x)%2 for x in lists),
                          tuple(parity(decode(x)+decode(255^x)) for x in m),
                          counts,len(set(flat)),patterns)
                rows.append((wire,n,values))
    assert len(unique)==8 and set(unique.values())=={24}
    assert fields[0]==fields[2] and fields[1]==fields[0]+fields[2]
    return rows


def main():
    assert __debug__
    path = Path(__file__).resolve().parents[1]/'docs/nec-matching.json'
    data = json.loads(path.read_bytes())
    ids = frames()
    assert data['frames']==list(map(list,ids))
    blocks = list(map(enumerate_block,ids))
    assert len({wire for b in blocks for wire,_,_ in b})==4608
    assert len({v[11] for b in blocks for _,_,v in b})==96
    assert len(data['exposure'])==40 and len(data['worlds'])==20
    tallies = {k:Counter() for k in NAMES}
    for i in range(80,120):
        test = int(i>=100)
        rng = np.random.default_rng([81630,i])
        selected = (rng.choice(6,4,replace=False)*2+test).tolist()
        src = sum((blocks[k] for k in selected),[])
        order = rng.permutation(1536)
        checksum = sha256(b''.join(src[j][0] for j in order)).hexdigest()
        assert data['exposure'][i-80]==dict(world=i,ids=selected,sha256=checksum)
        outcomes = {k:np.zeros(1536,dtype=bool) for k in NAMES+['solver']}
        lengths = np.array([n for _,n,_ in src])
        for tick,j in enumerate(order):
            _,n,v = src[j]
            outcomes['solver'][j] = True
            for key,x in zip(NAMES,v[:12]+(tick,tick%8)+v[14:],strict=True):
                if test:
                    outcomes[key][j] = (tallies[key][x]>0)==(n!=1)
                else:
                    tallies[key][x] += 1 if n!=1 else -1
        if not test:
            continue
        truth = data['worlds'][i-100]
        assert truth['world']==i and set(truth['results'])==set(outcomes)
        for key, right in outcomes.items():
            for n,label in enumerate(['rejected_zero','accepted_one','rejected_two']):
                assert truth['results'][key][label]==right[lengths==n].sum()
            # Toggle graph in original block order. Each bit flip changes
            # the case offset by 8 allowed vectors x 6 permutations x bit.
            edges = sum(int((right.reshape(-1,2,d).all(axis=1)).sum()) for d in [48,96,192])
            z,y,x = [float(right[lengths==n].mean()) for n in range(3)]
            r = truth['results'][key]
            assert r['correct_pairs']==edges and r['both']==edges/2304
            assert r['ba']==right.mean() and r['signed']==2*right.mean()-1
            assert (r['sensitivity_zero'],r['specificity'],r['sensitivity_two'])==(z,y,x)
    assert data['slots']=={k:len(t) for k,t in tallies.items()}
    indices = np.random.default_rng(271828).integers(20,size=(10000,20))
    assert set(data['summary'])==set(NAMES+['solver'])
    for k,measures in data['summary'].items():
        assert len(measures)==6
        for key,s in measures.items():
            x = np.array([w['results'][k][key] for w in data['worlds']])
            lo,hi = np.percentile(x[indices].mean(axis=1),[2.5,97.5])
            assert s==dict(low=lo,high=hi,mean=x.mean())
    flags = [k for k in NAMES if not .45<data['summary'][k]['ba']['mean']<.55]
    assert data['flags']==flags
    assert data['seconds']<180 and data['sampled_peak_bytes']<512*2**20
    print('NS3 checked 12 blocks, 96 families, 40 schedules, 480 score records')
    print({k:data['summary'][k]['ba']['mean'] for k in flags})


if __name__=='__main__':
    main()
