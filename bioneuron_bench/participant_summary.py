"""CX7. Replay existing participant evidence without executing participant code."""
import argparse
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from pathlib import Path
import re

from . import nec_custom as nec
from . import participant as base
from . import participant_streams as stream
from . import participant_pairs as pairs
from . import participant_continual as continual
from .bns13 import canonical, digest, loads, must
from .nec_release import regular, safe_path

TRACKS = ("cx2", "cx4", "cx5", "cx6")
REFERENCE = "reference-suite"
VERSION = "CX7-v1"
NOTICE = ("Local development only. No combined score, ranking or release credit. "
          "Missing tracks are absent. Unsupported trials have no imputed performance.")
CHECKS = {"cx2": "trace and reports", "cx4": "events and reports",
          "cx5": "stream and reports", "cx6": "inputs and aggregates", "cx8": "stream and reports"}
FIELDS = ("track", "panel", "condition", "setting", "status", "tested", "expected",
          "correct", "decisions", "nec_signed", "check", "eligible")
SOURCES = {"cx4": base.source_id, "cx5": stream.source_id, "cx6": pairs.identity}


def token(s):
    must(type(s) is str and re.fullmatch("[A-Za-z0-9][A-Za-z0-9._-]{0,63}", s))
    return s


def bind(root, model, version):
    token(model)
    token(version)
    root = safe_path(root)
    expected = {entry.name for entry in root.iterdir()}
    present = [k for k in TRACKS if k in expected]
    if "cx8" in expected:
        present.append("cx8")
    must(present)
    demo = model == REFERENCE
    if demo:
        must(version == VERSION and "cx2" not in present and "cx8" not in present and expected == set(present))
        model_digest = None
    else:
        must(expected == set(present) | {k+".py" for k in present} | {"model.py"})
        model_digest = base.source_hash(root/"model.py")
    tracks = {}
    for k in present:
        folder = safe_path(root/k)
        expected_files = {*nec.CONTENTS, "manifest.json"} if k == "cx2" else set(base.NAMES)
        must({entry.name for entry in folder.iterdir()} == expected_files)
        content = {}
        for name in sorted(expected_files):
            limit = (64 if name.endswith(".gz") else 4)*nec.LIMIT if k == "cx2" else base.LIMIT
            content[name] = sha256(regular(safe_path(folder/name), limit)).hexdigest()
        source = SOURCES[k](None) if demo else base.source_hash(root/(k+".py"))
        tracks[k] = dict(source=source, files=content)
    return dict(format=VERSION, model=model, version=version, common_source=model_digest,
                scope=digest(base.scope.locked()), tracks=tracks,
                mode="demonstration" if demo else "declared", eligible=False, official=False)


def read_pin(path):
    raw = regular(safe_path(path), 65536)
    item = loads(raw)
    must(type(item) is dict and canonical(item)+b"\n" == raw)
    return item


def pin(root, target, model, version):
    target = safe_path(target.parent)/target.name
    must(target.suffix == ".json" and not target.is_symlink() and
         not target.is_relative_to(safe_path(root)))
    data = bind(root, model, version)
    with target.open("xb") as f:
        f.write(canonical(data)+b"\n")
    return digest(data)


def entry(k, panel, condition, setting, tested, expected, correct=None, n=None, signed=None):
    if expected is None:
        state = "absent"
    elif tested == expected:
        state = "tested"
    else:
        state = "partial" if tested else "unsupported"
    if state != "tested":
        must(correct is None and n is None and signed is None)
    return dict(track=k, panel=panel, condition=condition, setting=setting,
                status=state, tested=tested, expected=expected, correct=correct,
                decisions=n, nec_signed=signed, check=CHECKS[k] if expected else "none",
                eligible=False)


