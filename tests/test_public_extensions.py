import importlib.util
import tempfile
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

from bioneuron_bench import allen, challenges as c, independent_labels, nec, nec_certificates
from bioneuron_bench import nec_matching, stable


class Portable(unittest.TestCase):
    def test_color_controls(self):
        records = list(c.generate(11,"relation",1))
        for phase in ("source","probe"):
            cases = [(x,y) for code,x,y in records if code==phase]
            self.assertEqual(len(cases),128)
            for a,b in combinations(range(3),2):
                counts = Counter((x[a*5:a*5+5]+x[b*5:b*5+5],y) for x,y in cases)
                for fields,y in counts:
                    self.assertEqual(counts[fields,y],counts[fields,1-y])
        self.assertEqual(len(set(x for _,x,y in records)),256)
        perm = (3,2,0,4,1)
        for _,x,y in records:
            renamed = tuple(perm[x[i+perm.index(j)]] for i in (0,5,10) for j in range(5))
            self.assertEqual(c.Reference().predict(renamed),y)

    def test_memory_control(self):
        rows = [c.memory(i) for i in range(20)]
        first = [r[0]["accuracy"] for r in rows]
        self.assertEqual(sum(e["range"] is None for e in first),2)
        for world in rows:
            self.assertEqual(len(world),5)
            for row in world:
                m = row["accuracy"]
                self.assertEqual(m["natural"],m["renamed"])
                self.assertEqual(m["no_feedback"],0)
                self.assertIn(m["range"],(None,1.))

    def test_fresh_credit_and_invalid_answer(self):
        class Model:
            def reset(self,*args):
                pass

            def predict(self,x):
                x.flags.writeable = True
                x[:] = 1
                return 0

            def learn(self,x,y):
                if x.any():
                    raise AssertionError("exposed mutated prediction")

        xs = np.zeros((2,16))
        self.assertEqual(independent_labels.play(Model,0,xs,[0,1])["balanced"],.5)
        self.assertRaises(ValueError,independent_labels.play,Model,0,xs,[0,2])
        self.assertFalse(nec_certificates.verify(((10,),)*2,b'{}')[2])
        cases = nec_matching.block(nec_matching.OBJECTS)
        a,b = [next(i for i,(_,y) in enumerate(cases) if y==(j,)) for j in (0,1)]
        cases[a],cases[b] = (cases[a][0],(1,)),(cases[b][0],(0,))
        self.assertRaises(ValueError,nec_matching.validate,cases)

    def test_buffers(self):
        class Under(nec.Adapter):
            def buffers(self):
                return 1
        self.assertRaisesRegex(ValueError,"buffer",nec.evaluate,nec.schedule(12),"A",12,Under)

    def test_transfer_and_time(self):
        for name in c.FAMILIES:
            episode = list(c.generate(7,name,1))
            metrics = c.run_world(episode,c.Reference,7)
            self.assertEqual(set(metrics),set(c.ARMS))
            self.assertEqual(metrics["clock"]["count"],sum(e[0]=="probe" for e in episode))

    def test_weighted_totals(self):
        data = stable.base.loads((Path(__file__).resolve().parents[1]/"docs/nec-bns-example/panel.json").read_bytes())
        result = stable.d2.calculate(data)
        values = {k:dict(worlds=[.6]*5) for k in stable.base.PLAN}
        result.update(stable.d2.combine(values,[.6]*5))
        rendered = stable.package(result,provenance={"test":True})
        self.assertAlmostEqual(rendered["provisional"],60000)
        self.assertAlmostEqual(sum(x["points"] for x in rendered["categories"].values()),60000)
        self.assertEqual((len(rendered["domains"]),len(rendered["stages"])),(5,5))
        self.assertIn(b"60,000.0000",stable.render(rendered)["index.html"])
        self.assertFalse(rendered["official"])


@unittest.skipUnless(importlib.util.find_spec("h5py"),"measured extra required")
class Measured(unittest.TestCase):
    def setUp(self):
        import h5py
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.nwb = self.root/"cell.nwb"
        self.csv = self.root/"selection.csv"
        self.csv.write_text("sweep,stimulus,response\ns1,stimulus/presentation/Sweep_1,acquisition/timeseries/Sweep_1\n")
        self.y = np.full(120,-65.)
        self.y[30:33] = 15.
        with h5py.File(self.nwb,"x") as f:
            for name,unit,data in (("stimulus/presentation","A",np.arange(120)*1e-12),
                                   ("acquisition/timeseries","V",self.y*.001)):
                g = f.create_group(name+"/Sweep_1")
                g.create_dataset("data",data=data).attrs["unit"] = unit
                g.create_dataset("starting_time",data=0.).attrs["rate"] = 1000.

    def test_voltage(self):
        cmd = self.root/"commands.npz"
        allen.commands(self.nwb,self.csv,cmd)
        with np.load(cmd) as data:
            self.assertEqual(set(data.files),{"s1","s1__Hz"})
            np.testing.assert_allclose(data["s1"],np.arange(120))
        pred = self.root/"pred.npz"
        np.savez(pred,s1=self.y)
        s = allen.compare(self.nwb,self.csv,pred,self.root/"out")
        self.assertEqual(s["candidate"]["event_f1"],1)
        self.assertEqual(s["shifted"]["event_f1"],0)
        self.assertEqual(s["constant"]["active_exact"],0)
        self.assertIsNone(s["candidate"]["experimental_cell"])
        for bad in (np.ones(6),np.full(120,np.nan)):
            np.savez(pred,s1=bad)
            self.assertRaises(ValueError,allen.compare,self.nwb,self.csv,pred,self.root/"bad")

    def test_alignment(self):
        import h5py
        with h5py.File(self.nwb,"r+") as f:
            f["acquisition/timeseries/Sweep_1/starting_time"].attrs["rate"] = 2000
        self.assertRaises(ValueError,allen.commands,self.nwb,self.csv,self.root/"bad.npz")
