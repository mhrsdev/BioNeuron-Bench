"""DB3 open mouse pilot. Sequential offline gates with no official score."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from time import perf_counter

import numpy as np

from . import measured_voltage as m
from .bns13 import canonical, digest, must
from .nec_release import regular, safe_path

ASSETS = (
    ("9df8f2e8-28c8-4b76-a539-e464cde2bf4e", "1033739844", "1034747154", 38316177,
     "f1acf0d8a67c3f466a348d10ab6bb3588c67c4ff2ae86d3ccedf3ed614f8029e"),
    ("3162de61-e7d4-40e4-bd20-d869f042d827", "1033739856", "1035142547", 26904593,
     "d4856a81c85fe2044b050e1edd5ab691f489372714c26365130261609340ff68"),
    ("20d70c8b-ab57-4046-a81d-2c1e980c6a78", "1034878374", "1034908700", 39591888,
     "2b80856715707e57a5c23fb10bc2713d33595bd59c84d46c39e105cd37eefee5"),
    ("02fec17b-295e-46a9-a9cb-e27c67deba74", "1034878383", "1035086524", 29316852,
     "bd272648340d2e5968c74b18f21760735941d867500d4b45a24e469dc3e7edde"),
)
PROFILE = r"X3LP_Rheo_DA_[0-9]+"
PHASES = ("census","fit","predict","score")
PRIOR = ("census","fit","predictions")
META_ERRORS = (ValueError,TypeError,AttributeError,KeyError,IndexError,ArithmeticError)


def archive(root,index):
    import h5py
    uid,mouse,session,size,sha = ASSETS[index]
    blob = regular(safe_path(Path(root)/(uid+".nwb")),size)
    must(len(blob)==size and sha256(blob).hexdigest()==sha,"invalid source")
    return h5py.File(BytesIO(blob),"r")


def profile(group):
    name = group.attrs.get("stimulus_description","")
    return str(group.attrs.get("neurodata_type","")),str(name)


def collect(groups,drive):
    seen = {}
    count = Counter()
    for key,group in groups.items():
        kind,name = profile(group)
        count[kind,name]+=1
        if re.fullmatch(PROFILE,name) and (not drive or kind=="CurrentClampStimulusSeries"):
            sweep = m.one(group.attrs["sweep_number"])
            must(type(sweep) is int and sweep>=0 and (sweep,name) not in seen)
            seen[sweep,name] = key
    return seen,[[a,b,n] for (a,b),n in sorted(count.items())]


def window(x):
    edge = m.boundaries(x)
    for a,b,c in zip(edge,edge[1:],edge[2:]):
        if (b-a>=m.ONSET and c-b>=m.N-m.ONSET and abs(x[b-1]-x[0])<=1
                and x[b]-max(x[b-1],x[0])>1):
            return int(b-m.ONSET)
    return None


def commands(file,index):
    uid,mouse,session,_,sha = ASSETS[index]
    must(m.one(file["general/subject/subject_id"][()]).decode()==mouse)
    groups = file["stimulus/presentation"]
    seen,count = collect(groups,True)
    rows,drives = [],{}
    for (sweep,desc),key in sorted(seen.items()):
        g = groups[key]
        row = dict(sweep=sweep,description=desc,key=key,status="invalid_command_metadata")
        rows.append(row)
        try:
            meta = row["command"] = m.series(g,True)
            row["status"] = "invalid_command_samples"
            x = m.physical(g["data"][:],meta,1e12)
        except META_ERRORS:
            continue
        start = window(x)
        row.update(status="no_eligible_plateau",full_sha256=sha256(x.astype("<f8").tobytes()).hexdigest())
        if start is None:
            continue
        drive = x[start:start+m.N].copy()
        drives[key] = drive
        row.update(status="eligible",first_sample=start,
                   initial_pA=float(x[0]),baseline_pA=float(drive[0]),
                   step_pA=float(drive[-1]-drive[0]),command_sha256=m.fingerprint(drive))
    return dict(asset=uid,mouse=mouse,session=session,sha256=sha,nwb=str(file.attrs["nwb_version"]),
                counts=count,rows=rows,eligible=len(drives)),drives


def census(root):
    m.partition(ASSETS)
    for i in (0,1,2,4):
        must({a[i] for a in ASSETS}.isdisjoint(a[i] for a in m.ASSETS))
    subjects,bank = [],[]
    for j in range(4):
        with archive(root,j) as f:
            data,drives = commands(f,j)
        subjects.append(data)
        bank.append(drives)
    return subjects,bank


def qc(file,record):
    groups = file.get("acquisition",{})
    matched,_ = collect(groups,False)
    decisions,valid = [],{}
    for source in record["rows"]:
        if source["status"]!="eligible":
            continue
        k = source["key"]
        identity = source["sweep"],source["description"]
        row = dict(key=k,sweep=identity[0],status="missing_response")
        decisions.append(row)
        if identity not in matched:
            continue
        response = groups[matched[identity]]
        try:
            row["status"] = "invalid_voltage_metadata"
            meta = row["voltage"] = m.series(response,False)
            row["status"] = "unmatched_clock_or_electrode"
            if any(meta[f]!=source["command"][f] for f in ("samples","start_s")):
                continue
            if file["stimulus/presentation"][k]["electrode"]!=response["electrode"]:
                continue
            row["status"] = "invalid_voltage_samples"
            start = source["first_sample"]
            y = m.physical(response["data"][start:start+m.N],meta,1e3)
            row["response_sha256"] = m.fingerprint(y)
        except META_ERRORS:
            continue
        width = int(np.diff(m.boundaries(y)).max())
        row["longest_run"] = width
        if width>=1000:
            row["status"] = "flat_voltage"
            continue
        row["status"] = "valid"
        valid[k] = y
    return dict(mouse=record["mouse"],rows=decisions,eligible=len(valid)),valid


def minimum(subjects,n):
    return len(subjects)==n and all(s["eligible"]>=3 for s in subjects)


def labeled(root,records,indices):
    subjects,ys = [],[]
    for j in indices:
        with archive(root,j) as f:
            data,values = qc(f,records[j])
        subjects.append(data)
        ys.append(values)
    return subjects,ys


def fit(records,drives,ys):
    traces = []
    for j in (0,1):
        for row in records[j]["rows"]:
            k = row["key"]
            if k in ys[j]:
                traces.append((row["step_pA"],ys[j][k],records[j]["mouse"],row["sweep"]))
    y = np.concatenate([v for _,v,*_ in traces])
    features = [m.features(drives[j][k]) for j in (0,1) for k in ys[j]]
    params = {name:m.affine(np.concatenate([f[name] for f in features]),y)
              for name in ("instant","filtered")}
    params["mean"] = float(y.mean())
    return params,traces


def forecast(records,drives,params,traces):
    subjects,predictions = [],[]
    for j in (2,3):
        rows,values = [],{}
        for key,x in drives[j].items():
            ys,nearest = m.forecast(x,params,traces)
            rows.append(dict(key=key,command_sha256=m.fingerprint(x),nearest=nearest,
                             predictions={arm:m.fingerprint(ys[arm]) for arm in m.ARMS}))
            values[key] = ys
        subjects.append(dict(mouse=records[j]["mouse"],rows=rows))
        predictions.append(values)
    return subjects,predictions


def summarize(subjects,labels,predictions):
    for subject,ys,outputs in zip(subjects,labels,predictions,strict=True):
        pairs = {arm:[] for arm in m.ARMS}
        for row in subject["rows"]:
            k = row["key"]
            if k not in ys:
                continue
            row["metrics"] = {}
            for arm in m.ARMS:
                pair = ys[k],outputs[k][arm]
                row["metrics"][arm] = m.accuracy([pair])
                pairs[arm].append(pair)
        metrics = subject["metrics"] = {k:m.accuracy(v) for k,v in pairs.items()}
        subject["delta_mV"] = metrics["filtered"]["rmse_mV"]-metrics["mean"]["rmse_mV"]
    averages = {}
    for arm in m.ARMS:
        averages[arm] = {}
        for field in ("rmse_mV","mean_error_mV","event_f1"):
            values = [s["metrics"][arm][field] for s in subjects]
            averages[arm][field] = None if None in values else sum(values)/len(subjects)
    return dict(animal_means=averages,delta_mV=sum(s["delta_mV"] for s in subjects)/len(subjects))


def packet(phase,subjects,previous,ready,**extra):
    report = dict(version="DB3",phase=phase,doi=m.DOI,profile=PROFILE,
                  hz=m.HZ,start_index=m.ONSET,samples=m.N,minimum_windows=3,
                  source=sha256(Path(__file__).read_bytes()).hexdigest(),
                  db2_source=sha256(Path(m.__file__).read_bytes()).hexdigest(),
                  prior_receipts=previous.copy(),subjects=subjects,
                  bns=None,spines=None,official=False,energy_j=None,**extra)
    if ready:
        return dict(report,status="complete")
    return dict(report,status="unavailable",reason="insufficient windows",voltage=None,events=None)


def gate(args,prior,i,report):
    if args.phase==PHASES[i] or report["status"]!="complete":
        return False
    key = PRIOR[i]
    pin = getattr(args,key+"_sha")
    m.verify(getattr(args,key),pin,report)
    prior[key] = pin
    return True


def evaluate(args):
    prior = {}
    records,drives = census(args.data)
    result = packet("census",records,prior,minimum(records,4))
    if not gate(args,prior,0,result):
        return result
    train,ys = labeled(args.data,records,(0,1))
    if not minimum(train,2):
        return packet("fit",train,prior,False)
    params,traces = fit(records,drives,ys)
    result = packet("fit",train,prior,True,coefficients=params)
    if not gate(args,prior,1,result):
        return result
    held,outputs = forecast(records,drives,params,traces)
    result = packet("predict",held,prior,True)
    if not gate(args,prior,2,result):
        return result
    must(args.phase=="score")
    test,ys = labeled(args.data,records,(2,3))
    if not minimum(test,2):
        return packet("score",test,prior,False)
    return packet("score",test,prior,True,**summarize(test,ys,outputs))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="phase",required=True)
    for i,phase in enumerate(PHASES):
        cmd = sub.add_parser(phase)
        cmd.add_argument("--data",required=True,type=Path)
        cmd.add_argument("--out",required=True,type=Path)
        for field in PRIOR[:i]:
            cmd.add_argument("--"+field,required=True,type=Path)
            cmd.add_argument("--"+field+"-sha",required=True)
    args = cli.parse_args()
    path = safe_path(args.out.parent)/args.out.name
    must(path.suffix==".json" and not path.exists() and not path.is_symlink())
    start = perf_counter()
    try:
        report = evaluate(args)
        must(perf_counter()-start<120)
    except META_ERRORS+(ImportError,OSError,RuntimeError) as exc:
        report = dict(version="DB3",phase=args.phase,status="unavailable",
                      reason=type(exc).__name__,voltage=None,events=None,
                      spines=None,bns=None,official=False)
    raw = canonical(report)+b"\n"
    with path.open("xb") as f:
        f.write(raw)
    print(report["phase"],report["status"],sha256(raw).hexdigest())
    return 0 if report["status"]=="complete" else 2


if __name__=="__main__":
    raise SystemExit(main())