def groups(k, records):
    if k == "cx8":
        for r in records:
            row = entry(k, r["protocol"], r["condition"]+"."+r["phase"], r["tasks"],
                        r["tested"], r["expected"], r["correct"], r["scheduled"])
            row.update({key: r[key] for key in continual.EXTRA})
            yield row
        return
    cells = {}
    for row in records:
        if k == "cx4":
            key = row["panel"], row["schedule"], row["setting"]
        elif k == "cx5":
            key = row["panel"], row["track"], row["level"]
        else:
            must(k == "cx6")
            key = "AV2", row["mask"], row["ms"]
        cells.setdefault(key, []).append(row)
    for key, rows in cells.items():
        expected = 1 if k == "cx6" else 5
        must(len(rows) == expected)
        tested = sum(k == "cx4" or row["status"] == "tested" for row in rows)
        complete = tested == expected
        hits = sum(r["correct"] for r in rows) if complete else None
        denominator = "pairs" if k == "cx6" else "n"
        n = sum(r[denominator] for r in rows) if complete else None
        yield entry(k, *key, tested, expected, hits, n)


def replay(args):
    bundle = safe_path(args.bundle)
    plan = read_pin(args.plan)
    stamp = lambda: bind(bundle, plan["model"], plan["version"])
    must(canonical(plan) == canonical(stamp()))
    must(("cx6" in plan["tracks"]) == bool(args.av2 or args.local))
    rows, extra = [], {}
    for k in (*TRACKS, "cx8"):
        if k == "cx8" and k not in plan["tracks"]:
            continue
        if k not in plan["tracks"]:
            rows.append(entry(k, "-", "-", None, None, None))
            continue
        folder = bundle/k
        source = None if plan["mode"] == "demonstration" else bundle/(k+".py")
        if k == "cx2":
            result = nec.verify(folder, source)
            manifest = loads(regular(safe_path(folder/"manifest.json"), nec.LIMIT))
            extra[k] = dict(evaluator=manifest["package_sha256"], primary=result,
                            memory=manifest["configuration"]["regime"])
            rows.append(entry(k, "NEC", "primary", "all", 1, 1, signed=result["mean"]))
            continue
        if k == "cx6":
            verified = pairs.verify(argparse.Namespace(path=folder, source=source, av2=args.av2,
                                                       local=args.local))
        else:
            api = {"cx4": base, "cx5": stream, "cx8": continual}[k]
            verified = api.verify(folder, source)
        evidence = loads(regular(safe_path(folder/"results.json"), base.LIMIT))
        must(digest(evidence) == verified and evidence["scope_lock"] == plan["scope"])
        must(evidence["source_sha256"] == plan["tracks"][k]["source"])
        extra[k] = dict(replay=verified)
        if k == "cx4":
            extra[k].update(lookup=evidence["lookup"])
        if k == "cx6":
            extra[k].update(inputs=evidence["inputs"])
        rows.extend(groups(k, evidence["rows"]))
    must(canonical(plan) == canonical(stamp()))
    return dict(plan=plan, pin=digest(plan), details=extra, rows=rows, notice=NOTICE,
                eligible=False, official=False, score=None)


