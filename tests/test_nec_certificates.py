import unittest

from bioneuron_bench.nec_certificates import (
    ACTIONS, IDS, STATUS, cells, challenges, decode, evidence,
    family, fields, joint, response, sample, solve, verify,
)


class CertificateTests(unittest.TestCase):
    base = (5, 3, 3, 6, 3, 6, 6, 0)

    def test_orbits(self):
        self.assertEqual(len(set(ACTIONS)), 48)
        for act in ACTIONS:
            self.assertEqual(family(self.base), family(tuple(self.base[i] for i in act)))

    def test_trade(self):
        shapes = set()
        for t in range(4):
            wire, expected = sample(cells(self.base, t), IDS, (1, 2, 0))
            rows = decode(wire)
            self.assertEqual(solve(rows), expected)
            self.assertEqual(len(expected), t)
            keys = fields(rows, len(wire), 3)
            shapes.add((keys["lengths"], keys["pairs"], len(wire)))
            status = STATUS[min(2,t)]
            self.assertEqual(joint(keys), status)
            w, e = evidence(rows, status, partial=False)
            self.assertEqual(verify(rows, response(status,w,e)), (status, t>0, True))
            for payload in challenges(rows,status,w,e):
                self.assertFalse(verify(rows, payload)[2])
        self.assertEqual(len(shapes), 1)

    def test_noncanonical_proofs(self):
        rows = ((10, 11), (10, 12), (10, 11))
        self.assertTrue(verify(rows, response("one", [10], [-1,1,2]+[2]*29))[2])
        self.assertEqual(verify(rows, response("one", [10])), ("one",True,False))
        for index in (True, 1.0, -1, 3):
            self.assertFalse(verify(rows, response("one", [10], [-1,index,2]+[2]*29))[2])
        rows = ((10, 11, 12),)*3
        self.assertTrue(verify(rows, response("many", [11,12]))[2])
        for w in ([10,10],[12,11],[10,13],[10,True],[10.0,11],[10],[10,11,12]):
            self.assertFalse(verify(rows, response("many", w))[2])

    def test_malformed(self):
        rows = ((10, 11),)*3
        ok = response("many", [10,11])
        bad = [b'{', b'{}', b'null', ok+b' '*513, ok+b'\xff',
               b'{"status":"none",'+ok[1:], b'{"extra":0,'+ok[1:],
               ok.replace(b'many', b'other'), ok.replace(b'10', b'NaN'),
               ok.replace(b'10', b'Infinity'), ok.replace(b'10', b'-Infinity')]
        for item in bad:
            self.assertEqual(verify(rows,item), (None, False, False))

    def test_bad_singleton(self):
        rows = ((10,11),)*3
        self.assertFalse(verify(rows, response("one", [10], [-1]+[0]*31))[2])
        self.assertFalse(verify(rows, response("none", [], [0]*32))[2])
