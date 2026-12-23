"""CX2 wheel-local template export, trusted invocation and data-only verification."""
import argparse
from hashlib import sha256
from html import escape
from importlib.resources import files
from pathlib import Path
import tempfile

import numpy as np

from .api import Unsupported
from .bns13 import canonical, digest, loads, must
from . import nec_bns as d2
from . import nec_bns_panel as panel_api
from . import nec_bns_report as reports
from . import nec_disclosure as md
from .nec_release import regular, safe_path, implementation


VERSION = "CX2"
REPORTS = ("stages.csv","summary.json","report.md","index.html")
CONTENTS = (*REPORTS, "trace.jsonl.gz","panel.json","disclosure.json")
LIMIT = 2**20
UNAVAILABLE = ["energy","GPU accounting","scalar memory attribution","physical operation counts",
               "independent authentication","complete D1 submission","official BNS"]


def source_hash(source):
    path = safe_path(source)
    must(path.suffix == ".py")
    return sha256(regular(path,LIMIT)).hexdigest()


def init(path):
    path = Path(path)
    must(path.suffix == ".py" and path.name not in ("__init__.py","__main__.py"))
    root = safe_path(path.parent)
    must(not (root/path.name).is_symlink())
    data = files("bioneuron_bench").joinpath("nec_starter.py").read_bytes()
    with (root/path.name).open("xb") as handle:
        handle.write(data)
    return sha256(data).hexdigest()


def package_digest():
    package = files("bioneuron_bench")
    paths = ("nec_custom.py", "nec_starter.py", "nec_bns_report.py")
    return digest(dict(core=implementation(), extra={
        k: sha256(package.joinpath(k).read_bytes()).hexdigest() for k in paths}))


def validate_config(cfg):
    must(type(cfg) is dict and set(cfg) == {"regime","fault","gain","scalar_fields"})
    must(cfg["regime"] in ("internal_lossy","internal_exact"))
    must(cfg["fault"] in ("primary_only","shared_fault"))
    must(type(cfg["gain"]) in (int,float) and 0 < cfg["gain"] <= 1)
    names = cfg["scalar_fields"]
    must(type(names) is list and 2 <= len(names) <= 64)
    must(all(type(k) is str and k.isidentifier() and len(k) <= 64 for k in names))
    must(len(set(names)) == len(names) and {"lifetime","sham"} <= set(names))
    must(not set(names).intersection(("weights","trace")))


def checked(factory, cfg, sham):
    validate_config(cfg)
    model = factory(sham=sham)
    try:
        must(model.modulation is True and model.sham is sham)
        must(type(model.lifetime) is int and model.lifetime == 0)
        must(set(vars(model)) == {"weights","trace",*cfg["scalar_fields"]})
        for k in cfg["scalar_fields"]:
            v = vars(model)[k]
            must(type(v) in (bool,int,float) and np.isfinite(v))
        for arr in (model.weights,model.trace):
            must(type(arr) is np.ndarray and arr.dtype == np.float64 and arr.shape == (256,))
            must(arr.flags.owndata and arr.flags.writeable and not arr.any())
        must(not np.shares_memory(model.weights,model.trace))
        must(all(callable(getattr(model,k)) for k in ("observe","update","internal")))
        must(model.buffers() == 4096)
    except (TypeError,ValueError,AttributeError) as exc:
        raise Unsupported("Unsupported D2 adapter or memory layout") from exc
    return model


def disclosure(panel, cfg):
    validate_config(cfg)
    must(panel["scope"] == "development")
    d = dict(version=md.VERSION, source=panel["model_sha256"], identity=None,
             schedule=digest(panel_api.definition()), machine=panel["machine"],
             timing=None, scalar_bytes=None, hardware_id=None, primary=2048,
             slots=256,bits=64,overhead=0,precision="binary64",track="D2",
             reset="once_per_world_arm",feedback="scheduled_only",
             retention="across_five_stages",addressing="indexed",location="internal",
             source_type=md.REGIMES[cfg["regime"]][1],access=md.ACCESS.copy(),
             custody="local_retained",teacher_in_rest=False, **cfg)
    md.declaration(panel,d)
    return d


