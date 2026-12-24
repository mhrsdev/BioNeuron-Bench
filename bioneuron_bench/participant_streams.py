"""CX5. Isolated companion to CX4 for full next-symbol traces."""
import argparse
from array import array
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from pathlib import Path
from sys import getsizeof

from . import autonomous_stream as a
from . import streaming_time as t
from . import release_scope as scope
from .api import Unsupported
from .bns13 import canonical, digest, loads, must
from .nec_custom import source_hash
from .nec_release import regular, safe_path
from .participant import charge, NAMES, LIMIT

LEVELS = range(1,13)
WORLDS = range(5)
TEMP_N = 1000
AUTO_N = 256
TEMPLATE = b"""# Review this script, then provide your own factories if desired.
import sys
from bioneuron_bench.participant_streams import Driven, Autonomous, Decline, run

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Provide one new output directory.")
    print(run(sys.argv[1], Driven, Autonomous, source=__file__))
"""


def Decline(*args):
    raise Unsupported()


def Driven(track,lag):
    return t.Reader("ring",lag)


class Autonomous:
    """AS1 ordered empirical control with a charged packed count table."""
    __slots__ = ("width","pos","first","last","used","counts")

    def __init__(self,groups):
        self.width = 4*groups
        self.pos = self.first = self.last = self.used = 0
        self.counts = array("I",[0])*64

    def step(self,x):
        if self.pos==self.width:
            self.counts[16*self.first+4*self.last+x] += 1
            self.pos = 0
            return 0
        if self.pos==0:
            self.first = x
        if self.pos==self.width-4:
            self.last = x
        self.pos += 1
        self.used |= 1<<x
        if self.pos%4:
            return next(k for k in range(4) if not self.used & (1<<k))
        self.used = 0
        if self.pos<self.width:
            return 0
        j = 16*self.first+4*self.last
        row = self.counts[j:j+4]
        return row.index(max(row))

    def bytes(self):
        return getsizeof(self)+5*28+getsizeof(self.counts)


class Tape:
    """One charge at construction and after every step. Replay never calls a model."""
    def __init__(self,model,record,count):
        self.model,self.record = model,record
        self.pos = 0
        self.charges = []
        self.guesses = StringIO()
        if record is not None:
            must(type(record) is dict and set(record)=={"guesses","charges"})
            guesses,runs = record["guesses"],record["charges"]
            must(type(guesses) is str and len(guesses)==count and set(guesses)<=set("0123"))
            must(type(runs) is list and 0<len(runs)<=count+1)
            for row in runs:
                must(type(row) is list and len(row)==2)
                must(type(row[0]) is int and 0<row[0]<=count+1)
                charge(row[1])
            must(sum(r[0] for r in runs)==count+1)
            self.values = (v for n,v in runs for _ in range(n))
        self.observe()

    def observe(self):
        value = charge(self.model.bytes()) if self.record is None else next(self.values)
        if self.charges and self.charges[-1][1]==value:
            self.charges[-1][0] += 1
        else:
            self.charges.append([1,value])

    def step(self,*visible):
        value = (self.model.step(*visible) if self.record is None
                 else int(self.record["guesses"][self.pos]))
        must(type(value) is int and 0<=value<4)
        self.guesses.write(str(value))
        self.pos += 1
        self.observe()
        return value

    def bytes(self):
        return self.charges[-1][1]

    def finish(self,count):
        must(self.pos==count)
        return dict(guesses=self.guesses.getvalue(),charges=self.charges)


