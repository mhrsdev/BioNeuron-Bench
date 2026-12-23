"""Only synthetic public test vectors. No live keys or submissions."""
import unittest
from copy import deepcopy
from hashlib import sha256
from bioneuron_bench import integrity as I


def fixture(failure=False,reuse=False):
    def digest(k):
        return sha256(str(k).encode()).hexdigest()
    manifest = {key:digest(key) for key in I.FREEZE}
    manifest.update(cases=[digest(i) for i in range(5)],revision="a"*40)
    frozen = I.freeze(manifest)
    reveals = [(bytes([1 if reuse else i+1])*32,bytes([i+10])*32) for i in range(5)]
    commitments = [I.commitment(frozen,*r) for r in reveals]
    parent = I.initial(frozen,commitments)
    rows = []
    for i,case in enumerate(manifest["cases"]):
        row = {k:digest((k,i)) for k in I.RECEIPT}
        row.update(case=case,world=commitments[i],previous=parent,
                   status="timeout" if failure and i==3 else "completed")
        rows.append(row)
        parent = I.entry(row)
    return dict(manifest=manifest,openings=reveals,records=rows,frozen=frozen,
                commitments=commitments,tip=parent)


class Integrity(unittest.TestCase):
    def test_transcript(self):
        primary = fixture()
        self.assertEqual(I.verify(**primary)["incomplete"],[])
        fail = I.verify(**fixture(failure=True))
        self.assertEqual(len(fail["incomplete"]),1)
        self.assertFalse(fail["official"])
        self.assertIsNone(fail["bns"])
        self.assertRaises(ValueError,I.verify,**fixture(reuse=True))

    def test_changes(self):
        for mutate in (lambda x:x["records"].reverse(),
                       lambda x:x["records"].pop(),
                       lambda x:x["records"][0].update(prediction="1"*64),
                       lambda x:x["records"][2].update(aux="other"),
                       lambda x:x["records"][3].update(status="completed"),
                       lambda x:x["manifest"].update(scorer="b"*64),
                       lambda x:x["manifest"]["cases"].reverse(),
                       lambda x:x["openings"].reverse(),
                       lambda x:x["commitments"].reverse(),
                       lambda x:x.update(tip="a"*64)):
            panel = fixture(failure=True)
            mutate(panel)
            self.assertRaises(ValueError,I.verify,**panel)

    def test_cross_binding(self):
        old = fixture()
        new = deepcopy(old)
        new["manifest"]["revision"] = "1"*40
        new["frozen"] = I.freeze(new["manifest"])
        self.assertRaises(ValueError,I.verify,**new)
        self.assertRaises(ValueError,I.commitment,old["frozen"],bytes(32),bytes([1])*32)
