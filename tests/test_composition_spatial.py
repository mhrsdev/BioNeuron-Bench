import unittest

from bioneuron_bench.composition_spatial import conditions, spatial_hits, align


class Design(unittest.TestCase):
    def test_spatial(self):
        for level in range(1,8):
            for name, stream, _ in conditions("spatial",level,73):
                result = spatial_hits(stream,name,level)
                self.assertEqual(result["relation"],len(stream)//2)
                if name != "original":
                    self.assertEqual(result["pixel_upper"],len(stream)//4)
                if name == "diagonal":
                    self.assertEqual(result["box_upper"],len(stream)//4)

    def test_inverse(self):
        for axis in ("generalization","reversal","adaptability"):
            arms = list(conditions(axis,7,73))
            for name,stream,seed in arms[1:]:
                self.assertEqual(seed,arms[0][2])
                for a,b in zip(arms[0][1],stream):
                    self.assertEqual(a.target,b.target)
                    self.assertTrue((align(a.x,"original")[:9]==align(b.x,name)[:9]).all())
                    self.assertEqual(b.x[12:14].sum()==2,b.score)
