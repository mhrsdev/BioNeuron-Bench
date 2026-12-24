"""Independent ER1 stream construction and readout replay for archived decisions."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np


def features(w,h):
    inputs, dimensions, sham = [np.random.default_rng([871031,w,i]) for i in (1,2,3)]
    x = inputs.integers(2,size=(1281,8))*2-1
    i,j = dimensions.permutation(8)[:2]
    targets = dict(current=x[1:,i]*x[1:,j], delayed=x[:-1,i]*x[1:,j])
    foil = 2*sham.integers(2,size=1024)-1
    W = np.random.default_rng([871032,w]).normal(size=(1024,8))[:h]/np.sqrt(8)
    previous = np.zeros(h)
    activations = np.empty((1280,h))
    for k,z in enumerate(x[1:].astype(float)):
        u = W@z + .75*previous
        activations[k] = u
        previous = np.where(u >= 1,0,u)
    return x,targets,foil,dict(clip=np.clip(activations,0.,1.),spike=(activations>=1.).astype(float))


def fit(hid,teacher):
    p = np.zeros(hid.shape[1])
    pred = []
    ties = [0,0]
    for t,row in enumerate(hid):
        q = np.dot(row,p)
        pred.append(1 if q >= 0 else -1)
        ties[int(t>=1024)] += int(q==0)
        if t<1024:
            p += ((teacher[t]-q)*(.5/len(p)))*row
    return np.array(pred), ties, np.linalg.norm(p)


if __name__=='__main__':
    assert __debug__
    raw = (Path(__file__).resolve().parents[1]/'docs/extreme-demo/resource-parity.json').read_bytes()
    assert sha256(raw).hexdigest()=='13d8371a50a8aed9c6063ce9ec01da34138730881b8724900ae836b39bcb3927'
    data = json.loads(raw)
    assert data['score'] is None and data['eligible'] is data['official'] is False
    samples = np.random.default_rng(871034).integers(20,size=(5000,20))
    rows = {}
    widths = [16,64,256,1024]
    matched = total = 0
    arms = [(t,u,v) for t in ('current','delayed') for u in ('real','sham') for v in ('spike','clip')]
    def counts(flag):
        return [int(flag[:1024].sum()),int(flag[1024:].sum())]
    assert len(data['worlds']) == 20
    for w,world in enumerate(data['worlds']):
        assert world['world']==w and len(world['rows'])==32
        for k,h in enumerate(widths):
            x, targets, foil, f = features(w,h)
            fires = int(f['spike'].sum())
            assert world['cold']=={task:counts(y==1) for task,y in targets.items()}
            hidden = sha256(np.stack([f['spike'], f['clip']],axis=1).tobytes()).hexdigest()
            order = np.random.default_rng([871033,w,h]).permutation(8)
            batch = world['rows'][8*k:8*k+8]
            assert len({r['hidden'] for r in batch})==1
            for idx,r in zip(order,batch):
                task,teacher,kind = arms[idx]
                assert (task,teacher,kind,h)==(r['task'],r['teacher'],r['kind'],r['width'])
                pred,ties,norm = fit(f[kind], targets[task] if teacher=='real' else foil)
                assert r['hits']==counts(pred==targets[task])
                assert r['replies']==sha256((pred==1).astype('u1').tobytes()).hexdigest()
                assert r['zero_drive']==ties and r['silent_features']==counts(~f[kind].any(1))
                assert np.isclose(norm,r['norm'],atol=1e-12,rtol=1e-12)
                assert (r['resets'],r['predictions'],r['updates'],r['trainable'])==(fires,1280,1024,h)
                assert r['firing_rate']==fires/(1280*h) and r['elapsed_ns']>0
                assert (r['persistent_bytes'],r['array_bytes'])==(h*80,h*113)
                assert (r['macs'],r['threshold'],r['clip_comparisons'],r['scalar_update_ops'],
                        r['readout_writes'])==(13824*h,h*1280,h*2560,2048,h*1024)
                matched += int(hidden == r['hidden'])
                total += 1
                rows.setdefault((task,h,kind,teacher),[]).append(r)
    print('Matched raw hidden bytes',matched,'of',total)
    def check(actual,v):
        np.testing.assert_allclose(actual,[v.mean(),*np.quantile(v[samples].mean(axis=1),[.025,.975])],
                                   rtol=0,atol=1e-14)
    assert len(data['estimates'])==8
    for cell in data['estimates']:
        t,h=cell['task'],cell['width']
        check(cell['cold'],np.array([z['cold'][t][1] for z in data['worlds']])/256)
        gains={}
        for k in ('clip','spike'):
            def vector(u,width=h,s=1):
                return np.array([z['hits'][s] for z in rows[t,width,k,u]])/(256 if s else 1024)
            for u in ('real','sham'):
                r=cell[k][u]
                check(r['test'],vector(u))
                check(r['train'],vector(u,s=0))
                check(r['versus16'],vector(u)-vector(u,16))
                assert np.median([z['elapsed_ns'] for z in rows[t,h,k,u]])==r['median_ns']
            gains[k]=vector('real')-vector('sham')
            check(cell[k]['gain'],gains[k])
        check(cell['primary'],gains['clip']-gains['spike'])
        print(t,h,cell['primary'])
