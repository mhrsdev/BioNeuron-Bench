"""GI2 toy diagnostic. Validate via low-weight examples without fitting the exact solver."""
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import json
import numpy as np
from bioneuron_bench.nonlinear_transfer import design


def digest(a):
    return sha256(json.dumps(np.asarray(a).tolist(),separators=(',',':')).encode()).hexdigest()


def check(record):
    order,bias,train,probes,mask=design(record['index'])
    # Reuse only the public input generator. Verify support and query constraints.
    pools=[set(s) for s in train]
    assert len(set(probes))==128 and set(probes).isdisjoint(pools[0]|pools[1])
    assert len(pools[0]&pools[1])==72 and len(pools[0]|pools[1])==76
    assert sum(x!=y for x,y in zip(*train))==2
    assert all(a[4]*a[6]*a[7]==0 for a in pools[0]|pools[1])
    assert all(x[0]*x[1]==x[2]*x[3] for x in pools[0])
    basis={tuple((j in c) for j in range(8)) for k in range(3) for c in combinations(range(8),k)}
    assert len(basis)==37 and basis<=pools[1]
    assert basis-pools[0]=={(1,1,0,0,0,0,0,0),(0,0,1,1,0,0,0,0)}
    assert (1,1,1,1,0,0,0,0) in pools[0]
    q=np.array(probes)
    assert record['query']==digest(q[:,order]) and record['mask']==digest(mask)
    delivered=np.flatnonzero(mask)+3
    delivered=delivered[delivered<128]
    first=delivered[0]+1
    assert len(delivered)==record['delivered'] and sum(mask)==record['selected']

    diff=(q[:,0]*q[:,1])^(q[:,2]*q[:,3])
    cube=q[:,4]*q[:,6]*q[:,7]
    before=np.arange(128)<first
    subsets=np.stack([np.ones(128,int),1-diff,diff,before,~before,cube])
    assert subsets.sum(axis=1).tolist()==record["sizes"]==[128,64,64,first,128-first,16]
    assert cube@diff==8

    def labels(x,r):
        return (x[:,2*r]*x[:,2*r+1]+x[:,4]*x[:,5]+x[:,6]+x[:,7]+bias)%2

    def features(x):
        z=x[:,order]
        return np.column_stack([np.ones(len(z)),z,*[z[:,i]*z[:,j] for i,j in combinations(range(8),2)]])

    # In the ambiguous design the two product columns coincide. Under
    # zeroing of free terms, only the earlier visible pair survives.
    earlier=int(min(order.index(2),order.index(3))<min(order.index(0),order.index(1)))
    p=np.searchsorted(delivered,np.arange(128))-1
    source=delivered[p]-3
    known=p>=0
    for ci,cond in enumerate(record['conditions']):
        t=np.array(train[ci])
        assert digest(t[:,order])==cond['inputs']
        X,Q=features(t),features(q)
        near=(t[None,:,:]!=q[:,None,:]).sum(axis=-1).argmin(axis=1)
        for r,data in enumerate(cond['roles']):
            y=labels(t,r)
            truth=labels(q,r)
            assert digest(y)==data['support'] and y.sum()==data['support_ones']
            assert data['rank']==36+ci
            exact=labels(q,r if ci else earlier)
            predictions=[exact]
            for width in (9,37):
                mat=np.vstack([X[:,:width],np.eye(width)])
                w=np.linalg.lstsq(mat,np.r_[2*y-1,np.zeros(width)],rcond=None)[0]
                predictions.append((Q[:,:width]@w>1e-10).astype(int))
            frozen=np.column_stack([*predictions,y[near],np.full(128,int(y.sum()>37))])
            assert digest(frozen)==data['frozen']
            assert cube@(exact==(truth^cube))==data['alt_cube_hits']
            for flip,row in enumerate(data['shifts']):
                target=truth^flip
                assert digest(target)==row['target'] and (subsets@target).tolist()==row['ones']
                online=frozen.copy()
                latest=source[known]
                online[known]^=frozen[latest]^target[latest,None]
                online=np.column_stack([online,np.where(known,target[source],y[-1])])
                assert digest(online)==row['adaptive'] and digest(online[:first])==row['before']
                correct=np.column_stack([frozen,online])==target[:,None]
                assert (subsets@correct).tolist()==row['hits']


def main():
    if not __debug__:
        raise RuntimeError("Use standard Python without optimization")
    report=json.loads((Path(__file__).resolve().parents[1]/'docs/extreme-demo/gi2.json').read_bytes())
    rows=report['records']
    assert report['official'] is False and report['bns'] is None
    assert [row['index'] for row in rows]==list(range(20))
    scores=np.empty((20,2,2,6,11))
    for i,row in enumerate(rows):
        check(row)
        for c,condition in enumerate(row['conditions']):
            for f in range(2):
                totals=sum(np.array(role['shifts'][f]['hits']) for role in condition['roles'])
                scores[i,c,f]=totals/(2*np.array(row['sizes'])[:,None])
    bootstrap=np.random.default_rng(271828).integers(20,size=(10000,20))

    def compare(x,receipt):
        low,high=np.percentile(x[bootstrap].mean(axis=1),[2.5,97.5])
        np.testing.assert_allclose([low,high,x.mean()],[receipt[k] for k in ('low','high','mean')],
                                   rtol=0,atol=1e-12)

    summary=report['summary']
    compare(scores[:,1,0,2,0]-scores[:,0,0,2,0],summary['primary'])
    for c,f,s,j in np.ndindex(scores.shape[1:]):
        compare(2*scores[:,c,f,s,j]-1,summary['signed'][c][f][s][j])
    print('GI2 verified 20 worlds, 160 query conditions and 265 intervals')


if __name__=='__main__':
    main()
