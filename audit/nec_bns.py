"""Check public D2 trace, counters, evidence and signed arithmetic independently.

Only the original public event generator is shared with the measurement.
No adapter, D2 implementation, or aggregate scoring helpers are used.
"""
import csv
import gzip
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
import sys

import numpy as np
from bioneuron_bench.nec_world import LIMITS, schedule

ARMS = 'ABCDSZR'


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def close(x,y):
    assert math.isclose(x,y,abs_tol=1e-12,rel_tol=1e-12),(x,y)


def check_ci(r, v):
    x = np.array(v)
    idx = np.random.default_rng(271828).integers(20,size=(10000,20))
    lo,hi = np.quantile(x[idx].mean(1),[.025,.975])
    for k,y in zip(('mean','low','high'),(x.mean(),lo,hi)):
        close(r[k],y)


def check_stage(rows, raw):
    tests = [x for x in rows if x['kind']=='test']
    rest = [x for x in rows if x['kind']=='rest']
    anchors = [x['correct'] for x in tests if x['task']=='anchor']
    unknown = [x for x in tests if x['target'] is None]
    assert raw['ticks']==len(rows) and raw['feedback']==sum(r['feedback'] for r in rows)
    assert raw['ops']==sum(r['ops'] for r in rows)
    assert raw['rest_ops']==len(rest)*64==sum(r['ops'] for r in rest)
    assert raw['first']==sum(anchors[:32]) and raw['last']==sum(anchors[-32:])
    for k, task in [('acquired','acquisition'), ('rule','rule')]:
        assert raw[k]==sum(x['correct'] for x in tests if x['task']==task)
    assert raw['state_bytes']==max(x['state_bytes'] for x in rows)<=4096
    assert raw['rss']==max(x['ram_bytes'] for x in rows)<512*2**20
    close(raw['wall_ms'],sum(x['latency_ms'] for x in rows))
    close(raw['rest_ms'],sum(x['latency_ms'] for x in rest))
    close(raw['rest_l1'],sum(x['weight_l1'] for x in rest))
    assert raw['unknown']==len(unknown)>0
    assert raw['detected']==sum(x['prediction'] is None for x in unknown)
    brier=0.
    for r in tests:
        answered = r['prediction'] is not None
        correct = answered and r['prediction']==r['target']
        assert r['answered']==answered and r['correct']==correct
        assert 0<=r['confidence']<=1 and (answered or r['confidence']==0)
        brier += (r['confidence']-int(correct))**2
    close(raw['brier_sum'],brier)
    q = -1.
    for label, key in enumerate(('zero','one')):
        block = [x for x in tests if x['target']==label]
        assert raw[key]==len(block)>0
        hits = sum(x['prediction']==label for x in block)
        assert raw['correct'+str(label)]==hits
        assert raw['reject'+str(label)]==sum(x['prediction'] is None for x in block)
        q += hits/len(block)
    known = len(tests)-len(unknown)
    cov = 1-(raw['reject0']+raw['reject1'])/known
    reject = raw['detected']/len(unknown)
    factor = (3+cov*reject-brier/len(tests))/4
    return min(q,q*factor)


