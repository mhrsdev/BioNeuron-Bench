"""No measured inputs, network or hidden files used by these tests."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np

from bioneuron_bench import measured_voltage as m


class TestMeasured(unittest.TestCase):
    def test_drive(self):
        x = np.r_[np.zeros(1100),np.ones(9000)*10.]
        self.assertEqual(m.window(x),100)
        self.assertIsNone(m.window(x[:-1]))
        z = m.features(x[100:])["filtered"]
        self.assertEqual(z[1000],0.)
        self.assertAlmostEqual(z[2000],10*(1-np.exp(-1)))
        self.assertAlmostEqual(m.physical(np.array([2]),dict(scale=.001,offset=.002),1000)[0],4.)
        with self.assertRaises(ValueError):
            m.physical(np.array([np.nan]),dict(scale=.001,offset=.002),1000)

    def test_event_window(self):
        ref = np.full(m.N,-70.)
        pred = ref.copy()
        self.assertIsNone(m.accuracy([(ref,pred)])["event_f1"])
        ref[[200,400]] = 10.
        pred[300] = 5.
        a = m.accuracy([(ref,pred)])
        self.assertEqual(a["paired"],1)
        self.assertAlmostEqual(a["event_f1"],2/3)
        pred[300] = -70.
        pred[501] = 10.
        self.assertEqual(m.accuracy([(ref,pred)])["paired"],0)

    def test_overlap(self):
        for k in (0,1,2,4):
            items = list(map(list,m.ASSETS))
            items[3][k] = items[0][k]
            with self.assertRaises(ValueError):
                m.partition(items)

    def test_bad_commitment(self):
        args = SimpleNamespace(data=None,phase="score",fit=None,fit_sha="0"*64,
                               predictions=None,prediction_sha="1"*64)
        with patch.object(m,"fit",return_value=({},[])), patch.object(m,"predict",return_value=({},[])), \
                patch.object(m,"verify",side_effect=[None,ValueError()]), patch.object(m,"score") as score:
            with self.assertRaises(ValueError):
                m.evaluate(args)
            score.assert_not_called()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"fake.json"
            path.write_bytes(b"{}\n")
            with self.assertRaises(ValueError):
                m.verify(path,"0"*64,{})
            with self.assertRaises(ValueError):
                m.verify(path,m.sha256(path.read_bytes()).hexdigest(),{"x":2})

    def test_drives_only(self):
        try:
            import h5py
        except ImportError:
            self.skipTest("optional h5py")
        with h5py.File("inert.h5","w",driver="core",backing_store=False) as file:
            g = file.create_group("stimulus/presentation/a")
            g.attrs.update(neurodata_type="CurrentClampStimulusSeries",
                           stimulus_description=m.PROFILE,sweep_number=1)
            t = g.create_dataset("starting_time",data=0.)
            t.attrs.update(rate=m.HZ,unit="Seconds")
            d = g.create_dataset("data",data=np.r_[np.zeros(1000),np.ones(9000)*10.])
            d.attrs.update(conversion=1.e-12,unit="amperes")
            _,rows = m.read(file,False)
            self.assertEqual(rows[0][1:],(None,None))
            with self.assertRaises(KeyError):
                m.read(file,True)
            t.attrs["rate"] = 20000
            with self.assertRaises(ValueError):
                m.read(file,False)
            t.attrs["rate"] = m.HZ
            d.attrs["unit"] = "volts"
            with self.assertRaises(ValueError):
                m.read(file,False)
