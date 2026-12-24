"""CX8. Local continual adapter with replayable decision records."""
import argparse
import base64
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

from . import continual_edit as edit
from . import continual_induction as induction
from . import release_scope as scope
from .api import Unsupported
from .bns13 import canonical, digest, loads, must
from .nec_release import regular, safe_path
from .participant import NAMES, source_hash

STARTER = b"""# Review before running. Replace factory only with trusted local code.
import sys
from bioneuron_bench.participant_continual import Admitted, run


def factory(protocol, seed):
    return Admitted(protocol)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Provide a new output folder.")
    print(run(sys.argv[1], factory, __file__))
"""
SIZES = (10, 100, 1000)
WORLDS = range(20)
PROTOCOLS = {"CL1": ("change", "sham"), "CL2": induction.CONDITIONS}
EXTRA = ("answered", "abstained", "success", "coverage", "conditional")
FIELDS = ("protocol", "tasks", "condition", "phase", "status", "tested", "expected",
          "correct", "scheduled", *EXTRA, "eligible")
NOTICE = ("Local development only. Ineligible for scores. Tested counts lifetimes. "
          "Success and coverage divide by scheduled decisions. Conditional correctness "
          "divides by answers. Absent rates remain blank. Memory is self-reported.")
LIMIT = 8*2**20


class Admitted:
    def __init__(self, protocol):
        self.admitted = set()
        self.model = edit.Reference("family") if protocol == "CL1" else induction.Selector("select")

    def predict(self, x):
        return self.model.predict(x) if x[0] in self.admitted else None

    def learn(self, x, label):
        if len(self.admitted) < 128:
            self.admitted.add(x[0])
        if x[0] in self.admitted:
            self.model.learn(x, label)

    def payload_bytes(self):
        return 4*len(self.admitted) + self.model.payload_bytes()


def encode(tape):
    return base64.b64encode(tape).decode("ascii")


def decode(text, n):
    must(type(text) is str and len(text) == n*32 and text.isascii())
    tape = base64.b64decode(text, validate=True)
    must(len(tape) == n*24 and encode(tape) == text)
    must(all(x < 8 or x == 255 for x in tape))
    return tape


def size(value):
    must(type(value) is int and 0 <= value < 2**53)
    return value


def trial(protocol, n, condition, w, factory, record=None):
    must(protocol in PROTOCOLS and condition in PROTOCOLS[protocol])
    must(type(n) is int and 0 < n <= 1000 and type(w) is int and 0 <= w < 20)
    identity = dict(protocol=protocol, tasks=n, condition=condition, world=w)
    replay = factory is None
    second = protocol == "CL2"
    declined = dict(**identity, status="unsupported")
    if replay:
        must(type(record) is dict)
        if canonical(record) == canonical(declined):
            return declined, None
        must(record.get("status") == "tested" and "tape" in record and "peak_payload" in record)
        tape = decode(record["tape"], n)
        peak = size(record["peak_payload"])
    else:
        must(record is None)
        try:
            model = factory(protocol, 17002 if second else 17001)
        except Unsupported:
            return declined, None
        tape = bytearray()
        peak = 0
    change = condition.endswith("change")
    observations = (induction.stream(n, w, condition.startswith("info"), change)
                    if second else edit.stream(n, w, change))
    totals = {p: [0, 0, 0] for p in (induction.PHASES if second else edit.STAGES)}
    visible = sha256()
    releases = 0
    for i, (x, code, target, label, _) in enumerate(observations):
        phase = induction.PHASES[code] if second else code
        if not replay:
            answer = model.predict(x)
            must(answer is None or type(answer) is int and 0 <= answer < 8)
            tape.append(255 if answer is None else answer)
        count = totals[phase]
        count[0] += tape[i] == target
        count[1] += tape[i] != 255
        count[2] += 1
        visible.update(edit.WIRE.pack(*x))
        visible.update(bytes([255 if label is None else label]))
        if label is not None:
            releases += 1
            if not replay:
                model.learn(x, label)
        if not replay:
            peak = max(peak, size(model.payload_bytes()))
    must(len(tape) == 24*n == i+1 and releases == n*(17 if second else 16))
    payload = dict(**identity, status="tested", calls=len(tape), updates=releases,
                   peak_payload=peak, visible=visible.hexdigest(), tape=encode(tape))
    if replay:
        must(canonical(record) == canonical(payload))
    return payload, totals