def report(panel, d, out):
    result = d2.calculate(panel)
    must(result["candidate"] is None and result["nec"] is not None and not result["official"])
    result.update(adapter=VERSION, disclosure=d, unsupported=UNAVAILABLE)
    result["blockers"].extend(["local manifest only","no independent memory commitment"])
    reports.export(result,out)
    notes = [
        "CX2 trusted custom adapter SHA256 " + d["source"],
        f"Declared {d['regime']} / {d['fault']} / rest gain {d['gain']}. "
        "Indexed primary and supervised auxiliary arrays, 2,048 bytes each. "
        "Trace retention can support replay. No evidence of autonomous recovery.",
        "Unavailable: " + ", ".join(UNAVAILABLE) + ". Managed operations are adapter estimates."
    ]
    with (out/"report.md").open("ab") as f:
        f.write(("\n\n"+"\n\n".join(notes)+"\n").encode())
    path = out/"index.html"
    block = "".join("<p>"+escape(s)+"</p>" for s in notes)
    path.write_bytes(path.read_bytes().replace(b"</body>",block.encode()+b"</body>"))
    return result["nec"]["arms"]["A"]["signed"]


def manifest(out, source, cfg):
    validate_config(cfg)
    hashes = {}
    for name in CONTENTS:
        size = (64 if name.endswith(".gz") else 4)*LIMIT
        hashes[name] = sha256(regular(safe_path(out/name),size)).hexdigest()
    return dict(version=VERSION, source_sha256=source_hash(source),
                package_sha256=package_digest(), configuration=cfg, files=hashes,
                official=False, bns=None)


def save(path,obj):
    with path.open("xb") as f:
        f.write(canonical(obj)+b"\n")


def run(factory, cfg, source, out):
    initial = source_hash(source)
    fixed = loads(canonical(cfg))
    out = Path(out)
    out = safe_path(out.parent)/out.name
    must(bool(out.name) and not out.is_symlink() and not out.exists(), "Use a fresh output path")
    panel = panel_api.run_panel(out,lambda:checked(factory,fixed,False),
                                lambda:checked(factory,fixed,True),initial)
    d = disclosure(panel,fixed)
    save(out/"disclosure.json",d)
    signed = report(panel,d,out)
    value = manifest(out,source,fixed)
    must(value["source_sha256"] == initial and canonical(cfg) == canonical(fixed))
    save(out/"manifest.json",value)
    return signed


def verify(folder, source):
    out = safe_path(folder)
    must({p.name for p in out.iterdir()} == {*CONTENTS,"manifest.json"}, "Unexpected inventory")
    raw = regular(safe_path(out/"manifest.json"),LIMIT)
    cfg = loads(raw)["configuration"]
    expected = manifest(out,source,cfg)
    must(raw == canonical(expected)+b"\n", "Manifest mismatch")
    p = loads(regular(out/"panel.json",4*LIMIT))
    must(p["model_sha256"] == expected["source_sha256"])
    d = disclosure(p,cfg)
    must(regular(out/"disclosure.json",LIMIT) == canonical(d)+b"\n")
    replay = md.assess(p,out/"trace.jsonl.gz",d)
    must(replay["comparison"] == "within_panel_descriptive" and replay["candidate"] is None)
    with tempfile.TemporaryDirectory() as tmp:
        signed = report(p,d,Path(tmp))
        for name in REPORTS:
            must(regular(Path(tmp)/name,4*LIMIT) == regular(out/name,4*LIMIT),
                 "Reconstructed report mismatch")
    must(expected == manifest(out,source,cfg))
    return signed


def status(what,signed):
    print(f"{what}. Primary signed NEC {signed['mean']:.5f} "
          f"[{signed['low']:.5f}, {signed['high']:.5f}]. "
          "Local development only. Official score unavailable.")
    return 0


ERRORS = (Unsupported, ValueError, TypeError, KeyError, OSError, RuntimeError,
          IndexError, AttributeError, ArithmeticError, EOFError)


def adapter_cli(factory,cfg,source):
    parser = argparse.ArgumentParser(description="Run a trusted custom D2 model")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        return status("Created local reports",run(factory,cfg,source,args.out))
    except ERRORS as exc:
        print(f"Unsupported or failed D2 run ({type(exc).__name__}). No result. "
              "Inspect adapter capabilities and use a new output directory.")
        return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(required=True,dest="command")
    cmds.add_parser("init").add_argument("file", type=Path)
    check = cmds.add_parser("verify")
    check.add_argument("folder", type=Path)
    check.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "init":
            print("Review the script before executing. SHA256", init(args.file))
            return 0
        return status("Verified local replay",verify(args.folder,args.source))
    except ERRORS as exc:
        print(f"Request rejected ({type(exc).__name__}). Check paths, evidence and version.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
