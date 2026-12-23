import unittest

import numpy as np
from bioneuron_bench.address_composition import Recent, run_one


class MemoryComposition(unittest.TestCase):
    def test_last_write(self):
        table = Recent()
        table.teach(np.arange(32),np.ones(32))
        table.teach([0,32],[3,2])
        np.testing.assert_array_equal(table.read(np.array([0,1,31,32])),[3,0,1,2])
        self.assertEqual(len(table.dump()),256)

    def test_world(self):
        for n in (16,64):
            row = run_one(0,90,n)
            self.assertEqual(row["table_bytes"],128+2*n)
            self.assertEqual(row["lookup_bytes"],704)
            self.assertEqual(row["hits"][1][0][2],0)
            self.assertTrue(all(c[0]==64 for c in row["both_correct"]))
