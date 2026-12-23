"""Synthetic public test vectors only. A self-issued witness cannot establish trust."""
from unittest import TestCase
from copy import deepcopy
from bioneuron_bench import integrity as ledger
from bioneuron_bench.admission import audit,fingerprint


def fixture(count=20, status="completed",permutation="shuffle"):
    axis = dict(name="toy",levels=2,classes=2,count=100,permutation=permutation)
    plan = dict(worlds=count,axes=[axis],revision="RC1-preflight",contract=fingerprint("demo"))
    cases = [fingerprint(["toy",l,i]) for l in (1,2) for i in range(count)]
    manifest = {k:fingerprint(k) for k in ledger.FREEZE}
    manifest.update(protocol=fingerprint(plan),cases=cases,revision="a"*40)
    f = ledger.freeze(manifest)
    openings = [[fingerprint([i,"seed"]),fingerprint([i,"nonce"])] for i in range(len(cases))]
    commitments = [ledger.commitment(f,bytes.fromhex(a),bytes.fromhex(b)) for a,b in openings]
    parent = ledger.initial(f,commitments)
    records,results = [],[]
    for j,key in enumerate(cases):
        hits = dict(model=30+j,baseline=50,no_learning=50,shuffled_feedback=49)
        if permutation=="shuffle":
            hits["permuted"] = 57
        result = dict(stream=fingerprint([j,"data"]),balance=[50,50],hits=hits,
                      permutation=fingerprint(j) if permutation=="shuffle" else None)
        row = dict(world=commitments[j],case=key,status=status,
                   prediction=fingerprint(result),feedback=fingerprint(["feed",j]),
                   resources=fingerprint(["cost",j]),log=fingerprint(["log",j]),previous=parent)
        parent=ledger.entry(row)
        results.append(result)
        records.append(row)
    panel=dict(plan=plan,manifest=manifest,openings=openings,records=records,results=results)
    return panel,dict(frozen=f,tip=parent,commitments=commitments)


class Admission(TestCase):
    def test_signed(self):
        for mode in ("preserve","shuffle"):
            r=audit(*fixture(permutation=mode))
            self.assertFalse(r["official"])
            self.assertIsNone(r["bns"])
            self.assertEqual(len(r["summary"]),2)
            self.assertAlmostEqual(r["summary"][0]["paired_minus_baseline"][0],-.21)

    def test_incomplete(self):
        for n in (5,19):
            with self.assertRaises(ValueError):
                audit(*fixture(n))
        for status in ("failed","interrupted","timeout","unsupported"):
            with self.assertRaises(ValueError):
                audit(*fixture(status=status))

    def test_changes(self):
        panel,witness=fixture()
        for edit in (lambda p:p["plan"]["axes"][0].update(levels=1),
                     lambda p:p["results"][2]["hits"].update(model=99),
                     lambda p:p["results"][1].update(permutation=None),
                     lambda p:p["results"].pop(),
                     lambda p:p["records"].reverse(),
                     lambda p:p["openings"].__setitem__(6,p["openings"][2])):
            changed=deepcopy(panel)
            edit(changed)
            with self.assertRaises(ValueError):
                audit(changed,witness)
