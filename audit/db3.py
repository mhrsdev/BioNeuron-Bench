"""DB3 offline receipt replay without model imports."""
from hashlib import sha256
from io import BytesIO
import json, re, sys
from collections import Counter
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/'docs/extreme-demo'
PROFILE=re.compile(r'X3LP_Rheo_DA_[0-9]+')



def fingerprint(x):
    return sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()


def assets():
    doc=(ROOT/'docs/MEASURED_COHORT.md').read_text(encoding='utf8')
    rows=[]
    for line in doc.splitlines():
        if 'api.dandiarchive.org' in line and line.startswith(('| Calibration |','| Held out |')):
            _,role,mouse,session,info,_=map(str.strip,line.split('|'))
            asset=info.split(']')[0][1:]
            pin=info.split(chr(96))[1]
            assert len(pin)==64 and len(asset)==36
            rows.append((role,mouse,session,asset,pin))
    assert [r[0] for r in rows]==['Calibration']*2+['Held out']*2
    assert all(len({r[j] for r in rows})==4 for j in range(1,5))
    assert not any(r[1] in {'1005590371','1005590381','1009188948','1009188957'} for r in rows)
    return rows


def opened(path,subject):
    import h5py
    _,mouse,_,uid,pin=subject
    p=path/(uid+'.nwb')
    assert p.is_file() and not p.is_symlink() and p.stat().st_size<128*2**20
    blob=p.read_bytes()
    assert sha256(blob).hexdigest()==pin
    f=h5py.File(BytesIO(blob),'r')
    assert np.asarray(f['general/subject/subject_id'][()]).item().decode()==mouse
    return f


def physical(g,units):
    d,t=g['data'],g['starting_time']
    assert 'timestamps' not in g and t.attrs['rate']==50000
    assert t.attrs['unit'].lower()=='seconds' and np.isfinite(t[()])
    assert d.attrs['unit']==units and d.attrs['conversion']>0 and d.ndim==1
    return d[:].astype(float)*float(d.attrs['conversion'])+float(d.attrs.get('offset',0))

def sweeps(f,key,kind):
    rows={}
    for g in f[key].values():
        if g.attrs.get('neurodata_type')!=kind or not PROFILE.fullmatch(g.attrs.get('stimulus_description','')):
            continue
        i=np.asarray(g.attrs['sweep_number']).item()
        assert type(i) is int and i>=0 and (i,g.attrs['stimulus_description']) not in rows
        rows[i,g.attrs['stimulus_description']]=g
    return rows


def command(g):
    x=physical(g,'amperes')*1e12
    assert np.isfinite(x).all()
    for t in np.flatnonzero(np.diff(x)>1)+1:
        if t<1000 or t+9000>len(x):
            continue
        if abs(x[t-1]-x[0])>1 or x[t]-x[0]<=1:
            continue
        if np.ptp(x[t-1000:t])==np.ptp(x[t:t+9000])==0:
            return int(t-1000),x[t-1000:t+9000]
    return None



def audit(folder=None):
    blob=(REPORTS/'db3-census.json').read_bytes()
    assert sha256(blob).hexdigest()=='03378fc3c40a2dcfd5ae667052afb0a88b4567921d25f84ba01faa07630ed7ac'
    r=json.loads(blob)
    assert (r['version'],r['status'],r['phase'],r['prior_receipts'])==('DB3','unavailable','census',{})
    assert r['minimum_windows']==3 and r['official'] is False
    assert all(r[k] is None for k in ('voltage','events','bns'))
    totals=Counter()
    sizes=[]
    for subject,row in zip(assets(),r['subjects'],strict=True):
        assert list(subject[1:])==[row[k] for k in ('mouse','session','asset','sha256')]
        cats={(k,n):v for k,n,v in row['counts']}
        n=sum(v for (k,name),v in cats.items() if k=='CurrentClampStimulusSeries' and PROFILE.fullmatch(name))
        assert n==len(row['rows']) and all(i['status']=='eligible' for i in row['rows'])
        sizes.append(n)
        for (k,name),v in cats.items():
            totals[k]+=v
        if folder is None:
            continue
        with opened(folder,subject) as f:
            commands=sweeps(f,'stimulus/presentation','CurrentClampStimulusSeries')
            assert len(commands)==n
            assert Counter((g.attrs.get('neurodata_type',''),g.attrs.get('stimulus_description',''))
                           for g in f['stimulus/presentation'].values())==cats
            for item in row['rows']:
                g=commands.pop((item['sweep'],item['description']))
                assert g.name.split('/')[-1]==item['key']
                assert fingerprint(physical(g,'amperes')*1e12)==item['full_sha256']
                start,x=command(g)
                assert start==item['first_sample'] and fingerprint(x)==item['command_sha256']
                assert x[-1]-x[0]==item['step_pA']
    assert sizes==[2,4,2,5] and min(sizes)<r['minimum_windows']
    assert totals['CurrentClampStimulusSeries']==180 and sum(totals.values())==257
    print('DB3', 'command replay' if folder else 'receipt',sizes,'STOP before response access')


if __name__=='__main__':
    audit(Path(sys.argv[1]) if len(sys.argv)>1 else None)
