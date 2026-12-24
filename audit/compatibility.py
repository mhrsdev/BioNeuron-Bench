"""CP1 offline regression. Run only with trusted isolated installations."""
import argparse
import hashlib
import importlib.metadata as meta
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

PINS = {
    "1.0.0rc1": "01f09f6d7c683b63526ecc6e5702088fbec2d325ed6168f052dea43f5897e0d2",
    "1.0.0rc1+necd1": "d344ce408ce36ba2ee767d4a9d19e4d073b9dbc8650983aea529596c0766b0e4",
}


def check(valid, label):
    if not valid:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def select(data, keys):
    return {name: data[name] for name in keys.split()}


def payload(wheel, version):
    check(sha(wheel.read_bytes()) == PINS[version], "wheel digest")
    check(meta.version("bioneuron-bench") == version, "installation version")
    import bioneuron_bench
    root = Path(bioneuron_bench.__file__).resolve().parent
    check(root.is_relative_to(Path(sys.prefix).resolve()), "outside environment")
    with zipfile.ZipFile(wheel) as z:
        archived = {name: sha(z.read(name)) for name in z.namelist()
                    if name.startswith("bioneuron_bench/") and name.endswith((".py", ".json"))}
    local = {p.relative_to(root.parent).as_posix(): sha(p.read_bytes())
             for p in root.rglob("*") if p.suffix in (".py", ".json")}
    check(local and archived == local, "wheel payload differs")
    return local


def cli(root, *args, module="bioneuron_bench"):
    cmd = [sys.executable, "-I", "-B", "-m", module, *args]
    return subprocess.run(cmd, check=True, cwd=root, stdout=subprocess.PIPE, timeout=120).stdout


def capture(wheel, out, version):
    members = payload(wheel, version)
    out.mkdir(parents=True, exist_ok=False)
    listing = json.loads(cli(out, "list"))
    if version.endswith("+necd1"):
        for group in ("", "streams", "pairs", "continual", "summary"):
            args = [group] if group else []
            help_text = cli(out, *args, "--help", module="bioneuron_bench.participant")
            check(b"usage:" in help_text, "help")
            (out / ("help-" + (group or "root") + ".txt")).write_bytes(help_text)
    cli(out, "run", "--model", "statistical", "--axes", "pattern,logical",
        "--levels", "1,7", "--seeds", "5", "--out", "legacy")
    legacy = json.loads((out / "legacy/report.json").read_bytes())
    check(legacy["official"] is False and len(legacy["scores"]) == 4
          and all(score is None for score in legacy["scores"].values()), "legacy status")
    core = select(legacy, "config seed_commitment official scores partial_predictive_index")
    core["results"] = []
    check(len(legacy["results"]) == 20, "legacy cells")
    for row in legacy["results"]:
        check(row["status"] == "tested", "missing result")
        cell = select(row, "axis level index width data_seed model_seed status stream_hash "
                           "matrix accuracy balanced_accuracy chance quality")
        cell["rows"] = [x[:6] for x in row["rows"]]
        core["results"].append(cell)

    from bioneuron_bench.extreme import run
    x = run(tracks=("composition", "adaptation"), out=out / "x1a", feedback="partial")
    check(x["official"] is False and x["bns"] is None and len(x["rows"]) == 240, "X1a scope")
    public = select(x, "suite feedback official bns models tracks worlds levels model_seeds summary")
    public["rows"] = [select(r, "model world track level first_tick events updates scored accuracy "
                                "pooled phases signed matrix prevalence curve input_sha256 predictions_sha256")
                      for r in x["rows"]]
    log = (out / "x1a/events.jsonl").read_bytes()
    check(log.count(b"\n") == sum(row["scored"] for row in x["rows"]), "ledger length")
    stats = dict(list_sha256=sha(encode(listing)), legacy_sha256=sha(encode(core)),
                 x1a_sha256=sha(encode(public)), ledger_sha256=sha(log),
                 legacy_trials=sum(len(r["rows"]) for r in core["results"]),
                 x1a_counts={k: sum(row[k] for row in x["rows"]) for k in ("events", "updates", "scored")})
    record = dict(version=version, members=members, stats=stats)
    (out / "receipt.json").write_bytes(encode(record))
    print(json.dumps(stats))


def verify(root, version):
    records = []
    for label, expected in zip(("rc", "dev"), PINS):
        folder = root / label
        receipt = json.loads((folder / "receipt.json").read_bytes())
        check(receipt["version"] == expected, "version order")
        checked = json.loads(cli(folder, "verify", "legacy"))
        check(checked == dict(checked_cells=20, recomputed=20, official=False), "verification")
        records.append(receipt)
    a, b = [r["members"] for r in records]
    missing = sorted(a.keys() - b.keys())
    changed = sorted(k for k in a if k in b and a[k] != b[k])
    print(json.dumps(dict(reader=version, verified=2, common=len(a.keys() & b.keys()),
                          missing=missing, changed=changed, added=len(b.keys() - a.keys()))))
    check(not missing and encode(records[0]["stats"]) == encode(records[1]["stats"]), "difference")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("label", choices=("rc", "dev"))
    parser.add_argument("--capture", type=Path, metavar="WHEEL")
    args = parser.parse_args()
    version = tuple(PINS)[int(args.label == "dev")]
    check(sys.flags.isolated and sys.prefix != sys.base_prefix, "use isolated virtual environment")
    check(all(os.environ.get(k + "_NUM_THREADS") == "1" for k in ("OMP", "OPENBLAS", "MKL")),
          "one thread required")
    check(meta.version("bioneuron-bench") == version, "incorrect installation")
    if args.capture:
        capture(args.capture, args.root.resolve() / args.label, version)
    else:
        verify(args.root.resolve(), version)


if __name__ == "__main__":
    main()
