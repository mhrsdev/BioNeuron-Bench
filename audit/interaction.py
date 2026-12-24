"""AV3 aggregate checks and optional independent primal SVD and bootstrap replay.
Run python -I -B audit/interaction.py [MINI_ZIP OPTDIGITS_FOLDER] offline.
"""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import agreement as av

report=json.loads((av.D/'interaction.json').read_bytes())


def spectrum(raw):
    frames=np.lib.stride_tricks.sliding_window_view(raw,400,axis=1)[:,::160,:]
    transformed=np.fft.fft(frames*np.hanning(400),512,axis=-1)
    return np.log1p(np.abs(transformed[:,:,:257])).mean(axis=1)


def normalize(x,offset):
    z=x-offset
    return z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12)


def setup(rows,audio):
    def vector(x):
        if audio:
            return np.frombuffer(x.ljust(32000,b'\0'),dtype='<i2')/32768.
        return np.frombuffer(x,dtype=np.uint8).astype(float)
    views=[np.stack([vector(x) for _,x,*_ in subset]) for _,subset in rows]
    y,z=[np.array([2*c-1 for c,*_ in subset]) for _,subset in rows]
    features=spectrum(views[0]) if audio else views[0]
    center=features.mean(axis=0)
    train=normalize(features,center)
    u,s,v=np.linalg.svd(train,full_matrices=False)
    return views[1],center,y,z,s,v,u.T@y


def weight(y,gen):
    idx=np.concatenate([np.where(y==v)[0][gen.integers(12,size=(5000,12))] for v in (-1,1)],axis=1)
    freq=np.zeros((5000,24),int)
    np.add.at(freq,(np.arange(5000)[:,None],idx),1)
    return freq


def aggregate():
    assert report['approved_sha256']==av.sha256(av.raw).hexdigest()
    assert not report['eligible'] and report['score'] is None and report['max_residual']<1e-7
    conditions=report['conditions']
    assert set(conditions)=={'clean','mask_audio','mask_image','mask_both'}
    for name,d in conditions.items():
        rows=d['rows']
        n=1 if name=='clean' else 20
        assert len(rows)==d['draws']==n and d['pairs']==576*n
        for i,r in enumerate(rows):
            a,b=r['audio_hits'],r['image_hits']
            assert r['draw']==i
            assert r['both_correct']==a*b and r['both_wrong']==(24-a)*(24-b)
            assert r['correct']['late']==a*b+(24-a)*(24-b)
            for key in ('early','late','similarity','additive'):
                matrix=np.array(r['confusion'][key])
                assert np.trace(matrix)==r['correct'][key] and (matrix.sum(1)==288).all()
            assert r['correct']['additive']==288
            for key in ('zero_audio','zero_image'):
                assert r['ablated_correct'][key]=={'early':288,'late':288}
        for k,total in d['totals'].items():
            assert total==sum(r['correct'][k] for r in rows)
            assert abs(total/d['pairs']-d['stats'][k]['mean'])<1e-13
        print(name,d['stats']['early_minus_late'])


def replay():
    x,ma,_,y,s,a,h=setup(list(av.selected()),True)
    w,mv,_,z,t,v,g=setup(list(av.images()),False)
    truth=y[:,None]==z
    products=s[:,None]*t
    core=np.outer(h,g)*products/(1+products**2)
    rng=np.random.default_rng(744000)
    ua,uv=weight(y,rng),weight(z,rng)
    quadrant=np.arange(32)//16
    quadrants=(quadrant[:,None]*2+quadrant).ravel()
    clean={}
    for key in ('clean','mask_both','mask_audio','mask_image'):
        d=report['conditions'][key]
        totals={}
        for i,r in enumerate(d['rows']):
            pieces=np.random.default_rng(741000+i).integers(4,size=(24,1))
            slots=np.random.default_rng(742000+i).integers(4,size=(24,1))
            sound=x*(pieces==np.arange(16000)//4000) if key in ('mask_audio','mask_both') else x
            img=w*(slots==quadrants) if key in ('mask_image','mask_both') else w
            assert (~sound.any(1)).sum()==r['silent'] and (~img.any(1)).sum()==r['blank']
            left=normalize(spectrum(sound),ma)@a.T
            right=normalize(img,mv)@v.T
            aa=left@(s*h/(1+s*s))>=0
            vv=right@(t*g/(1+t*t))>=0
            assert (aa==(y>0)).sum()==r['audio_hits'] and (vv==(z>0)).sum()==r['image_hits']
            early=left@core@right.T>=0
            late=aa[:,None]==vv
            assert (early!=late).sum()==r['early_late_different']
            signed=2*early.astype(int)-1
            assert (signed*signed[0,0]!=np.outer(signed[:,0],signed[0])).sum()==r['rectangle_errors']
            perm=np.random.default_rng(743000+i).permutation(24)
            predicted=dict(early=early,late=late,similarity=np.outer(left@(s*h),right@(t*g))>=0,
                           additive=np.ones_like(truth),early_shuffle=early[perm],late_shuffle=late[perm])
            for k,p in predicted.items():
                assert (p==truth).sum()==r['correct'][k]
                totals[k]=totals.get(k,0)+(p==truth).astype(int)
        est={k:value/d['draws'] for k,value in totals.items()}
        if key=='clean':
            clean=est.copy()
        est['early_minus_late']=est['early']-est['late']
        for k in ('early','late'):
            est[k+'_minus_clean']=est[k]-clean[k]
        for k,value in est.items():
            dist=np.einsum('ni,ij,nj->n',ua,value,uv)/576
            np.testing.assert_allclose(np.percentile(dist,[2.5,97.5]),d['stats'][k]['ci95'],atol=1e-13)
    print('AV3 primal predictions and crossed intervals verified')


if __name__=='__main__':
    assert __debug__ and len(sys.argv) in (1,3)
    aggregate()
    if len(sys.argv)==3:
        av.SOURCE,av.FOLDER=map(Path,sys.argv[1:])
        replay()
