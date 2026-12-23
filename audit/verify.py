"""Independent recomputation for public development ledgers, not a judge."""
import hashlib
import json
from math import isclose
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bioneuron_bench.tasks import AXES, generate, MECHANISMS


def require(ok, message):
    if not ok:
        raise ValueError(message)


def close(left, right):
    return type(left) in (int, float) and isclose(left, right, abs_tol=1e-12, rel_tol=1e-12)


def verify_cell(cell, trials, feedback):
    counts = [[0, 0], [0, 0]]
    h = hashlib.sha256()
    require(len(cell['rows']) == len(trials), 'row count')
    for i, (r, t) in enumerate(zip(cell['rows'], trials)):
        require(len(r) == 9 and r[:2] == [i, t.phase], 'order')
        require(all(type(r[j]) is int for j in (0, 2, 3, 4, 5)), 'integer')
        require(r[2] in (0, 1) and r[3] == t.target, 'class')
        learn = t.feedback and feedback
        require(r[4:6] == [int(t.score), int(learn)], 'feedback')
        require(type(r[6]) is type(r[7]) is int and 0 <= r[6] <= r[7], 'clock')
        require((type(r[8]) is int and r[8] >= 0) if learn else r[8] is None, 'update')
        if t.score:
            counts[t.target][r[2]] += 1
        h.update(t.x.astype('<f8').tobytes())
        h.update(f'/{t.target}/{t.phase}/{int(t.feedback)}/{int(t.score)}'.encode())
    require(h.hexdigest() == cell['stream_hash'], 'input receipt')
    require(counts == cell['matrix'] and min(map(sum, counts)) > 0, 'matrix')
    ba = sum(row[i]/sum(row) for i, row in enumerate(counts))/2
    acc = sum(row[i] for i, row in enumerate(counts))/sum(map(sum, counts))
    q = max(0., 2*ba-1)
    for key, expected in [('accuracy', acc), ('balanced_accuracy', ba), ('chance', .5), ('quality', q)]:
        require(close(cell[key], expected), key)
    require(cell['verified_cost'] is False, 'unverified cost')
    return q


def verify(obj):
    require(obj['official'] is False and obj['status'] == 'public draft', 'draft only')
    require(obj['scores'] == dict.fromkeys(('cognitive', 'scalability', 'biological', 'efficiency')), 'scores')
    cfg = obj['config']
    n, axes, levels = cfg['seeds'], cfg['axes'], cfg['levels']
    require(type(n) is int and 5 <= n <= 100 and type(cfg['feedback']) is bool, 'plan')
    require(axes and len(axes) == len(set(axes)) and set(axes) <= set(AXES), 'axes')
    require(levels and len(levels) == len(set(levels)), 'levels')
    require(all(type(t) is int and 1 <= t <= 7 for t in levels), 'level')
    schedule = [(a, t, i, d) for a in axes for t in levels for i in range(n)
                for d in ((16, 64, 256) if a == 'scalability' else (16,))]
    require(len(schedule) == len(obj['results']), 'incomplete')
    contributions = [[] for _ in range(n)]
    seeds = []
    for plan, cell in zip(schedule, obj['results']):
        axis, t, i, d = plan
        require(plan == tuple(cell[k] for k in ('axis', 'level', 'index', 'width')), 'schedule')
        ds, ms = [int(np.random.SeedSequence(v).generate_state(1)[0])
                  for v in ([153, AXES.index(axis), t, i], [917, i])]
        require([ds, ms] == [cell['data_seed'], cell['model_seed']], 'seeds')
        seeds.append([ds, ms])
        if axis in MECHANISMS:
            require(cell['status'] == 'unsupported' and 'quality' not in cell, 'unsupported')
            continue
        require(cell['status'] == 'tested', 'failed or missing entry')
        q = verify_cell(cell, generate(axis, t, ds, d), cfg['feedback'])
        if axis in AXES[:19]:
            contributions[i].append(q)
    require(hashlib.sha256(json.dumps(seeds).encode()).hexdigest() == obj['seed_commitment'], 'seed receipt')
    index = obj['partial_predictive_index']
    if contributions[0]:
        points = np.array([1000*sum(v)/len(v) for v in contributions])
        ix = np.random.default_rng(271828).integers(n, size=(10000, n))
        bounds = np.percentile(points[ix].mean(1), (2.5, 97.5))
        for k, value in zip(('mean', 'low', 'high'), (points.mean(), *bounds)):
            require(close(index[k], value), 'partial index')
    else:
        require(index is None, 'unexpected index')
    return len(schedule)


if __name__ == '__main__':
    print('verified development cells', verify(json.loads(Path(sys.argv[1]).read_bytes())))
