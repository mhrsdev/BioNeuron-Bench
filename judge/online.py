"""Trusted CI driver. No task data or filesystem sharing with the model."""
from contextlib import contextmanager
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import select
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from control import canonical,choice,command,fields,seed

PIN="96a74d6c53301d85ecd3ed7ae14e149a9eb730d7002f6d2d0cdc84670283119f"


def frozen():
    data=(HERE/"alpha.json").read_bytes()
    require(hashlib.sha256(data).hexdigest()==PIN)
    checks=json.loads(data)["sha256"]
    require(len(checks)==97)
    release_metadata={"README.md","ACCEPTANCE.md","RELEASE_NOTES.md","CHANGELOG.md",
                      "pyproject.toml","audit/freeze.py","SUBMISSION.md","INSTALLATION.md"}
    for path,h in checks.items():
        if path in release_metadata:
            continue
        p=ROOT/path
        require(not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==h)


def require(ok):
    if not ok:
        raise ValueError("trial gate")


@contextmanager
def channel(args,deadline,name=None):
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,bufsize=0,close_fds=True,
                          env={} if name is None else None)
    def send(raw):
        require(len(raw)<=1024 and not select.select([proc.stdout],[],[],0)[0])
        require(proc.stdin.write(raw)==len(raw))
        reply=b""
        while len(reply)<512:
            left=deadline-time.monotonic()
            require(left>0 and select.select([proc.stdout],[],[],min(15,left))[0])
            chunk=os.read(proc.stdout.fileno(),513-len(reply))
            require(chunk)
            reply+=chunk
            if b"\n" in reply:
                return reply
        raise ValueError("output budget")
    try:
        yield send
        proc.stdin.close()
        require(proc.wait(timeout=5)==0 and not proc.stdout.read(1))
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=5)
            if name:
                subprocess.run(["docker","rm","-f",name],timeout=10,
                               stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
        proc.stdin.close()
        proc.stdout.close()


def exercise(schedule,generate,seed_pair,actor,scorer):
    total=labels=graded=0
    means=[]
    chain=hashlib.sha256()
    for k,row in enumerate(schedule):
        axis=row["axis"]
        level,index=int(row["level"]),int(row["index"])
        data,_=seed_pair(axis,level,index)
        require(actor(canonical({"reset":True}))==b'{"ok":1}\n')
        stream=generate(axis,level,data)
        predictions=bytearray()
        matrix=[[0,0],[0,0]]
        for trial in stream:
            response=actor(canonical({"x":trial.x.tolist()}))
            yhat=choice(response)
            record=canonical(dict(index=total,choice=yhat,target=trial.target,score=int(trial.score)))
            require(scorer(record)==canonical({"committed":total+1}))
            chain.update(record)
            predictions.append(yhat)
            if trial.score:
                matrix[trial.target][yhat]+=1
                graded+=1
            if trial.feedback:
                require(actor(canonical({"teach":trial.target}))==b'{"ok":1}\n')
                labels+=1
            total+=1
        out=fields(scorer(b'{"end":1}\n'),("predictions","matrix"),512)
        require(hashlib.sha256(predictions).hexdigest()==out["predictions"]==row["predictions_sha256"])
        require(out["matrix"]==matrix)
        ba=sum(v[i]/sum(v) for i,v in enumerate(matrix))/2
        acc=sum(matrix[i][i] for i in (0,1))/sum(map(sum,matrix))
        for key,value in [("balanced_accuracy",ba),("accuracy",acc),("normalized",max(0.,2*ba-1))]:
            require(abs(float(row[key])-value)<=1e-12)
        means.append(ba)
        if (k+1)%100==0:
            print(canonical(dict(completed=k+1,verified=total)).decode().strip(),flush=True)
    require(scorer(b'{"complete":1}\n')==canonical(dict(commit=chain.hexdigest(),total=total)))
    return dict(official=False,cells=len(means),verified=total,graded=graded,teacher=labels,
                mean_balanced_accuracy=math.fsum(means)/len(means),commit=chain.hexdigest())


def run(image):
    frozen()
    sys.path.insert(0,str(ROOT))
    from bioneuron_bench.tasks import AXES,generate
    from bioneuron_bench.engine import seed_pair
    with (ROOT/"docs"/"paired.csv").open(encoding="utf8") as file:
        schedule=[r for r in csv.DictReader(file) if r["axis"] in AXES[:19] and r["model"]=="statistical"]
    require(len(schedule)==665)
    random.Random(seed(sys.stdin.buffer)).shuffle(schedule)
    name="j1-"+os.urandom(12).hex()
    deadline=time.monotonic()+720
    score=[sys.executable,"-I","-B","-S",str(HERE/"stream_score.py")]
    print(canonical(dict(image=image,started=True)).decode().strip(),flush=True)
    with channel(score,deadline) as sc,channel(command(image,name),deadline,name) as model:
        outcome=exercise(schedule,generate,seed_pair,model,sc)
    print(canonical(outcome).decode().strip())


if __name__=="__main__":
    try:
        run(sys.argv[1])
    except Exception:
        raise SystemExit('{"attempt":"failed","official":false}')
