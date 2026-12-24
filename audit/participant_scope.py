"""POS1. Rebuild participant coverage from verified CX7 records and the SC1 lock."""
import argparse
from collections import Counter
import csv
from html import escape
from io import StringIO
import json
from pathlib import Path

from bioneuron_bench import participant_summary as index
from bioneuron_bench import release_scope as scope
from bioneuron_bench.bns13 import canonical, digest, must
from bioneuron_bench.nec_release import regular, safe_path

# Native groups, not independent trials or scores.
GROUPS = {"cx2": {"NEC": 1}, "cx4": {"CR1": 12, "HR2": 8},
          "cx5": {"TS2": 24, "AS1": 24}, "cx6": {"AV2": 24},
          "cx8": {"CL1": 60, "CL2": 120}}
EXPECTED = {"cx2": 1, "cx4": 5, "cx5": 5, "cx6": 1, "cx8": 20}
RELATED = {"integrated": "NEC", "causal": "CR1", "temporal": "TS2",
           "joint": "AV2", "waveform": "AV2", "horizon": "HR2",
           "immediate": "CL1 CL2", "final": "CL1 CL2", "correction": "CL1 CL2"}
NOTICE = ("Local descriptive scope only. Group counts use different units. "
          "Related panels indicate topics only, never level or replicate credit. "
          "Absent means no submitted track. Unsupported groups were declined. "
          "Tested includes abstentions. No ranking or score.")
NAMES = ("scope.json", "scope.csv", "scope.md", "index.html")


def native(rows, present):
    must(set(present) <= set(GROUPS) and present)
    must(all(r["track"] in GROUPS and r["eligible"] is False for r in rows))
    inventory = []
    for k, panels in GROUPS.items():
        selected = [r for r in rows if r["track"] == k]
        if k not in present:
            # Historic CX7 suppresses the absent CX8 row.
            absent = [] if k == "cx8" else [index.entry(k, "-", "-", None, None, None)]
            must(canonical(selected) == canonical(absent), "unexpected absent row")
        else:
            must(Counter(r["panel"] for r in selected) == panels, "incomplete panel")
            keys = {(r["panel"], r["condition"], r["setting"]) for r in selected}
            must(len(keys) == len(selected), "duplicate setting")
        states = {}
        for r in selected if k in present else ():
            t, n = r["tested"], r["expected"]
            must(type(t) is int and type(n) is int and n == EXPECTED[k] and 0 <= t <= n)
            status = "tested" if t == n else "partial" if t else "unsupported"
            must(status == r["status"])
            if status != "tested":
                must(all(r.get(x) is None for x in ("correct", "decisions", "nec_signed",
                                                      *(index.continual.EXTRA if k == "cx8" else ()))))
            if k == "cx8" and status == "tested":
                a, b, m, c = (r[x] for x in ("answered", "abstained", "decisions", "correct"))
                must(all(type(x) is int for x in (a,b,m,c)) and m > 0 and c >= 0 and
                     0 <= b <= m and c <= a and a+b == m)
                must(canonical([r[x] for x in ("success", "coverage", "conditional")]) ==
                     canonical([c/m, a/m, c/a if a else None]))
            states.setdefault(r["panel"], []).append(status)

        def group(name, outcomes):
            if k not in present:
                return dict(track=k, panel=name, status="absent", tested=None,
                            partial=None, unsupported=None, groups=None)
            tally = Counter(outcomes)
            return dict(track=k, panel=name,
                        status=outcomes[0] if len(tally) == 1 else "mixed",
                        tested=tally["tested"], partial=tally["partial"],
                        unsupported=tally["unsupported"], groups=len(outcomes))

        inventory.append(group("all", [r["status"] for r in selected]))
        inventory.extend(group(p, states.get(p, [])) for p in panels)
    return inventory


def assemble(source, inventory):
    plan = source["plan"]
    must(plan["scope"] == inventory["lock_sha256"] and source["pin"] == digest(plan))
    must(source["eligible"] is False and source["official"] is False and source["score"] is None)
    tracks = native(source["rows"], plan["tracks"])
    rows = []
    for row in inventory["rows"]:
        must(row["full_endpoint"] == "unsupported" and not row["verified_replicates"]
             and row["required_replicates"] == list(range(5)))
        rows.append(dict(domain=row["domain"], category=row["category"], test=row["test"],
                         level=row["level"], required=row["required"], slots=row["required_replicates"],
                         related=RELATED.get(row["test"], "").split(), endpoint="unsupported",
                         verified=[], blockers=row["blockers"], reason=row["gap"]))
    domains = dict(Counter(r["domain"] for r in rows))
    must(domains == dict(cognitive=252, knowledge=72, biological=36, efficiency=60, scalability=24)
         and len({(r["test"], r["level"]) for r in rows}) == 444
         and inventory["required_replicate_rows"] == 2220 and inventory["verified_replicate_rows"] == 0)
    return dict(format="POS1", notice=NOTICE, model=plan["model"], version=plan["version"],
                mode=plan["mode"], scope=plan["scope"], pin=source["pin"], index=digest(source),
                eligible=False, official=False, score=None, domains=domains, gates=inventory["gates"],
                groups=tracks, rows=rows, required_slots=2220, verified_slots=0)

