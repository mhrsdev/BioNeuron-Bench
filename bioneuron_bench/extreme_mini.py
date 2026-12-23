"""SX1. Local-only inspected archive, no extraction and no audio identifiers in receipts."""
import argparse
from hashlib import sha1,sha256
from io import BytesIO
import json
from pathlib import Path
import re
import stat
from time import perf_counter_ns as tick
import wave
from zipfile import ZipFile

import numpy as np
import psutil

from .extreme_speech import PREFIX_MS

PIN = "49650f2341b26d886b46b3f4fb8fed59e30300b17550f1ee4a768b3106cf93a0"
WORDS = ("down","go","left","no","right","stop","up","yes")
SEEDS = (719,8081,9817,15013,20177)
ARMS = ("raw","padding","constant")


def require(ok):
    if not ok:
        raise ValueError("invalid or incomplete SX1 input")


def partition(speaker):
    bucket = (int(sha1(speaker.encode()).hexdigest(),16)%(2**27))*(100./(2**27-1))
    return "development" if bucket<10 else "excluded" if bucket<20 else "train"


def index(z):
    info = z.infolist()
    require(len(info)==16020 and len({i.filename for i in info})==len(info))
    records = {w:[] for w in WORDS}
    for i in info:
        if i.is_dir() or i.filename.startswith("__MACOSX/") or i.filename=="mini_speech_commands/README.md":
            continue
        match = re.fullmatch(r"mini_speech_commands/([a-z]+)/([0-9a-z]+)_nohash_[0-9]+\.wav",i.filename)
        require(match and match[1] in WORDS and 44<i.file_size<=65536 and not i.flag_bits&1)
        require(stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG))
        stem = i.filename.rsplit("/",1)[1]
        records[match[1]].append((sha256(stem.encode()).digest(),match[2],i))
    require(all(len(rows)==1000 for rows in records.values()))
    return records


def select(records):
    used = set()
    chosen = []
    for subset,n in (("train",96),("development",12)):
        rows = []
        for label,name in enumerate(WORDS):
            count = 0
            for _,speaker,member in sorted(records[name],key=lambda row:row[0]):
                if partition(speaker)==subset and speaker not in used:
                    rows.append((sha256(speaker.encode()).digest(),label,member))
                    used.add(speaker)
                    count += 1
                    if count==n:
                        break
            require(count==n)
        chosen.append(sorted(rows,key=lambda row:row[0]))
    return chosen


def decode(raw):
    with wave.open(BytesIO(raw),"rb") as f:
        n = f.getnframes()
        require((f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getcomptype())==(1,2,16000,"NONE"))
        require(0<n<=16000)
        pcm = np.frombuffer(f.readframes(n),dtype="<i2")
        require(len(pcm)==n)
    return pcm


def load(source):
    require(not source.is_symlink() and source.is_file() and source.stat().st_size==182082353)
    h = sha256()
    with source.open("rb") as f:
        while data:=f.read(1<<20):
            h.update(data)
        require(h.hexdigest()==PIN)
        with ZipFile(f) as z:
            groups = select(index(z))
            seen = set()
            splits = []
            receipt = {"archive":PIN}
            for label,group in zip(("train","development"),groups):
                paths,signals = sha256(),sha256()
                rows = []
                for _,y,entry in group:
                    pcm = decode(z.read(entry))
                    key = sha256(np.pad(pcm,(0,16000-len(pcm))).tobytes()).digest()
                    require(key not in seen)
                    seen.add(key)
                    paths.update(entry.filename.encode()+b"\n")
                    signals.update(bytes([y])+key)
                    rows.append((pcm,y))
                splits.append(rows)
                receipt[label] = dict(speakers=len(rows),membership=paths.hexdigest(),
                                      audio=signals.hexdigest(),counts=np.bincount([y for _,y in rows]).tolist())
    return splits,receipt


def prefix(pcm,width,arm):
    x = np.zeros(width,dtype=np.float64)
    n = min(width,len(pcm))
    if arm=="raw":
        x[:n] = pcm[:n]/32768.
    elif arm=="padding":
        x[:n] = 1.
    return x


def latency(values):
    return dict(zip(("p50_us","p95_us","p99_us"),(np.percentile(values,[50,95,99])/1000).tolist()))


def one(order,train,dev,ms,arm):
    width = 16*ms
    w = np.zeros((8,width))
    begin = tick()
    updates = 0
    for i in order[0]:
        pcm,y = train[i]
        x = prefix(pcm,width,arm)
        p = int(np.argmax(w@x)) if arm!="constant" else 0
        if p!=y and arm!="constant":
            w[y] += x
            w[p] -= x
            updates += 1
    train_ms = (tick()-begin)/1e6
    cm = np.zeros((8,8),dtype=int)
    ready,total = [],[]
    hits = np.empty(len(dev),dtype=int)
    for i in order[1]:
        pcm,y = dev[i]
        a = tick()
        x = prefix(pcm,width,arm)
        b = tick()
        p = int(np.argmax(w@x)) if arm!="constant" else 0
        c = tick()
        ready.append(c-b)
        total.append(c-a)
        cm[y,p] += 1
        hits[i] = int(p==y)
    return hits,dict(train_ms=train_ms,updates=updates,matrix=cm.tolist(),
                     ready=latency(ready),total=latency(total),dev=int(hits.sum()),
                     array_bytes=w.nbytes,host_rss=psutil.Process().memory_info().rss)


def pilot(splits):
    train,dev = splits
    np_rng = np.random.default_rng(271828)
    labels = np.asarray([y for _,y in dev])
    indices = np.concatenate([np_rng.choice(np.flatnonzero(labels==i),(10000,12)) for i in range(8)],axis=1)
    def summary(x):
        draws = x[indices].mean(axis=1)
        return dict(mean=float(x.mean()),interval=np.percentile(draws,[2.5,97.5]).tolist())
    result = []
    for ms in PREFIX_MS:
        ok = np.array([len(x)>=16*ms for x,_ in dev])
        row = dict(ms=ms,dev_padded=int((~ok).sum()),train_padded=sum(len(x)<16*ms for x,_ in train))
        means = {}
        for arm in ARMS:
            scores,records = [],[]
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                order = rng.permutation(len(train)),rng.permutation(len(dev))
                hits,stats = one(order,train,dev,ms,arm)
                records.append(dict(seed=seed,**stats))
                scores.append(hits)
            x = np.mean(scores,axis=0)
            means[arm] = x
            row[arm] = dict(**summary(x),orders=records,unpadded=float(x[ok].mean()) if ok.any() else None)
        row["raw_minus_padding"] = summary(means["raw"]-means["padding"])
        result.append(row)
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--approved-input",type=Path)
    args = parser.parse_args()
    start = tick()
    inputs,receipt = load(args.source)
    setup_s = (tick()-start)*1e-9
    if args.approved_input:
        require(json.loads(args.approved_input.read_bytes())==receipt)
        receipt = dict(protocol="SX1",official=False,bns=None,receipt=receipt,setup_s=setup_s,
                       prefixes=pilot(inputs),wall_s=(tick()-start)*1e-9)
    with args.out.open("x",encoding="utf8") as target:
        json.dump(receipt,target,indent=2,allow_nan=False)
