import unittest
import numpy as np
from bioneuron_bench.kar_adapter import Readout, exercise, bit


class Custom(unittest.TestCase):
    def test_no_teacher_in_frozen_mode(self):
        class Guard(Readout):
            def predict(self, key):
                if type(key) is not int:
                    raise ValueError("only scalar keys allowed")
                return super().predict(key)

            def learn(self, key, target):
                raise AssertionError("teacher leak")

        cell = next(exercise(Guard,world_seed=6800,model_seed=90,supervised=False))
        self.assertEqual(cell["teacher_calls"],0)
        self.assertIsNone(cell["J"])
        self.assertEqual(cell["state_bytes"],29*128*8)

    def test_mistake_rule(self):
        m = Readout(9)
        self.assertEqual(bit(m,222),0)
        h = m.encode(222)
        initial = m.save()
        m.learn(222,1)
        np.testing.assert_allclose(h,m.weights)
        self.assertEqual(bit(m,222),1)
        m.load(initial)
        self.assertEqual(bit(m,222),0)
        self.assertEqual(initial,m.save())

    def test_invalid_bit(self):
        class Invalid:
            def predict(self,key):
                return True
        self.assertRaises(ValueError,bit,Invalid(),1)
