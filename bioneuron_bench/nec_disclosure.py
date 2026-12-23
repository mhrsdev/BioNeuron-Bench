"""MD1 disclosure checks. Replays retained D2 evidence without loading model code by name."""
import argparse
import csv
import gzip
import hashlib
from io import BytesIO
from html import escape
from importlib.resources import files
from pathlib import Path

from .bns13 import canonical, digest, integer, loads, must
from .engine import interval
from .nec import expand
from .nec_bns import calculate, coverage
from .nec_bns_panel import ARMS, WORLDS, arm_record, definition, schedule_arm
from .nec_world import LIMITS, schedule


ACCESS = dict(A="write_only", B="restore", C="write_only", D="restore",
              S="discard", Z="idle", R="idle")
REGIMES = {"absent": ("none","none"), "internal_exact": ("internal","last_supervised_sign"),
           "internal_lossy": ("internal","compressed_supervision"),
           "external_exact": ("external","last_supervised_sign")}
VERSION = "MD1-draft"


def reference_hash():
    raw = files("bioneuron_bench").joinpath("nec_adapter.py").read_bytes()
    return hashlib.sha256(raw).hexdigest()


def historical(panel):
    must(panel["scope"] == "development" and panel["model_sha256"] == reference_hash())
    return dict(version=VERSION, source=reference_hash(), identity=None,
                schedule=digest(definition()), machine=panel["machine"],
                timing=None, scalar_bytes=None, hardware_id=None,
                primary=2048, slots=256, bits=64, overhead=0,
                scalar_fields=["shift","pulse","lifetime"], precision="binary64",
                track="D2", reset="once_per_world_arm", feedback="scheduled_only",
                regime="internal_exact", retention="across_five_stages", addressing="indexed",
                fault="primary_only", gain=.25, location="internal",
                source_type="last_supervised_sign", access=ACCESS.copy(),
                custody="local_retained", teacher_in_rest=False)


def inventory(d):
    must(type(d) is dict and d.get("regime") in REGIMES)
    for k in ("primary","slots","bits","overhead"):
        must(integer(d[k]))
    must(d["primary"] > 0 and d["bits"] <= 1024)
    scalar = d["scalar_bytes"]
    must(scalar is None or integer(scalar) and scalar > 0)
    must((d["location"],d["source_type"]) == REGIMES[d["regime"]])
    must(type(d["gain"]) in (int,float))
    if d["regime"] == "absent":
        must(d["slots"] == d["bits"] == d["overhead"] == d["gain"] == 0
             and d["addressing"] == "none" and d["fault"] == "primary_only"
             and d["access"] == dict.fromkeys(ARMS,"idle"))
    else:
        must(d["slots"] > 0 and d["bits"] > 0 and d["addressing"] == "indexed")
        must(d["access"] == ACCESS and d["fault"] in ("primary_only","shared_fault"))
        must(type(d["gain"]) in (int,float) and 0 < d["gain"] <= 1)
    auxiliary = (d["slots"]*d["bits"]+7)//8 + d["overhead"]
    buffers = d["primary"] + (0 if d["location"]=="external" else auxiliary)
    lower = d["primary"] + auxiliary
    return dict(primary=d["primary"], auxiliary=auxiliary, buffers=buffers,
                known_bytes=lower, scalar_bytes=scalar,
                total_bytes=None if scalar is None else lower+scalar)


