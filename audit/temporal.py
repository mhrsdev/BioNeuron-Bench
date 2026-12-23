"""Independently replay TS2 with explicit indexing and a dictionary of successor counts."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import statistics

FILE = Path(__file__).resolve().parents[1]/'docs/extreme-demo/temporal-stream.json'
ARMS = ('ring','reverse','sorted','short','current','zero','clock','estimate')
LAGS = [2,3,4,6,9,13,20,30,45,68,102,153]


def digest(values):
    return sha256(bytes(values)).hexdigest()


def stream(d, seed):
    rng = Random(seed)
    symbols = [rng.randrange(4) for _ in range(d+1)]
    innovations = [rng.randrange(4) for _ in range(1000)]
    for e in innovations:
        symbols.append((symbols[-1]-symbols[-1-d]+e)%4)
    return symbols, [None]*d+innovations+[None]


def mode(counts):
    return max(range(4), key=lambda k: counts[k])


def replay(symbols, innovations, d, driven):
    counts = defaultdict(Counter)
    histogram = Counter()
    forecasts = {key:[] for key in ARMS}
    inputs = []
    previous = None
    for t,x in enumerate(symbols):
        u = innovations[t] if driven else None
        inputs.extend([x,4 if u is None else u])
        old = symbols[t-d] if t>=d else 0
        short = symbols[t-d+1] if t>=d-1 else 0
        estimates = (x-old,old-x,abs(x-old),x-short,x,0)
        for name,v in zip(ARMS[:6],estimates):
            forecasts[name].append((v+(u or 0))%4)
        forecasts['clock'].append(t%4)
        if previous is not None:
            counts[previous][x]+=1
        previous = None if u is None else (x,u)
        guess = mode(counts[previous]) if driven else (x-mode(histogram))%4
        forecasts['estimate'].append(guess)
        histogram[x]+=1
    labels = symbols[d+1:] if driven else [(b-a)%4 for a,b in zip(symbols,symbols[d:-1])]
    return forecasts,inputs,labels


def check():
    if not __debug__:
        raise RuntimeError('Requires assertions')
    data = json.loads(FILE.read_bytes())
    assert data['version']=='TS2' and data['score'] is data.get('official_score') is None
    assert data['eligible'] is data['official'] is False
    groups = defaultdict(Counter)
    for a,b,u in product(range(4),repeat=3):
        groups[tuple(sorted([a,b])),u][(a-b+u)%4]+=1
    best = sum(max(c.values()) for c in groups.values())
    assert best==48 and data['symmetry']==dict(n=64,reverse=32,sorted=48,best_unordered=best)
    hits = defaultdict(list)
    assert len(data['cells'])==60
    calls = 0
    for i,c in enumerate(data['cells']):
        level,world = i//5+1,i%5
        assert (c['level'],c['world'])==(level,world)
        d = LAGS[level-1]
        seed = 943000+100*world+level
        symbols,innovations = stream(d,seed)
        even = sum((a-b)%2==0 for a,b in zip(symbols,symbols[d:-1]))
        assert set(c['tracks'])=={'temporal','sequence'}
        for track,arms in c['tracks'].items():
            predictions,inputs,labels = replay(symbols,innovations,d,track=='sequence')
            assert set(arms)==set(ARMS)
            for name,r in arms.items():
                assert (r['seed'],r['lag'],r['world'],r['level'],r['track'])==(seed,d,world,level,track)
                assert r['status']=='tested' and r['requested']==r['n']==1000
                assert r['eligible'] is r['official'] is False and r['physical_bytes'] is r['energy_j'] is None
                assert r['symbols']==digest(symbols) and r['inputs']==digest(inputs)
                assert r['targets']==digest(labels) and r['predictions']==digest(predictions[name])
                assert r['even']==even and r['terminal']==symbols[-1] and r['calls']==len(symbols)
                assert 0<min(r['initial'],r['final'])<=max(r['initial'],r['final'])<=r['peak']
                calls+=len(symbols)
                counts = Counter(zip(labels,predictions[name][d:-1],strict=True))
                assert r['confusion']==[[counts[y,v] for v in range(4)] for y in range(4)]
                assert r['correct']==sum(counts[y,y] for y in range(4))
                hits[level,track,name].append(r['correct'])
            assert arms['ring']['correct']==1000 and arms['reverse']['correct']==even
    assert len(data['levels'])==len(hits)==192
    for r in data['levels']:
        counts = hits.pop((r['level'],r['track'],r['arm']))
        assert len(counts)==5
        ratios = sorted(sum(z)/5000 for z in product(counts,repeat=5))
        center = sum(counts)/5000
        for key,project in [('accuracy',lambda x:x),('signed',lambda x:(4*x-1)/3),('gap',lambda x:1-x)]:
            low,high = sorted((project(ratios[78]),project(ratios[3046])))
            assert all(abs(a-b)<1e-12 for a,b in zip([project(center),low,high],r[key],strict=True))
    print('TS2 calls',calls,'scored',960000)
    for name in ARMS:
        print(name,*(round(statistics.mean(r['accuracy'][0] for r in data['levels']
                       if r['arm']==name and r['track']==track),6) for track in ('temporal','sequence')))


if __name__=='__main__':
    check()