def trajectory(rows,arm,record,world,events):
    j = 0
    labels = []
    cache = {e.args[0]:e.target for e in events if e.task=='foundation'}
    assert set(cache)==set(range(32))
    erased, probes = set(), 0
    active = 0
    for stage in range(1,6):
        within = 0
        assert record['stages'][stage-1]['stage']==stage
        for ev in (x for x in events if x.stage==stage):
            bound = ev.kind=='boundary'
            n = (16 if arm in 'BDS' else 0) if bound else 1
            for _ in range(n):
                r = rows[j]
                assert (r['tick'],r['world'],r['stage'],r['arm'])==(j,world,stage,arm)
                j += 1
                if bound:
                    assert r['kind']=='rest' and r['target'] is None
                else:
                    assert (r['kind'],r['task'],r['target'],r['feedback'])==(
                        ev.kind,ev.task,ev.target,ev.feedback)
                    labels.append([r[k] for k in ('live_index','stage','prediction','confidence','ops','weight_l1')])
                if r['kind']=='fault':
                    erased = set(ev.args)
                    assert len(erased)==8 and erased<=cache.keys()
                if not bound and ev.feedback and ev.op=='read' and ev.task!='foundation':
                    assert ev.args[0] not in cache
                if r['task']=='anchor' and ev.args[0] in erased and arm not in 'ZR':
                    k=ev.args[0]
                    assert cache[k]==r['target']
                    if arm in 'BD' and (stage==5 or r['marker']=='post_rest' or
                                       any(item['kind']=='rest' and item['stage']==4 for item in rows[:j])):
                        assert r['prediction']==cache[k]
                        close(r['confidence'],.625)
                    else:
                        assert r['prediction'] is None
                    probes += 1
                live = r['kind'] not in ('rest','fault')
                assert r['modulation']==(.5 if live and arm in 'CD' and stage>1 and within<24 else 0.)
                assert 0<=r['ops']<=r['budget']==(LIMITS[stage-1] if live else 64)
                active += live
                within += live
                assert r['live_index']==active and 0<=r['latency_ms']<1000
    assert probes==(0 if arm in 'ZR' else 24)
    assert len(rows)==j and digest(labels)==record['live_sha256']
    assert sum(r['latency_ms'] for r in rows)<30000
    return [check_stage([x for x in rows if x['stage']==raw['stage']],raw)
            for raw in record['stages']]


def main(root, oracle=trajectory):
    assert __debug__
    panel = json.loads((root/'panel.json').read_bytes())
    output = json.loads((root/'summary.json').read_bytes())
    assert len(panel['worlds'])==20 and panel['scope']=='development'
    assert output['panel_sha256']==digest(panel)
    assert not output['eligible'] and not output['official']
    assert all(output[key] is None for key in ('candidate','uncapped','cap','domains','categories','bns'))
    path = root/'trace.jsonl.gz'
    assert output['trace_sha256']==panel['trace_sha256']==sha256(path.read_bytes()).hexdigest()
    cube = np.empty((20,7,5))
    ticks = 0
    with gzip.open(path,'rb') as stream:
        groups = groupby(map(json.loads,stream),lambda x:(x['world'],x['arm']))
        for i,w in enumerate(panel['worlds']):
            world = 160+i
            events = schedule(world)
            assert w['world']==world and w['schedule']==digest([vars(e) for e in events])
            assert ''.join(r['arm'] for r in w['arms'])==ARMS
            assert w['arms'][0]['live_sha256']==w['arms'][4]['live_sha256']
            for j,record in enumerate(w['arms']):
                key,items = next(groups)
                assert key==(world,ARMS[j])
                rows = list(items)
                ticks += len(rows)
                cube[i,j] = oracle(rows, ARMS[j],record,world,events)
        assert next(groups,None) is None
    assert (cube[:,5]==0).all() and (cube[:,6]==-1).all()
    assert np.array_equal(cube[:,0],cube[:,4])
    nec = output['nec']
    scores = cube.mean(2).T
    a,b,c,d,s,_,_ = scores
    for k,x in [('B-A',b-a),('B-S',b-s),('S-A',s-a),('C-A',c-a),('D-C-B+A',d-c-b+a)]:
        check_ci(nec['contrasts'][k],x)
    for i,arm in enumerate(ARMS):
        check_ci(nec['arms'][arm]['signed'],scores[i])
        for j,stage in enumerate(nec['arms'][arm]['stages']):
            check_ci(stage['signed_interval'],cube[:,i,j])
    for i,g in enumerate(nec['groups']):
        close(g,a[i::5].mean())
    with (root/'stages.csv').open(newline='') as source:
        rows = list(csv.DictReader(source))
        assert len(rows)==35
        for r in rows:
            close(float(r['signed']),cube[:,ARMS.index(r['arm']),int(r['stage'])-1].mean())
    print('D2 checked',ticks,'rows, 700 stages, 160 erased addresses per arm')
    print('mean signed A, B, C, D, S, Z, R',scores.mean(1))


if __name__=='__main__':
    main(Path(sys.argv[1]))