def declaration(panel, d):
    expected = {"version","source","identity","schedule","machine","timing","scalar_bytes",
                "hardware_id","primary","slots","bits","overhead","scalar_fields","precision",
                "track","reset","feedback","regime","retention","addressing","fault","gain",
                "location","source_type","access","custody","teacher_in_rest"}
    must(type(d) is dict and set(d) == expected)
    must(d["schedule"] == digest(definition()) and d["version"] == VERSION and d["track"]=="D2")
    must(d["source"] == panel["model_sha256"] and d["teacher_in_rest"] is False)
    must(d["retention"] == "across_five_stages" and d["feedback"] == "scheduled_only")
    must(d["reset"]=="once_per_world_arm" and d["custody"] in ("local_retained","judge_retained"))
    must(type(d["precision"]) is str and 0 < len(d["precision"]) <= 80)
    must(canonical(d["machine"]) == canonical(panel["machine"]))
    must(canonical(d["identity"]) == canonical(panel.get("identity")))
    fields = d["scalar_fields"]
    must(type(fields) is list and len(fields)>0 and all(type(k) is str and k.strip() for k in fields))
    must(len(set(fields)) == len(fields))
    if d["source"] == reference_hash():
        spec = historical(dict(scope="development", model_sha256=d["source"], machine=d["machine"]))
        for k in set(spec)-{"identity","timing","hardware_id","custody","scalar_bytes"}:
            must(canonical(spec[k]) == canonical(d[k]), "reference disclosure mismatch")
    if panel["scope"] != "development":
        info = d["identity"]
        must(info["machine"]["precision"] == d["precision"])
        must(info["model"]["external_memory"] is (d["location"]=="external"))
    for k in ("timing","hardware_id"):
        must(d[k] is None or type(d[k]) is str and bool(d[k].strip()))
    size = inventory(d)
    for world in panel["worlds"]:
        for arm in world["arms"]:
            if arm["arm"] not in "ZR":
                must(all(r["state_bytes"] == size["buffers"] for r in arm["stages"]))
    return size


def commitment(d):
    return dict(version=VERSION, declaration=digest(d), schedule=digest(definition()))


def review_fields(panel, plan, trace):
    return dict(panel=digest(panel), commitment=digest(plan), trace=digest(trace),
                source_audited=True, retention_checked=True)


def pairing(left,right):
    """Policy match only. It cannot verify unobserved memory or actual execution."""
    if left["regime"] != right["regime"]:
        return "separate_regimes"
    if canonical(left) != canonical(right):
        return "unmatched"
    if any(left[k] is None for k in ("identity","scalar_bytes","timing","hardware_id")):
        return "incomplete"
    return "matched_declarations_only"


def row_gate(r, event, world, arm, tick, live, lane):
    active = event.kind not in ("fault", "rest")
    pred, prob = r["prediction"], r["confidence"]
    must(pred is None or type(pred) is int and pred in (0,1))
    if active:
        must(type(prob) in (int,float) and 0<=prob<=1 and (pred is not None or prob==0))
    else:
        must(pred is None and prob is None)
    test = event.kind == "test"
    match = dict(world=world, arm=arm, tick=tick, stage=event.stage, kind=event.kind,
                 target=event.target, feedback=int(event.feedback), live_index=live,
                 task=event.task, marker=event.marker, reason=event.reason,
                 solvable=int(event.target is not None) if test else None,
                 answered=int(pred is not None) if test else None,
                 correct=int(pred is not None and pred == event.target) if test else None,
                 budget=LIMITS[event.stage-1] if active else 64,
                 modulation=.5 if active and arm in "CD" and event.stage>1 and lane<=24 else 0.)
    must(canonical(match)==canonical({k:r[k] for k in match}))
    must(integer(r["ops"]) and r["ops"]<=r["budget"] and integer(r["state_bytes"])
         and integer(r["ram_bytes"]) and r["state_bytes"]<=4096 and 0<r["ram_bytes"]<512*2**20)
    must(type(r["latency_ms"]) in (int,float) and 0<=r["latency_ms"]<1000)
    must(type(r["weight_l1"]) in (int,float) and r["weight_l1"]>=0)
    if event.kind=="rest":
        must(r["ops"]==64 and (arm!="S" or r["weight_l1"]==0))


