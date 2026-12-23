"""Recompute public KAR point estimates and resampling from trial counts."""
from pathlib import Path
import sys
import json
import re
import numpy as np

MODES = ('frozen','shuffled','one','small','large','external')
LIMITS = (100,1000,10000,100000,1000000)


def require(value):
    if not value:
        raise ValueError('KAR evidence mismatch')


def review(folder):
    totals = {}
    hashes = {}
    for line in (folder/'runs.jsonl').read_bytes().splitlines():
        row = json.loads(line)
        n, seed, mode = row['n'], row['seed'], row['mode']
        key = (mode,seed,n)
        require(key not in totals and n in LIMITS and seed in range(4801,4806) and mode in MODES)
        stage = LIMITS.index(n)+1
        new = n - (0 if stage==1 else LIMITS[stage-2])
        p, r = n+20*stage, n+10*stage
        require([row[x] for x in ('model_seed','new','presentations','unique','revisions')] ==
                [seed+4300,new,p,r,p-r])
        require(row['hardware_ops'] is row['energy_J'] is None)
        require(row['state_bytes'] > 0 and row['restart_s'] > 0)
        require(row['writes']==(0 if mode=='frozen' else p))

        def metric(entry, size, field):
            correct = entry['correct']
            require(type(correct) is int and 0 <= correct <= size == entry['n'])
            require(entry['accuracy']==correct/size)
            for name in ('target_sha','prediction_sha'):
                require(re.fullmatch('[a-f0-9]{64}',entry[name]))
            require(hashes.setdefault((seed,n,field),entry['target_sha']) == entry['target_sha'])
            return correct/size

        b = metric(row['cold'],new,'cold')
        z = metric(row['new_after'],new,'new_after')
        for field, size in [('initial',10), ('prequential',new), ('before_all',n), ('prior_h',10)]:
            metric(row[field],size,field)
        raw = {k:metric(row['probes'][k], n if k in 'ABJ' else 10, k) for k in 'ABGHIJ'}
        require(set(row['reasoning'])=={'2','3','4'})
        for k in 'CDEF':
            raw[k] = sum(metric(v[k],64,k+d) for d,v in row['reasoning'].items())/3
        require(raw==row['accuracy'])
        q = {k:max(0,2*v-1) for k,v in raw.items()}
        terms = [150*min(1,max(0,(z-b)/max(1-b,1/n))),
                 75*(q['A']+q['B']),50*sum(q[k] for k in 'HIJ'),
                 50*sum(q[k] for k in 'CDE'),100*q['F'],100*q['G'],
                 100*max(0,2*z-1)*r/p,100*q['J']]
        np.testing.assert_allclose(terms,row['components'], rtol=1e-12,atol=1e-12)
        np.testing.assert_allclose([sum(terms),n*q['J']],[row['total'],row['recoverable']],rtol=1e-12)
        totals[key] = sum(terms)
    summary = json.loads((folder/'summary.json').read_bytes())
    require(summary['complete'] and summary['official'] is False and len(totals) == 150)
    ix = np.random.default_rng(271828).integers(5, size=(10000,5))
    for mode in MODES:
        means = np.array([sum(totals[mode,s,n] for n in LIMITS)/5 for s in range(4801,4806)])
        ref = summary['results'][mode]
        np.testing.assert_allclose(means,ref['seeds'],rtol=1e-12)
        np.testing.assert_allclose(
            [np.mean(means), np.std(means,ddof=1), *np.percentile(means[ix].mean(1), [2.5,97.5])],
            [ref[k] for k in ('mean','sd','low','high')],rtol=1e-12,atol=1e-12)
        print(mode, means.mean())


if __name__ == '__main__':
    review(Path(sys.argv[1]))