def verify_files(folder, exports):
    root = safe_path(folder)
    must(root.is_dir() and {p.name for p in root.iterdir()} == set(exports))
    for name, raw in exports.items():
        must(regular(safe_path(root / name), 4*2**20) == raw, "export mismatch")


def evaluate(args):
    plan = index.read_pin(args.plan)
    must(digest(plan) == args.expect, "plan pin")
    locked = scope.locked()
    must(plan["scope"] == digest(locked), "different installed scope")
    source = index.replay(args)
    must(source["pin"] == args.expect)
    verify_files(args.index, index.render(source))
    return assemble(source, scope.build(locked))


def render(data):
    identity = ("model", "version", "mode", "pin", "scope", "index", "eligible")
    native_keys = ("track", "panel", "status", "tested", "partial", "unsupported", "groups")
    endpoints = ("domain", "category", "test", "level", "related", "endpoint",
                 "slots", "verified", "blockers")
    csv_out = StringIO()
    writer = csv.writer(csv_out, lineterminator="\n")
    writer.writerow((*identity, *native_keys, *endpoints))
    title = "POS1 participant scope"
    notes = [NOTICE, "All 2,220 slots unverified. Separate studies cannot fill participant slots.",
             "All means a track subtotal. Do not add it to the individual panel counts.",
              "Endpoint rows by domain · " + ", ".join(f"{k} {v}" for k, v in data["domains"].items())]
    notes.extend(f"{k} {data[k]}" for k in identity)
    md = ["# " + title, "", *[v+"\n" for v in notes]]
    web = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>'+title+'</title><style>body{font:1rem/1.5 system-ui;margin:auto;'
           'padding:1rem;max-width:88rem;overflow-wrap:anywhere}section{overflow:auto}'
           'table{border-collapse:collapse}th,td{padding:.4rem;white-space:nowrap;'
           'border-bottom:1px solid #888;text-align:left}</style><main><h1>'+title+'</h1>',
           *["<p>"+escape(note)+"</p>" for note in notes],
           '<a href="scope.json">JSON</a> · <a href="scope.csv">CSV</a> · '
           '<a href="scope.md">Markdown</a>']

    def text(value):
        if type(value) is list:
            return " ".join(map(str, value))
        return "" if value is None else str(value)

    for name, keys, records in (("Native groups", native_keys, data["groups"]),
                                ("Endpoint requirements", endpoints, data["rows"])):
        md.extend(["## "+name, "", " | ".join(keys), " | ".join(["---"]*len(keys))])
        web.append('<section tabindex="0" aria-label="'+name+'"><table><caption>'+name+
                   '</caption><thead><tr>'+''.join('<th scope="col">'+k+'</th>' for k in keys)+
                   '</tr></thead><tbody>')
        for row in records:
            writer.writerow([data[k] for k in identity] +
                            [text(row.get(k)) for k in (*native_keys, *endpoints)])
            values = [text(row[k]) or "—" for k in keys]
            md.append(" | ".join(values))
            web.append('<tr><th scope="row">'+escape(values[0])+'</th>'+
                       ''.join('<td>'+escape(v)+'</td>' for v in values[1:])+'</tr>')
        md.append("")
        web.append("</tbody></table></section>")
    for code, reason in data["gates"].items():
        md.append(f"* **{code}** {reason}")
        web.append("<p><strong>"+escape(code)+"</strong> "+escape(reason)+"</p>")
    web.append("</main></html>")
    return dict(zip(NAMES, (canonical(data)+b"\n", csv_out.getvalue().encode(),
                            ("\n".join(md)+"\n").encode(), ("\n".join(web)+"\n").encode()),
                    strict=True))


def execute(args):
    root = safe_path(args.out.parent) / args.out.name
    must(not root.is_symlink() and all(not root.is_relative_to(safe_path(p))
                                      for p in (args.bundle, args.index)))
    data = evaluate(args)
    outputs = render(data)
    if args.action == "verify":
        verify_files(root, outputs)
    else:
        must(args.action == "build" and not root.exists())
        root.mkdir()
        for name, raw in outputs.items():
            with (root / name).open("xb") as f:
                f.write(raw)
    return digest(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("build", "verify"))
    for name in ("bundle", "plan", "index", "out"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--expect", required=True, help="independently retained CX7 plan digest")
    inputs = cli.add_mutually_exclusive_group()
    inputs.add_argument("--local", type=Path)
    inputs.add_argument("--av2", type=Path, nargs=3, metavar=("ZIP", "DIGITS", "INPUT"))
    args = cli.parse_args()
    try:
        print(json.dumps(dict(status="consistent", digest=execute(args), eligible=False, score=None)))
    except (*index.nec.ERRORS, AttributeError, RecursionError, index.pairs.BadZipFile):
        print(json.dumps(dict(status="rejected", eligible=False, score=None)))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