def one(factory,panel,track,level,world,replay,record):
    ts = panel=="TS2"
    args = (track,t.LAGS[level-1]) if ts else (level+1,)
    count = TEMP_N+t.LAGS[level-1]+1 if ts else AUTO_N*(4*(level+1)+1)
    if replay:
        tape = None if record is None else Tape(None,record,count)
    else:
        try:
            model = factory(*args)
        except Unsupported:
            tape = None
        else:
            tape = Tape(model,None,count)
    use = Decline if tape is None else lambda *unused:tape
    if ts:
        row = t.evaluate(use,track,level,world,TEMP_N)
    else:
        row = a.evaluate(use,level,world,track,AUTO_N)
    row.update(panel=panel,track=track,declared_initial=None,declared_peak=None,
               declared_final=None,storage="self_reported",transitions=row.get("transitions"),
               transition_hits=row.get("transition_hits"),filler_hits=row.get("filler_hits"),
               filler_n=None,trace=None)
    if tape is None:
        must(row["status"]=="unsupported")
        return row,None
    evidence = tape.finish(count)
    must(row["status"]=="tested" and row["calls"]==count)
    row.update(declared_initial=tape.charges[0][1],declared_final=tape.bytes(),
               declared_peak=max(v for n,v in tape.charges),trace=digest(evidence))
    if not ts:
        row["filler_n"] = row["transitions"]-row["n"]
        must(row["transition_hits"]==row["correct"]+row["filler_hits"])
    return row,evidence


def evaluate(driven,autonomous,identity,records=None):
    replay = records is not None
    expected = len(LEVELS)*len(WORLDS)*(len(t.TRACKS)+len(a.TRACKS))
    must(not replay or type(records) is list and len(records)==expected)
    rows,ledger = [],[]
    lock = digest(scope.locked())
    for name,tracks,factory in (("TS2",t.TRACKS,driven),("AS1",a.TRACKS,autonomous)):
        for track in tracks:
            for level in LEVELS:
                for world in WORLDS:
                    record = records[len(rows)] if replay else None
                    row,tape = one(factory,name,track,level,world,replay,record)
                    rows.append(row)
                    ledger.append(tape)
    return dict(version="CX5",score=None,eligible=False,official=False,
                scope_lock=lock,source_sha256=identity,rows=rows,ledger=ledger,
                physical=dict(rss=None,vram=None,joules=None,operations=None,latency=None))


FIELDS = ("panel","track","level","world","status","eligible","official","calls","requested",
          "n","correct","transitions","transition_hits","filler_n","filler_hits","first16",
          "later","novel","novel_hits","repeated","repeated_hits","storage","declared_initial",
          "declared_peak","declared_final","symbols","inputs","tape","prefix","predictions","trace")
INTRO = (
    "Unranked development. Physical costs are unavailable. State bytes are self-reported. "
    "Unsupported rows have no measurements. A blank or dash means unavailable.",
    "TS2 discloses lag. The sequence mode adds an external drive. The example ring knows "
    "the exact difference rule. TS2 counts the requested decisions only.",
    "AS1 supplies symbols only. Alignment and group count are known. The example assumes specific "
    "ordered roles. Critical and filler counts partition the transitions. The terminal guess is unscored.",
    "Per-world records are in cells.csv. Input hashes, decisions and state samples are in results.json."
)


def tables(data):
    yield ("Panel","Mode","Level","Status","Critical or TS2","Filler","All transitions","Peak bytes")
    groups = {}
    for r in data["rows"]:
        groups.setdefault((r["panel"],r["track"],r["level"]),[]).append(r)
    for key,group in groups.items():
        tested = [r for r in group if r["status"]=="tested"]
        status = f"{len(tested)}/{len(group)} tested"
        if len(tested)!=len(group):
            yield (*key,status+" · unsupported","-","-","-","-")
            continue
        def ratio(num,den):
            if group[0][den] is None:
                return "-"
            return f"{sum(r[num] for r in group)}/{sum(r[den] for r in group)}"
        yield (*key,status,ratio("correct","n"),ratio("filler_hits","filler_n"),
               ratio("transition_hits","transitions"),max(r["declared_peak"] for r in group))


