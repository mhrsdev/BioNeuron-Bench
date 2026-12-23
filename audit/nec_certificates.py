"""Rebuild NS4 counts and exposure with bit masks, independent of the runner."""
import json
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import numpy as np


def permute(i, order):
    return sum(((i>>(2-k))&1) << (2-j) for j,k in enumerate(order))


ACTIONS = tuple(tuple(permute(i,order)^bits for i in range(8))
                for order in permutations(range(3)) for bits in range(8))


@lru_cache(maxsize=None)
def orbit(counts):
    return min(tuple(counts[j] for j in action) for action in ACTIONS)


def templates():
    rng = np.random.default_rng(81640)
    seen = set()
    out = []
    for h in list(range(4,10))*2:
        for m in (2,2,2,3,3,3):
            for _ in range(10000):
                base = np.array([h,1,1,4,1,4,4,0])
                base[1:-1] += rng.multinomial(17-h,[1/6]*6)
                triple = [tuple(map(int,base+t*np.array([-1,1,1,-1,1,-1,-1,1])))
                          for t in (0,1,m)]
                families = set(map(orbit,triple))
                if not families.intersection(seen):
                    seen |= families
                    out.append((h,m,triple))
                    break
            else:
                raise ValueError('template rejection cap')
    return out


def ids(mask):
    return tuple(i+10 for i in range(32) if (mask>>i)&1)


def features(clues, tick):
    a,b,c = clues
    lists = tuple(map(ids,clues))
    flat = sum(lists,())
    parity = sum((x>y) for i,x in enumerate(flat) for y in flat[i+1:])%2
    wire = ('["pick",'+str(list(map(list,lists))).replace(' ','')+']').encode()
    pairs = ((a,b),(a,c),(b,c))
    lengths = tuple(map(len,lists))
    overlaps = tuple((x&y).bit_count() for x,y in pairs)
    union = (a|b|c).bit_count()
    number = union - sum(lengths) + sum(overlaps)
    assert number == (a&b&c).bit_count()
    cells = Counter(4*((a>>i)&1)+2*((b>>i)&1)+((c>>i)&1) for i in range(32))
    key = orbit(tuple(cells[i] for i in range(8)))
    values = (len(wire),a,b,c,*(tuple(sorted(p)) for p in pairs),
              tuple(sorted(clues)),key,lengths,overlaps,union,sum(flat)%2,
              tuple(sum(row)%2 for row in lists),parity,tick)
    return wire, values


def proof_ok(clues,pred):
    # A fallback exclusion always points to a true list for non-solutions.
    # The partial strategy succeeds iff the proposed status is correct
    # and all its named candidates also satisfy clue 3.
    a,b,c = clues
    proposed = ids(a&b)[:pred]
    return len(proposed)==pred and all((c>>(i-10))&1 for i in proposed)


NAMES = ('bytes a b c ab ac bc bag orbit lengths pairs union '
         'sum_parity list_parities inversions tick').split()


def world(i,slots):
    rng = np.random.default_rng([81640,i])
    entries = []
    for _,m,triple in slots:
        for order in permutations(range(3)):
            for n,hist in zip((0,1,m),triple):
                labels = list(map(int,rng.permutation(32)))
                membership = [k for k,count in enumerate(hist) for _ in range(count)]
                clues = tuple(sum(1<<j for j,k in zip(labels,membership)
                                  if k & (4>>axis)) for axis in order)
                assert (clues[0]&clues[1]&clues[2])==sum(1<<j for j in labels[32-n:])
                entries.append(clues)
    return entries,rng.permutation(648)


def counts(status,proof):
    status,proof = status.reshape(216,3),proof.reshape(216,3)
    assert not (proof & ~status).any()
    return dict(status=int(status.sum()),certified=int(proof.sum()),
                triple_status=int(status.all(1).sum()),triple_certified=int(proof.all(1).sum()),
                proof_none=int(proof[:,0].sum()),proof_one=int(proof[:,1].sum()),
                proof_many=int(proof[:,2].sum()),witness_one=int(proof[:,1].sum()),
                witness_many=int(proof[:,2].sum()))


