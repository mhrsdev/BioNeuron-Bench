"""In-process development runner for trusted adapters."""
import hashlib
import json
import platform
import sys
from time import perf_counter_ns as tick, process_time_ns

import numpy as np
import psutil

from .api import Unsupported
from .tasks import AXES, LEVELS, MECHANISMS, generate

PROC = psutil.Process()
FIELDS = ("neurons","synapses","trainable_parameters","state_bytes","compartments",
          "model_bytes","operations","synaptic_events","dense_macs","precision")


def interval(values):
    a = np.asarray(values,dtype=float)
    if a.ndim!=1 or len(a)<5 or not np.isfinite(a).all():
        raise ValueError("five or more independent finite observations required")
    resampled = np.random.default_rng(271828).choice(a,size=(10000,len(a)))
    bounds = np.quantile(resampled.mean(1),[.025,.975])
    return {"mean":float(a.mean()),"low":float(bounds[0]),"high":float(bounds[1])}


def seed_pair(axis,level,index):
    data = int(np.random.SeedSequence([153,AXES.index(axis),level,index]).generate_state(1)[0])
    model = int(np.random.SeedSequence([917,index]).generate_state(1)[0])
    return data,model


def env():
    return dict(python=platform.python_version(),os=platform.system(),machine=platform.machine(),
                numpy=np.__version__,psutil=psutil.__version__,logical_cpus=psutil.cpu_count(),
                ram_bytes=psutil.virtual_memory().total,available_bytes=psutil.virtual_memory().available,
                gpu_device=None,framework="in-process CPU wall, batch 1",trusted_only=True,
                supported_python=sys.version_info>=(3,10))


def timing(ns):
    if not ns:
        return None
    a = np.array(ns)*1e-6
    return dict(count=len(ns),mean_ms=float(a.mean()),p50_ms=float(np.median(a)),
                p95_ms=float(np.percentile(a,95)),p99_ms=float(np.percentile(a,99)),
                total_ms=float(a.sum()))


def outcome(y,p,classes):
    K = classes
    if type(K) is not int or not 2<=K<=1024 or len(y)!=len(p) or not len(y):
        raise ValueError("invalid dimensions")
    for v in (y,p):
        if any(not isinstance(a,(int,np.integer)) or isinstance(a,bool) or not 0<=a<K for a in v):
            raise ValueError("invalid class index")
    mat = np.bincount(K*np.asarray(y,dtype=int)+np.asarray(p,dtype=int),
                      minlength=K*K).reshape(K,K)
    if np.any(mat.sum(1)==0):
        raise ValueError("missing query class")
    ba = float((mat.diagonal()/mat.sum(1)).mean())
    return dict(matrix=mat.tolist(),balanced_accuracy=ba,chance=1/K,
                accuracy=float(np.trace(mat)/mat.sum()),quality=max(0.,(ba-1/K)/(1-1/K)))


def observe(model,x,k):
    ready = tick()
    p = model.predict(x)
    sync = getattr(model,"synchronize",None)
    if sync:
        sync()
    if type(p) is bool or not isinstance(p,(int,np.integer)) or not 0<=p<k:
        raise ValueError("invalid class")
    return int(p),tick()-ready


