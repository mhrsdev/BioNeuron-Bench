"""Independent CL2 check via hidden table completion and the last write to each slot."""
from hashlib import sha256
from pathlib import Path
import json
import struct
import numpy as np


def design(size, world):
    keys, codes, laws, now, end = [np.random.default_rng([861031, size, world, i]) for i in range(1,6)]
    seen, last, tasks = set(), {}, []
    for j in range(size):
        while (tag := int(keys.integers(1, 2**30))) in seen:
            pass
        seen.add(tag)
        last[tag%32] = j
        rows,cols = [[0]+(codes.permutation(7)+1).tolist() for _ in range(2)]
        h = int(laws.integers(4))
        order = now.permutation(15).tolist()
        near = now.permutation(3).tolist()
        tasks.append((tag, rows, cols, h, order, near))
    delay = [(j,end.permutation(3).tolist()) for j in end.permutation(size)]
    return tasks, last, delay


def oracle(design, info, change):
    tasks, last, delay = design
    anchors = [(i,0) for i in range(8)] + [(0,i) for i in range(1,8)]
    queued = []
    for j,(key,R,C,h,order,near) in enumerate(tasks):
        edit,other,demo,check = [i for i,a in enumerate(R) if a%2]
        col,first,c1,c2 = [i for i,b in enumerate(C) if b%2]
        if not info:
            col = next(i for i,b in enumerate(C) if i and not b%2)
        def event(stage,row,column):
            a,b = R[row], C[column]
            revised = change and row == edit and stage not in (0,1,2)
            updated = R[check] if revised else a
            def law(r):
                return tuple((r+b+2*k*(r*b%2)) % 8 for k in range(4))
            old = law(a)
            new = law(updated)
            if row and column:
                assert len(set(new)) == (1 if stage==1 and not info else 4)
            return (stage,key,row,column,old,new,h,last[key%32]==j)
        for k in order:
            yield event(0,*anchors[k])
        yield event(1,demo,col)
        yield event(2,check,first)
        yield event(3,edit,0)
        coords = [(edit,0),(edit,c1),(other,c1)]
        for k in near:
            yield event(4+k,*coords[k])
        queued.append((event(7,edit,0),event(8,edit,c2),event(9,other,c2)))
    for j,order in delay:
        for k in order:
            yield queued[j][k]


def reconstruct(n, tasks, condition, observations):
    info, change = condition.startswith('info'), condition.endswith('change')
    tape = list(oracle(tasks, info, change))
    wire = b''.join(struct.pack('<IBBB', key,r,c,new[h] if phase in (0,1,3) else 255)
                    for phase,key,r,c,old,new,h,stored in tape)
    for policy in ('select','ignore','fixed','bounded','exact'):
        stale = forgotten = 0
        good, cover = [0]*10, [0]*10
        replies, starts = bytearray(), bytearray()
        eligible = set()
        for stage,key,r,c,old,new,h,stored in tape:
            truth = old[h] if stage == 3 else new[h]
            if stage == 0 or (stage >= 7 and policy == 'bounded' and not stored):
                guess = 255
            elif stage in (3,4,7):
                guess = old[h] if policy == 'ignore' else truth
            elif policy == 'exact':
                guess = 255
            elif policy == 'fixed':
                guess = new[0]
            elif stage == 1:
                guess = 255 if info else truth
            elif not info:
                guess = 255
            else:
                guess = old[h] if policy == 'ignore' else truth
            replies.append(guess)
            if stage <= 3:
                starts.append(guess)
            good[stage] += guess == truth
            cover[stage] += guess != 255
            if stage == 4 and guess == truth:
                eligible.add(key)
            if stage == 7 and key in eligible:
                forgotten += guess != truth
            if stage == 8:
                stale += guess == old[h]
        payload = {'bounded':640, 'exact':112*n}.get(policy, 20*n)
        assert observations[policy] == dict(
            status='tested', visible=sha256(wire).hexdigest(), replies=sha256(replies).hexdigest(),
            pre=sha256(starts).hexdigest(), correct=good, answered=cover,
            stale=stale if change else None, lost=forgotten, eligible_near=len(eligible),
            peak_payload=payload, calls=24*n, updates=17*n)


if __name__ == '__main__':
    assert __debug__
    path = Path(__file__).resolve().parents[1]/'docs/extreme-demo/continual-induction.json'
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == 'fa0aff130d4b14098a227bc3bbcbf1e77b2a98c448f314855a0ca791e20a1cf3'
    data = json.loads(raw)
    assert data['eligible'] is data['official'] is False and data['score'] is None
    for n,panel in zip((10,100,1000),data['panels'],strict=True):
        assert panel['tasks']==n and panel['primary']==panel['secondary']==[1]*3
        assert len(panel['worlds'])==20
        for w, conditions in enumerate(panel['worlds']):
            tasks = design(n, w)
            assert sorted(conditions)==['decoy_change','decoy_sham','info_change','info_sham']
            for cond, replies in conditions.items():
                reconstruct(n, tasks, cond, replies)
        draw = np.random.default_rng([861032,n]).integers(20,size=(5000,20))
        for cond, line in panel['stats'].items():
            for method, obj in line.items():
                source = [w[cond][method] for w in panel['worlds']]
                success = np.array([x['correct'] for x in source])
                coverage = np.array([x['answered'] for x in source])
                far = success[:,8]/n
                np.testing.assert_allclose(obj['far'],[far.mean(),*np.quantile(
                    far[draw].mean(axis=1),[.025,.975])],rtol=0,atol=1e-14)
                for i,(h,a) in enumerate(zip(success.sum(0),coverage.sum(0))):
                    size = 20*n*(15 if i==0 else 1)
                    assert obj['rates'][i] == [h/size,a/size,h/a if a else None]
        print(n,n*24*20*20,panel['stats']['info_change']['bounded']['far'])
