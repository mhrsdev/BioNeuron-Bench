"""EM1 direct-child metering on fixed trusted public workloads."""
import argparse
import csv
import hashlib
import math
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
import tempfile
import time

# Isolated child loads only its own installed package or the same source checkout.
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import psutil
from bioneuron_bench import nec, nec_release
from bioneuron_bench.bns13 import canonical, digest, loads, must
from bioneuron_bench.nec_world import schedule


BLOCK = ("idle","cpu","resident","nec")
MIB = 2**20
CAP = 512*MIB
CLOCK = time.perf_counter_ns
PERIOD = .005


def identity():
    """Fixed trusted code only, never a participant path."""
    return digest([hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   nec_release.implementation()])


def work(name, fixture):
    if name == "idle":
        time.sleep(.15)
        return {"duration_ms":150}
    if name == "resident":
        allocation = bytearray(32*MIB)
        for i in range(0,len(allocation),4096):
            allocation[i] = 1
        time.sleep(.15)
        return {"touched":sum(allocation[::4096])}
    if name == "cpu":
        buffer = bytes(MIB)
        h = hashlib.sha256()
        for _ in range(256):
            h.update(buffer)
        return {"iterations":256, "digest":h.hexdigest()}
    if name == "rg1":
        must(fixture is not None)
        code, info = nec_release.execute(Path(fixture["bundle"]),Path(fixture["trust"]),fixture["pin"])
        must(code==3 and info["scope"]=="fixture" and info["candidate"] is None)
        return {"gate":digest(info), "ticks":info["resources"]["ticks"]}
    must(name=="nec")
    fingerprints = []
    ticks = live = operations = 0
    for world in range(160,165):
        events = schedule(world)
        for arm in "AB":
            rows = nec.evaluate(events,arm,world)
            ticks += len(rows)
            live += rows[-1]["live_index"]
            operations += sum(r["ops"] for r in rows)
            fingerprints.append((world,arm,nec.digest(events),digest([
                [r["prediction"],r["confidence"],r["correct"],r["ops"]] for r in rows])))
    return dict(digest=digest(fingerprints),ticks=ticks,live=live,operations=operations)


def interpreter():
    """Avoid the Windows venv process redirector. No import paths from CLI or environment."""
    if os.name != "nt" or sys.prefix == sys.base_prefix:
        return [sys.executable,"-I","-B"]
    import sysconfig
    active = Path(sys.prefix).resolve(strict=True)
    expected = (active/"Lib"/"site-packages").resolve(strict=True)
    must(expected.is_relative_to(active) and (active/"pyvenv.cfg").is_file())
    must(Path(sys.executable).resolve(strict=True).is_relative_to(active))
    must(all(Path(sysconfig.get_path(k)).resolve(strict=True)==expected for k in ("purelib","platlib")))
    base = Path(sys._base_executable).resolve(strict=True)
    must(base.is_relative_to(Path(sys.base_prefix).resolve(strict=True)))
    must(all(Path(m.__file__).resolve(strict=True).is_relative_to(expected) for m in (np,psutil)))
    return [str(base),"-I","-B","-S","-c",
            "import runpy,sys;sys.path.append("+repr(str(expected))+");"
            "runpy.run_path(sys.argv.pop(1),run_name='__main__')"]


def launch(folder):
    return [*interpreter(),str(Path(__file__).resolve()),"--worker",str(folder)]


def handshake(pid):
    return canonical([pid,platform.python_implementation(),sys.version,sys.platform,
                      np.__version__,psutil.__version__,identity()])


def child(folder):
    name, fixture = loads((folder/"request").read_bytes())
    if name=="identity_only":
        (folder/"init").write_bytes(handshake(os.getpid()))
        (folder/"init").rename(folder/"ready")
        for _ in range(1000):
            if (folder/"release").exists():
                return
            time.sleep(.01)
        raise RuntimeError("probe timeout")
    (folder/"init").write_bytes(handshake(os.getpid()))
    (folder/"init").rename(folder/"ready")
    for key in ("start","release"):
        end = time.monotonic()+90
        while not (folder/key).exists():
            must(time.monotonic()<end)
            time.sleep(.001)
        if key=="start":
            payload = canonical(work(name,fixture))
            (folder/"tmp").write_bytes(payload)
            (folder/"tmp").rename(folder/"done")


def high_water(process, mem):
    if hasattr(mem,"peak_wset"):
        return int(mem.peak_wset)
    if sys.platform.startswith("linux"):
        try:
            lines = Path(f"/proc/{process.pid}/status").read_text(encoding="ascii").splitlines()
            value = next(x for x in lines if x.startswith("VmHWM:"))
            return int(value.split()[1])*1024
        except (OSError, ValueError, StopIteration):
            pass
    return None


