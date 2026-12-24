"""CX4, trusted local CR1 and HR2 demonstration, offline evidence replay only."""
import argparse
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from pathlib import Path
from random import Random
from sys import getsizeof

from . import causal_worlds as cr
from . import horizon_random as hr
from . import release_scope as scope
from .bns13 import canonical, digest, loads, must
from .nec_custom import source_hash
from .nec_release import regular, safe_path

NAMES = ("results.json","cells.csv","report.md","index.html")
LIMIT = 32*2**20
WORLDS = range(5)
LEVELS = range(1,13)
COUNT = 1000
TEMPLATE = b"""# Trusted local example. Review and replace the two factories with your own.
import sys
from bioneuron_bench.participant import Passive, run
from bioneuron_bench.horizon_random import Signed

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Provide one new output directory.")
    print(run(sys.argv[1], Passive, Signed, source=__file__, lookup="none"))
"""


class Passive:
    __slots__ = ()

    def predict(self, view):
        return cr.infer(cr.masked(view,0))

    def bytes(self):
        return getsizeof(self)


def charge(n):
    must(type(n) is int and 0<n<2**53)
    return n


def causal(factory,level,world,record):
    rng = Random(631900+100*world+level)
    matrix = [[0]*4 for _ in range(4)]
    ledger = []
    public, replies = sha256(), sha256()
    if record is not None:
        must(type(record) is list and len(record)==COUNT)
    for index in range(COUNT):
        view,label = cr.expose(cr.task(rng,level))
        public.update(cr.wire(view))
        if record is None:
            adapter = factory()
            initial = charge(adapter.bytes())
            guess = adapter.predict(view)
            final = charge(adapter.bytes())
            del adapter
        else:
            item = record[index]
            must(type(item) is list and len(item)==3)
            initial,guess,final = item
            charge(initial)
            charge(final)
        must(type(guess) is int and 0<=guess<4)
        ledger.append([initial,guess,final])
        matrix[label][guess] += 1
        replies.update(cr.wire((label,guess)))
    return dict(panel="CR1",setting=level,world=world,schedule="intervention",
                n=COUNT,correct=sum(matrix[i][i] for i in range(4)),confusion=matrix,
                inputs=public.hexdigest(),predictions=replies.hexdigest(),
                reads=COUNT,writes=0,initializations=COUNT,
                hits=None,misses=None,correct_defaults=None,
                declared_peak=max(max(t[0],t[2]) for t in ledger),
                declared_final=ledger[-1][-1]),ledger


class Recorder:
    """Only scalar outcomes and reported charges leave the adapter."""
    def __init__(self, factory, k, record):
        self.record = record
        if record is None:
            self.model = factory(k)
        else:
            must(type(record) is list and len(record)==1+8*k+2000)
        self.events = []
        self.append(1)

    def append(self, length, fields=()):
        if self.record is None:
            row = [*fields,charge(self.model.bytes())]
        else:
            row = self.record[len(self.events)]
            must(type(row) is list and len(row)==length)
            charge(row[-1])
        self.events.append(row)
        return row

    def write(self,key,value):
        if self.record is None:
            must(self.model.write(key,value) is None)
        self.append(1)

    def read(self,key):
        if self.record is None:
            result = self.model.read(key)
            must(type(result) is tuple and len(result)==2)
        else:
            result = ()
        a,b,_ = self.append(3,result)
        return a,b

    def bytes(self):
        return self.events[-1][-1]


def stream(factory,k,world,schedule,record,lookup):
    capacity = {"none":None,"full":k,"capped":min(k,128)}[lookup]
    tape = Recorder(factory,k,record)
    exposure,result = hr.evaluate(lambda _:tape,k,world,schedule,capacity=capacity)
    # Replaying data cannot independently attest call time or physical bytes.
    result.pop("call_ns")
    peak = max(tape.events[0][0],result.pop("charged_peak_bytes"))
    must(peak==max(row[-1] for row in tape.events))
    must(result.pop("actual")==exposure["inputs"])
    return dict(panel="HR2",setting=k,world=world,schedule=schedule,
                inputs=exposure["inputs"],initializations=1,exposure=exposure,
                declared_peak=peak,declared_final=tape.bytes(),**result),tape.events


def evaluate(cases,streams,source,lookup,record=None):
    must(lookup in ("none","full","capped"))
    package = digest(scope.locked())
    count = len(WORLDS)*(len(LEVELS)+len(hr.LOADS)*len(hr.SCHEDULES))
    if record is not None:
        must(type(record) is list and len(record)==count)
    rows,ledger = [],[]

    def include(method,*args):
        tape = None if record is None else record[len(rows)]
        must(record is None or type(tape) is list)
        if method is stream:
            row,data = method(*args,tape,lookup)
        else:
            row,data = method(*args,tape)
        row.update(eligible=False,official=False,storage="self_reported",
                   trace=digest(data),accuracy=row["correct"]/row["n"])
        rows.append(row)
        ledger.append(data)

    for level in LEVELS:
        for w in WORLDS:
            include(causal,cases,level,w)
    for k in hr.LOADS:
        for w in WORLDS:
            for schedule in hr.SCHEDULES:
                include(stream,streams,k,w,schedule)
    return dict(version="CX4",eligible=False,official=False,score=None,
                scope_lock=package,source_sha256=source,lookup=lookup,
                physical=dict(rss=None,vram=None,joules=None,hardware_ops=None,latency=None),
                rows=rows,ledger=ledger)


COLUMNS = ("panel","setting","world","schedule","n","correct","accuracy",
           "hits","misses","correct_defaults","reads","writes","initializations",
           "declared_peak","declared_final","storage","eligible","official",
           "inputs","predictions","trace")
