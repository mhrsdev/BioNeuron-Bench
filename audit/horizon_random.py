"""Independently regenerate HR2 packet evidence and signed-counter readouts."""
from pathlib import Path
from hashlib import sha256
from random import Random
from struct import pack
from itertools import product
import json
import numpy as np

ARMS=['exact','capped','blank','learner','masked','clock','frequency','counter']
SCHEDULE=['ordered','random']
DRAWS=np.array(list(product(range(5),repeat=5)))


def trial(k,w,s,block):
    seed=824000+1000*w+k
    keys=np.asarray(Random(seed).sample(range(1,2**30),8*k)).reshape(8,k)
    g,h,t=[Random(seed+d) for d in (100000,200000,300000)]
    conf={a:np.zeros((4,4),int) for a in ARMS}
    replies={a:sha256() for a in ARMS}
    events,blank,joint=sha256(),sha256(),sha256()
    charges=np.zeros((4,30),int)
    cap_hits=ceiling=0
    exposure=[]
    for packet,addresses in enumerate(keys):
        vals=np.array([g.randrange(4) for _ in range(k)])
        mask=set(h.sample(range(250),125))
        pos=np.arange(250)%k if s=='ordered' else np.array([t.randrange(k) for _ in range(250)])
        vectors=2*((addresses[:,None]>>np.arange(30))&1)-1
        freq=np.bincount(vals,minlength=4)
        ceiling+=freq.max()
        for a,v,z in zip(addresses,vals,vectors):
            blob=pack('>BIB',0,a,v)
            events.update(blob)
            blank.update(blob)
            charges[v]=np.clip(charges[v]+z,-7,7)
        learned=(vectors@charges.T).argmax(1)
        masked=charges.sum(axis=1).argmin()
        for j,i in enumerate(pos):
            age=k-1-i+j
            seen=j in mask
            value=vals[i]
            events.update(pack('>BI',1,addresses[i]))
            blank.update(pack('>BI',1,0))
            joint.update(pack('>BHHHB',packet,j,i,age,seen))
            capped=i>=k-128
            outcomes=[value,value if capped else 0,0,learned[i],masked,
                      vals[j%k],freq.argmax(),(packet*250+j)%4]
            if seen:
                exposure.append([j,i,age])
                cap_hits+=int(capped)
            for a,v in zip(ARMS,outcomes):
                src=packet*k+i if a=='exact' or (a=='capped' and capped) else -1
                replies[a].update(pack('>Bi',v,src))
                if seen:
                    conf[a][value,v]+=1
    e=block['exposure']
    assert e['inputs']==events.hexdigest() and e['joint']==joint.hexdigest()
    assert (e['world'],e['k'],e['seed'],e['schedule'])==(w,k,seed,s)
    assert e['blind_expectation']==ceiling/(8*k)
    table=np.array(exposure).T
    assert len(exposure)==1000
    for col,name,m in zip(table,['slots','positions','ages'],[250,k,k+249]):
        assert np.bincount(col,minlength=m).tolist()==e[name]
    assert [table[2].min(),table[2].max()]==[e['minimum'],e['maximum']]
    rates={}
    for a in ARMS:
        r=block['results'][a]
        assert r['actual']==(blank if a in ('masked','blank') else events).hexdigest()
        assert r['predictions']==replies[a].hexdigest()
        assert [r['n'],r['reads'],r['writes']]==[1000,2000,8*k]
        assert r['correct']==conf[a].trace() and r['confusion']==conf[a].tolist()
        assert r['charged_peak_bytes']>0 and r['call_ns']>0
        hits={'exact':1000,'blank':0,'capped':cap_hits}.get(a)
        assert r['hits']==hits
        assert r['misses']==(None if hits is None else 1000-hits)
        assert r['correct_defaults']==(None if hits is None else r['correct']-hits)
        rates[a]=r['correct']/1000
    return rates


def interval(values,summary):
    x=np.sort(values[DRAWS].mean(axis=1))
    assert np.allclose([values.mean(),x[78],x[-79]],summary,atol=1e-12,rtol=0)


def main():
    assert __debug__
    data=json.loads((Path(__file__).resolve().parents[1]/'docs/extreme-demo/horizon-random.json').read_bytes())
    assert data['version']=='HR2' and not data['eligible'] and not data['official'] and data['score'] is None
    for level,k in zip(data['loads'],(64,128,256,512),strict=True):
        ratings={}
        stats=level['statistics']
        assert level['k']==k and len(level['cells'])==5
        for w,c in enumerate(level['cells']):
            assert c['world']==w and c['k']==k
            order=[list(pair) for pair in product(SCHEDULE,ARMS)]
            Random(1224000+1000*w+k).shuffle(order)
            assert c['order']==order
            for s in SCHEDULE:
                ratings[w,s]=trial(k,w,s,c['trials'][s])
        def scores(a,s='random'):
            return np.array([ratings[w,s][a] for w in range(5)])
        for a in ARMS:
            for s in SCHEDULE:
                interval(scores(a,s),stats[a][s])
            interval(scores(a)-scores(a,'ordered'),stats[a]['change'])
        for a,b in [('learner','masked'),('clock','frequency'),('capped','exact'),('exact','blank')]:
            interval(scores(a)-scores(b),stats[a+'-'+b])
        print('HR2 K',k,{a:round(scores(a).mean(),5) for a in ARMS})


if __name__=='__main__':
    main()
