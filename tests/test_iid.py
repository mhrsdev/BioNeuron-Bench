import unittest
import numpy as np

from bioneuron_bench.independent_labels import LEVELS,field,paired,play,summarize
from bioneuron_bench.tasks import generate


class Independent(unittest.TestCase):
    def test_released_conditionals(self):
        for level in LEVELS:
            rng = np.random.default_rng(7121)
            polarity = int(rng.integers(2))
            rng.integers(3)
            trial = generate("online",level,7121)
            for i,t in enumerate(trial):
                if i%48==0:
                    rng.permutation(np.repeat([0,1],24))
                row = field(rng,level,i)
                np.testing.assert_array_equal(row[t.target^polarity],t.x)
                self.assertTrue(t.feedback and t.score)

    def test_nuisance(self):
        for l in LEVELS:
            _,arms = paired(20,l)
            x,a = arms["balanced"]
            y,b = arms["independent"]
            self.assertEqual(a[:48].sum(),24)
            self.assertEqual(a[48:].sum(),24)
            np.testing.assert_array_equal(x[:,3:],y[:,3:])
            np.testing.assert_array_equal(x[a==b],y[a==b])
            self.assertTrue(np.all(np.sign(x[a!=b,:3])==-np.sign(y[a!=b,:3])))
        self.assertRaises(ValueError,paired,32,1)
        self.assertRaises(ValueError,summarize,[],LEVELS)

    def test_feedback_timing(self):
        calls = []
        class Spy:
            def reset(self,seed,width,classes):
                calls.append((seed,width,classes))

            def predict(self,x):
                self_shape = (x.shape,x.flags.writeable,x.base is None)
                calls.append(self_shape)
                return 0

            def learn(self,x,y):
                calls.append(y)

        result = play(Spy,89,np.zeros((3,16)),np.ones(3,dtype=int))
        self.assertEqual(calls,[(89,16,2)]+[((16,),False,True),1]*3)
        self.assertEqual(result["raw"],0.)
        self.assertIsNone(result["balanced"])
