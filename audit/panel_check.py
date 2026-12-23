"""Review complete public reports without dispatching adapters or using board counters."""
from collections import Counter
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit.verify import verify, require
from bioneuron_bench.baselines import REGISTRY


def retained(folder, n):
    obj = json.loads((folder/f'tasks-{n}.json').read_bytes())
    require(n == obj['tasks'] and len(obj['runs']) == 5, 'scope')
    averages = []
    for i, rec in enumerate(obj['runs']):
        d, m = [int(np.random.SeedSequence(v).generate_state(1)[0])
                for v in ([153, 2, 1, i], [917, i])]
        require((d, m) == (rec['data_seed'], rec['model_seed']), 'schedule')
        codes = np.random.default_rng(d).permutation(1024)[:n]
        rows = rec['observations']
        require([r['code'] for r in rows] == list(codes), 'codes')
        scores = []
        for row in rows:
            for key in ('online','train_labels','before','after','labels'):
                require(len(row[key]) == 8 and set(row[key]) <= {0, 1}, 'binary')
            require(sum(row['labels']) == sum(row['train_labels']) == 4, 'balance')
            start, end = [sum(y == p for y, p in zip(row['labels'], row[k]))/8
                          for k in ('before', 'after')]
            loss = (start - end)*100
            require([start, end, loss] == [row['initial'], row['final'], row['loss_pp']], 'hits')
            scores.append([start, end, loss])
        means = np.mean(scores[:-1], axis=0)
        np.testing.assert_allclose(means, [rec[k] for k in ('mean_initial','mean_final','mean_loss_pp')])
        require(scores[-1][1] == rec['newest'], 'newest')
        averages.append([*means, rec['newest']])
    idx = np.random.default_rng(271828).integers(5, size=(10000, 5))
    for k, name in enumerate(('mean_initial','mean_final','mean_loss_pp','newest')):
        values = np.array(averages)[:, k]
        expected = [values.mean(), *np.percentile(values[idx].mean(1), [2.5, 97.5])]
        np.testing.assert_allclose(expected, [obj['summary'][name][v] for v in ('mean','low','high')])
    print('task count, mean initial, final, loss pp, newest', n, np.mean(averages, axis=0))


def panel(folder):
    seen = set()
    with (folder/'paired.csv').open(newline='', encoding='utf8') as handle:
        records = list(csv.DictReader(handle))
    require(len(records) == 7 * 910, 'count')
    totals = Counter()
    signatures = {}
    for model in REGISTRY:
        obj = json.loads((folder/model/'report.json').read_bytes())
        require(verify(obj) == 910, 'incomplete schedule')
        rows = [r for r in records if r['model'] == model]
        require(len(rows) == 910 and obj['config']['name'] == model, 'adapter')
        scores, clipped = [], []
        for r, cell in zip(rows, obj['results']):
            k = tuple(r[x] for x in ('axis','level','index','width'))
            require((model, k) not in seen, 'duplicate')
            seen.add((model, k))
            require(k == tuple(str(cell[x]) for x in ('axis','level','index','width')), 'schedule')
            require(r['status'] == cell['status'], 'status')
            totals[r['status']] += 1
            if r['status'] == 'unsupported':
                require(not any(r[x] for x in ('accuracy','balanced_accuracy','normalized','predictions_sha256')), 'unsupported')
                continue
            require(signatures.setdefault(k, cell['stream_hash']) == cell['stream_hash'], 'pairing')
            digest = hashlib.sha256(bytes(row[2] for row in cell['rows'])).hexdigest()
            require(r['predictions_sha256'] == digest, 'predictions')
            ba = float(r['balanced_accuracy'])
            require(float(r['accuracy']) == cell['accuracy'] and ba == cell['balanced_accuracy'], 'accuracy')
            require(abs(max(0.,2*ba-1)-float(r['normalized'])) < 1e-12, 'clipping')
            if r['axis'] not in ('efficiency','scalability'):
                scores.append(ba)
                clipped.append(max(0.,2*ba-1))
        require(len(scores) == 665, 'predictive scope')
        print('model, BA, unfloored excess, clipped index, below chance', model,
              np.mean(scores), 1000*(2*np.mean(scores)-1), 1000*np.mean(clipped),
              sum(x < .5 for x in scores))
    print(totals)


if __name__ == '__main__':
    for count in (10, 100, 1000):
        retained(Path(sys.argv[1]), count)
    panel(Path(sys.argv[2]))