def snapshot(process, barrier=False):
    before = CLOCK()
    mem = process.memory_info()
    must(0 < mem.rss < CAP, "RSS guard")
    must(not process.children(), "unexpected child process")
    point = dict(t=before,rss=mem.rss)
    if barrier:
        io = None
        try:
            raw = process.io_counters()
            if min(raw.read_bytes,raw.write_bytes)>=0:
                io = [raw.read_bytes,raw.write_bytes]
        except (psutil.AccessDenied,AttributeError,NotImplementedError):
            pass
        times = process.cpu_times()
        point.update(io=io,cpu=[times.user,times.system],hwm=high_water(process,mem))
    return point


def delta(a,b):
    if a is None or b is None:
        return [None,None]
    must(len(a)==len(b)==2 and all(0<=x<=y and math.isfinite(y) for x,y in zip(a,b)))
    return [y-x for x,y in zip(a,b)]


def metrics(start, ready, release, points, stop, finish, observer):
    must(points and start<=ready["t"]<=release<stop<=finish and observer>=0)
    last = points[-1]
    must("cpu" in last and "cpu" in ready)
    series = [ready,*points]
    must(all(0 < v["rss"] < CAP for v in series))
    gaps = [(b["t"]-a["t"])/1e6 for a,b in zip(series,series[1:])]
    must(min(gaps)>=0 and release<=points[0]["t"]<=last["t"]<=stop)
    user,kernel = delta(ready["cpu"],last["cpu"])
    must(user is not None)
    reads,writes = delta(ready["io"],last["io"])
    high = max(v["rss"] for v in series)
    return dict(ready_ms=(release-start)/1e6, work_ms=(stop-release)/1e6,
                launch_exit_ms=(finish-start)/1e6, samples=len(series), max_gap_ms=max(gaps),
                ready_rss=ready["rss"], work_peak_rss=high, end_rss=last["rss"],
                growth=high-ready["rss"], os_hwm=last["hwm"], user_s=user,kernel_s=kernel,
                cpu_s=user+kernel,cpu_to_end_s=sum(last["cpu"]),observer_cpu_s=observer,
                read_bytes=reads, write_bytes=writes)


def check_work(name, result):
    if name=="idle":
        must(result == {"duration_ms":150})
    elif name=="resident":
        must(result=={"touched":8192})
    elif name=="cpu":
        must(result["iterations"]==256 and len(result["digest"])==64)
    elif name=="rg1":
        must(result["ticks"]==257380 and len(result["gate"])==64)
    else:
        must(name=="nec" and result["ticks"]>result["live"]>0 and result["operations"]>0
             and len(result["digest"])==64)


def trial(name, index, fixture, deadline):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    with tempfile.TemporaryDirectory(prefix="em1-") as location:
        folder = Path(location)
        (folder/"request").write_bytes(canonical([name,fixture if name=="rg1" else None]))
        command = launch(folder)
        before = time.process_time()
        start = CLOCK()
        process = subprocess.Popen(command, cwd=folder, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            probe = psutil.Process(process.pid)
            startup = []
            points = []
            for key, target in (("ready",startup),("done",points)):
                while not (folder/key).exists():
                    must(process.poll() is None and time.monotonic()<deadline, "timeout or child error")
                    target.append(snapshot(probe))
                    time.sleep(PERIOD)
                must(time.monotonic()<deadline)
                if key=="ready":
                    must((folder/"ready").read_bytes()==handshake(process.pid),"identity")
                    ready = snapshot(probe,True)
                    release = CLOCK()
                    (folder/"start").touch()
                else:
                    points.append(snapshot(probe,True))
                    stop = CLOCK()
            (folder/"release").touch()
            must(process.wait(timeout=5)==0)
            finish = CLOCK()
            observer = time.process_time()-before
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=5)
        result = loads((folder/"done").read_bytes())
        check_work(name,result)
        values = metrics(start,ready,release,points,stop,finish,observer)
        total_peak = max([values["work_peak_rss"]]+[p["rss"] for p in startup])
        return dict(block=index,name=name,process_peak_rss=total_peak,
                    startup_samples=len(startup),receipt=digest(result),activity=result,**values)


def order(i):
    n = i % len(BLOCK)
    return BLOCK[n:]+BLOCK[:n]


