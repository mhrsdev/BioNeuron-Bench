"""Public paired development challenges. All methods receive observation tuples only."""
from collections import Counter, defaultdict
import csv
from html import escape
from itertools import product
from statistics import fmean

import numpy as np

from .bns13 import must, digest, canonical
from .engine import interval
from .nec_world import schedule
from .nec_release import regular, safe_path


FAMILIES = ("composition","confound","spectrum","projection","dictionary","short","long","relation")
ARMS = ("full","target_only","no_feedback","shuffled","clock")
SEEDS = range(20)


def relation(rng):
    """Eight variants per group. Toggling any field reverses uniqueness."""
    a = np.array([1,0,3,2,4])
    used = set()
    for _ in range(2000):
        p,q,r = [rng.permutation(5) for _ in range(3)]
        b = q[a[np.argsort(q)]]
        group = []
        for i,j,k in product(range(2),repeat=3):
            first = a[p] if i else p
            second = q[a] if j else q
            third = r[b] if k else r
            count = np.count_nonzero(third[second[first]] == np.arange(5))
            fields = tuple(map(int,np.concatenate([first,second,third])))
            group.append((fields,int(count!=1)))
        if len({y for _,y in group})==2 and not any(x in used for x,_ in group):
            used.update(x for x,_ in group)
            yield group
            if len(used)==256:
                return
    raise ValueError("incomplete permutation panel")


def generate(seed,name,level):
    """Yield (phase, observation, expected). None denotes unlabelled context."""
    rng = np.random.default_rng([1100,seed,FAMILIES.index(name),level])
    if name=="relation":
        groups = list(relation(rng))
        for phase,subset in (("source",groups[:16]),("probe",groups[16:])):
            block = sum(subset,[])
            for i in rng.permutation(len(block)):
                yield (phase,*block[i])
        return
    if name in ("short","long"):
        for y in rng.permutation([0,1]*16):
            key = int(rng.integers(256))
            yield "source",(0,key),int(y)
            gaps = (2,8,32) if name=="short" else (115,236,471)
            for j in range(gaps[level-1]+int(rng.integers(8))):
                yield "context",(1,int(rng.integers(256))),None
            yield "probe",(2,key),int(y)
        return
    signs = rng.choice([-1,1],16)
    code = rng.permutation(16)
    phase_flip = int(rng.integers(2))
    freq = rng.permutation(np.arange(1,7))[:2]
    steps = [("source",48)]
    if name in ("projection","dictionary"):
        steps.append(("support",10-2*level))
    steps.append(("probe",48))
    for phase,n in steps:
        shifted = phase!="source"
        for i,j in enumerate(rng.permutation(n)):
            y = int(j%2)
            signal = 2*y-1
            x = rng.normal(0,.06*level,16)
            if name=="composition":
                left = j//2 % 4
                right = (left+(y^phase_flip)+2*shifted)%4
                x[left] = x[4+right] = 1.
            elif name=="confound":
                x[0] += .5*signal
                x[1] += (.3+.2*level)*signal*(-1 if shifted else 1)
            elif name=="spectrum":
                angle = rng.uniform(0,np.pi/2)+shifted*np.pi/2+rng.integers(2)*np.pi
                x += np.cos(freq[y]*np.arange(16)*np.pi/8+angle)
            elif name=="projection":
                angle = level*np.pi/6 if shifted else 0.
                x[:2] += signal*np.array([np.cos(angle),np.sin(angle)])
            else:
                key = j//2%4
                x[2*key+(y^phase_flip)] = 1.
                if shifted:
                    x[8+2*key+y] = .35*level
            yield phase,tuple(map(float,(signs*x)[code])),y


class Reference:
    """Shape-aware control with explicit structural priors, not a generic model."""
    def __init__(self):
        self.labels = {}
        self.direction = np.zeros(16)
        self.samples = 0

    def predict(self,x):
        if len(x)==2:
            return self.labels.get(x[1],0)
        if len(x)==15:
            return int(sum(x[10+x[5+x[i]]]==i for i in range(5))!=1)
        return int(np.dot(self.direction,x)>0)

    def learn(self,x,y):
        if len(x)==2:
            self.labels[x[1]] = y
        elif len(x)==16:
            self.direction += (2*y-1)*np.asarray(x)
        self.samples += 1


def run_world(stream, factory, seed):
    """One lifetime per arm. Source and support feedback follow prediction."""
    outcomes = {}
    for arm in ARMS:
        rng = np.random.default_rng([953,seed])
        model = factory()
        perm = {phase:iter(rng.permutation([y for code,x,y in stream if code==phase]))
                for phase in ("source","support")}
        answers = []
        hits = 0
        labels = []
        for t,(phase,x,y) in enumerate(stream):
            p = t%2 if arm=="clock" else model.predict(x)
            must(type(p) is int and p in (0,1))
            if phase=="probe":
                answers.append(p)
                hits += p==y
                labels.append(y)
            if phase in perm and arm not in ("clock","no_feedback"):
                if arm=="target_only" and phase=="source":
                    continue
                model.learn(x,int(next(perm[phase])) if arm=="shuffled" else y)
        must(labels.count(0)==labels.count(1)>0)
        outcomes[arm] = dict(hits=hits,count=len(labels),accuracy=hits/len(labels),
                             predictions="".join(map(str,answers)))
    return outcomes


