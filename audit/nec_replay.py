"""Independent counterfactual anchor check, without adapter imports."""
from itertools import product
import json
from pathlib import Path
import sys
from bioneuron_bench.nec_world import schedule
from audit.nec_bns import digest, check_ci


def check(path):
    assert __debug__
    data = json.loads(path.read_bytes())
    assert len(data['worlds'])==20
    tally = {x+y:[] for x,y in product('IER','SBP')}
    for i,w in enumerate(data['worlds'],180):
        events = schedule(i)
        assert w['schedule_sha256']==digest([vars(e) for e in events])
        labels = {e.args[0]:e.target for e in events if e.task=='foundation'}
        damage, = [e.args for e in events if e.kind=='fault']
        assert list(damage)==w['damaged']
        stored = [2*labels[x]-1 for x in damage]
        assert set(w['arms'])==set(tally)
        assert len({r['before_sha256'] for r in w['arms'].values()})==1
        for mode,record in w['arms'].items():
            trace = {'I':stored,'E':[0]*8,'R':[stored[-1]]+stored[:-1]}[mode[0]]
            gain = {'S':0,'B':.25,'P':1}[mode[1]]
            assert record['trace']==trace and record['final_weights']==[gain*t for t in trace]
            assert record['fault_operations']==24 and record['rest_operations']==4096
            assert record['live']==record['ticks']-65
            for phase,r in record['probes'].items():
                v = [0]*8 if phase=='pre' else record['final_weights']
                pred = [int(a>0) if a else None for a in v]
                all_pred = [pred[damage.index(k)] if k in damage else labels[k] for k in range(32)]
                assert all_pred==r['all_predictions'] and pred==r['affected_predictions']
                assert [(.5+.5*abs(t)) if t else 0. for t in v]==r['affected_confidence']
                hits = sum(p==labels[k] for p,k in zip(pred,damage))
                assert hits==r['affected']['correct'] and pred.count(None)==r['affected']['abstain']
                if phase=='post':
                    tally[mode].append(hits/8)
    for phase in ('post','final'):
        for name,r in data['contrasts'][phase].items():
            if name=='interaction':
                values = [a-b-c+d for a,b,c,d in zip(*(tally[k] for k in ('IB','IS','EB','ES')))]
            else:
                x,y = name.split('-')
                values = [a-b for a,b in zip(tally[x],tally[y])]
            check_ci(r,values)
    print('affected hits out of 160 at both checkpoints', {k:int(sum(v)*8) for k,v in tally.items()})


if __name__=='__main__':
    check(Path(sys.argv[1]))
