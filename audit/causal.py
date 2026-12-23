"""CR1 independent regeneration via side equality and a two-bit effect mask."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
NAMES=['solve','zero','random','passive','one','reuse','shift','copy']


def line(x):
    return json.dumps(x,separators=(',',':')).encode('ascii')+b'\n'


def verify(cell):
    level=cell['level']
    n=2*level
    seed=631900+cell['world']*100+level
    assert seed==cell['seed'] and n==cell['pairs'] and cell['n']==1000
    src,random_arm=Random(seed),Random(seed+100000)
    conf=np.zeros((8,4,4),int)
    visible,answers=sha256(),sha256()
    for _ in range(1000):
        x=[[src.randrange(2) for _ in range(5)] for _ in range(n)]
        changes,calibration,live,initial,stale=[],[],[],[],[]
        for i,(root,parity,side,prev,now) in enumerate(x):
            # Only a single clamped bit changed in calibration iff the
            # requested opposite-side intervention changes its partner.
            before=[prev,prev^parity]
            after=[v ^ int(k==side or side==root) for k,v in enumerate(before)]
            changes.append(int((after[0]^after[1])!=parity))
            assert changes[-1]==int(side!=root)
            calibration.append([i,side,before,after])
            current=[now,now^parity]
            live.append([i,current])
            initial.append(current[side])
            stale.append(before[side])
        i,j=src.sample(range(n),2)
        query=[[k,1-x[k][2]] for k in (i,j)]
        src.shuffle(calibration)
        src.shuffle(live)
        visible.update(line([calibration,live,query]))
        base=2*initial[i]+initial[j]
        effect=2*changes[i]+changes[j]
        target=effect^base
        shifted=2*changes[(i+1)%n]+changes[(j+1)%n]
        guesses=[target,0,random_arm.randrange(4),base,base^(effect&2),
                 3^target,base^shifted,2*stale[i]+stale[j]]
        assert {base^mask for mask in range(4)}=={0,1,2,3}
        assert [sum((base^mask)==(base^(mask&k)) for mask in range(4)) for k in (0,2,3)]==[1,2,4]
        answers.update(line([target,guesses]))
        conf[np.arange(8),target,guesses]+=1
    assert visible.hexdigest()==cell['inputs'] and answers.hexdigest()==cell['decisions']
    assert cell['sibling_hits']==[1000,2000,4000]
    assert dict(zip(NAMES,conf.tolist()))==cell['confusion']
    scores=conf.trace(axis1=1,axis2=2)
    assert dict(zip(NAMES,scores))==cell['correct']
    return scores/1000


def main():
    assert __debug__
    d=json.loads((ROOT/'docs/extreme-demo/causal.json').read_bytes())
    assert d['arms']==NAMES and not d['official'] and not d['eligible'] and d['score'] is None
    by_index={(r['level'],r['world']):r for r in d['rows']}
    stats={(r['level'],r['arm']):r for r in d['levels']}
    assert len(by_index)==len(d['rows'])==60 and len(stats)==len(d['levels'])==96
    indices=np.array(list(product(range(5),repeat=5)))
    results=[]
    for level in range(1,13):
        p=np.array([verify(by_index[level,i]) for i in range(5)])
        results.append(p)
        b=np.sort(p[indices].mean(axis=1),axis=0)
        estimates=np.stack([p.mean(axis=0),b[78],b[-79]])
        for k,name in enumerate(NAMES):
            r=stats[level,name]
            x=estimates[:,k]
            for key,y in [('accuracy',x),('deficit',1-x[[0,2,1]]),('signed',(4*x-1)/3)]:
                assert np.allclose(r[key],y,atol=1e-13,rtol=0)
    print('CR1 60000 tasks, 480000 controls, 240000 sibling cases')
    print(dict(zip(NAMES,np.mean(results,axis=(0,1)).tolist())))


if __name__=='__main__':
    main()
