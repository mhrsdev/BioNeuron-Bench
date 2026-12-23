"""Experimental input-only trusted in-process CPU bridge."""
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter_ns

import numpy as np

from .engine import interval
from .nec import digest, require
from .nec_world import schedule

WORLD_SHA = "bc14d287cc6772797b8250da514c46feb1e99c0aae0652f45a6178f98d982e03"
OPS = ("read","solve","parity","xor","reverse_xor","xor_plain","diagonal",
       "vote","combine","next","order","shift","pulse")


def encode(op, args):
    require(op in OPS and 0<=len(args)<=14 and
            all(type(v) is int and abs(v)<=255 for v in args),"invalid instruction")
    x = np.zeros(40)
    x[OPS.index(op)] = 1.
    x[13:13+len(args)] = np.asarray(args)/255.
    x[27] = len(args)/14.
    x.flags.writeable = False
    return x


def verified(evidence):
    raw = Path(evidence).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==WORLD_SHA,"evidence mismatch")
    schedules = json.loads(raw)["schedules"]
    require(len(schedules)==20,"count")
    for i,h in enumerate(schedules):
        require(digest(schedule(i))==h,"world mismatch")
    return schedules


def metrics(rows):
    valid = [r for r in rows if r["solvable"]]
    answered = [r for r in rows if r["prediction"] is not None]
    hits = sum(r["hit"] for r in valid)
    return dict(tests=len(rows),solvable=len(valid),correct=hits,
                accuracy=hits/len(valid) if valid else None,coverage=len(answered)/len(rows),
                selective_accuracy=hits/len(answered) if answered else None,
                unknown_rejected=sum(r["prediction"] is None and not r["solvable"] for r in rows))


def evaluate(factory,index,world_hash):
    events = schedule(index)
    require(digest(events)==world_hash,"schedule drift")
    seed = int(np.random.SeedSequence([191402,index]).generate_state(1)[0])
    model = factory()
    model.reset(seed,40,2)
    rows = []
    h = hashlib.sha256()
    prediction_ns = update_ns = 0
    for pos,e in enumerate(events):
        if e.kind in ("boundary","fault"):
            continue
        x = encode(e.op,e.args)
        h.update(x.astype("<f8",copy=False).tobytes())
        t = perf_counter_ns()
        p = model.predict(x)
        prediction_ns += perf_counter_ns()-t
        require(p is None or (type(p) is not bool and isinstance(p,(int,np.integer))
                              and int(p) in (0,1)),"invalid response")
        p = int(p) if p is not None else None
        scored = e.kind=="test"
        live = len(rows)
        rows.append(dict(world=index,event=pos,live=live,stage=e.stage,task=e.task,kind=e.kind,
                         solvable=int(scored and e.target is not None),feedback=int(e.feedback),
                         prediction=p,target=e.target,hit=int(scored and e.target is not None
                                                             and p==e.target)))
        if e.feedback:
            require(e.target in (0,1),"unauthorized feedback")
            t = perf_counter_ns()
            model.learn(encode(e.op,e.args),e.target)
            update_ns += perf_counter_ns()-t
    tests = [r for r in rows if r["kind"]=="test"]
    require(len(rows)==1810 and len(tests)==1270 and digest(events)==world_hash,"schedule mismatch")
    info = metrics(tests)
    for key in ("stage","task"):
        info[key] = {}
        for group in sorted({r[key] for r in tests}):
            info[key][str(group)] = metrics([r for r in tests if r[key]==group])
    info.update(world=index,seed=seed,events=len(rows),schedule_sha256=world_hash,
                updates=sum(r["feedback"] for r in rows),input_sha256=h.hexdigest(),
                predict_ns=prediction_ns,learn_ns=update_ns)
    return info,rows


def run(factory,out,evidence):
    schedules = verified(evidence)
    folder = Path(out)
    folder.mkdir(exist_ok=False,parents=True)
    worlds = []
    with (folder/"decisions.csv").open("x",encoding="utf8",newline="") as f:
        for index,h in enumerate(schedules):
            info,rows = evaluate(factory,index,h)
            worlds.append(info)
            if index==0:
                writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
                writer.writeheader()
            writer.writerows(rows)
    report = dict(version="NEC-A0",official=False,score=None,worlds=worlds,
                  accuracy=interval([r["accuracy"] for r in worlds]),
                  skipped_per_world={"fault":1,"boundaries":4},
                  unsupported=["rest","fault","modulation","energy","confidence","budget"],
                  evidence_sha256=WORLD_SHA,
                  decisions_sha256=hashlib.sha256((folder/"decisions.csv").read_bytes()).hexdigest())
    (folder/"summary.json").write_text(json.dumps(report,allow_nan=False,indent=2)+"\n",
                                        encoding="utf8",newline="\n")
    return report
