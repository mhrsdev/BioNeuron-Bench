import copy
from functools import partial
import tempfile
from pathlib import Path
import unittest

import numpy as np
from bioneuron_bench.baselines import REGISTRY
from bioneuron_bench.engine import run
from bioneuron_bench.reports import verify
from bioneuron_bench.science import (efficiency_cell, scaling_cell, cognitive_grid,
                                   specimen, dendritic_control, toy_branches)
from bioneuron_bench.claims import PROBES, paired_initial, threshold_control, toy_threshold
from bioneuron_bench.extensions import grouped, Example, interference
from bioneuron_bench.tasks import AXES, MECHANISMS, generate, oracle, content_stress


class Development(unittest.TestCase):
    def test_constructive_ceiling(self):
        for a in AXES:
            if a in MECHANISMS:
                continue
            for l in range(1,8):
                for seed in range(5):
                    seq = generate(a,l,seed)
                    x = [t.x for t in seq]
                    self.assertEqual(list(oracle(a,l,seed,x)), [t.target for t in seq])
                    self.assertEqual({t.target for t in seq if t.score},{0,1})

    def test_shortcuts(self):
        # At L1 forgetting temporal position destroys all class information.
        seq = [t for t in generate("temporal",1,5) if t.score]
        self.assertEqual(len({tuple(sorted(t.x)) for t in seq}),1)
        for a in ("short_memory","long_memory","retention"):
            probes = [t for t in generate(a,7,5) if t.score]
            self.assertEqual(len({t.x.tobytes() for t in probes}),1)
            self.assertEqual(sum(t.target for t in probes),len(probes)//2)
        seq = generate("pattern",7,5)
        flags = lambda xs: {tuple(t.x[12:14]) for t in xs}
        self.assertEqual(flags(seq[:48]),{(0,0),(1,0),(0,1)})
        self.assertEqual(flags(seq[48:]),{(1,1)})

    def test_independent_baselines(self):
        # Scalar drive 1.0 induces a spike on each step of the static cell.
        x = np.array([1.,0.])
        for name,factory in REGISTRY.items():
            m = factory()
            m.reset(1729,2,2)
            if name in ("lif","adaptive","biophysical","local_snn"):
                z = m.features(x)
                np.testing.assert_array_equal(z[1:],np.zeros(3))
                if name=="adaptive":
                    self.assertTrue(0<z[0]<1)
                elif name=="biophysical":
                    self.assertAlmostEqual(z[0],(1-np.exp(-3.6))*8/18)
                else:
                    self.assertEqual(z[0],1.)
            if name=="random":
                expected = np.random.default_rng(1729).integers(2,size=20)
                np.testing.assert_equal([m.predict(x) for _ in expected],expected)
                continue
            before = copy.deepcopy(m)
            for _ in range(20):
                m.learn(x,1)
                m.learn(-x,0)
            self.assertEqual((m.predict(x),m.predict(-x)),(1,0))
            if name=="mlp":
                self.assertFalse(np.array_equal(before.w,m.w))
            elif name=="local_snn":
                self.assertAlmostEqual(m.mu[1,0],1-.85**20)
            elif name=="statistical":
                np.testing.assert_equal(m.mu,[-x,x])

    def test_calibrators(self):
        linear,nonlinear = [dendritic_control(partial(toy_branches,nonlinear=k))
                            for k in (False,True)]
        self.assertEqual(max(t["residual_max"] for t in linear),0)
        self.assertGreater(nonlinear[0]["area_delta"],nonlinear[2]["area_delta"])
        self.assertAlmostEqual(nonlinear[3]["area_delta"],0)
        t = threshold_control(toy_threshold)
        self.assertEqual([u["second_event"] for u in t],[1,0,1,0,1,1])
        self.assertAlmostEqual(t[3]["second_threshold"],1+.5*.8**7)
        self.assertEqual(len(PROBES),10)

    def test_waveforms(self):
        a = [-2,2,-2,2,-2]
        b = [-1,-1,1,-1,-1]
        obj = specimen([(a,b,1000.)],experimental=True)
        self.assertEqual(obj["paired"],1)
        self.assertAlmostEqual(obj["event_f1"],2/3)
        self.assertIsNone(specimen([(b,b,1000.)])["experimental_cell"])
        self.assertIsNone(specimen([([0,0],[0,0],2000.)],experimental=True)["experimental_cell"])
        self.assertLess(specimen([(a,[-1]*5,1000.)],experimental=True)["experimental_cell"],500)

    def test_scores_and_floor(self):
        self.assertIsNone(efficiency_cell(1,1,1,10000,9000))
        self.assertIsNone(scaling_cell(.5,1,1,1,1))
        self.assertAlmostEqual(efficiency_cell(1,1,1,2**20,100000,audited=True),500)
        self.assertAlmostEqual(scaling_cell(1,1,2,4,2,audited=True),500)
        self.assertIsNone(cognitive_grid([[1]*7]*21))
        # A symmetric, chance-centered pair has positive per-cell clipping bias.
        raw = np.array([.4,.6])
        self.assertAlmostEqual(np.maximum(0,2*raw-1).mean(),.1)
        self.assertAlmostEqual(max(0,2*raw.mean()-1),0)

    def test_disjoint_groups(self):
        a = [Example("first",np.array([-1.]),0),Example("second",np.array([1.]),1)]
        b = [Example("third",np.array([-.5]),0),Example("third",np.array([.5]),1)]
        def check(xs):
            return grouped(REGISTRY["statistical"],a,xs,modality="audio",classes=2)
        self.assertEqual(check(b)["macro_group_accuracy"],1.)
        self.assertIsNone(check(b)["interval"])
        for bad in [a,[Example("other",np.array([1.]),0),b[1]]]:
            self.assertRaises(ValueError,check,bad)

    def test_state_and_control(self):
        obs = paired_initial(REGISTRY["statistical"])
        self.assertTrue(all(r["unlabeled"]==.5 for r in obs["pairs"]))
        for r in interference(REGISTRY["random"],10)["runs"]:
            self.assertEqual(r["observations"][-1]["before"],r["observations"][-1]["after"])
        for w in (16,64,256):
            for item in content_stress(313,w):
                self.assertEqual(item.target,int(np.prod(item.x)>0))
                self.assertEqual(len(item.x),w)

    def test_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)/"example"
            run(REGISTRY["random"],axes=["pattern"],levels=[1],out=d)
            self.assertEqual(verify(d)["recomputed"],5)
            (d/"runs.csv").write_text("changed",encoding="utf8")
            self.assertRaises(ValueError,verify,d)