def render(data):
    out = StringIO()
    writer = csv.DictWriter(out,fieldnames=FIELDS,extrasaction="ignore",lineterminator="\n")
    writer.writeheader()
    writer.writerows(data["rows"])
    title = "CX5 · Streaming development results"
    head,*body = tables(data)
    md = ["# "+title,"",*INTRO,""," | ".join(head)," | ".join(["---"]*len(head))]
    web = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>'+title+'</title><style>body{font:1rem/1.55 system-ui;max-width:75rem;margin:auto;'
           'padding:1rem}section{overflow:auto}table{border-collapse:collapse}td,th{padding:.5rem;'
           'border-bottom:1px solid #65768b;text-align:left}thead{background:#e1eff9}</style>',
           '<main><h1>'+title+'</h1>',*["<p>"+s+"</p>" for s in INTRO],
           '<a href="cells.csv">World records</a> · <a href="results.json">Replay ledger</a>',
           '<section tabindex="0" aria-label="World groups"><table><caption>Correct / observed</caption>',
           '<thead><tr>'+''.join('<th scope="col">'+h+'</th>' for h in head)+'</tr></thead><tbody>']
    for row in body:
        md.append(" | ".join(map(str,row)))
        web.append('<tr><th scope="row">'+row[0]+'</th>'+
                   ''.join('<td>'+escape(str(v))+'</td>' for v in row[1:])+'</tr>')
    web.append("</tbody></table></section>")
    for key in ("scope_lock","source_sha256"):
        label = key+" = "+data[key]
        md.extend(["","\x60"+label+"\x60"])
        web.append("<p><code>"+escape(label)+"</code></p>")
    web.append("</main></html>")
    return dict(zip(NAMES,(canonical(data)+b"\n",out.getvalue().encode(),
                           ("\n".join(md)+"\n").encode(),("\n".join(web)+"\n").encode())))


def source_id(path):
    return source_hash(path) if path is not None else sha256(TEMPLATE).hexdigest()


def run(output,driven,autonomous,*,source):
    must(source is not None or (driven is Driven and autonomous is Autonomous))
    path = Path(output)
    path = safe_path(path.parent)/path.name
    must(not path.exists() and not path.is_symlink())
    identity = source_id(source)
    data = evaluate(driven,autonomous,identity)
    must(source_id(source)==identity)
    reports = render(data)
    must(all(0<len(raw)<=LIMIT for raw in reports.values()))
    path.mkdir()
    for name,raw in reports.items():
        with (path/name).open("xb") as f:
            f.write(raw)
    return digest(data)


def verify(path,source=None):
    root = safe_path(path)
    must({p.name for p in root.iterdir()}==set(NAMES))
    raw = {k:regular(safe_path(root/k),LIMIT) for k in NAMES}
    data = loads(raw["results.json"])
    must(type(data) is dict and data["source_sha256"]==source_id(source))
    must(type(data["ledger"]) is list)
    if source is None:
        must(None not in data["ledger"])
    replayed = evaluate(None,None,data["source_sha256"],data["ledger"])
    must(render(replayed)==raw)
    return digest(replayed)


def main(argv):
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action",required=True)
    for name in ("init","demo","verify"):
        sub = commands.add_parser(name)
        sub.add_argument("path",type=Path)
        if name=="verify":
            sub.add_argument("--source",type=Path)
    args = cli.parse_args(argv)
    try:
        if args.action=="init":
            path = safe_path(args.path.parent)/args.path.name
            must(path.suffix==".py" and not path.is_symlink())
            with path.open("xb") as handle:
                handle.write(TEMPLATE)
            identity = source_id(path)
        elif args.action=="demo":
            identity = run(args.path,Driven,Autonomous,source=None)
        else:
            identity = verify(args.path,args.source)
        print("CX5 unranked",args.action,identity)
        return 0
    except (KeyError,ValueError,TypeError,IndexError,OSError,AttributeError,RecursionError):
        print("CX5 rejected. Check output path, source, package and complete ledger.")
        return 2
