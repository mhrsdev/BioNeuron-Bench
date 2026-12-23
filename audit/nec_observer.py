"""Independently reaggregate paired observer receipts, including order and gaps."""
from pathlib import Path
import csv
import json
import sys

import numpy as np
from .nec_bns import digest,close


def main(source, prior):
    data=json.loads((source/'pairs.json').read_bytes())
    reference=json.loads((prior/'meter.json').read_bytes())
    fixed=next(r['activity'] for r in reference['rows'] if r['name']=='nec')
    assert data['official'] is data['eligible'] is False
    assert data['joules'] is data['bns'] is None
    with (source/'trials.csv').open(newline='') as stream:
        for row,c in zip(data['rows'],csv.DictReader(stream),strict=True):
            assert c=={k:'' if v is None else str(v) for k,v in row.items() if k!='activity'}
            assert row['digest']==digest(row['activity'])
            assert row['work_ms']>=row['child_ms']>0 and row['child_cpu_ms']>=0
            assert 0<row['work_peak_rss']<=row['process_peak']<512*2**20
            if row['os_hwm'] is not None:
                close(100*(1-row['process_peak']/row['os_hwm']),row['shortfall_percent'])
            if not row['on']:
                assert row['max_gap_ms'] is None and row['samples']==2 and row['startup_samples']==0
            if row['name']=='nec':
                assert row['activity']==fixed
    assert len(data['rows']) in (20,26)
    for name,n in [('nec',10),('rg1',3)]:
        rows=[r for r in data['rows'] if r['name']==name]
        if not rows:
            assert name=='rg1' and len(data['rows'])==20
            continue
        assert len(rows)==2*n and len({r['digest'] for r in rows})==1
        group=data['panels'][name]
        first=np.random.default_rng([81642,n]).permutation(np.arange(n))<n//2
        diffs=[]
        for i,x in enumerate(first):
            a,b=rows[2*i:2*i+2]
            assert a['pair']==b['pair']==i and a['on']==x and b['on']!=x
            on,off=(a,b) if x else (b,a)
            delta=100*(on['child_ms']-off['child_ms'])/off['child_ms']
            reported=group['differences'][i]
            close(reported['percent'],delta)
            for k in group['medians']:
                if k!='percent':
                    close(on[k]-off[k],reported[k])
            diffs.append(delta)
        for k,v in group['medians'].items():
            close(np.median([row[k] for row in group['differences']]),v)
        ds=np.array(diffs)
        close(np.median(ds[first]),group['on_first'])
        close(np.median(ds[~first]),group['off_first'])
        close(min(ds),group['low'])
        close(max(ds),group['high'])
        if name=='nec':
            idx=np.random.default_rng(81643).integers(n,size=(10000,n))
            ci=np.quantile(np.median(ds[idx],axis=1),[.025,.975])
            assert np.allclose(ci,group['interval'],rtol=0,atol=1e-10)
        else:
            assert group['interval'] is None
        print(name,n,'pairs, median percent',np.median(ds),group['interval'])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
