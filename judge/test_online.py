"""Test only the reviewed public reference and local protocol."""
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/"bioneuron_bench")]
from online import frozen,canonical,exercise
from centroid import Centroid,dispatch
from stream_score import Scorer


class Delivery(unittest.TestCase):
    def test_core_unchanged(self):
        frozen()

    def test_bad_message(self):
        learner=Centroid()
        dispatch(learner,None,{"reset":True})
        for obj in ({"teach":1},{"x":[0.]*16,"id":12},{"seed":1},{"reset":1},
                    {"x":[0.]*15},{"x":[float("nan")]*16},{"x":[True]*16}):
            with self.assertRaises(ValueError):
                dispatch(learner,None,obj)
        last,_=dispatch(learner,None,{"x":[.25]*16})
        last,_=dispatch(learner,last,{"teach":1})
        with self.assertRaises(ValueError):
            dispatch(learner,last,{"teach":1})

    def test_score_order(self):
        sc=Scorer()
        signal=canonical(dict(index=0,target=1,choice=1,score=0))
        self.assertEqual(sc.step(signal),canonical(dict(committed=1)))
        for row in (signal,b'{"end":1}\n',b'{"complete":1}\n',
                    canonical(dict(index=1,target=1,choice=1,score=1,earned=1))):
            with self.assertRaises(ValueError):
                sc.step(row)

    def test_no_early_feedback(self):
        import json
        from types import SimpleNamespace
        import numpy as np
        calls=[]
        def actor(data):
            calls.append(set(json.loads(data)).pop())
            return b'{"ok":1}\n' if calls[-1]=="reset" else b'{"prediction":0}\n'
        def dishonest(data):
            calls.append("score")
            return b'{"committed":2}\n'
        trial=SimpleNamespace(x=np.zeros(16),score=True,target=0,feedback=True)
        with self.assertRaises(ValueError):
            exercise([dict(axis="pattern",level=1,index=0)],lambda *_:[trial],
                     lambda *_:(1,2),actor,dishonest)
        self.assertEqual(calls,["reset","x","score"])


if __name__=="__main__":
    unittest.main()
