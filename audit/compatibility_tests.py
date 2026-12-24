"""CP1 isolated discovery. Run only on a reviewed checkout and installed wheel."""
from pathlib import Path
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREFIX = Path(sys.prefix).resolve()


def check_imports():
    for name, module in list(sys.modules.items()):
        if name == "bioneuron_bench" or name.startswith("bioneuron_bench."):
            where = getattr(module, "__file__", None)
            if not where or not Path(where).resolve().is_relative_to(PREFIX):
                raise RuntimeError(f"non-installed import {name}")
    if ROOT in {Path(p).resolve() for p in sys.path}:
        raise RuntimeError("checkout on search path")


def main():
    if not sys.flags.isolated or sys.prefix == sys.base_prefix or Path.cwd().resolve() != ROOT:
        raise RuntimeError("run from checkout root in isolated installed environment")
    import bioneuron_bench
    check_imports()
    if "audit" in sys.modules:
        raise RuntimeError("unexpected existing audit helpers")
    helpers = types.ModuleType("audit")
    helpers.__path__ = [str(ROOT / "audit")]
    sys.modules["audit"] = helpers
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    sys.path[:] = [p for p in sys.path if Path(p).resolve() != ROOT]
    check_imports()
    # Run the affected module first, exactly once, preserving all discovered cases.
    def flatten(group):
        for case in group:
            if isinstance(case, unittest.TestSuite):
                yield from flatten(case)
            else:
                yield case

    cases = list(flatten(suite))
    cases.sort(key=lambda case: not case.id().startswith("test_alpha_memory."))
    if sum(case.id().startswith("test_alpha_memory.") for case in cases) != 4:
        raise RuntimeError("missing memory checks")
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(cases))
    check_imports()
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
