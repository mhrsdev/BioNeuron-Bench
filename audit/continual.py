"""Regenerate schedules and infer each CL1 policy's responses algebraically."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import numpy as np


def schedule(n, w):
    keys, tables, choices, order, late = (np.random.default_rng([851031, n, w, j])
                                         for j in range(1, 6))
    used, maps, records = set(), set(), []
    latest = {}
    for _ in range(n):
        while (tag := int(keys.integers(1, 1 << 30))) in used:
            pass
        while (v := tuple(tables.integers(8, size=15).tolist())) in maps:
            pass
        used.add(tag)
        maps.add(v)
        latest[tag % 32] = tag
        a, b = [int(i)+1 for i in choices.permutation(7)[:2]]
        col = [int(i)+1 for i in choices.permutation(7)[:3]]
        delta = int(choices.integers(1, 8))
        anchors = [(i, 0) for i in range(8)] + [(0, i) for i in range(1, 8)]
        first = [('train', *anchors[j]) for j in order.permutation(15)]
        for k, prefix in enumerate(('pre', 'near', 'far')):
            look = [(prefix+'_edit', a, col[k]), (prefix+'_other', b, col[k])]
            if k:
                look.insert(0, (prefix+'_direct', a, 0))
            if k < 2:
                first.extend(look[j] for j in order.permutation(len(look)))
                if not k:
                    first.append(('revision', a, 0))
        records.append((tag, v, a, delta, first, look))
    def expand(record, events):
        tag, v, a, delta, _, _ = record
        for s, r, c in events:
            old = (v[r] + (v[c+7] if c else 0)) % 8
            yield s, (tag, r, c), old, delta if r == a else 0, latest[tag % 32] == tag
    for record in records:
        yield from expand(record, record[4])
    for j in late.permutation(n):
        yield from expand(records[j], [records[j][5][i] for i in late.permutation(3)])


def check(n, w, both):
    tape = list(schedule(n, w))
    assert len(tape) == n*24
    pos = {key: t for t, (s, (key, _, _), *_) in enumerate(tape) if s == 'revision'}
    gaps = [t-pos[key]-1 for t, (s, (key, _, _), *_) in enumerate(tape) if s == 'far_direct']
    wire = sha256(b''.join(struct.pack('<IBB', *x) for _, x, *_ in tape)).hexdigest()
    for cond in ('change', 'sham'):
        change = cond == 'change'
        labels = bytes(old if s == 'train' else (old + d*change) % 8 if s == 'revision' else 255
                       for s, _, old, d, _ in tape)
        for policy, size in zip(('blind', 'exact', 'family', 'frozen', 'bounded'),
                                [0, n*105, n*19, n*19, 32*19]):
            hits, kept = {}, set()
            forgotten = 0
            predictions, unseen = bytearray(), bytearray()
            stale = dict(near_edit=0, far_edit=0)
            for s, (key, row, col), old, d, remains in tape:
                target = (old + d*change*s.startswith(('near', 'far'))) % 8
                p = target
                if (policy == 'blind' or s == 'train' or (policy == 'exact' and row and col)
                        or (policy == 'bounded' and s.startswith('far') and not remains)):
                    p = 0
                elif policy == 'frozen':
                    p = old
                predictions.append(p)
                if row and col:
                    unseen.append(p)
                hits[s] = hits.get(s, 0) + (p == target)
                if s in stale:
                    stale[s] += p == old
                if s == 'near_direct' and p == target:
                    kept.add(key)
                if s == 'far_direct' and key in kept:
                    forgotten += p != target
            assert both[cond][policy] == dict(
                status='tested', calls=24*n, updates=16*n, inputs=wire, teacher=sha256(labels).hexdigest(),
                replies=sha256(predictions).hexdigest(), unseen=sha256(unseen).hexdigest(),
                peak_payload=size, hits=hits, old_intrusions=stale if change else None,
                eligible_near=len(kept), forgotten=forgotten,
                loss_rate=forgotten/len(kept) if kept else None, lag=[min(gaps), sum(gaps), max(gaps)])


if __name__ == '__main__':
    assert __debug__
    path = Path(__file__).resolve().parents[1]/'docs/extreme-demo/continual-edit.json'
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == '84abce6ed53862e742db4fcc69bd41248bca27c141299c6ae4c3438f1f41fa0a'
    data = json.loads(raw)
    assert data['eligible'] is data['official'] is False and data['score'] is None
    for n, panel in zip((10, 100, 1000), data['panels'], strict=True):
        assert panel['tasks'] == n and panel['primary'] == [1]*3 and len(panel['worlds']) == 20
        for w, both in enumerate(panel['worlds']):
            check(n, w, both)
        idx = np.random.default_rng([851032, n]).integers(20, size=(5000, 20))
        for cond, arms in panel['accuracy'].items():
            for arm, stages in arms.items():
                for stage, ci in stages.items():
                    counts = np.array([r[cond][arm]['hits'][stage] for r in panel['worlds']])
                    d = n*(15 if stage == 'train' else 1)
                    rates = counts/d
                    np.testing.assert_allclose(ci, [rates.mean(), *np.quantile(
                        rates[idx].mean(1), [.025, .975])], atol=1e-14, rtol=0)
        print(n, n*24*20*10, panel['accuracy']['change']['bounded']['far_edit'])