def memory(seed):
    """Same events, different address code, feedback, forgetting and shortcut tests."""
    rng = np.random.default_rng([799,seed])
    events = schedule(seed+160)
    perm = rng.permutation(256)
    banks = {k:{} for k in ("natural","renamed","no_feedback","shuffled","fault")}
    teach = defaultdict(list)
    for e in events:
        if e.feedback and e.op=="read":
            teach[e.stage].append(e.target)
    for seq in teach.values():
        rng.shuffle(seq)
    counts = defaultdict(Counter)
    for e in events:
        if e.kind=="fault":
            for key in e.args:
                banks["fault"].pop(int(perm[key]),None)
        if e.op!="read":
            continue
        orig = e.args[0]
        idx = int(perm[orig])
        if e.kind=="test":
            totals = counts[e.stage]
            must(banks["natural"].get(orig)==banks["renamed"].get(idx))
            if e.target is not None:
                totals["answered_denominator"] += 1
                for arm,bank in banks.items():
                    totals[arm] += bank.get(orig if arm=="natural" else idx)==e.target
            cls = "outside" if e.target is None else "inside"
            totals[cls] += 1
            for mode,key in (("range",orig),("renamed_range",idx)):
                totals[mode+"_"+cls] += ((key>=224)==(cls=="outside"))
        if e.feedback:
            banks["natural"][orig] = e.target
            banks["renamed"][idx] = banks["fault"][idx] = e.target
            banks["shuffled"][idx] = teach[e.stage].pop()
    rows = []
    for stage,c in sorted(counts.items()):
        must(c["natural"]==c["renamed"] and c["no_feedback"]==0)
        accuracy = {k:c[k]/c["answered_denominator"] for k in banks}
        for mode in ("range","renamed_range"):
            accuracy[mode] = (fmean(c[mode+"_"+k]/c[k] for k in ("inside","outside"))
                              if c["inside"] and c["outside"] else None)
        rows.append(dict(stage=stage,counts=dict(c),accuracy=accuracy))
    return rows


def evaluate(factory=Reference):
    results, summary = [],[]
    for name in FAMILIES:
        for level in range(1,2 if name=="relation" else 4):
            cells = []
            for seed in SEEDS:
                events = list(generate(seed,name,level))
                outcomes = run_world(events,factory,seed)
                cells.append(outcomes)
                results.append(dict(family=name,level=level,seed=seed,
                                    schedule=digest(events),arms=outcomes))
            scores = {k:interval([row[k]["accuracy"] for row in cells]) for k in ARMS}
            diffs = {k:interval([row["full"]["accuracy"]-row[k]["accuracy"] for row in cells])
                     for k in ARMS[1:]}
            summary.append(dict(family=name,level=level,scores=scores,paired=diffs))
    recall = [memory(i) for i in SEEDS]
    def available(xs):
        values = [v for v in xs if v is not None]
        return dict(interval(values),n=len(values)) if len(values)>=5 else dict(mean=None,n=len(values))
    stress = [{k:available([r[i]["accuracy"][k] for r in recall])
               for k in row["accuracy"]} for i,row in enumerate(recall[0])]
    return dict(official=False,bns=None,worlds=len(SEEDS),results=results,
                summary=summary,nec_memory=recall,stages=stress)


def view(out,title,rows,notice):
    with (out/"metrics.csv").open("x",encoding="utf8",newline="") as f:
        w = csv.writer(f)
        w.writerow(["condition","value","measurement","maximum"])
        w.writerows(rows)
    head = escape(title)
    html = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>'+head+'</title>',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<style>body{font:16px/1.5 system-ui;margin:auto;max-width:64rem;padding:1rem;color:#143455}'
            'table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #def;'
            'padding:.5rem;text-align:left}meter{width:100%;display:block;accent-color:#096862}'
            'th{background:#daf4ef;position:sticky;top:0}section{overflow:auto}</style><body>',
            '<h1>'+head+'</h1><p>Unranked · '+escape(notice)+'</p>',
            '<section><table><thead><tr><th>Condition</th><th>Measure</th><th>Value</th></tr></thead><tbody>']
    md = ["# "+title,"","Unranked · "+notice,"","| Condition | Measure | Value |","|---|---|---:|"]
    for name,value,measure,top in rows:
        v = "Unavailable" if value is None else f"{value:.4f}"
        bar = "" if value is None else f'<meter max="{top}" value="{value}"></meter>'
        html.append(f"<tr><td>{escape(name)}</td><td>{escape(measure)}</td><td>{v}{bar}</td></tr>")
        md.append(f"| {name} | {measure} | {v} |")
    html.append("</tbody></table></section></body></html>")
    (out/"index.html").write_text("\n".join(html),encoding="utf8",newline="\n")
    (out/"report.md").write_text("\n".join(md)+"\n",encoding="utf8",newline="\n")


def export(out,data):
    out.mkdir(exist_ok=False)
    (out/"results.json").write_bytes(canonical(data)+b"\n")
    rows = [(f"NEC reads · stage {i}",v["mean"],k+f' · n={v["n"]}',1)
            for i,stage in enumerate(data["stages"],1) for k,v in stage.items()]
    for r in data["summary"]:
        for k,v in r["scores"].items():
            measure = f'{k} · 95% [{v["low"]:.3f}, {v["high"]:.3f}]'
            rows.append((r["family"]+" · "+str(r["level"]),v["mean"],measure,1))
    view(out,"Recall, transfer and shortcut checks",rows,
         "Synthetic tasks. The NEC range controls predict answerability using balanced accuracy. "
         "Other read controls count correct bits on solvable probes. Remaining rows give probe accuracy. "
         "The built-in relation solver knows the rule. It is a positive control. "
         "See results.json for paired deltas and separate world records.")
    return digest(data)


def replay(out):
    """Regenerate deterministic built-in controls from fresh independent objects."""
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        ref = safe_path(temp)/"reference"
        pin = export(ref,evaluate())
        must({p.name for p in ref.iterdir()}=={p.name for p in safe_path(out).iterdir()})
        for p in ref.iterdir():
            must(regular(safe_path(out/p.name),8*2**20)==p.read_bytes())
        return pin
