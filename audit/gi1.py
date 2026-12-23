"""Independent GI1 construction and paired resampling from public random indices."""
import hashlib
from itertools import permutations
import json
from pathlib import Path
import numpy as np


OPS=np.asarray(list(permutations(range(4))))


def digest(data):
    return hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()


def check(record):
    i,l=record['index'],record['level']
    delay=(l-1)//2
    rng=np.random.default_rng([523941,i,l])
    bias=int(rng.integers(4))
    offsets=rng.permutation(4)
    flags=[]
    programs=[]
    base=np.zeros((2,144,4),int)
    for block in range(2):
        env=[(0,0),(1,0),(0,1)]*16
        rng.shuffle(env)
        flags.extend(env)
        for t in range(48):
            k=48*block+t
            base[:,k]=rng.integers(4)
            base[1,k]+=block*offsets
            programs.append(rng.integers(24,size=2**delay))
    flags.extend([(1,1)]*48)
    for t in range(96,144):
        base[:,t]=rng.permutation(4)
        programs.append(rng.integers(24,size=2**delay))
    mask=rng.random(48)<.7
    due=np.flatnonzero(mask)+delay
    due=due[due<48]
    before=1+due[0] if len(due) else 48
    assert (record['selected'],record['released'],record['before'],record['delay'])==(mask.sum(),len(due),before,delay)
    assert record['mask_sha']==digest(mask.tolist())
    symbols=(base+np.sum(flags,axis=1)[None,:,None])%4
    inverse=[]
    for seq in programs:
        q=np.arange(4)
        for code in seq:
            q=OPS[code,q]
        inverse.append(np.argsort(q))
    starts=np.array(inverse)[np.arange(144)[None,:,None],symbols]
    assert np.array_equal(starts[0,:48],starts[1,:48]) and np.array_equal(starts[0,96:],starts[1,96:])
    assert len(record['arms'])==2
    for arm,data in enumerate(record['arms']):
        inputs=[(flags[t],starts[arm,t].tolist(),programs[t].tolist()) for t in range(144)]
        assert digest(inputs)==data['input_sha']
        targets=[]
        decisions=[]
        S=symbols[arm]
        for role in range(4):
            y=(base[arm,:96,role]+bias)%4
            residual=(y[:,None]-S[:96])%4
            valid=np.ones(4,bool)
            pre=[]
            first={}
            for t,flag in enumerate(flags[:96]):
                intercept=first.get((0,0),0)
                pre.append(((S[t]+first.get(flag,intercept))%4).tolist())
                valid &= first.setdefault(flag,residual[t])==residual[t]
            assert valid.sum()==(1 if arm else 4)
            assert valid[role]
            chosen=int(np.argmax(valid))
            bad=int(np.argmin(valid))
            A=base[arm,96:]
            prediction=(A[:,chosen]+bias)%4
            false=(A[:,bad]+bias)%4
            marker=int(np.argmax(np.bincount(y)))
            labels=(A[:,role]+bias+np.arange(4)[:,None])%4
            targets.append((y.tolist(),labels.tolist()))
            past=np.searchsorted(due,np.arange(48))-1
            available=past>=0
            ids=due[past]-delay
            histories=[]
            for s,target in enumerate(labels):
                adapt=prediction.copy()
                adapt[available]=(adapt[available]+(target-prediction)[ids[available]])%4
                last=np.where(available,target[ids],y[-1])
                votes=np.stack([prediction,(prediction+2)%4,false,np.full(48,marker),adapt,last],axis=1)
                histories.append(votes.tolist())
                hits=votes==target[:,None]
                expected=hits.sum(0).tolist()
                for j in (4,5):
                    expected.extend([int(hits[:before,j].sum()),int(hits[before:,j].sum())])
                assert data['hits'][role][s]==expected
            decisions.append((pre,histories))
        assert digest(targets)==data['target_sha'] and digest(decisions)==data['predictions_sha']
    return np.asarray([d['hits'] for d in record['arms']])


def main():
    assert __debug__
    d=json.loads(Path('docs/extreme-demo/gi1.json').read_bytes())
    assert d['official'] is False and d['bns'] is None and d['seconds']<120
    assert [(x['index'],x['level']) for x in d['cells']]==[(i,k) for i in range(20) for k in range(1,13)]
    cells=np.stack([check(x) for x in d['cells']]).reshape(20,12,2,4,4,10)
    assert np.all(cells[:,:,1,:,0,0]==48)
    assert np.all(cells[:,:,1,:,2,1]==48)
    assert np.all(cells[:,:,0,:,0,0].sum(2)==48)
    draws=np.random.default_rng(271828).integers(20,size=(10000,20))

    def interval(values,r):
        lo,hi=np.quantile(values[draws].mean(1),[.025,.975])
        assert np.allclose((values.mean(),lo,hi),(r['mean'],r['low'],r['high']),atol=1e-12,rtol=0)

    acc=cells[..., :6].sum(3)/192
    for level,r in zip(range(13),d['levels'],strict=True):
        assert r['level']==level
        p=acc[:,level-1] if level else acc.mean(1)
        interval(p[:,1,0,0]-p[:,0,0,0],r['paired_accuracy'])
        for a,s,j in np.ndindex(2,4,6):
            interval((4*p[:,a,s,j]-1)/3,r['signed'][a][s][j])
    print('GI1 verified 240 paired cells, all input, target and prediction hashes and 637 intervals')


if __name__=='__main__':
    main()
