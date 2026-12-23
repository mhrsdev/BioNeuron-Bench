"""Reconstruct HR1 from source event indices and closed-form eviction positions."""
import hashlib
import json
from pathlib import Path
from random import Random
from struct import pack
from itertools import product
import numpy as np

DRAWS=np.array(list(product(range(5),repeat=5)))
ARMS=('bounded','sized','lag','latest','counter')


def check(record):
    data={k:v for k,v in record.items() if k!='sha256'}
    blob=json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    assert hashlib.sha256(blob).hexdigest()==record['sha256']


def cell(record):
    check(record)
    seed=817000+record['world']*100+record['level']
    assert seed==record['seed'] and record['idle']==[True,True]
    horizons=[100,100<<((record['level']+1)//2)]
    assert record['horizons']==horizons
    order=list(product(horizons,('unique','overwrite'),ARMS))
    Random(seed+300000).shuffle(order)
    data={(r['h'],r['regime'],r['arm']):r for r in record['rows']}
    assert list(data)==order and len(record['rows'])==len(order)
    keys=Random(seed).sample(range(2**30),12600)
    val,slot=Random(seed+100000),Random(seed+200000)
    truth,side,first,second=[],[],[],[]
    for _ in range(1000+horizons[1]//2):
        x,y,p=val.randrange(4),val.randrange(4),slot.randrange(2)
        truth.append(x)
        side.append(p)
        first.append(y if p else x)
        second.append(x if p else y)
    digest=hashlib.sha256(b''.join(pack('>IBB',keys[i],truth[i],side[i]) for i in range(1000))).hexdigest()
    for h,regime in product(horizons,('unique','overwrite')):
        gap=h//2
        end=1000+gap
        unique=regime=='unique'
        wire=hashlib.sha256()
        for i in range(end):
            query=keys[i-gap] if i>=gap else keys[i+8400]
            pair=[keys[i],keys[4200+(i if unique else 0)]]
            p=side[i]
            wire.update(pack('>BIBIBBI',0,pair[p],first[i],pair[1-p],second[i],1,query))
        for name in ARMS:
            r=data[h,regime,name]
            assert r['targets']==digest and r['inputs']==wire.hexdigest()
            assert r['n']==1000 and r['reads']==end and r['writes']==r['events']==2*end
            if name in ('bounded','sized'):
                cap=128 if name=='bounded' else h+2
                distinct=2*end if unique else end+1
                assert r['resident']==min(distinct,cap) and r['evictions']==max(0,distinct-cap)
                assert r['replacements']==2*end-distinct
                kept=[(h+1-p if unique else gap+1)<cap for p in side[:1000]]
                assert r['hits']==sum(kept)
                votes=[0]*gap+[t if keep else 0 for t,keep in zip(truth,kept)]
                assert r['peak_bytes']>56*r['resident']
            else:
                votes={'lag':[0]*gap+first[:1000],'latest':first[:end],
                       'counter':[i%4 for i in range(end)]}[name]
                assert r['hits'] is None
                assert r['resident']=={'lag':gap+1,'latest':1,'counter':0}[name]
            assert hashlib.sha256(bytes(votes)).hexdigest()==r['predictions']
            table=np.bincount(np.array(truth[:1000])*4+votes[gap:],minlength=16).reshape(4,4)
            assert table.tolist()==r['confusion'] and table.trace()==r['correct']
            assert table.sum(axis=1).tolist()==r['histogram']
            hits=np.array(votes[gap:])==truth[:1000]
            assert np.bincount(side[:1000],weights=hits).tolist()==r['slot_correct']
            assert np.bincount(side[:1000]).tolist()==r['slots']
            assert 0<r['ready_ns']<r['wall_ns'] and r['cpu_ns']>=0  # A single short trial may not span a CPU clock tick.
            assert r['eps']==2*end*1e9/r['wall_ns'] and r['qps']==1e12/r['wall_ns']
            assert r['adapter_eps']==2*end*1e9/r['ready_ns']
    return data


def interval(values,expected):
    arr=np.array(values)
    estimates=np.sort(arr[DRAWS].mean(axis=1))
    assert np.allclose([arr.mean(),estimates[78],estimates[-79]],expected,rtol=1e-12,atol=1e-13)


def main():
    assert __debug__
    d=json.loads((Path(__file__).resolve().parents[1]/'docs/extreme-demo/horizon.json').read_bytes())
    assert not d['official'] and not d['eligible'] and d['score'] is d['joules'] is None
    assert len(d['levels'])==12
    count=0
    for level,z in enumerate(d['levels'],1):
        check(z)
        assert z['level']==level and [(c['level'],c['world']) for c in z['cells']]==[(level,w) for w in range(5)]
        rows=[cell(r) for r in z['cells']]
        count+=sum(r['events'] for x in rows for r in x.values())
        h=100<<((level+1)//2)
        assert len(z['contrasts'])==10
        for pair in z['contrasts']:
            r,a=pair['regime'],pair['arm']
            def get(horizon,key='correct',regime=r):
                return np.array([b[horizon,regime,a][key] for b in rows])
            interval(get(h)/1000,pair['scaled_accuracy'])
            interval((get(h)-get(100))/1000,pair['accuracy_delta'])
            interval((get(h,regime='unique')-get(h,regime='overwrite'))/1000,pair['scaled_unique_minus_overwrite'])
            for key in ('eps','adapter_eps','qps','peak_bytes'):
                interval(get(h,key)/get(100,key),pair['ratios'][key])
    print('HR1',count,'events across 1200 trials, 1200000 scored decisions')


if __name__=='__main__':
    main()
