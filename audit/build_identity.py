"""BI1. Show and optionally check a trusted installed development build."""
import argparse
import base64
import csv
from email.parser import BytesHeaderParser
import hashlib
from importlib.machinery import PathFinder
from io import StringIO
import json
from pathlib import Path
import re
import sys
import sysconfig

if __package__:
    from . import participant_recovery as audit
else:
    if not sys.flags.isolated:
        raise SystemExit("Use python -I -B audit/build_identity.py")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import participant_recovery as audit


PACKAGE = "bioneuron_bench"
META = ("METADATA", "WHEEL", "entry_points.txt")
require = audit.require


def members(root):
    raw = {}
    total = 0
    for directory in (audit.local(root), audit.local(root/"schemas")):
        for item in directory.iterdir():
            p = audit.local(item)
            if p.is_dir() and (p.name == "__pycache__" or p == root/"schemas"):
                continue
            key = p.relative_to(root).as_posix()
            require(key == audit.LOCK or
                    re.fullmatch(r"[a-zA-Z0-9_]+\.py|schemas/[a-zA-Z0-9_.-]+\.schema\.json", key),
                    "unexpected package member")
            data = audit.read(p, 4*audit.MIB)
            total += len(data)
            require(total <= 32*audit.MIB and len(raw) < 512, "package limits")
            raw[key] = data
    require({"__init__.py", "release_scope.py", audit.LOCK} <= raw.keys(), "missing member")
    return raw


def scope(raw):
    lock = audit.mapping(raw[audit.LOCK].replace(b"\r\n", b"\n"))
    sources = {k: audit.sha(v.replace(b"\r\n", b"\n")) for k, v in raw.items() if k != audit.LOCK}
    require(lock["version"] == "SC1" and sources == lock["package"], "SC1 drift")
    return audit.sha(audit.canonical(lock))


def record(meta, raw, fields):
    rows = csv.reader(StringIO(audit.read(meta/"RECORD", 2*audit.MIB).decode("utf8")), strict=True)
    observed = {}
    for path, checksum, size in rows:
        require(path not in observed and len(observed) < 2048, "record layout")
        observed[path] = (checksum, size)
    for name, mapping in ((PACKAGE, raw), (meta.name, fields)):
        for path, data in mapping.items():
            pin = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode("ascii")
            require(observed.get(name+"/"+path) == ("sha256="+pin, str(len(data))), "RECORD drift")
    for path in observed:
        if path.startswith(PACKAGE+"/") and "/__pycache__/" not in path:
            require(path.split("/", 1)[1] in raw, "extra record")


def identify(root, checkout=None, expect=None, expect_scope=None):
    root = audit.local(root)
    found = [p for p in root.iterdir() if re.fullmatch(
        r"bioneuron[-_]bench-.*\.(?:dist|egg)-info", p.name, flags=re.I)]
    require(len(found) == 1, "missing or ambiguous distribution")
    meta = audit.local(found[0])
    fields = {name: audit.read(meta/name, 4*audit.MIB) for name in META}
    header = BytesHeaderParser().parsebytes(fields["METADATA"])
    require(header.get_all("Name") == ["bioneuron-bench"] and
            len(header.get_all("Version", [])) == 1, "metadata")
    version = header["Version"]
    require(re.fullmatch("[0-9][0-9a-zA-Z.+_-]{0,63}", version) and
            meta.name == PACKAGE+"-"+version+".dist-info", "version")
    raw = members(root/PACKAGE)
    record(meta, raw, fields)
    lock = scope(raw)
    identity = dict(format="BI1", version=version,
                    package={k: audit.sha(v) for k, v in raw.items()},
                    metadata={k: audit.sha(v) for k, v in fields.items()})
    fingerprint = audit.sha(audit.canonical(identity))
    if expect is not None:
        require(expect == fingerprint, "build mismatch")
    if expect_scope is not None:
        require(expect_scope == lock, "scope mismatch")
    if checkout is not None:
        expected = members(audit.local(checkout)/PACKAGE)
        require(scope(expected) == lock, "checkout mismatch")
    checks = {"checkout": checkout is not None, "build": expect is not None,
              "scope": expect_scope is not None}
    return dict(format="BI1", version=version, build_sha256=fingerprint,
                scope_sha256=lock, package_files=len(raw), checks=checks,
                status="matched" if any(checks.values()) else "inspected",
                eligible=False, official=False)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--checkout", type=Path, help="compare normalized source and SC1 with this checkout")
    cli.add_argument("--expect", help="separately retained exact build fingerprint")
    cli.add_argument("--expect-scope", help="separately retained SC1 scope digest")
    args = cli.parse_args()
    try:
        require(sys.flags.isolated and sys.prefix != sys.base_prefix, "use isolated virtual environment")
        root = audit.local(sysconfig.get_path("purelib"))
        require(root.is_relative_to(audit.local(sys.prefix)), "outside environment")
        spec = PathFinder.find_spec(PACKAGE)
        require(spec is not None and spec.origin and audit.local(spec.origin) == root/PACKAGE/"__init__.py",
                "unexpected import target")
        print(json.dumps(identify(root, args.checkout, args.expect, args.expect_scope)))
    except (OSError, ValueError, TypeError, KeyError, RecursionError, csv.Error, OverflowError):
        print(json.dumps(dict(status="rejected", eligible=False, official=False)))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