def check_parser(clues):
    """Black-box check alternative valid certificates and distinct mutations."""
    from bioneuron_bench.nec_certificates import verify
    rows = tuple(map(ids, clues))
    solutions = ids(clues[0]&clues[1]&clues[2])
    w = list(solutions[-2:])
    status = ('none','one','many')[len(w)]
    exclusions = [] if len(w)==2 else [
        max((i for i,row in enumerate(rows) if x not in row),default=-1)
        for x in range(10,42)]
    def encode(s,w,e):
        return json.dumps(dict(status=s,w=w,e=e)).encode()
    ok = encode(status,w,exclusions)
    assert verify(rows,ok)==(status,bool(w),True)
    broken = encode('many' if not w else 'none',w,exclusions)
    assert not verify(rows,broken)[2]
    assert not verify(rows,b'{"w":[],'+ok[1:])[2]
    if len(w)==2:
        wrong = encode(status,w[::-1],exclusions)
    else:
        x = next(x for x in rows[2] if x not in w)
        exclusions[x-10] = 2
        wrong = encode(status,w,exclusions)
    assert not verify(rows,wrong)[2]


def main():
    assert __debug__
    receipt = Path(__file__).resolve().parents[1]/'docs/nec-certificates.json'
    data = json.loads(receipt.read_bytes())
    allslots = templates()
    manifest = [[list(triple[0]),m] for _,m,triple in allslots]
    assert data['pools']==[manifest[:36],manifest[36:]]
    assert len(data['wire_sha256'])==40 and len(data['worlds'])==20
    rules = [defaultdict(lambda:[0,0,0]) for _ in NAMES]
    checks = {name:[] for name in NAMES+['solver','joint','empty']}
    for i in range(120,160):
        fit = i<140
        rows,order = world(i,allslots[:36] if fit else allslots[36:])
        digest = sha256()
        correct = {name:np.zeros(648,bool) for name in checks}
        proved = {name:np.zeros(648,bool) for name in checks}
        meta = [None]*648
        for t,j in enumerate(order):
            clues = rows[j]
            wire,values = features(clues,t)
            digest.update(wire)
            meta[j] = values[0],values[9],values[10]
            if fit:
                for k,x in enumerate(values):
                    rules[k][x][j%3] += 1
                continue
            assert all(values[k] not in rules[k] for k in (7,8))
            check_parser(clues)
            ok = proof_ok(clues,j%3)
            for k,name in enumerate(NAMES):
                votes = rules[k].get(values[k],[0,0,0])
                wins = votes.index(max(votes))==j%3
                correct[name][j],proved[name][j] = wins,wins and ok
            for name in ('solver','joint','empty'):
                correct[name][j] = True
                proved[name][j] = (name=='solver' or (name=='joint' and ok))
        assert data['wire_sha256'][str(i)]==digest.hexdigest()
        assert meta[::3]==meta[1::3]==meta[2::3]
        assert all(len(set(col))>1 for col in zip(*meta))
        if not fit:
            scored = {k: counts(correct[k],proved[k]) for k in checks}
            assert data['worlds'][i-140]==dict(world=i,scores=scored)
            for k,r in scored.items():
                checks[k].append(r)
    assert data['slots']==dict(zip(NAMES,map(len,rules)))
    boot = np.random.default_rng(271828).integers(20,size=(10000,20))
    flagged = []
    for name,recs in checks.items():
        rates = {k:np.array([r[k] for r in recs])/(648 if k in ('status','certified') else 216)
                 for k in recs[0]}
        rates['excess'] = (rates['status']*3-1)/2
        for metric,x in rates.items():
            lo,hi = np.quantile(x[boot].mean(1),[.025,.975])
            assert data['summary'][name][metric]==dict(low=lo,high=hi,mean=x.mean())
        if name in NAMES and rates['status'].mean()>=.4:
            flagged.append(name)
        if name in ('joint','solver','empty') or name in flagged:
            print(name,'status',rates['status'].mean(),'certified',rates['certified'].mean())
    assert data['flags']==flagged
    assert data['corruptions_rejected']==38880
    assert data['seconds']<180 and data['sampled_peak_bytes']<512*2**20
    print('verified all 72 slots, 40 wire digests, 380 score records and intervals')


if __name__=='__main__':
    main()