def trajectory(stream, world, events, expected):
    arm = expected["arm"]
    rows, probes = [], {"pre":[0,0], "post":[0,0], "end":[0,0]}
    fault, = [e for e in events if e.kind=="fault"]
    require_keys = set(fault.args)
    must(len(require_keys)==8)
    live = lane = stage = 0
    replay = 0
    for tick, event in enumerate(expand(events,schedule_arm(arm))):
        if stage != event.stage:
            stage, lane = event.stage, 0
        if event.kind not in ("rest","fault"):
            live += 1
            lane += 1
        if event.kind=="rest":
            replay += 1
        line = stream.readline(4097)
        must(line.endswith(b"\n") and len(line)<=4096)
        r = loads(line)
        row_gate(r,event,world,arm,tick,live,lane)
        if stage>=4 and event.task=="anchor":
            phase = "end" if stage==5 else "pre" if event.marker=="pre_rest" else "post"
            probes[phase][int(event.args[0] not in require_keys)] += r["correct"]
        rows.append(r)
    must(canonical(arm_record(rows,arm,events)) == canonical(expected))
    return dict(world=world, arm=arm, ticks=len(rows), replay_ticks=replay,
                operations=sum(r["ops"] for r in rows),
                wall_ms=sum(r["latency_ms"] for r in rows),
                rest_ms=sum(r["latency_ms"] for r in rows if r["kind"]=="rest"),
                rest_ops=sum(r["ops"] for r in rows if r["kind"]=="rest"),
                **{f"{phase}_{label}":v[j] for phase,v in probes.items()
                   for j,label in enumerate(("affected","spared"))})


def replay(panel, path):
    size = path.stat().st_size
    must(path.is_file() and 0 < size <= 64*2**20)
    with path.open("rb") as compressed:
        raw = compressed.read(64*2**20+1)
    sha = hashlib.sha256(raw).hexdigest()
    must(len(raw)==size and sha==panel["trace_sha256"])
    rows = []
    with gzip.GzipFile(fileobj=BytesIO(raw), mode="rb") as stream:
        for entry in panel["worlds"]:
            i = entry["world"]
            events = schedule(i)
            rows.extend(trajectory(stream,i,events,arm) for arm in entry["arms"])
        must(not stream.read(1))
    return dict(sha256=sha, compressed_bytes=size, ticks=sum(r["ticks"] for r in rows), rows=rows)


def summarize(trace):
    groups = {arm:[r for r in trace["rows"] if r["arm"] == arm] for arm in ARMS}
    result = {}
    for arm, data in groups.items():
        must([r["world"] for r in data] == list(WORLDS))
        result[arm] = {k:sum(r[k] for r in data) for k in data[0] if k not in ("arm","world")}
    pairs = {}
    for left,right in ("BS","BA","DC","SA"):
        metrics = {}
        for phase in ("pre","post","end"):
            for label,n in (("affected",8),("spared",24)):
                k = phase+"_"+label
                metrics[k] = interval([(x[k]-y[k])/n for x,y in zip(groups[left],groups[right])])
        pairs[left+"-"+right] = metrics
    return result,pairs


def assess(panel, trace_file, d, plan=None, reviewed=None, d1=None,
           d2_plan=None, d2_review=None):
    """Local evidence checks. No route to official points or cross-regime ranking."""
    result = dict(version=VERSION, official=False, eligible=False, bns=None,
                  candidate=None, comparison="unavailable", blockers=coverage(panel))
    if result["blockers"]:
        return result
    base = calculate(panel,d1,d2_plan,d2_review)
    reasons = result["blockers"]
    reasons.extend(base["blockers"])
    if d is None:
        reasons.append("missing memory declaration")
        return result
    size = declaration(panel,d)
    result.update(declaration=d, inventory=size, panel_sha256=digest(panel))
    if trace_file is None or not Path(trace_file).is_file():
        reasons.append("missing retained judge trace")
        return result
    trace = replay(panel,Path(trace_file))
    groups, contrasts = summarize(trace)
    result.update(arms=groups, contrasts=contrasts, trace=trace,
                  comparison="within_panel_descriptive")
    if plan is None or reviewed is None:
        reasons.append("missing independent memory precommit or review")
    else:
        must(canonical(plan)==canonical(commitment(d)))
        must(canonical(reviewed)==canonical(review_fields(panel,plan,trace)))
    for key in ("hardware_id","timing","scalar_bytes"):
        if d[key] is None:
            reasons.append("unknown "+key)
    if d["custody"] != "judge_retained":
        reasons.append("no independent custody")
    if panel["machine"]["joules"] is None:
        reasons.append("unmetered NEC energy")
    if panel["scope"] != "review":
        reasons.append("non-review scope")
    if not reasons:
        result["candidate"] = base["candidate"]
    return result


