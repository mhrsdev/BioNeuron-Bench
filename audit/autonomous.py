"""Replay the AS1 panel using cellwise enumeration and explicit observed blocks."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'docs/extreme-demo/autonomous.json'


def complete(prefix=()):
    i=len(prefix)
    if i==16:
        yield prefix
        return
    for value in range(4):
        if value not in prefix[i//4*4:] and value not in prefix[i%4::4]:
            yield from complete(prefix+(value,))


def mode(counts):
    return max(range(4),key=lambda k:counts[k])


def forecast(blocks,tables):
    ordered,unordered,first,bag=({} for _ in range(4))
    surviving=tables
    seen=set()
    for i,(groups,response) in enumerate(blocks):
        a=groups[0][0]
        b=groups[-1][0]
        pos=a*4+b
        label_counts=Counter(s[pos] for s in surviving)
        entries=[d.setdefault(key,Counter()) for d,key in
                 ((ordered,(a,b)),(unordered,(min(a,b),max(a,b))),(first,a),(bag,0))]
        guesses=[mode(label_counts),*map(mode,entries),i%4]
        filler=[]
        for group in groups:
            assert sorted(group)==list(range(4))
            filler.extend(min(set(range(4))-set(group[:k])) for k in (1,2,3))
            filler.append(0)
        # Last member of the final permutation triggers a response forecast.
        yield guesses,filler[:-1],len(surviving),(a,b) not in seen
        seen.add((a,b))
        for e in entries:
            e[response]+=1
        surviving=[s for s in surviving if s[pos]==response]


def digest(seq):
    return sha256(bytes(seq)).hexdigest()


def generate(level,world,rule):
    seed=1054000+100*world+level
    rng,foil=Random(seed+100000),Random(seed+200000)
    blocks=[]
    for _ in range(256):
        groups=[rng.sample(range(4),4) for _ in range(level+1)]
        y=rule[4*groups[0][0]+groups[-1][0]] if rule is not None else foil.randrange(4)
        blocks.append((groups,y))
    return blocks


def verify_arm(row,tape,prefix,guesses,novel,truth,counts,seed,d,w,track):
    assert row['official'] is row['eligible'] is False
    assert row['requested']==row['n']==256 and row['energy_j'] is row['model_bytes'] is None
    assert row['status']=='tested' and row['candidates']==counts
    assert (row['seed'],row['level'],row['world'],row['condition'],row['groups'])==(seed,d,w,track,d+1)
    assert row['calls']==len(tape) and row['transitions']==len(tape)-1
    assert row['tape']==digest(tape) and row['predictions']==digest(guesses) and row['prefix']==digest(prefix)
    width=4*(d+1)+1
    critical=guesses[width-2::width]
    pairs=Counter(zip(truth,critical,strict=True))
    assert row['confusion']==[[pairs[i,j] for j in range(4)] for i in range(4)]
    hits=[a==b for a,b in zip(truth,critical)]
    successes=sum(hits)
    assert row['correct']==successes and row['first16']==sum(hits[:16]) and row['later']==sum(hits[16:])
    assert row['novel']==sum(novel) and row['repeated']==256-sum(novel)
    assert row['novel_hits']==sum(i and j for i,j in zip(hits,novel))
    assert row['repeated_hits']==successes-row['novel_hits']
    n=sum(u==v for u,v in zip(tape[1:],guesses))
    assert row['transition_hits']==n and row['filler_hits']==n-successes
    return successes


def bounds(counts):
    totals=sorted(sum(v) for v in product(counts,repeat=5))
    return [sum(counts)/1280,totals[78]/1280,totals[3046]/1280]


def audit():
    assert __debug__
    data=json.loads(FILE.read_bytes())
    assert data['version']=='AS1' and data['score'] is None and data['official'] is data['eligible'] is False
    tables=list(complete())
    assert len(tables)==len(set(tables))==data['squares']==576
    assert len(data['cells'])==60 and len(data['levels'])==12
    metrics=defaultdict(list)
    arms=('consistent','ordered','sorted','first','bag','cycle')
    calls=0
    for i,cell in enumerate(data['cells']):
        world=i%5
        level=i//5+1
        assert (cell['level'],cell['world'])==(level,world)
        seed=1054000+world*100+level
        rule=Random(seed).choice(tables)
        unordered=defaultdict(Counter)
        for a,b in product(range(4),repeat=2):
            unordered[min(a,b),max(a,b)][rule[a*4+b]]+=1
        assert cell['best_unordered']==sum(max(row.values()) for row in unordered.values())/16
        for track in ('fixed','fresh'):
            blocks=generate(level,world,rule if track=='fixed' else None)
            forecasts=[[] for _ in arms]
            sizes,novel,truth,prefix,tape=[],[],[],[],[]
            for ((groups,y),(responses,filler,k,is_first)) in zip(blocks,forecast(blocks,tables),strict=True):
                raw=[v for permutation in groups for v in permutation]
                prefix.extend(raw)
                tape.extend(raw+[y])
                truth.append(y)
                novel.append(is_first)
                sizes.append(k)
                for answers,r in zip(forecasts,responses):
                    answers.extend(filler+[r,0])
                if track=='fixed':
                    assert k>0 and (k!=1 or responses[0]==y)
            assert set(cell['arms'][track])==set(arms)
            for j,arm in enumerate(arms):
                n=verify_arm(cell['arms'][track][arm],tape,prefix,forecasts[j],novel,truth,
                             sizes if j==0 else None,seed,level,world,track)
                metrics[level,track,arm].append(n)
                calls+=len(tape)
    for level,s in enumerate(data['levels'],1):
        assert s['level']==level
        for arm in arms:
            a,b=metrics[level,'fixed',arm],metrics[level,'fresh',arm]
            assert s['arms'][arm]==dict(fixed=bounds(a),fresh=bounds(b),difference=bounds([x-y for x,y in zip(a,b)]))
        for t in ('fixed','fresh'):
            delta=[a-b for a,b in zip(metrics[level,t,'ordered'],metrics[level,t,'sorted'])]
            assert s['ordered_minus_sorted'][t]==bounds(delta)
    print(calls,'calls')
    for arm in arms:
        print(arm,*(sum(sum(metrics[l,t,arm]) for l in range(1,13)) for t in ('fixed','fresh')))


if __name__=='__main__':
    audit()
