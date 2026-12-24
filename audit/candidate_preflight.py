"""Check a trusted installed build, reviewed scope and approved RG1 closure together."""
import argparse
from importlib.machinery import PathFinder
import json
from pathlib import Path
import sys
import sysconfig

if __package__:
    from . import build_identity as bi
else:
    if not sys.flags.isolated:
        raise SystemExit("Use python -I -B audit/candidate_preflight.py")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_identity as bi

PINS = {"build_sha256", "scope_sha256", "trust_sha256", "identity_sha256", "review_sha256"}


def assess(args, installation, scope, rg):
    rg.token(args.expect)
    raw = rg.regular(rg.safe_path(args.plan), 4096)
    rg.must(rg.sha(raw) == args.expect)
    plan = rg.loads(raw)
    rg.must(type(plan) is dict and set(plan) == PINS)
    for value in plan.values():
        rg.token(value)
    checkout = Path(__file__).resolve().parents[1]
    build = bi.identify(installation, checkout, plan["build_sha256"], plan["scope_sha256"])
    report = scope.build(scope.locked(checkout))
    scope.verify(report, checkout/"docs"/"release-scope")
    rg.must(build["build_sha256"] == plan["build_sha256"])
    rg.must(report["lock_sha256"] == build["scope_sha256"] == plan["scope_sha256"])
    rg.must(report["required_replicate_rows"] == 2220 and report["verified_replicate_rows"] == 0)
    code, result = rg.execute(args.bundle, args.trust, plan["trust_sha256"])
    rg.must(code == 3 and result["status"] == "receipts_verified_release_blocked")
    rg.must(result["scope"] == "review" and result["resources"]["identity"] == plan["identity_sha256"])
    rg.must(result["review_sha256"] == plan["review_sha256"])
    rg.must(result["trust_sha256"] == plan["trust_sha256"] and result["blockers"])
    rg.must(result["eligible"] is False and result["official"] is False)
    rg.must(result["candidate"] is None and result["bns"] is None)
    return dict(result, plan_sha256=args.expect, build_sha256=build["build_sha256"],
                scope_sha256=report["lock_sha256"], required=2220, adjudicated=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "bundle", "trust"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--expect", required=True)
    args = parser.parse_args()
    try:
        bi.require(sys.flags.isolated and sys.prefix != sys.base_prefix, "isolated venv required")
        root = bi.audit.local(sysconfig.get_path("purelib"))
        spec = PathFinder.find_spec(bi.PACKAGE)
        bi.require(root.is_relative_to(bi.audit.local(sys.prefix)) and spec and spec.origin and
                   bi.audit.local(spec.origin) == root/bi.PACKAGE/"__init__.py", "unexpected package")
        from bioneuron_bench import nec_release as rg, release_scope as scope
        result = assess(args, root, scope, rg)
    except Exception:
        print(json.dumps(dict(status="rejected", eligible=False, official=False, candidate=None, bns=None)))
        return 2
    print(json.dumps(result, allow_nan=False))
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
