"""Separate MD1 companion to audit.nec_bns. Replay from retained D2 log only."""
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from .nec_bns import ARMS, check_ci, close, schedule


def main(source, result):
    assert __debug__
    path = source/'trace.jsonl.gz'
    doc = json.loads((result/'summary.json').read_bytes())
    assert doc['official'] is False and doc['eligible'] is False
    assert doc['bns'] is doc['candidate'] is None and doc['blockers']
    assert doc['declaration']['source_type']=='last_supervised_sign'
    size = doc['inventory']
    assert size['total_bytes'] is None and size['known_bytes']==4096
    assert size['primary']==size['auxiliary']==2048
    trace = doc['trace']
    assert trace['compressed_bytes']==path.stat().st_size and trace['ticks']==257380
    assert trace['sha256']==sha256(path.read_bytes()).hexdigest()
    with (result/'worlds.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==len(trace['rows'])==140
    terms = {}
    with gzip.open(path,'rb') as stream:
        for i in range(160,180):
            ev = [x for x in schedule(i) if x.kind!='boundary']
            damaged, = [set(x.args) for x in ev if x.kind=='fault']
            assert len(damaged)==8
            for j,a in enumerate(ARMS):
                n = 7*(i-160)+j
                data = trace['rows'][n]
                assert data['world']==i and data['arm']==a
                records = [json.loads(next(stream)) for _ in range(data['ticks'])]
                assert all(r['world']==i and r['arm']==a for r in records)
                rest = [r for r in records if r['kind']=='rest']
                assert data['replay_ticks']==len(rest)==(64 if a in 'BDS' else 0)
                assert data['operations']==sum(r['ops'] for r in records)
                assert data['rest_ops']==64*len(rest)
                close(data['wall_ms'],sum(r['latency_ms'] for r in records))
                close(data['rest_ms'],sum(r['latency_ms'] for r in rest))
                live = [r for r in records if r['kind']!='rest']
                pairs = [(e,r) for e,r in zip(ev,live,strict=True)
                         if e.task=='anchor' and e.stage>=4]
                assert len(pairs)==96
                for t,phase in enumerate(['pre','post','end']):
                    for col,s in [('affected',8),('spared',24)]:
                        label = phase+'_'+col
                        hits = [r['prediction']==e.target for e,r in pairs[t*32:t*32+32]
                                if (e.args[0] in damaged)==(s==8)]
                        assert len(hits)==s and sum(hits)==data[label]
                        terms.setdefault((a,label),[]).append(sum(hits)/s)
                for k,v in data.items():
                    if k!='arm':
                        close(v,float(rows[n][k]))
                assert rows[n]['arm']==a
        assert not stream.read(1)
    for a in ARMS:
        for key,value in doc['arms'][a].items():
            close(value,sum(r[key] for r in trace['rows'] if r['arm']==a))
    for contrast in ('B-S','B-A','D-C','S-A'):
        a,b = contrast.split('-')
        group = doc['contrasts'][contrast]
        assert len(group)==6
        for k,report in group.items():
            check_ci(report,np.subtract(terms[a,k],terms[b,k]))
    print('MD1 verified 140 trajectories, 13,440 probes and 24 paired intervals')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