NOTICE = ("Public development only. Ineligible for ranking. State is self-reported. "
          "No physical memory, operation, timing or energy validation. "
          "A dash or blank cell means unavailable. There is no combined score.")


def tables(data):
    # Only validated numeric fields and fixed labels may enter display formats.
    groups = {}
    for row in data["rows"]:
        key = (row["panel"],row["setting"],row["schedule"])
        groups.setdefault(key,[]).append(row)
    heading = ("Panel","Level or K","Schedule","Correct","Scored","Hits","Correct defaults",
               "Peak declared bytes")
    yield heading
    for key,rows in groups.items():
        counts = [sum(r[k] for r in rows) if rows[0][k] is not None else "-"
                  for k in ("correct","n","hits","correct_defaults")]
        yield tuple(map(str,(*key,*counts,max(r["declared_peak"] for r in rows))))


def render(data):
    out = StringIO()
    writer = csv.DictWriter(out,fieldnames=COLUMNS,extrasaction="ignore",lineterminator="\n")
    writer.writeheader()
    writer.writerows(data["rows"])
    heading,*body = tables(data)
    label = "CX4 | Causal and memory development panels"
    note = ("The setting is a CR1 level or HR2 occupancy K. Each row pools its own five worlds. "
            "Ordered reads are a predictable foil. See cells.csv for individual worlds and "
            "results.json for exposure, confusion and state records.")
    md = ["# "+label,"",NOTICE,"",note,""," | ".join(heading)," | ".join(["---"]*len(heading))]
    web = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>'+label+'</title><style>body{font:1rem/1.55 system-ui;max-width:72rem;margin:auto;'
           'padding:1rem}section{overflow:auto}table{border-collapse:collapse}td,th{padding:.5rem;'
           'border-bottom:1px solid #687586;text-align:left}thead{background:#e1eff9}</style>',
           '<main><h1>'+label+'</h1><p><strong>'+NOTICE+'</strong></p><p>'+note+'</p>',
           '<a href="cells.csv">World records</a> · <a href="results.json">Replay ledger</a>',
           '<section tabindex="0" aria-label="Results"><table><caption>Separate panel results</caption>',
           '<thead><tr>'+''.join('<th scope="col">'+x+'</th>' for x in heading)+'</tr></thead><tbody>']
    for values in body:
        md.append(" | ".join(values))
        web.append('<tr><th scope="row">'+values[0]+'</th>'+
                   ''.join('<td>'+escape(x)+'</td>' for x in values[1:])+'</tr>')
    web.append("</tbody></table></section>")
    for key in ("lookup","scope_lock","source_sha256"):
        displayed = key+" = "+data[key]
        md.extend(["","\x60"+displayed+"\x60"])
        web.append("<p><code>"+escape(displayed)+"</code></p>")
    web.append("</main></html>")
    return dict(zip(NAMES,(canonical(data)+b"\n",out.getvalue().encode(),
                           ("\n".join(md)+"\n").encode(),("\n".join(web)+"\n").encode())))


def source_id(path):
    return source_hash(path) if path is not None else sha256(TEMPLATE).hexdigest()


def run(output,cases,streams,*,source,lookup="none"):
    must(source is not None or (cases is Passive and streams is hr.Signed and lookup=="none"))
    path = Path(output)
    path = safe_path(path.parent)/path.name
    must(not path.exists() and not path.is_symlink())
    identity = source_id(source)
    data = evaluate(cases,streams,identity,lookup)
    must(source_id(source)==identity)
    reports = render(data)
    path.mkdir()
    for name,raw in reports.items():
        with (path/name).open("xb") as handle:
            handle.write(raw)
    return digest(data)


def verify(path,source=None):
    root = safe_path(path)
    must({p.name for p in root.iterdir()}==set(NAMES))
    raw = {key:regular(safe_path(root/key),LIMIT) for key in NAMES}
    data = loads(raw["results.json"])
    must(type(data) is dict and data["source_sha256"]==source_id(source))
    must(type(data["ledger"]) is list)
    if source is None:
        must(data["lookup"]=="none")
    replayed = evaluate(None,None,source_id(source),data["lookup"],record=data["ledger"])
    must(render(replayed)==raw)
    return digest(replayed)


def main():
    import sys
    if sys.argv[1:2]==["continual"]:
        from .participant_continual import main as continual_cli
        return continual_cli(sys.argv[2:])
    if sys.argv[1:2]==["summary"]:
        from .participant_summary import main as summary_cli
        return summary_cli(sys.argv[2:])
    if sys.argv[1:2]==["pairs"]:
        from .participant_pairs import main as pairs_cli
        return pairs_cli(sys.argv[2:])
    if sys.argv[1:2]==["streams"]:
        from .participant_streams import main as stream_cli
        return stream_cli(sys.argv[2:])
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action",required=True)
    for name in ("init","demo","verify"):
        sub = commands.add_parser(name)
        sub.add_argument("path",type=Path)
        if name=="verify":
            sub.add_argument("--source",type=Path)
    args = cli.parse_args()
    try:
        if args.action=="init":
            path = safe_path(args.path.parent)/args.path.name
            must(path.suffix==".py" and not path.is_symlink())
            with path.open("xb") as handle:
                handle.write(TEMPLATE)
            value = source_id(path)
        elif args.action=="demo":
            value = run(args.path,Passive,hr.Signed,source=None)
        else:
            value = verify(args.path,args.source)
        print("CX4 unranked",args.action,value)
        return 0
    except (KeyError,ValueError,TypeError,IndexError,OSError,AttributeError,RecursionError):
        print("CX4 rejected. Check the source, output path, package and complete ledger.")
        return 2


if __name__=="__main__":
    raise SystemExit(main())