def aggregate(rows):
    names = [k for i in range(5) for k in order(i)]
    must([r["name"] for r in rows]==names)
    must([r["block"] for r in rows]==[i for i in range(5) for _ in BLOCK])
    groups = {k:[r for r in rows if r["name"]==k] for k in BLOCK}
    summary = {}
    for k, records in groups.items():
        must(len({r["receipt"] for r in records})==1,"workload changed")
        summary[k] = {}
        for field in ("ready_ms","work_ms","launch_exit_ms","cpu_s","observer_cpu_s",
                      "process_peak_rss","growth","max_gap_ms","samples"):
            x = [r[field] for r in records]
            summary[k][field] = dict(median=median(x),low=min(x),high=max(x))
    cpu = [x["cpu_s"]-y["cpu_s"] for x,y in zip(groups["cpu"],groups["idle"])]
    resident = [x["growth"]-y["growth"] for x,y in zip(groups["resident"],groups["idle"])]
    return dict(summary=summary,cpu_delta_s=cpu,resident_delta_bytes=resident,
                sensitivity_pass=median(cpu)>=.020 and median(resident)>=16*MIB)


def run(fixture=None):
    deadline = time.monotonic()+166
    rows = [trial(k,i,None,deadline) for i in range(5) for k in order(i)]
    summary = aggregate(rows)
    verifier = trial("rg1",5,fixture,deadline) if fixture else None
    return dict(version="EM1", official=False, candidate=None,bns=None, joules=None,
                gpu=None, hardware_operations=None, implementation_sha256=identity(),
                machine=dict(os=platform.system(),arch=platform.machine(),python=platform.python_version(),
                             psutil=psutil.__version__,numpy=np.__version__),
                rows=rows,rg1=verifier,**summary)


def export(record,out):
    out.mkdir(parents=True,exist_ok=False)
    (out/"meter.json").write_bytes(canonical(record)+b"\n")
    data = record["rows"]+([record["rg1"]] if record["rg1"] else [])
    with (out/"trials.csv").open("x",encoding="utf8",newline="") as f:
        writer = csv.DictWriter(f,[k for k in data[0] if k!="activity"],extrasaction="ignore",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    lines = ["# EM1 · Direct process measurements","",
             "Sensitivity controls "+("passed." if record["sensitivity_pass"] else "failed. "
             "Do not interpret timing or memory results on this host."),
             "Fresh processes, five paired blocks. No participant ranking or official score.",
             "Median [minimum, maximum]. Wall is in ms, CPU in seconds, RSS in bytes.",
             "Energy, GPU usage and hardware operations are unavailable.", "",
             "| Workload | Work wall | Launch to exit | Work CPU | Sampled process peak RSS |",
             "|---|---:|---:|---:|---:|"]
    for name in BLOCK:
        cells = [name]
        for key in ("work_ms","launch_exit_ms","cpu_s","process_peak_rss"):
            r = record["summary"][name][key]
            cells.append(f"{r['median']:.4f} [{r['low']:.4f}, {r['high']:.4f}]")
        lines.append("| "+" | ".join(cells)+" |")
    lines.extend(["",f"Median CPU minus idle = {median(record['cpu_delta_s']):.5f} s.",
                  f"Median added resident growth vs idle = {median(record['resident_delta_bytes'])} bytes.",
                  "The NEC slice includes judge work. RSS includes runtime overhead and shared pages.",
                  "The registered sampling cadence is nominal. See trials.csv for gaps and process counters."])
    if record["rg1"]:
        r = record["rg1"]
        lines.extend(["","One separate synthetic RG1 verification, release blocked.",
                      f"Work {r['work_ms']:.3f} ms, CPU {r['cpu_s']:.4f} s, "
                      f"sampled process peak {r['process_peak_rss']} bytes."])
    text = "\n".join(lines)+"\n"
    (out/"report.md").write_text(text,encoding="utf8",newline="\n")
    from bioneuron_bench.nec_disclosure import html_report
    html = html_report(text).replace("MD1 disclosure","EM1 process report")
    (out/"index.html").write_text(html,encoding="utf8",newline="\n")


def main():
    if len(sys.argv)==3 and sys.argv[1]=="--worker" and sys.flags.isolated:
        child(Path(sys.argv[2]))
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    for key in ("bundle","trust","pin"):
        parser.add_argument("--"+key)
    args = parser.parse_args()
    fixture = dict(bundle=args.bundle,trust=args.trust,pin=args.pin)
    if any(fixture.values()):
        must(all(fixture.values()))
        for k in ("trust","bundle"):
            fixture[k] = os.path.abspath(fixture[k])
    else:
        fixture = None
    must(not args.out.exists())
    record = run(fixture)
    export(record,args.out)
    return 0 if record["sensitivity_pass"] else 2


if __name__=="__main__":
    sys.exit(main())
