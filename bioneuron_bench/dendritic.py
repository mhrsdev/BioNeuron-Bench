"""Synthetic DB1 site-addressing and superposition assay. No scoring path."""
import argparse
from functools import partial
from hashlib import sha256
from importlib.resources import files
from itertools import product
from pathlib import Path
from time import perf_counter

import numpy as np
import psutil

from .api import Unsupported
from .bns13 import canonical, digest, loads, must
from .engine import interval
from .nec_release import regular, safe_path


ARMS = ("linear","site_minus","branch_minus","branch_plus","pool_minus","pool_plus","alias")
PLACEMENT = ("repeat","sibling","other")
LAGS = (0,3,15)
DOSES = tuple(product((.5,1.),repeat=2))
STRATA = tuple(product(PLACEMENT,LAGS,DOSES))
FIELDS = ("branch_onset","branch_peak_abs","branch_area",
          "final_onset","final_peak_abs","final_area")
EPS = 1e-10


def protocol(index):
    rng = np.random.default_rng([794123,index])
    tau = float(rng.uniform(4,8))
    bits = rng.integers(2,size=4).tolist()
    return tau,[2*(1-i//2)+k for i,k in enumerate(bits)]


def simulation(tau,pulses,*,mode):
    """All quantities except onset, sampling interval and tau are dimensionless."""
    must(mode in ARMS)
    t = np.arange(121)*.5
    sites = np.zeros((4,121))
    for i,onset,amplitude in pulses:
        dt = t-onset
        index = i-i%2 if mode=="alias" else i
        sites[index] += np.where(dt>=0,amplitude*np.exp(-dt/tau),0.)

    def apply(level,x):
        if mode.startswith(level+"_"):
            return x + (.5 if mode.endswith("plus") else -.5)*np.maximum(0.,x-1)
        return x

    sites = apply("site",sites)
    branches = apply("branch",sites.reshape(2,2,121).sum(axis=1))
    soma = apply("pool",branches.sum(axis=0))
    return np.vstack((sites,branches,soma))


def response(adapter,tau,pulses):
    data = np.asarray(adapter(tau,pulses))
    if data.shape!=(7,121) or data.dtype.kind not in "iuf":
        raise Unsupported("need all seven ordered numeric channels at 121 sample times")
    data = data.astype("<f8",copy=True)
    must(np.isfinite(data).all() and np.max(np.abs(data)) < 1e9)
    return data


def stats(r,tick):
    return [float(r[tick]),float(np.abs(r).max()),float(.5*r.sum())]


def observe(adapter,index, *, check_mode=None):
    tau,others = protocol(index)
    original,isolated = sha256(),sha256()
    calls = 0

    def read(pulses):
        nonlocal calls
        calls += 1
        y = response(adapter,tau,pulses)
        original.update(y.tobytes())
        return y

    baseline = read(())
    must(np.array_equal(baseline,read(())), "unstable initial state")
    singles = {}
    addressed = 0
    for i,lag,amp in product(range(4),LAGS,(.5,1.)):
        pulse = (i,10+lag,amp)
        single = read((pulse,))-baseline
        must(np.max(np.abs(single[:,:2*pulse[1]])) <= EPS, "pre-event response")
        isolated.update(single.tobytes())
        singles[pulse] = single
        active = np.flatnonzero(np.max(np.abs(single[:4]),axis=1)>EPS)
        addressed += int(active.tolist()==[i])

    changed,isolated_count = 0,0
    cache = {}
    sums = []
    for placement,lag,(a,b) in STRATA:
        group = []
        for i in range(4):
            j = {"repeat":i,"sibling":i^1,"other":others[i]}[placement]
            pulses = ((i,10,a),(j,10+lag,b))
            y = read(pulses)
            must(np.array_equal(y,read(pulses)), "nondeterministic pair")
            must(np.max(np.abs(y-read(pulses[::-1])))<=EPS, "arrival-list order affected response")
            y -= baseline
            at = 2*(10+lag)
            must(np.max(np.abs(y[:,:at]-singles[pulses[0]][:,:at]))<=EPS,
                 "second pulse affected the past")
            residual = y-singles[pulses[0]]-singles[pulses[1]]
            br = 4+i//2
            group.append(stats(residual[br],at)+stats(residual[6],at))
            key = (placement,lag,i)
            cache[key,a,b] = y[:4].copy()
            for position,addr in enumerate((i,j)):
                if (a,b)[position] != 1.:
                    continue
                previous = cache[key,.5,b] if position==0 else cache[key,a,.5]
                delta = np.max(np.abs(y[:4]-previous),axis=1)
                changed += int(delta[addr]>EPS)
                isolated_count += int(np.all(np.delete(delta,addr)<=EPS))
            if check_mode is not None:
                validate_curve(check_mode,placement,residual,br,at,tau,a,b,lag)
        sums.append(np.mean(group,axis=0).tolist())
    must(np.array_equal(baseline,read(())), "resting trace changed")
    must(calls==459 and len(sums)==36)
    primary = (sums[STRATA.index(("sibling",0,(1.,1.)))][3]-
               sums[STRATA.index(("other",0,(1.,1.)))][3])
    return dict(index=index,tau_ms=tau,other=others,calls=calls,
                measurements=sums,addressed=addressed,changed=changed,isolated=isolated_count,
                primary=primary,trace_sha256=original.hexdigest(),single_sha256=isolated.hexdigest())


def validate_curve(mode,place,r,branch,at,tau,a,b,lag):
    # Single-pulse nonlinear term vanishes below or at one.
    excess = np.zeros(121)
    excess[at:] = .5*np.maximum(0.,(a*np.exp(-lag/tau)+b)*
                                 np.exp(-np.arange(121-at)*.5/tau)-1)
    if mode.endswith("minus"):
        excess *= -1
    local = (mode=="site_minus" and place=="repeat" or
             mode.startswith("branch_") and place!="other")
    final = local or mode.startswith("pool_")
    must(np.max(np.abs(r[branch]-(excess if local else 0)))<=EPS)
    must(np.max(np.abs(r[6]-(excess if final else 0)))<=EPS)


def assess(adapter,mode=None):
    start = perf_counter()
    proc = psutil.Process()
    rss = 0
    draws = []
    for index in range(20):
        draws.append(observe(adapter,index,check_mode=mode))
        rss = max(rss,proc.memory_info().rss)
        must(perf_counter()-start<120)
    primary = interval([r["primary"] for r in draws])
    contrasts = []
    for lag in LAGS:
        for dose in DOSES:
            s,o = [STRATA.index((place,lag,dose)) for place in ("sibling","other")]
            contrasts.append([interval([r["measurements"][s][i]-r["measurements"][o][i]
                                        for r in draws]) for i in (0,3)])
    return dict(draws=draws,primary=primary,contrasts=contrasts,
                sampled_rss=rss,seconds=perf_counter()-start)


def envelope():
    return dict(version="DB1",response_units="arbitrary",time_units="ms",dt=.5,
                score=None,official=False,biological_fidelity="unverified",
                energy_j=None,gpu=None,physical_ops=None,
                strata=STRATA,fields=FIELDS,single_tests_per_draw=24,
                dose_tests_per_draw=144)


def write(path,data):
    path = Path(path)
    must(path.suffix==".json")
    target = safe_path(path.parent)/path.name
    must(not target.is_symlink())
    with target.open("xb") as f:
        f.write(canonical(data)+b"\n")


def adapter_cli(adapter,source):
    """Explicit trusted Python callback. Never dynamically load code from a path."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    try:
        code = regular(safe_path(source),2**20)
        result = assess(adapter)
        must(code==regular(safe_path(source),2**20))
        write(args.out, dict(**envelope(),result=result,source=sha256(code).hexdigest()))
        print("Local synthetic response diagnostic. No biological score.")
        return 0
    except (Unsupported,ValueError,TypeError,ArithmeticError,OSError) as exc:
        print(f"Unsupported or invalid response ({type(exc).__name__}). No score.")
        return 2


def starter():
    return files("bioneuron_bench").joinpath("dendritic_starter.py").read_bytes()


def calibration(external):
    start = perf_counter()
    arms = {}
    for name in ARMS:
        arm = assess(partial(simulation,mode=name),name)
        expected = {"branch_plus":.5,"branch_minus":-.5}.get(name,0.)
        for row in arm["draws"]:
            must(abs(row["primary"]-expected)<=EPS)
            if name=="alias":
                even = sum(i%2==0 for i in row["other"])
                must(row["addressed"]==12 and row["changed"]==row["isolated"]==60+6*even)
            else:
                must(row["addressed"]==24 and row["changed"]==row["isolated"]==144)
                if arms:
                    must(row["single_sha256"]==arms["linear"]["draws"][row["index"]]["single_sha256"])
        arms[name] = arm
        must(perf_counter()-start<120)
    ref = arms["branch_plus"]
    payload = loads(regular(safe_path(external),2**20))
    original = sha256(starter()).hexdigest()
    ext = payload["result"]
    must(set(ext)==set(ref) and type(ext["seconds"]) in (int,float) and 0<ext["seconds"]<120)
    must(type(ext["sampled_rss"]) is int and ext["sampled_rss"]>0)
    expected = dict(ref,seconds=ext["seconds"],sampled_rss=ext["sampled_rss"])
    must(canonical(payload)==canonical(dict(**envelope(),source=original,result=expected)),
         "expected unchanged starter results")
    return dict(**envelope(),arms=arms,external=dict(source=original,
                result_sha256=digest(payload),matched="branch_plus",
                sampled_rss=ext["sampled_rss"],seconds=ext["seconds"]),
                seconds=perf_counter()-start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True,dest="command")
    commands.add_parser("init").add_argument("file",type=Path)
    cmd = commands.add_parser("panel")
    cmd.add_argument("--external",type=Path,required=True)
    cmd.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    if args.command=="init":
        must(args.file.suffix==".py" and args.file.name not in ("__main__.py","__init__.py"))
        path = safe_path(args.file.parent)/args.file.name
        must(not path.is_symlink())
        with path.open("xb") as f:
            f.write(starter())
        print("Inspect this trusted example before execution.")
    else:
        write(args.out,calibration(args.external))


if __name__=="__main__":
    main()