def exercise(factory,stream,model_seed,width,classes=2,feedback=True):
    if type(feedback)!=bool or type(width)!=int or width<1 or type(classes)!=int or not 2<=classes<=1024:
        raise ValueError("invalid schedule")
    model = factory()
    before = tick()
    model.reset(model_seed,width,classes)
    startup = tick()-before
    ns,wall,updates,rows,y,p = [],[],[],[],[],[]
    rss = PROC.memory_info().rss
    digest = hashlib.sha256()
    start,cpu = tick(),process_time_ns()
    for i,t in enumerate(stream):
        entry = tick()
        x = np.array(t.x,dtype=np.float64,copy=True)
        if (not isinstance(t.target,(int,np.integer)) or isinstance(t.target,bool)
                or type(t.feedback)!=bool or type(t.score)!=bool or not isinstance(t.phase,str)):
            raise ValueError("invalid target or flags")
        if x.shape!=(width,) or not np.isfinite(x).all() or not 0<=t.target<classes:
            raise ValueError("invalid trial")
        x.flags.writeable = False
        predicted,elapsed = observe(model,x,classes)
        end = tick()-entry
        ns.append(elapsed)
        wall.append(end)
        if t.score:
            y.append(t.target)
            p.append(predicted)
        digest.update(np.asarray(t.x,dtype='<f8').tobytes())
        digest.update(f"/{t.target}/{t.phase}/{int(t.feedback)}/{int(t.score)}".encode())
        learn = t.feedback and feedback
        rows.append([i,t.phase,predicted,int(t.target),int(t.score),int(learn),elapsed,end])
        if learn:
            s = tick()
            model.learn(np.array(t.x,copy=True),t.target)
            sync = getattr(model,"synchronize",None)
            if sync:
                sync()
            updates.append(tick()-s)
        rows[-1].append(updates[-1] if learn else None)
        if i%32==0:
            rss=max(rss,PROC.memory_info().rss)
    duration,cpu = tick()-start,process_time_ns()-cpu
    declared = getattr(model,"resources",dict)()
    metrics = {k:declared.get(k) for k in FIELDS}
    for k,v in metrics.items():
        if v is None:
            continue
        if k=="precision":
            if v not in ("float16","float32","float64","bfloat16","int8","int16","int32","mixed"):
                raise ValueError("invalid precision")
        elif type(v) not in (int,float) or not np.isfinite(v) or v<0:
            raise ValueError("invalid cost")
    json.dumps(metrics,allow_nan=False)
    return dict(**outcome(y,p,classes),rows=rows,reset_ns=startup,ready=timing(ns),
                end_to_end=timing(wall),update=timing(updates),stream_hash=digest.hexdigest(),
                examples_s=len(rows)*1e9/duration,cpu_s=cpu*1e-9,cpu_core_percent=100*cpu/duration,
                rss_sampled_bytes=max(rss,PROC.memory_info().rss),gpu_percent=None,vram_peak=None,
                joules_inference=None,joules_learning=None,resources=metrics,verified_cost=False)


def run(model_factory,*,axes=None,levels=None,seeds=5,out=None,name="custom",feedback=True,
        official=False):
    if type(feedback)!=bool or not isinstance(name,str):
        raise ValueError("invalid feedback mode or name")
    if official:
        raise PermissionError("no public judge or official certificates")
    if type(seeds)!=int or not 5<=seeds<=100:
        raise ValueError("use 5–100 independent seeds")
    axes = tuple(AXES if axes is None else axes)
    levels = tuple(range(1,8) if levels is None else levels)
    if not axes or not levels or len(set(axes))!=len(axes) or len(set(levels))!=len(levels):
        raise ValueError("empty or duplicate tasks")
    if not set(axes)<=set(AXES) or not all(type(k)==int and 1<=k<=7 for k in levels):
        raise ValueError("invalid exercise")
    results = []
    for axis in axes:
        for level in levels:
            for i in range(seeds):
                data,init = seed_pair(axis,level,i)
                for width in ((16,64,256) if axis=="scalability" else (16,)):
                    result = dict(axis=axis,level=level,index=i,data_seed=data,model_seed=init,width=width)
                    try:
                        if axis in MECHANISMS:
                            raise Unsupported("requires independent direct observations")
                        trials = generate(axis,level,data,width)
                        result.update(exercise(model_factory,trials,init,width,feedback=feedback))
                        result["status"]="tested"
                    except Unsupported as e:
                        result.update(status="unsupported",reason=str(e))
                    except Exception as e:
                        result.update(status="failed",reason=type(e).__name__)
                    results.append(result)
    config=dict(name=name,axes=axes,levels=levels,seeds=seeds,feedback=feedback)
    pairs=[[r["data_seed"],r["model_seed"]] for r in results]
    block = [r for r in results if r["axis"] in AXES[:19]]
    index = None
    if block and all(r["status"]=="tested" for r in block):
        index = interval([1000*np.mean([r["quality"] for r in block if r["index"]==i])
                          for i in range(seeds)])
    report = dict(config=config,environment=env(),results=results,
                  seed_commitment=hashlib.sha256(json.dumps(pairs).encode()).hexdigest(),
                  status="public draft",official=False,partial_predictive_index=index,
                  scores={k:None for k in ("cognitive","biological","efficiency","scalability")})
    if out is not None:
        from .reports import write
        write(report,out)
    return report