def collect(protocol, n, condition, observations):
    active = [x for x in observations if x is not None]
    tested = len(active)
    expected = len(observations)
    complete = tested == expected
    for phase in (induction.PHASES if protocol == "CL2" else edit.STAGES):
        row = dict.fromkeys(FIELDS)
        row.update(protocol=protocol, tasks=n, condition=condition, phase=phase,
                   tested=tested, expected=expected, eligible=False,
                   status="tested" if complete else "partial" if tested else "unsupported")
        if complete:
            correct, answered, total = (sum(x[phase][i] for x in active) for i in range(3))
            row.update(correct=correct, answered=answered, scheduled=total, abstained=total-answered,
                       success=correct/total, coverage=answered/total,
                       conditional=correct/answered if answered else None)
        yield row


def evaluate(factory, pin, records=None):
    count = len(WORLDS)*len(SIZES)*sum(map(len, PROTOCOLS.values()))
    replay = factory is None
    must((type(records) is list and len(records) == count) if replay else records is None)
    ledger, rows = [], []
    for protocol, conditions in PROTOCOLS.items():
        for n in SIZES:
            for condition in conditions:
                observations = []
                for w in WORLDS:
                    record = records[len(ledger)] if replay else None
                    payload, result = trial(protocol, n, condition, w, factory, record)
                    observations.append(result)
                    ledger.append(payload)
                rows.extend(collect(protocol, n, condition, observations))
    return dict(version="CX8", eligible=False, official=False, score=None, source_sha256=pin,
                scope_lock=digest(scope.locked()), ledger=ledger, rows=rows, notice=NOTICE)


def render(data):
    out = StringIO()
    csv_out = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    csv_out.writeheader()
    csv_out.writerows(data["rows"])
    keys = FIELDS[:-1]
    label = "CX8 continual learning"
    md = ["# "+label, "", NOTICE, "", " | ".join(keys), " | ".join(["---"]*len(keys))]
    web = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>'+label+'</title><style>body{font:1rem/1.5 system-ui;padding:1rem}'
           'section{overflow:auto}table{border-collapse:collapse}th,td{padding:.4rem;'
           'border-bottom:1px solid #8092a4}thead{background:#deeff9}</style>',
           '<main><h1>'+label+'</h1><p>'+NOTICE+'</p>',
           '<a href="cells.csv">CSV</a> · <a href="results.json">Full local evidence</a>',
           '<section tabindex="0" aria-label="Phase results"><table><caption>Separate phase '
           'results</caption><thead><tr>', ''.join('<th scope="col">'+k+'</th>' for k in keys),
           '</tr></thead><tbody>']
    for row in data["rows"]:
        values = [str(row[k]) if row[k] is not None else "" for k in keys]
        md.append(" | ".join(values))
        web.append('<tr><th scope="row">'+values[0]+'</th>'+
                   ''.join('<td>'+x+'</td>' for x in values[1:])+'</tr>')
    web.append("</tbody></table></section>")
    return dict(zip(NAMES, (canonical(data)+b"\n", out.getvalue().encode(),
                            ("\n".join(md)+"\n").encode(), ("\n".join(web)+"\n").encode()),
                    strict=True))


def run(output, factory, source):
    path = Path(output)
    root = safe_path(path.parent)/path.name
    must(not root.is_symlink() and not root.exists())
    pin = source_hash(source)
    data = evaluate(factory, pin)
    must(source_hash(source) == pin)
    reports = render(data)
    must(all(len(raw) <= LIMIT for raw in reports.values()))
    root.mkdir()
    for name, raw in reports.items():
        with (root/name).open("xb") as f:
            f.write(raw)
    return digest(data)


def verify(folder, source):
    root = safe_path(folder)
    must({p.name for p in root.iterdir()} == set(NAMES))
    raw = {k: regular(safe_path(root/k), LIMIT) for k in NAMES}
    saved = loads(raw["results.json"])
    must(type(saved) is dict)
    data = evaluate(None, source_hash(source), saved["ledger"])
    must(render(data) == raw)
    return digest(data)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init").add_argument("path", type=Path)
    check = sub.add_parser("verify")
    check.add_argument("path", type=Path)
    check.add_argument("--source", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "init":
            path = safe_path(args.path.parent)/args.path.name
            must(path.suffix == ".py" and not path.is_symlink() and
                 path.name not in ("__init__.py", "__main__.py"))
            with path.open("xb") as handle:
                handle.write(STARTER)
            value = source_hash(path)
        else:
            value = verify(args.path, args.source)
        print("CX8 unranked", args.action, value)
        return 0
    except (ValueError, TypeError, OSError, KeyError, IndexError, RecursionError, OverflowError):
        print("CX8 rejected. Check source and lifetime evidence.")
        return 2
