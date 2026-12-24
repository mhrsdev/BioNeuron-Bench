"""Offline voltage comparison, independent of any particular solver or participant."""
import csv
import hashlib
import re

import numpy as np

from .bns13 import must, canonical
from .science import specimen, crossings

KEY = re.compile(r"[a-zA-Z0-9_]{1,80}")
LIMIT = 8_000_000


def series(group, units):
    import h5py
    def read(field):
        must(isinstance(group.get(field, getlink=True), h5py.HardLink))
        data = group[field]
        must(isinstance(data,h5py.Dataset) and not data.is_virtual and not data.external)
        must(data.dtype.kind in "iuf" and data.size <= LIMIT)
        return data
    vector = read("data")
    start = read("starting_time")
    unit = vector.attrs["unit"]
    if isinstance(unit,bytes):
        unit = unit.decode("ascii")
    must(vector.ndim==1 and len(vector)>=2 and unit.lower() in units and start.size==1)
    scale = float(vector.attrs.get("conversion",1))
    offset = float(vector.attrs.get("offset",0))
    rate, t0 = float(start.attrs["rate"]),float(start[()].item())
    values = units[unit.lower()]*(scale*vector[:].astype(float)+offset)
    must(scale>0 and 0<rate<=1e7 and np.isfinite([scale,rate,t0,offset]).all())
    must(np.isfinite(values).all())
    return rate,t0,values


def trace(file, path, units):
    import h5py
    g = file
    for piece in path.strip("/").split("/"):
        must(isinstance(g.get(piece,getlink=True),h5py.HardLink))
        g = g[piece]
        must(isinstance(g,h5py.Group))
    return series(g, units)


def sweeps(nwb, manifest):
    """Caller-provided paths support both NWB1 and NWB2 acquisition layouts."""
    import h5py
    count = 0
    seen, traces = set(),set()
    with manifest.open(encoding="utf-8-sig",newline="") as stream, h5py.File(nwb,"r") as f:
        reader = csv.reader(stream)
        must(next(reader,None)==["sweep","stimulus","response"])
        for name,drive,output in reader:
            must(KEY.fullmatch(name) and not name.endswith("__Hz") and name not in seen and len(seen)<512)
            seen.add(name)
            hz,start,x = trace(f,drive,dict(a=1e12,amperes=1e12,ampere=1e12,pa=1))
            rate,onset,y = trace(f,output,dict(v=1000,volts=1000,volt=1000,mv=1))
            token = hashlib.sha256(x.astype("<f8").tobytes()+y.astype("<f8").tobytes()).digest()
            must(token not in traces and (rate,onset,len(y))==(hz,start,len(x)))
            traces.add(token)
            count += len(x)
            must(count<=LIMIT)
            yield name,hz,x,y
    must(seen)


def fingerprint(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            h.update(block)
    return h.hexdigest()


def commands(nwb, manifest, out):
    batch = {}
    for key,hz,x,_ in sweeps(nwb,manifest):
        batch[key] = x
        batch[key+"__Hz"] = np.array(hz)
    with out.open("xb") as f:
        np.savez(f,**batch)
    return dict(sweeps=len(batch)//2,command_sha256=fingerprint(out))


def metrics(pairs):
    score = specimen(pairs)
    active = exact = false_alarms = matched = 0
    for a,b,hz in pairs:
        na,nb = len(crossings(a,0)),len(crossings(b,0))
        exact += na==nb
        if na:
            active += 1
            matched += nb==na
        else:
            false_alarms += nb>0
    return dict(score,active=active,active_exact=matched if active else None,
                silent_false_alarms=false_alarms,count_exact=exact)


def compare(nwb, manifest, prediction, out):
    import zipfile
    must(prediction.stat().st_size <= LIMIT*9)
    with zipfile.ZipFile(prediction) as z:
        must(sum(x.file_size for x in z.infolist()) <= LIMIT*9)
    records = list(sweeps(nwb,manifest))
    runs = {k:[] for k in ("candidate","constant","shifted")}
    rows = []
    with np.load(prediction,allow_pickle=False) as bundle:
        must(sorted(bundle.files)==sorted(k for k,*_ in records))
        for key,hz,x,y in records:
            p = bundle[key]
            must(p.dtype.kind=="f" and p.shape==y.shape and np.isfinite(p).all())
            runs["candidate"].append((y,p,hz))
            runs["constant"].append((y,np.full_like(y,-65.),hz))
            runs["shifted"].append((y,np.roll(p,len(p)//2),hz))
            rows.append(dict(sweep=key,hz=hz,min_pA=float(x.min()),max_pA=float(x.max()),
                             **metrics([(y,p,hz)])))
    totals = {key:metrics(pairs) for key,pairs in runs.items()}
    result = dict(official=False,bns=None,source_sha256=fingerprint(nwb),
                  manifest_sha256=fingerprint(manifest),prediction_sha256=fingerprint(prediction),
                  rows=rows,metrics=totals)
    out.mkdir(exist_ok=False,parents=True)
    (out/"summary.json").write_bytes(canonical(result)+b"\n")
    with (out/"sweeps.csv").open("x",newline="",encoding="utf8") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    from .challenges import view
    view(out,"Measured voltage · paired sweeps",
         [(k,v["event_f1"],"Spike F1 within 2 ms",1) for k,v in totals.items()] +
         [(k,v["rmse_mV"],"Voltage RMSE in mV",max(1,max(r["rmse_mV"] for r in totals.values()))) for k,v in totals.items()] +
         [(r["sweep"],r["event_f1"],"Candidate F1",1) for r in rows],
         "Pooled counts stay separate from active-sweep agreement. Silent comparisons can have undefined F1. See sweeps.csv.")
    return totals
