import json
import unittest

import numpy as np

from bioneuron_bench.nec_replay import ARMS, TraceStudy, design, schedule, storage, world


class ReplayTests(unittest.TestCase):
    def test_small_fixture(self):
        keys = tuple(range(8))
        for arm in ARMS:
            m = TraceStudy(arm)
            for k in keys:
                m.update("read",(k,),k%2,0)
            original = m.trace[:8].copy()
            self.assertEqual(m.internal("fault",keys)[0],24)
            self.assertFalse(m.weights[:8].any())
            state = {"I":original, "E":np.zeros(8), "R":-original}[arm[0]]
            np.testing.assert_array_equal(state,m.trace[:8])
            self.assertEqual(m.internal("rest",(0,))[0],64)
            gain = {"S":0, "P":1, "B":.25}[arm[1]]
            np.testing.assert_array_equal(state*gain,m.weights[:8])
            self.assertGreater(storage(m)["python_shallow_unique"],m.buffers())
            with self.assertRaises(ValueError):
                m.internal("fault",keys)

    def test_no_hidden_storage(self):
        m = TraceStudy("RB")
        m.extra = 1
        with self.assertRaises(ValueError):
            storage(m)

    def test_bad_exposure(self):
        with self.assertRaises(ValueError):
            design(schedule(7777)[1:])

    def test_off_panel(self):
        record = world(7777)
        payload = json.dumps(record,sort_keys=True,separators=(",",":"),allow_nan=False)
        self.assertEqual(json.loads(payload)["arms"],record["arms"])
        self.assertEqual(set(record["arms"]),set(ARMS))
        self.assertEqual(len(record["damaged"]),8)
        for arm, result in record["arms"].items():
            self.assertEqual(result["rest_operations"],4096)
            self.assertEqual(result["probes"]["pre"]["affected"]["abstain"],8)
            if arm[0]=="E":
                self.assertEqual(result["probes"]["post"]["trace_defined"],0)
            if arm=="IP":
                self.assertEqual(result["exact_nonzero"],8)
