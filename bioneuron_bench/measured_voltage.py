"""DB2. Offline validation on four fixed, open mouse NWB assets, no score path."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from time import perf_counter

import numpy as np

from .bns13 import canonical, digest, loads, must
from .nec_release import regular, safe_path
from .science import specimen


DOI = "10.48324/dandi.001455/0.250625.2239"
# Asset, mouse, session, byte count, DANDI sha2-256. Fixed public split.
ASSETS = (
    ("f973c050-045b-4f48-a132-5a934477f65b", "1005590371", "1006178448", 23181346,
     "545341690b6f7b7e86f0e049f45ba4ca9b277197cac2271a7c004c95b68d6532"),
    ("97b9da4e-1e22-44cf-8e96-f130e516f673", "1005590381", "1006380781", 22964636,
     "b69363e61f3c60f248cfe16d3f29ea17a12a9bbc3a245686875ac2b0a542318c"),
    ("34b637ba-dfb0-4b63-8a61-ae7baf99c384", "1009188948", "1010665064", 32949736,
     "72839ff748540409a8644a1ad82dadbd35533d440b4531289801d3d9f4755f3c"),
    ("457f8194-8075-4fbd-ac8f-996410405b74", "1009188957", "1010965663", 29893037,
     "f94673c711bb68b0753ba1353db40f8b53c5fee5f6dc9ac4577d166bfae8fa2a"),
)
PROFILE = "X3LP_Rheo_DA_0"
HZ, N, ONSET = 50000, 10000, 1000
ARMS = ("mean","instant","filtered","delayed","retrieved")


def partition(assets):
    must(len(assets)==4)
    for k in (0,1,2,4):
        must(len({row[k] for row in assets})==4, "overlapping split")


def one(value):
    a = np.asarray(value)
    must(a.size==1)
    return a.item()


def number(value):
    v = one(value)
    must(type(v) in (int,float) and np.isfinite(v))
    return float(v)


def series(group,drive):
    must(group.attrs["neurodata_type"]==(
        "CurrentClampStimulusSeries" if drive else "CurrentClampSeries"))
    must("timestamps" not in group)
    t = group["starting_time"]
    must(t.attrs["unit"].lower()=="seconds" and number(t.attrs["rate"])==HZ)
    d = group["data"]
    must(d.ndim==1 and N<=len(d)<=2_000_000 and d.dtype.kind in "iuf")
    must(d.attrs["unit"]==("amperes" if drive else "volts"))
    scale = number(d.attrs["conversion"])
    offset = number(d.attrs.get("offset",0.))
    must(scale>0)
    return dict(start_s=number(t[()]), samples=len(d), scale=scale, offset=offset)


def physical(data,meta,factor):
    a = (data.astype("float64")*meta["scale"] + meta["offset"])*factor
    must(np.isfinite(a).all(), "invalid samples")
    return a


def groups(collection):
    selected = {}
    for g in collection.values():
        if g.attrs.get("stimulus_description")==PROFILE:
            k = one(g.attrs["sweep_number"])
            must(type(k) is int and k>=0 and k not in selected)
            selected[k] = g
    must(bool(selected), "absent stimulus profile")
    return selected


def boundaries(x):
    return np.r_[0,np.flatnonzero(np.diff(x)!=0)+1,len(x)]


def window(current):
    edge = boundaries(current)
    for a,b,c in zip(edge,edge[1:],edge[2:]):
        if b-a>=ONSET and c-b>=N-ONSET and current[b]-current[b-1]>1:
            return int(b-ONSET)
    return None


def fingerprint(array):
    must(array.shape==(N,) and np.isfinite(array).all())
    return sha256(np.asarray(array,dtype="<f8").tobytes()).hexdigest()


def read(file, labeled):
    """Drive-only mode never indexes acquisition or inspects voltage metadata."""
    stimuli = groups(file["stimulus/presentation"])
    include,exclude,records = [],[],[]
    for k,g in sorted(stimuli.items()):
        meta = series(g,True)
        x = physical(g["data"][:],meta,1e12)
        start = window(x)
        if start is None:
            exclude.append(k)
            continue
        drive = x[start:start+N].copy()
        include.append(dict(sweep=k,command=meta,first_sample=start,
                            baseline_pA=float(drive[0]),step_pA=float(drive[-1]-drive[0]),
                            command_sha256=fingerprint(drive)))
        records.append((drive,None,None))
    must(bool(records),"no qualifying current pulse")
    if labeled:
        responses = groups(file["acquisition"])
        must(set(responses)==set(stimuli), "unpaired sweeps")
        for i,row in enumerate(include):
            k = row["sweep"]
            response = responses[k]
            mv = series(response,False)
            for field in ("start_s","samples"):
                must(row["command"][field]==mv[field],"unaligned series")
            must(stimuli[k]["electrode"]==response["electrode"],"electrode mismatch")
            start = row["first_sample"]
            y = physical(response["data"][start:start+N],mv,1e3)
            must(len(y)==N and np.max(np.diff(boundaries(y)))<1000,
                 "missing or flat response interval")
            records[i] = records[i][0],y,mv
    return dict(windows=include,without_qualifying_pulse=exclude),records


def load(root,j,labeled):
    import h5py
    uid,mouse,session,size,sha = ASSETS[j]
    raw = regular(safe_path(Path(root)/(uid+".nwb")),size)
    must(len(raw)==size and sha256(raw).hexdigest()==sha,"unverified file")
    with h5py.File(BytesIO(raw),"r") as data:
        must(one(data["general/subject/subject_id"][()]).decode()==mouse)
        receipt,records = read(data,labeled)
        receipt.update(asset=uid,mouse=mouse,session=session,nwb=str(data.attrs["nwb_version"]),
                       sha256=sha)
    return receipt,records


def measured(y,mv):
    return dict(voltage=mv,response_sha256=fingerprint(y))


def features(drive):
    must(window(drive)==0 and len(drive)==N)
    # Closed-form causal exponential for this single step only.
    z = (drive[-1]-drive[0])*(-np.expm1(-np.maximum(np.arange(N)-ONSET,0)/1000.))
    return {"instant":drive-drive[0],"filtered":z}


def affine(x,y):
    a = x-x.mean()
    slope = float(np.dot(a,y-y.mean())/np.dot(a,a))
    return dict(intercept_mV=float(y.mean()-slope*x.mean()),mV_per_pA=slope)


def envelope(phase):
    return dict(version="DB2",doi=DOI,phase=phase,status="complete",
                profile=PROFILE,hz=HZ,samples=N,onset=ONSET,
                source=sha256(Path(__file__).read_bytes()).hexdigest(),
                partition_sha256=digest(ASSETS),official=False,bns=None,spines=None)


def fit(root):
    meta,bank = [],[]
    for j in (0,1):
        record,traces = load(root,j,True)
        for row,(x,y,mv) in zip(record["windows"],traces,strict=True):
            row.update(measured(y,mv))
            bank.append((float(x[-1]-x[0]),y,record["mouse"],row["sweep"]))
        meta.append(record)
    y = np.concatenate([r[1] for r in bank])
    aa = np.asarray([s for s,*_ in bank])[:,None]
    shape = features(np.r_[np.zeros(ONSET),np.full(N-ONSET,2.)])
    params = {k:affine((aa*(v/2)).ravel(),y) for k,v in shape.items()}
    params["mean"] = float(y.mean())
    return dict(**envelope("fit"),subjects=meta,coefficients=params),bank


def forecast(x,params,bank):
    designs = features(x)
    designs["delayed"] = np.r_[np.zeros(ONSET),designs["filtered"][:-ONSET]]
    step = float(x[-1]-x[0])
    closest = min(bank,key=lambda r:abs(r[0]-step))
    ys = {"mean":np.full(N,params["mean"]),"retrieved":closest[1].copy()}
    for k,v in designs.items():
        p = params["filtered" if k=="delayed" else k]
        ys[k] = p["intercept_mV"] + p["mV_per_pA"]*v
    return ys,dict(mouse=closest[2],sweep=closest[3],step_difference_pA=abs(closest[0]-step))


def predict(root,cal,bank,pin):
    subjects, outputs = [],[]
    for j in (2,3):
        data,records = load(root,j,False)
        subjects.append(data)
        predictions = []
        for row,(x,empty,mv) in zip(data["windows"],records,strict=True):
            must(empty is None and mv is None)
            ys,nearest = forecast(x,cal["coefficients"],bank)
            row.update(predictions={k:fingerprint(ys[k]) for k in ARMS},nearest=nearest)
            predictions.append(ys)
        outputs.append(predictions)
    return dict(**envelope("predict"),fit_sha256=pin,subjects=subjects),outputs


def accuracy(pairs):
    d = specimen([(y,p,HZ) for y,p in pairs])
    rates = {k:d[k] for k in ("samples","reference","predicted","paired","event_f1","rmse_mV")}
    if not rates["reference"]:
        rates["event_f1"] = None
    rates["mean_error_mV"] = float(np.mean([np.mean(p-y) for y,p in pairs]))
    return rates


def score(root,locked,outputs,pin):
    subjects = []
    for j,subject,estimates in zip((2,3),locked["subjects"],outputs,strict=True):
        data,records = load(root,j,True)
        evaluated = {k:[] for k in ARMS}
        for row,(x,y,mv),prev,ys in zip(data["windows"],records,subject["windows"],
                                        estimates,strict=True):
            must(canonical(row)==canonical({k:prev[k] for k in row}))
            row.update(measured(y,mv))
            row["metrics"] = {}
            for k in ARMS:
                must(fingerprint(ys[k])==prev["predictions"][k])
                evaluated[k].append((y,ys[k]))
                row["metrics"][k] = accuracy([(y,ys[k])])
        data["metrics"] = {k:accuracy(v) for k,v in evaluated.items()}
        data["delta_mV"] = data["metrics"]["filtered"]["rmse_mV"]-data["metrics"]["mean"]["rmse_mV"]
        subjects.append(data)
    averages = {}
    for arm in ARMS:
        averages[arm] = {}
        for field in ("rmse_mV","mean_error_mV","event_f1"):
            vals = [s["metrics"][arm][field] for s in subjects]
            averages[arm][field] = None if None in vals else sum(vals)/len(vals)
    return dict(**envelope("score"),prediction_sha256=pin,subjects=subjects,animal_means=averages,
                delta_mV=sum(s["delta_mV"] for s in subjects)/len(subjects))


def verify(path,pin,data):
    raw = regular(safe_path(path),2**20)
    must(sha256(raw).hexdigest()==pin and canonical(data)+b"\n"==raw,
         "receipt digest or reconstruction mismatch")


def evaluate(args):
    partition(ASSETS)
    cal,bank = fit(args.data)
    if args.phase=="fit":
        return cal
    verify(args.fit,args.fit_sha,cal)
    locked,outputs = predict(args.data,cal,bank,args.fit_sha)
    if args.phase=="predict":
        return locked
    must(args.phase=="score")
    verify(args.predictions,args.prediction_sha,locked)
    return score(args.data,locked,outputs,args.prediction_sha)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest="phase",required=True)
    for phase in ("fit","predict","score"):
        cmd = cmds.add_parser(phase)
        cmd.add_argument("--data",type=Path,required=True)
        cmd.add_argument("--out",type=Path,required=True)
        if phase!="fit":
            cmd.add_argument("--fit",type=Path,required=True)
            cmd.add_argument("--fit-sha",required=True)
        if phase=="score":
            cmd.add_argument("--predictions",type=Path,required=True)
            cmd.add_argument("--prediction-sha",required=True)
    args = cli.parse_args()
    target = safe_path(args.out.parent)/args.out.name
    must(target.suffix==".json" and not target.exists() and not target.is_symlink())
    start = perf_counter()
    try:
        report = evaluate(args)
        must(perf_counter()-start<120)
    except (ImportError, ValueError, AttributeError, KeyError, TypeError, OSError, RuntimeError,
            OverflowError, IndexError, ArithmeticError) as exc:
        report = dict(version="DB2",phase=args.phase,status="unavailable",reason=type(exc).__name__,
                      voltage=None,events=None,spines=None,bns=None,official=False)
    raw = canonical(report)+b"\n"
    with target.open("xb") as f:
        f.write(raw)
    print(report["status"],sha256(raw).hexdigest())
    return 0 if report["status"]=="complete" else 2


if __name__=="__main__":
    raise SystemExit(main())
