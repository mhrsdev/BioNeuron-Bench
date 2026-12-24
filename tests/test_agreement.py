import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np

from bioneuron_bench import agreement as av


class Agreement(unittest.TestCase):
    def test_identity(self):
        y = np.array([1,0,1,0])
        z = np.array([0,0,1,1])
        for yhat in (y,1-y,1-z):
            for zhat in (z,1-z,1-y):
                truth = [v==i for v in y for i in z]
                pred = [v==i for v in yhat for i in zhat]
                hits = sum(int(v==p) for v,p in zip(truth,pred))
                self.assertEqual(av.crossed(yhat,y,zhat,z)["correct"],hits)
            self.assertEqual(av.crossed(yhat,y,np.ones(4),z)["correct"],8)
        self.assertEqual(av.crossed(1-y,y,1-z,z)["correct"],16)

    def test_crossed_interval(self):
        y = np.array([1,0,0,1])
        z = np.array([1,1,0,0])
        self.assertEqual(av.ci(av.bootstrap(y,y,z,z)),[1.,1.])
        self.assertEqual(av.ci(av.bootstrap(1-y,y,z,z)),[0.,0.])
        self.assertEqual(av.ci(av.bootstrap(np.zeros(4),y,z,z)),[.5,.5])

    def test_shapes_and_tie(self):
        inputs = np.zeros((3,4))
        pred,blind = av.centroid(inputs,np.array([1,0,0]),inputs)
        self.assertEqual(pred.tolist(),[0,0,0])
        self.assertEqual(blind,0)
        self.assertEqual(av.vector(np.zeros(800),"spectrum").shape,(257,))

    def test_isolation(self):
        def check(x,v):
            self.assertIsNone(x.base)
            self.assertIsNone(v.base)
            self.assertFalse(x.flags.writeable or v.flags.writeable)
            return 0
        a,v = np.ones((2,1)),np.ones((3,2))
        self.assertEqual(av.cross_predict(check,a,v).shape,(2,3))
        with self.assertRaises(ValueError):
            av.cross_predict(lambda x,y:True,a,v)

    def test_refuse(self):
        def decline():
            raise av.Unsupported()
        self.assertEqual(av.external(decline,None,50)["status"],"unsupported")

    def test_header(self):
        with self.assertRaises(ValueError):
            list(av.parse(b"bad",1,"Training file"))
        self.assertTrue(all(len(row[-1])==64 for row in av.PINS))

    def test_gate(self):
        with TemporaryDirectory() as folder, patch.object(av,"inputs",return_value=(None,{"a":1})):
            approved = Path(folder)/"inputs.json"
            output = Path(folder)/"result.json"
            approved.write_text('{"a":true}')
            with self.assertRaises(ValueError):
                av.run(None,None,output,approved)
            self.assertFalse(output.exists())
            approved.write_text('{"a":1}')
            with patch.object(av,"prefixes",return_value=[]):
                av.run(None,None,output,approved)
            self.assertFalse(av.loads(output.read_bytes())["eligible"])
