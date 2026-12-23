"""EM2 paired observer costs. No participant command or score interface."""
import argparse
import csv
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
import tempfile
import time

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import psutil

from bioneuron_bench import nec_meter as m
from bioneuron_bench.bns13 import canonical, digest, loads, must


def identity(pid):
    return canonical([m.handshake(pid).hex(),m.hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])


def worker(folder):
    name, fixture = loads((folder/"request").read_bytes())
    must(name in ("nec","rg1"))
    (folder/"init").write_bytes(identity(os.getpid()))
    (folder/"init").rename(folder/"ready")
    for signal in ("start","release"):
        end = time.monotonic()+90
        while not (folder/signal).exists():
            must(time.monotonic()<end)
            time.sleep(.001)
        if signal=="start":
            cpu = time.process_time_ns()
            start = m.CLOCK()
            result = m.work(name,fixture)
            wall = m.CLOCK()-start
            cpu = time.process_time_ns()-cpu
            (folder/"tmp").write_bytes(canonical([result,wall,cpu]))
            (folder/"tmp").rename(folder/"done")


def assignments(name):
    n = {"nec":10,"rg1":3}[name]
    on_first = np.random.default_rng([81642,n]).permutation([True]*(n//2)+[False]*(n-n//2))
    return [(i,bool(value)) for i,flag in enumerate(on_first) for value in (flag,not flag)]


def gap(hwm, peak):
    must(type(peak) is int and 0<peak<m.CAP)
    if hwm is None:
        return None
    must(type(hwm) is int and 0<hwm<m.CAP)
    return 100*(hwm-peak)/hwm


def launch(name, number, on, fixture, deadline):
    env = dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1")
    with tempfile.TemporaryDirectory(prefix="em2-") as where:
        folder = Path(where)
        (folder/"request").write_bytes(canonical([name,fixture]))
        command = [*m.interpreter(),str(Path(__file__).resolve()),"--worker",where]
        parent_cpu = time.process_time()
        start = m.CLOCK()
        child = subprocess.Popen(command,cwd=folder,env=env,stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            probe = psutil.Process(child.pid)
            startup, points = [], []
            for key,target in (("ready",startup),("done",points)):
                while not (folder/key).exists():
                    must(time.monotonic()<deadline and child.poll() is None)
                    if on:
                        target.append(m.snapshot(probe))
                    time.sleep(m.PERIOD)
                must(time.monotonic()<deadline)
                if key=="ready":
                    must((folder/key).read_bytes()==identity(child.pid))
                    ready = m.snapshot(probe,True)
                    gap(ready["hwm"],ready["rss"])
                    release = m.CLOCK()
                    (folder/"start").touch()
                else:
                    points.append(m.snapshot(probe,True))
                    stop = m.CLOCK()
            (folder/"release").touch()
            must(child.wait(timeout=5)==0)
            finish = m.CLOCK()
            elapsed = time.process_time()-parent_cpu
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=5)
        obj,wall,cpu = loads((folder/"done").read_bytes())
        m.check_work(name,obj)
        must(type(wall) is int and 0<wall<=stop-release and type(cpu) is int and cpu>=0)
        data = m.metrics(start,ready,release,points,stop,finish,elapsed)
        if not on:
            data["max_gap_ms"] = None
        peak = max([v["rss"] for v in startup]+[data["work_peak_rss"]])
        diff = gap(data["os_hwm"],peak)
        return dict(name=name, pair=number, on=on, digest=digest(obj), activity=obj,
                    child_ms=wall/1e6, child_cpu_ms=cpu/1e6, ready_hwm=ready["hwm"],
                    process_peak=peak, shortfall_percent=diff, startup_samples=len(startup), **data)


def summarize(name,rows):
    must([(r["pair"],r["on"]) for r in rows]==assignments(name))
    must(all(r["name"]==name and r["child_ms"]>0 and r["child_cpu_ms"]>=0
             and r["digest"]==digest(r["activity"]) for r in rows))
    must(len({r["digest"] for r in rows})==1)
    diffs = []
    for first,last in zip(rows[::2],rows[1::2]):
        a,b = (first,last) if first["on"] else (last,first)
        delta = {k:a[k]-b[k] for k in ("child_ms","child_cpu_ms","work_ms","launch_exit_ms",
                                       "observer_cpu_s","ready_ms","cpu_s")}
        diffs.append(dict(pair=first["pair"],on_first=first["on"],
                          percent=100*(a["child_ms"]/b["child_ms"]-1),**delta))
    changes = [r["percent"] for r in diffs]
    ci = None
    if name=="nec":
        samples = np.random.default_rng(81643).choice(changes,size=(10000,len(changes)))
        ci = np.percentile(np.median(samples,axis=1),[2.5,97.5]).tolist()
    by_mode = {}
    for mode in (True,False):
        data = [r for r in rows if r["on"] == mode]
        summary = {}
        for key in ("child_ms","child_cpu_ms","work_ms","launch_exit_ms","observer_cpu_s",
                    "process_peak","os_hwm","shortfall_percent","max_gap_ms","samples"):
            values = [r[key] for r in data]
            summary[key] = None if None in values else median(values)
        by_mode["on" if mode else "off"] = summary
    return dict(differences=diffs, low=min(changes), high=max(changes),
                medians={k:median(r[k] for r in diffs) for k in diffs[0]
                         if k not in ("pair","on_first")},
                on_first=median(r["percent"] for r in diffs if r["on_first"]),
                off_first=median(r["percent"] for r in diffs if not r["on_first"]),
                interval=ci,modes=by_mode)


def capabilities(rows):
    hwm = all(r["os_hwm"] is not None and r["ready_hwm"] is not None for r in rows)
    io = all(r["read_bytes"] is not None and r["write_bytes"] is not None for r in rows)
    return dict(os_hwm=hwm, process_io=io, child_cpu=True, parent_cpu=True,
                endpoints=True, polling_on=True, polling_off=False,
                full_descendant_detection=False, isolation=False,
                metered_energy=False,gpu_attribution=False,learner_only=False)


def run(fixture=None):
    deadline = time.monotonic()+165
    rows, panels = [], {}
    for name in (("nec","rg1") if fixture else ("nec",)):
        trials = [launch(name,i,on,fixture if name=="rg1" else None,deadline)
                  for i,on in assignments(name)]
        panels[name] = summarize(name,trials)
        rows.extend(trials)
    return dict(version="EM2",eligible=False,official=False,bns=None,joules=None,
                capabilities=capabilities(rows),panels=panels,rows=rows,
                implementation=m.hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                em1=m.identity(),os=platform.system(),arch=platform.machine(),
                python=platform.python_version(),psutil=psutil.__version__,numpy=np.__version__)


def fmt(v):
    return "N/A" if v is None else f"{v:.4f}"


def export(record,path):
    path.mkdir(parents=True,exist_ok=False)
    rows = record["rows"]
    (path/"pairs.json").write_bytes(canonical(record)+b"\n")
    with (path/"trials.csv").open("x",encoding="utf8",newline="") as file:
        writer = csv.DictWriter(file,fieldnames=[k for k in rows[0] if k!="activity"],
                                extrasaction="ignore",lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# EM2 · Paired inspection cost", "",
             "OFF still checks barriers. No energy attribution or participant rank.",
             "Child wall and CPU in ms, parent CPU in s, memory in bytes. Gap is percent of OS peak.",
             "Capability flags = "+", ".join(k+"="+str(v) for k,v in record["capabilities"].items())]
    for name, data in record["panels"].items():
        med = data["medians"]
        lines.extend(["",name.upper()+" · median paired ON minus OFF", "",
                      f"Work change {fmt(med['percent'])}% "
                      f"[range {fmt(data['low'])}, {fmt(data['high'])}].",
                      f"ON first {fmt(data['on_first'])}%, OFF first {fmt(data['off_first'])}%.",
                      "95% paired median interval (%) = "+
                      (", ".join(map(fmt,data["interval"])) if data["interval"] else "N/A"),
                      f"Child wall {fmt(med['child_ms'])}, child CPU {fmt(med['child_cpu_ms'])}, "
                      f"parent CPU {fmt(med['observer_cpu_s'])}.", "",
                      "| Mode | Child wall | Child CPU | Parent CPU | Sampled peak | OS peak | Gap |",
                      "|---|---:|---:|---:|---:|---:|---:|"])
        for key, mode in data["modes"].items():
            cells = [key]+[fmt(mode[k]) for k in ("child_ms","child_cpu_ms","observer_cpu_s",
                                                 "process_peak","os_hwm","shortfall_percent")]
            lines.append("| "+" | ".join(cells)+" |")
    text = "\n".join(lines)+"\n"
    (path/"report.md").write_text(text,encoding="utf8",newline="\n")
    from bioneuron_bench.nec_disclosure import html_report
    html = html_report(text).replace("MD1 disclosure","EM2 paired inspection")
    (path/"index.html").write_text(html,encoding="utf8",newline="\n")


def main():
    if len(sys.argv)==3 and sys.argv[1]=="--worker" and sys.flags.isolated:
        worker(Path(sys.argv[2]))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    for k in ("bundle","trust","pin"):
        parser.add_argument("--"+k)
    args = parser.parse_args()
    must(not args.out.exists())
    fixture = dict(bundle=args.bundle,trust=args.trust,pin=args.pin)
    if any(fixture.values()):
        must(all(fixture.values()))
        for k in ("trust","bundle"):
            fixture[k] = os.path.abspath(fixture[k])
    else:
        fixture = None
    export(run(fixture),args.out)


if __name__=="__main__":
    main()
