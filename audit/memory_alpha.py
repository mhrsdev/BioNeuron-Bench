"""MA1 development controls. Run as python -m audit.memory_alpha OUTPUT."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "bioneuron_bench/tasks.py":"bae6a7d5faefefd0bf02791f0899e3780759e51c7b5099888a5225a29b921172",
    "bioneuron_bench/engine.py":"833f71cc72ddfdf825c76a6741f8c038cf4d035fc11b0fc4487ad61d430e870d",
    "bioneuron_bench/api.py":"b2f50b678cbc58eacdf9cb45a303249bc52381d584558041780deebe37ed3bb3",
    "docs/paired.csv":"5a872404c18ee450e167b954b520ea782558a220ddcb47c25804155fa2a765c8",
}
AXES = ["short_memory","long_memory","retention"]
MODES = ["cue","erase","overwrite","amplitude","uncorrected"]


class OneBit:
    def __init__(self,mode):
        self.mode = mode

    def reset(self,seed,input_dim,n_classes):
        self.match = self.bit = 0

    def feature(self,x):
        return int(x[0]>0) ^ int(self.mode!="uncorrected" and x[12]==1)

    def predict(self,x):
        guess = self.feature(x) ^ int(self.match<0)
        if self.mode=="amplitude":
            if abs(x[0])>.19:
                self.bit = guess
            return self.bit
        if x[10]==1:
            answer,self.bit = self.bit,0
            return answer
        if x[10]==-.5 or self.mode=="overwrite":
            self.bit = guess
        elif self.mode=="erase":
            self.bit = 0
        return guess

    def learn(self,x,y):
        self.match += 1 if self.feature(x)==y else -1


def run():
    if not __debug__:
        raise ValueError("assertions required")
    start = perf_counter()
    for rel,pin in PINS.items():
        assert sha256((ROOT/rel).read_bytes()).hexdigest()==pin
    from bioneuron_bench import tasks,engine,api
    for module in (tasks,engine,api):
        assert Path(module.__file__).resolve().parent==ROOT/"bioneuron_bench"
    cells = []
    choices = 0
    for axis in AXES:
        for level in range(1,8):
            for index in range(5):
                data,seed = engine.seed_pair(axis,level,index)
                stream = tasks.generate(axis,level,data)
                for mode in MODES:
                    assert perf_counter()-start < 180
                    out = engine.exercise(lambda:OneBit(mode),stream,seed,16)
                    rows = [r[:6] for r in out["rows"]]
                    choices += len(rows)
                    cues = [r for r in rows if r[1]=="cue"]
                    recall = [r for r in rows if r[4]]
                    assert len(cues)==len(recall)==32 and sum(r[3] for r in recall)==16
                    assert all(not c[5] and not r[5] and r[3]==c[3] and r[1]=="recall"
                               for c,r in zip(cues,recall))
                    assert all(t.x[10]==1 and sum(abs(t.x))==1 for t in stream if t.score)
                    assert out["balanced_accuracy"]==mean(r[2]==r[3] for r in recall)
                    cells.append(dict(axis=axis,level=level,index=index,mode=mode,
                        ba=out["balanced_accuracy"],cue=mean(r[2]==r[3] for r in cues),
                        preserved=mean(c[2]==r[2] for c,r in zip(cues,recall)),
                        ledger=sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()))
    summary = {}
    with (ROOT/"docs/paired.csv").open(encoding="utf8") as inp:
        archive = list(csv.DictReader(inp))
    for axis in AXES:
        originals = {}
        for model in sorted({r["model"] for r in archive}):
            rows = [r for r in archive if r["model"]==model and r["axis"]==axis]
            assert len(rows)==35 and all(r["status"]=="tested" for r in rows)
            values = [float(r["balanced_accuracy"]) for r in rows]
            originals[model] = [min(values),mean(values),max(values)]
        summary[axis] = {"archive":originals}
        for mode in MODES:
            rows = [r for r in cells if r["mode"]==mode and r["axis"]==axis]
            erase = [r for r in cells if r["mode"]=="erase" and r["axis"]==axis]
            s = {k:mean(r[k] for r in rows) for k in ("ba","cue","preserved")}
            s["level_ba"] = [mean(r["ba"] for r in rows if r["level"]==i) for i in range(1,8)]
            s["difference_by_index"] = [mean(r["ba"]-e["ba"] for r,e in zip(rows,erase)
                                              if r["index"]==i) for i in range(5)]
            summary[axis][mode] = s
    return dict(pins=PINS,official=False,choices=choices,seconds=perf_counter()-start,
                summary=summary,cells=cells)


if __name__=="__main__":
    result = run()
    with Path(sys.argv[1]).open("x",encoding="ascii",newline="\n") as dest:
        json.dump(result,dest,separators=(",",":"))
        dest.write("\n")
