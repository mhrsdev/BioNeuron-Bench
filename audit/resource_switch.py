"""Verify ER2 trusted starter responses and all paired effects without participant execution."""
import hashlib
from pathlib import Path
import json
import sys
import numpy as np


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replay(w,world):
    stimulus,rules,params,ordering=[np.random.default_rng([881042,w,i]) for i in range(1,5)]
    x=stimulus.integers(0,2,size=(1920,8))*2.-1
    selected=rules.permutation(8)[:4].reshape(2,2)
    a,b=[x[:,pair].prod(axis=1) for pair in selected]
    projection=params.normal(size=(256,8))/np.sqrt(8)
    rows={}
    matched=0
    for h,block in zip((64,256),world,strict=True):
        assert block['width']==h and block['status']=='tested'
        prev=np.zeros(h)
        u=np.empty((len(x),h))
        for i,z in enumerate(x):
            u[i]=projection[:h]@z+.75*prev
            prev=np.where(u[i]>=1.,0.,u[i])
        features={'spike':(u>=1).astype(float),'clip':u.clip(0.,1.)}
        hidden=digest(np.stack(list(features.values()),axis=1).tobytes())
        assert len({r['hidden'] for r in block['rows']})==1
        for pos,rec in zip(ordering.permutation(4),block['rows'],strict=True):
            s=('stable','switch')[pos//2]
            k=('spike','clip')[pos%2]
            assert (s,k)==(rec['schedule'],rec['kind'])
            matched+=int(rec['hidden']==hidden)
            teacher=a.copy()
            if s=='switch':
                teacher[640:1280]=b[640:1280]
            q=np.empty(len(x))
            weights=np.zeros(h)
            for i,z in enumerate(features[k]):
                q[i]=np.dot(z,weights)
                if i%640<512:
                    weights+=z*((teacher[i]-q[i])*(.5/h))
            pred=np.where(q>=0,1,-1)
            raw=(q>=0).astype('u1').tobytes()
            assert digest(raw)==rec['decisions'] and digest(raw[:640])==rec['prefix']
            hit=pred==teacher
            same=a==b
            values=np.column_stack([hit,pred==a,pred==b,q==0,same,hit&same,hit&~same])
            counts=values.reshape(30,64,7).sum(axis=1)
            assert counts.tolist()==rec['bins']
            assert rec['elapsed_ns']>0 and rec['spikes']==int(features['spike'].sum())
            assert rec['teaching_calls']==1536
            assert rec['persistent_bytes']==80*h and rec['array_bytes']==113*h
            assert rec['evaluator_macs']==17280*h and rec['comparisons']==5760*h
            assert rec['declared_macs']==3456*h and rec['declared_writes']==1536*h
            assert rec['declared_scalar_ops']==3072
            rows[h,k,s]=counts
    return rows,matched


def check(data):
    assert data['version']=='ER2' and data['energy_j'] is data['score'] is None
    assert data['eligible'] is data['official'] is False and data['participant_cost']=='declared'
    assert len(data['worlds'])==20
    allrows,matched=zip(*(replay(i,w) for i,w in enumerate(data['worlds'])))
    draws=np.random.default_rng(881043).integers(20,size=(5000,20))
    def interval(series):
        return [series.mean(),*np.quantile(series[draws].mean(axis=1),[.025,.975])]
    for (h,k),row in zip(((h,k) for h in (64,256) for k in ('spike','clip')),data['estimates'],strict=True):
        assert (h,k,'tested')==(row['width'],row['kind'],row['status'])
        effects=row['estimates']
        runs={}
        for arm in ('stable','switch'):
            counts=np.array([r[h,k,arm] for r in allrows])
            est=effects[arm]
            assert counts.sum(0).tolist()==est['counts']
            runs[arm]=counts[:,:,0]/64
            np.testing.assert_allclose(runs[arm].mean(axis=0),est['curve'],atol=1e-14,rtol=0)
            held=runs[arm].reshape(20,3,10)[:,:,-2:].mean(axis=2)
            np.testing.assert_allclose([interval(s) for s in held.T],est['held'],atol=1e-14,rtol=0)
        delta=runs['switch']-runs['stable']
        assert not delta[:,:10].any()
        for name,values in {'primary':delta[:,17]-delta[:,10],'initial':delta[:,10],
                            'late':delta[:,17],'return_gap':delta[:,20]}.items():
            np.testing.assert_allclose(interval(values),effects[name],atol=1e-14,rtol=0)
        print(h,k,'interaction',effects['primary'],'return',effects['return_gap'])
    print('307200 votes verified, native activity digest matches',sum(matched),'of 160')


if __name__=='__main__':
    assert __debug__
    root=Path(__file__).resolve().parents[1]
    raw=(root/'docs/extreme-demo/resource-switch.json').read_bytes()
    assert digest(raw)=='0061eb1da337b2e32f3777267aeee54c711093697b0b149de002b681693e2607'
    obj=json.loads(raw)
    assert obj['source_sha256']=='d1434e292567ddbff1043a146b79ad43fdca05fecaa29f1247f8ddfc379f763d'
    check(obj)
