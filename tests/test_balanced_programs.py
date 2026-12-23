import unittest
from bioneuron_bench.balanced_programs import cell,solve,tables,inverse


class Controls(unittest.TestCase):
    def test_synthetic(self):
        for level in (1,3,12):
            rows = cell(700,level,set())
            self.assertEqual(len(rows),96)
            tables(rows)
            for x,y in rows:
                self.assertEqual(len(x),40)
                self.assertEqual(solve(x),y)
                self.assertEqual(inverse(x,y),x[2])
            with self.assertRaises(ValueError):
                tables(rows[:-1])
