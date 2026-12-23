"""Open extensions for independent-group data and delayed interference."""
from copy import deepcopy
from dataclasses import dataclass

import numpy as np

from .tasks import Trial, balanced, content_stress
from .engine import exercise, observe, outcome, interval, seed_pair


@dataclass(frozen=True)
class Example:
    group: str
    signal: np.ndarray
    label: int


def grouped(factory,train,probe,*,modality,classes,seeds=5):
    """Preserve the provided order. No fitting, padding or hidden data loader."""
    if modality not in ("audio","image","events","spikes","multidimensional","logical","real"):
        raise ValueError("unknown modality")
    if type(seeds)!=int or not 5<=seeds<=100:
        raise ValueError("expected five to one hundred seeds")
    train,probe = tuple(train),tuple(probe)
    if not train or not probe:
        raise ValueError("both groups required")
    groups = [{ex.group for ex in split} for split in (train,probe)]
    if groups[0]&groups[1] or any(type(g)!=str or not g for g in groups[0]|groups[1]):
        raise ValueError("missing group or group overlap")
    observations = []
    shape = np.shape(train[0].signal)
    fingerprints = set()
    for query,split in enumerate((train,probe)):
        for ex in split:
            a = np.asarray(ex.signal)
            if a.dtype.kind not in "fiu" or a.shape!=shape or not a.ndim:
                raise ValueError("expected real-valued fixed-shape samples")
            x = np.array(a,dtype=np.float64,order="C").reshape(-1)
            x[x==0] = 0.
            key = x.tobytes()
            if query and key in fingerprints:
                raise ValueError("identical signal appeared in training")
            if not query:
                fingerprints.add(key)
            observations.append(Trial(x,ex.label,bool(query),not query,"probe" if query else "train"))
    runs = []
    for i in range(seeds):
        _,m = seed_pair("generalization",1,i)
        run = exercise(factory,observations,m,len(observations[0].x),classes)
        by_group = {}
        for ex,row in zip(probe,run["rows"][len(train):]):
            by_group.setdefault(ex.group,[]).append(row[2]==row[3])
        run["group_accuracy"] = [float(np.mean(v)) for v in by_group.values()]
        runs.append(run)
    acc = np.mean([r["group_accuracy"] for r in runs],axis=0)
    return dict(modality=modality,shape=shape,runs=runs,independent_groups=len(acc),
                macro_group_accuracy=float(acc.mean()),interval=interval(acc) if len(acc)>=5 else None)


def _read(model,x):
    a = x.copy()
    a.flags.writeable = False
    return observe(model,a,2)[0]


def _probe(model,probe):
    # The probe cannot update the learner or consume its RNG state.
    shadow = deepcopy(model)
    return [_read(shadow,x) for x,_ in probe]


def interference(factory,tasks=10,seeds=5):
    """Independent context-specific binary concepts. Fixed, task-conditioned input width."""
    if tasks not in (10,100,1000) or type(tasks)!=int or type(seeds)!=int or not 5<=seeds<=100:
        raise ValueError("expected 10, 100 or 1000 tasks with five or more seeds")
    runs = []
    for i in range(seeds):
        data,init = seed_pair("continual",1,i)
        rng = np.random.default_rng(data)
        model = factory()
        model.reset(init,16,2)
        probes = []
        tasks_seen = []
        for code in rng.permutation(1024)[:tasks]:
            sign = int(rng.integers(2))
            support,probe = [],[]
            for block in (support,probe):
                for y in balanced(rng,4):
                    x = rng.uniform(-.08,.08,16)
                    x[:10] = 2*((int(code)>>np.arange(10))&1)-1
                    x[10] += .75*(2*(int(y)^sign)-1)
                    block.append((x,int(y)))
            guesses = []
            for x,y in support:
                guesses.append(_read(model,x))
                model.learn(x.copy(),y)
                sync = getattr(model,"synchronize",None)
                if sync:
                    sync()
            labels = [y for _,y in probe]
            immediate = _probe(model,probe)
            tasks_seen.append(dict(code=int(code),labels=labels,before=immediate,
                                   train_labels=[y for _,y in support],online=guesses,
                                   initial=outcome(labels,immediate,2)["accuracy"]))
            probes.append(probe)
        for cell,probe in zip(tasks_seen,probes):
            after = _probe(model,probe)
            final = outcome(cell["labels"],after,2)["accuracy"]
            cell.update(after=after,final=final,loss_pp=100*(cell["initial"]-final))
        runs.append(dict(data_seed=data,model_seed=init,observations=tasks_seen,
                         mean_loss_pp=float(np.mean([r["loss_pp"] for r in tasks_seen[:-1]])),
                         mean_initial=float(np.mean([r["initial"] for r in tasks_seen[:-1]])),
                         mean_final=float(np.mean([r["final"] for r in tasks_seen[:-1]])),
                         newest=tasks_seen[-1]["final"]))
    summary = {k:interval([r[k] for r in runs]) for k in ("mean_loss_pp","mean_initial","mean_final","newest")}
    return dict(tasks=tasks,runs=runs,summary=summary)


def stress(factory):
    results = []
    for i in range(5):
        d,m = seed_pair("scalability",7,i)
        for w in (16,64,256):
            cell = exercise(factory,content_stress(d,w),m,w)
            results.append(dict(index=i,width=w,**cell))
    return results