def html_report(text):
    body = []
    table = False
    for line in text.splitlines():
        if line.startswith("|"):
            if "---" in line:
                continue
            tag = "td" if table else "th"
            if not table:
                body.append("<section><table>")
            table = True
            body.append("<tr>" + "".join(
                f"<{tag}>{escape(cell.strip())}</{tag}>" for cell in line.split("|")[1:-1]
            ) + "</tr>")
            continue
        if table:
            body.append("</table></section>")
            table = False
        if line:
            tag = "h1" if line.startswith("# ") else "p"
            body.append(f"<{tag}>{escape(line.lstrip('# '))}</{tag}>")
    if table:
        body.append("</table></section>")
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>MD1 disclosure</title>'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<style>body{margin:3% auto;padding:1em;max-width:72em;font:16px/1.5 system-ui;'
            'color:#163c39}section{overflow:auto}table{border-collapse:collapse;font-variant-numeric:'
            'tabular-nums}th,td{padding:.5em;border:1px solid #c3d5d1}th{background:#e6f3ef}'
            '</style><body>'+"\n".join(body)+'</body></html>\n')


def export(result, out):
    out = Path(out)
    out.mkdir(exist_ok=False, parents=True)
    data = result.get("trace",{}).get("rows",[])
    with (out/"worlds.csv").open("x",encoding="utf8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(data[0]) if data else ["world","arm"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    lines = ["# Memory disclosure · MD1", "", "Unapproved. No official score or ranking.", "",
             "Comparison = "+result["comparison"]+".",
             "Blockers include "+", ".join(result["blockers"])+".", ""]
    if "inventory" in result:
        size = result["inventory"]
        d = result["declaration"]
        total = size["total_bytes"]
        lines.extend([f"Regime = {d['regime']}. Auxiliary source = {d['source_type']}.",
                      f"Location = {d['location']}. Slots = {d['slots']}. Bits per slot = {d['bits']}.",
                      f"Access = {d['addressing']}. Retention = {d['retention']}. Gain = {d['gain']}.",
                      f"Primary {size['primary']} bytes, auxiliary {size['auxiliary']} bytes.",
                      f"Total model bytes = {total if total is not None else 'unknown'}.",
                      f"Fault = {d['fault']}. Custody = {d['custody']}.",
                      "No energy or authenticated retention guarantee.", ""])
    if data:
        lines.extend(["Pre and post refer to stage 4. End refers to stage 5. Counts use 160 "
                      "affected and 480 spared probes at each time. Rest time is part of "
                      "managed time. S discards its computed update.", "",
                      "| Arm | Backup access | Affected pre / post / end | Spared pre / post / end "
                      "| Ops | Rest ops | Managed ms | Rest ms |",
                      "|---|---|---|---|---:|---:|---:|---:|"])
        for arm, row in result["arms"].items():
            values = [" / ".join(str(row[k+"_"+label]) for k in ("pre","post","end"))
                      for label in ("affected","spared")]
            lines.append(f"| {arm} | {d['access'][arm]} | {values[0]} | {values[1]} "
                         f"| {row['operations']} | {row['rest_ops']} "
                         f"| {row['wall_ms']:.3f} | {row['rest_ms']:.3f} |")
        lines.extend(["", "Affected post-rest differences over 20 paired worlds", ""])
        for pair, group in result["contrasts"].items():
            r = group["post_affected"]
            lines.append(f"* {pair} = {r['mean']:.4f} [{r['low']:.4f}, {r['high']:.4f}]")
    text = "\n".join(lines).rstrip()+"\n"
    (out/"report.md").write_text(text,encoding="utf8",newline="\n")
    (out/"index.html").write_text(html_report(text),encoding="utf8",newline="\n")
    (out/"summary.json").write_bytes(canonical(result)+b"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--d2",required=True,type=Path)
    parser.add_argument("--out",required=True,type=Path)
    args = parser.parse_args()
    path = args.d2/"panel.json"
    must(path.stat().st_size <= 4*2**20)
    panel = loads(path.read_bytes())
    export(assess(panel,args.d2/"trace.jsonl.gz",historical(panel)), args.out)
