"""Check EM1 summary and timing counters against the independent retained D2 trace."""
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
from statistics import median
import sys
from .nec_bns import close, digest


def main(d2,out):
    assert __debug__
    panel=json.loads((d2/'panel.json').read_bytes())
    path=d2/'trace.jsonl.gz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==panel['trace_sha256']
    jobs=[]
    live=ticks=ops=0
    with gzip.open(path,'rb') as stream:
        groups=groupby(map(json.loads,stream),lambda r:(r['world'],r['arm']))
        for (world,arm),items in groups:
            if world>164:
                break
            if arm in ('A','B'):
                block=list(items)
                jobs.append([world,arm,panel['worlds'][world-160]['schedule'],
                             digest([[r[k] for k in ('prediction','confidence','correct','ops')] for r in block])])
                live+=block[-1]['live_index']
                ticks+=len(block)
                ops+=sum(r['ops'] for r in block)
    assert len(jobs)==10
    nec=dict(ticks=ticks,live=live,operations=ops,digest=digest(jobs))
    h=hashlib.sha256()
    buf=bytes(1<<20)
    for _ in range(256):
        h.update(buf)
    expected={'idle':dict(duration_ms=150),'cpu':dict(iterations=256,digest=h.hexdigest()),
              'resident':dict(touched=8192),'nec':nec}
    d=json.loads((out/'meter.json').read_bytes())
    assert d['version']=='EM1' and d['official'] is False
    assert all(d[k] is None for k in ('candidate','bns','joules','gpu','hardware_operations'))
    rows=d['rows']
    assert len(rows)==20
    extra=d['rg1']
    if extra:
        assert extra['activity']['ticks']==257380 and extra['name']=='rg1' and extra['block']==5
    with (out/'trials.csv').open(newline='') as f:
        for i,(r,c) in enumerate(zip(rows+([extra] if extra else []),csv.DictReader(f),strict=True)):
            assert c=={k:'' if v is None else str(v) for k,v in r.items() if k!='activity'}
            if i<20:
                name=list(expected)[(i//4+i)%4]
                assert r['block']==i//4 and r['name']==name and r['activity']==expected[name]
            assert r['receipt']==digest(r['activity'])
            assert 0<r['ready_ms']+r['work_ms']<=r['launch_exit_ms']+1e-8
            assert r['samples']>=2 and r['max_gap_ms']>=0
            assert 0<r['ready_rss']<=r['work_peak_rss']<=r['process_peak_rss']<512*2**20
            assert r['growth']==r['work_peak_rss']-r['ready_rss']
            assert 0<=r['end_rss']<=r['work_peak_rss']
            close(r['cpu_s'],r['kernel_s']+r['user_s'])
    groups={name:[r for r in rows if r['name']==name] for name in expected}
    for name,g in groups.items():
        for field,report in d['summary'][name].items():
            values=sorted(row[field] for row in g)
            assert report==dict(low=values[0],median=values[2],high=values[4])
    cpu=[a['cpu_s']-b['cpu_s'] for a,b in zip(groups['cpu'],groups['idle'])]
    memory=[a['growth']-b['growth'] for a,b in zip(groups['resident'],groups['idle'])]
    assert cpu==d['cpu_delta_s'] and memory==d['resident_delta_bytes']
    passed=median(cpu)>=.020 and median(memory)>=16*2**20
    assert d['sensitivity_pass']==passed
    print('EM1 timing aggregates and retained behaviors verified',ticks,ops,median(cpu),median(memory),passed)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
