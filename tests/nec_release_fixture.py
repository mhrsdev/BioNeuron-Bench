"""Synthetic public conformance test only. No real authority or persistent keys."""
import gzip

from bioneuron_bench import nec_bns as d2
from bioneuron_bench import nec_bns_panel as panel
from bioneuron_bench import nec_disclosure as md
from bioneuron_bench import nec_release as rg
from bioneuron_bench.bns13_fixture import fixture


def issue(blobs,times,costs):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    parties = [Ed25519PrivateKey.generate() for _ in range(2)]

    def identity(i):
        raw = parties[i].public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
        return dict(id=("fixture-registrar","fixture-reviewer")[i],key=raw.hex())

    def sign(i,claim):
        signature = parties[i].sign(rg.message(claim))
        return rg.canonical(dict(claim=claim, signature=signature.hex()))

    trust = dict(version=rg.VERSION,scope="fixture",run="a"*64,freeze=100,
                 registrar=identity(0),reviewer=identity(1),commit_sha256="0"*64,
                 implementation=rg.implementation())
    begin,_ = rg.claims(trust,blobs,times,costs)
    blobs["commit.json"] = sign(0,begin)
    trust["commit_sha256"] = rg.sha(blobs["commit.json"])
    _,end = rg.claims(trust,blobs,times,costs)
    blobs["closure.json"] = sign(1,end)
    return trust


def artificial_rows(world,events,arm):
    """No model inference. Scheduled lengths with synthetic constant output."""
    rows = []
    stage = live = lane = 0
    for i,e in enumerate(md.expand(events,md.schedule_arm(arm))):
        if e.stage != stage:
            stage, lane = e.stage, 0
        active = e.kind not in ("rest","fault")
        lane += active
        live += active
        pred = 0 if active and arm!="R" else None
        test = e.kind=="test"
        rows.append(dict(world=world,arm=arm,tick=i,stage=stage,live_index=live,
                         task=e.task,kind=e.kind,feedback=int(e.feedback),marker=e.marker,
                         reason=e.reason,target=e.target,prediction=pred,
                         solvable=int(e.target is not None) if test else None,
                         correct=int(pred==0 and e.target==0) if test else None,
                         answered=int(pred==0) if test else None,
                         confidence=(.5 if pred==0 else 0.) if active else None,
                         modulation=.5 if active and arm in "CD" and stage>1 and lane<=24 else 0.,
                         ops=64 if e.kind=="rest" else 1,weight_l1=0.,
                         budget=md.LIMITS[stage-1] if active else 64,
                         state_bytes=4,ram_bytes=1048576,latency_ms=.001))
    return rows


def build(directory):
    submission, pre, review = fixture()
    review["reviewer"] = "fixture-reviewer"
    case = dict(version=panel.VERSION, scope="fixture", seconds=10, worlds=[],
                identity={k:pre[k] for k in ("model","machine","profile")},
                machine=dict(cpu="synthetic",os="fixture",python="fixture",numpy="fixture",
                             gpu=None,joules=None), model_sha256="2"*64)
    archive = directory/"fixture.gz"
    records = []
    with gzip.open(archive,"xb",compresslevel=1) as output:
        for index in panel.WORLDS:
            events = panel.schedule(index)
            arms = []
            for arm in panel.ARMS:
                rows = artificial_rows(index,events,arm)
                arms.append(panel.arm_record(rows,arm,events))
                for r in rows:
                    output.write(rg.canonical(r)+b"\n")
                # Independent fixture summary for an all-zero decision and all-reject R.
                records.append(dict(world=index,arm=arm,ticks=len(rows),
                                    replay_ticks=64 if arm in "BDS" else 0,
                                    operations=sum(r["ops"] for r in rows),
                                    wall_ms=sum(r["latency_ms"] for r in rows),
                                    rest_ms=sum(r["latency_ms"] for r in rows if r["kind"]=="rest"),
                                    rest_ops=sum(r["ops"] for r in rows if r["kind"]=="rest")))
                damaged = next(e.args for e in events if e.kind=="fault")
                for label,selected in (("affected",True),("spared",False)):
                    hits = sum(arm!="R" and e.target==0 for e in events if e.task=="foundation"
                               and ((e.args[0] in damaged)==selected))
                    for phase in ("pre","post","end"):
                        records[-1][phase+"_"+label] = hits
            case["worlds"].append(dict(world=index,schedule=panel.schedule_hash(events),arms=arms))
    raw = archive.read_bytes()
    case["trace_sha256"] = rg.sha(raw)
    trace = dict(sha256=rg.sha(raw),compressed_bytes=len(raw),
                 ticks=sum(r["ticks"] for r in records),rows=records)
    d = dict(version=md.VERSION,source=case["model_sha256"],identity=case["identity"],
             schedule=md.digest(md.definition()),machine=case["machine"],
             timing="exclusive",scalar_bytes=8,hardware_id="f"*64,
             primary=4,slots=0,bits=0,overhead=0,scalar_fields=["counter"],
             precision=pre["machine"]["precision"],track="D2",reset="once_per_world_arm",
             feedback="scheduled_only",regime="absent",retention="across_five_stages",
             addressing="none",fault="primary_only",gain=0,location="none",source_type="none",
             access=dict.fromkeys(panel.ARMS,"idle"),custody="judge_retained",teacher_in_rest=False)
    link = d2.link(pre,case)
    commitment = md.commitment(d)
    pieces = dict(base_plan=pre, d2_plan=link, memory_plan=commitment, declaration=d,
                  submission=submission, base_review=review, panel=case,
                  d2_review=d2.receipt(link,case,submission,review),
                  memory_review=md.review_fields(case,commitment,trace))
    blobs = {key+".json":rg.canonical(value) for key,value in pieces.items()}
    blobs["trace.jsonl.gz"] = raw
    costs = rg.resources(case,d,pre["profile"]["budget"])
    trust = issue(blobs,dict(start=101,finish=111,review=112),costs)
    return trust,blobs


def save(directory,trust,blobs):
    bundle = directory/"bundle"
    bundle.mkdir()
    for k,v in blobs.items():
        (bundle/k).write_bytes(v)
    pin_file = directory/"trust.json"
    pin_file.write_bytes(rg.canonical(trust))
    return bundle,pin_file,rg.sha(pin_file.read_bytes())