def render(data):
    plan = data["plan"]
    identity = ["model", "version", "mode"]
    fields = FIELDS + (continual.EXTRA if "cx8" in plan["tracks"] else ())
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=(*identity, "pin", *fields), lineterminator="\n")
    writer.writeheader()
    for row in data["rows"]:
        writer.writerow({**{k: plan[k] for k in identity}, "pin": data["pin"], **row})
    title = f'Participant evidence | {plan["model"]} | {plan["version"]}'
    detail = [NOTICE, "This profile is "+plan["mode"]+". Reference controls are separate models. "
              "A custom model declaration does not authenticate shared weights or execution.",
              "One CX2 trial denotes its full five-stage panel. CX4 and CX5 count worlds. "
              "CX6 counts a complete prefix and mask. Settings are levels, HR2 occupancy K "
              "or AV2 milliseconds. AS1 counts critical predictions only. The NEC signed "
              "result stays separate. CX6 verifies aggregate arithmetic only.",
              "Pin "+data["pin"], "Scope "+plan["scope"]]
    if plan["common_source"]:
        detail.append("Declared common source "+plan["common_source"])
    for k, item in plan["tracks"].items():
        detail.append(k+" source "+item["source"])
    if "cx2" in data["details"]:
        detail.append("NEC memory "+data["details"]["cx2"]["memory"])
    if "cx4" in data["details"]:
        detail.append("HR2 lookup "+data["details"]["cx4"]["lookup"])
    if "cx6" in data["details"]:
        detail.append("Pairs input "+data["details"]["cx6"]["inputs"]["route"])
    if "cx8" in data["details"]:
        detail.append("CX8 settings count tasks. Tested counts lifetimes. Success and coverage "
                      "divide by scheduled decisions. Conditional correctness divides by answers.")
    keys = tuple(k for k in fields if k != "eligible")
    md = ["# "+title, "", "\n\n".join(detail), "", " | ".join(keys), " | ".join(["---"]*len(keys))]
    web = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>'+escape(title)+'</title><style>body{font:1rem/1.5 system-ui;margin:auto;'
           'padding:1rem;max-width:80rem;overflow-wrap:anywhere}section{overflow:auto}'
           'table{border-collapse:collapse}th,td{padding:.4rem;white-space:nowrap;'
           'border-bottom:1px solid #8092a4}thead{background:#deeff9}</style>',
           '<main><h1>'+escape(title)+'</h1>', *['<p>'+escape(x)+'</p>' for x in detail],
           '<a href="cells.csv">CSV</a> · <a href="results.json">JSON</a>',
           '<section tabindex="0" aria-label="Replay results"><table><caption>Track coverage'
           '</caption><thead><tr>', ''.join('<th scope="col">'+k+'</th>' for k in keys),
           '</tr></thead><tbody>']
    for row in data["rows"]:
        texts = [str(row[k]) if row.get(k) is not None else "—" for k in keys]
        md.append(" | ".join(texts))
        web.append('<tr><th scope="row">'+texts[0]+'</th>'+
                   ''.join('<td>'+escape(x)+'</td>' for x in texts[1:])+'</tr>')
    web.append("</tbody></table></section>")
    return dict(zip(base.NAMES, (canonical(data)+b"\n", buf.getvalue().encode(),
                                 ("\n".join(md)+"\n").encode(), ("\n".join(web)+"\n").encode()),
                    strict=True))


def execute(args):
    root = safe_path(args.out.parent)/args.out.name
    must(not root.is_symlink() and not root.is_relative_to(safe_path(args.bundle)))
    if args.action == "build":
        must(not root.exists())
    data = replay(args)
    reports = render(data)
    if args.action == "build":
        root.mkdir()
        for name, raw in reports.items():
            with (root/name).open("xb") as f:
                f.write(raw)
    else:
        root = safe_path(root)
        must({x.name for x in root.iterdir()} == set(base.NAMES))
        for name, raw in reports.items():
            must(regular(safe_path(root/name), 2**20) == raw)
    return digest(data)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    for action in ("pin", "build", "verify"):
        command = sub.add_parser(action)
        command.add_argument("bundle", type=Path)
        command.add_argument("plan", type=Path)
        if action == "pin":
            command.add_argument("--model", required=True)
            command.add_argument("--version", required=True)
        else:
            command.add_argument("out", type=Path)
            data = command.add_mutually_exclusive_group()
            data.add_argument("--av2", type=Path, nargs=3, metavar=("ZIP", "DIGITS", "INPUT"))
            data.add_argument("--local", type=Path)
    args = cli.parse_args(argv)
    try:
        if args.action == "pin":
            value = pin(args.bundle, args.plan, args.model, args.version)
        else:
            value = execute(args)
        print("CX7 unranked", args.action, value)
        return 0
    except (*nec.ERRORS, RecursionError, AttributeError, pairs.BadZipFile):
        print("CX7 rejected. Check bundle inventory, identities, scope, input and reports.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
