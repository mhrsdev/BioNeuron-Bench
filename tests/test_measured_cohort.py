"""DB3 checks on generated arrays only."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from bioneuron_bench import measured_cohort as z


class TestDB3(unittest.TestCase):
    def test_current_rules(self):
        self.assertIsNone(z.window(np.r_[np.zeros(5),-10*np.ones(1000),np.zeros(9000)]))
        self.assertIsNone(z.window(np.r_[np.zeros(999),10*np.ones(9000)]))
        self.assertIsNone(z.window(np.r_[np.zeros(1000),np.ones(9000)]))
        self.assertEqual(z.window(np.r_[np.zeros(1000),2*np.ones(9000)]),0)

    def test_minimum(self):
        self.assertTrue(z.minimum([{"eligible":3}]*4,4))
        bad = [{"eligible":2},{"eligible":10}]
        self.assertFalse(z.minimum(bad,2))
        report = z.packet("score",bad,{},False)
        self.assertIsNone(report["voltage"])
        self.assertEqual(report["subjects"],bad)
        self.assertNotIn("animal_means",report)

    def test_receipt_gate(self):
        args = SimpleNamespace(phase="score",data=None,census=None,census_sha="x",fit=None,
                               fit_sha="y",predictions=None,predictions_sha="z")
        coverage = [{"eligible":3}]*4
        with patch.object(z,"census",return_value=(coverage,[])), \
                patch.object(z.m,"verify",side_effect=[None,None,ValueError()]), \
                patch.object(z,"labeled",return_value=(coverage[:2],[])) as access, \
                patch.object(z,"fit",return_value=({},[])), \
                patch.object(z,"forecast",return_value=([],[])):
            with self.assertRaises(ValueError):
                z.evaluate(args)
            access.assert_called_once_with(None,coverage,(0,1))

    def test_forecast(self):
        x = np.r_[np.zeros(1000),np.full(9000,2.)]
        drives = [{"a":x,"b":x*2,"c":x*3} for _ in range(4)]
        rec = [dict(mouse=i,rows=[dict(key=k,sweep=j,step_pA=float(v[-1]))
                                   for j,(k,v) in enumerate(d.items())]) for i,d in enumerate(drives)]
        labels = [{k: .1*v-70 for k,v in d.items()} for d in drives[:2]]
        params,bank = z.fit(rec,drives,labels)
        _,pred = z.forecast(rec,drives,params,bank)
        subjects = [dict(rows=[dict(key=k) for k in values]) for values in labels]
        stats = z.summarize(subjects,labels,pred)
        self.assertAlmostEqual(stats["animal_means"]["instant"]["rmse_mV"],0)
        self.assertIsNone(stats["animal_means"]["filtered"]["event_f1"])

    def test_hdf5(self):
        try:
            import h5py
        except ImportError:
            self.skipTest("optional measured")
        with h5py.File("memory.h5","w",driver="core",backing_store=False) as f:
            f.attrs["nwb_version"] = "test"
            f["general/subject/subject_id"] = z.ASSETS[0][1]
            electrode = f.create_group("electrode")
            def add(j,data,drive=True):
                g = f.create_group(("stimulus/presentation/" if drive else "acquisition/")+str(j))
                kind = "CurrentClampStimulusSeries" if drive else "CurrentClampSeries"
                g.attrs.update(neurodata_type=kind,stimulus_description="X3LP_Rheo_DA_1",sweep_number=j)
                g["electrode"] = electrode
                d = g.create_dataset("data",data=data)
                d.attrs.update(unit="amperes" if drive else "volts",conversion=1e-12 if drive else .001)
                t = g.create_dataset("starting_time",data=0.)
                t.attrs.update(rate=50000.,unit="seconds")
                return g
            for j in range(6):
                add(j,np.r_[np.zeros(1000),np.ones(9000)*(j+1)])
            receipt,values = z.commands(f,0)
            self.assertEqual(len(values),5)
            y = np.arange(10000)*.001-70
            for j in range(1,5):
                v = y.copy()
                v[-(999+j%2):] = 0.
                g = add(j,v,False)
                if j==3:
                    g["starting_time"].attrs["rate"] = 10000
            outcome,valid = z.qc(f,receipt)
            self.assertEqual(set(valid),{"2","4"})
            self.assertEqual([a["status"] for a in outcome["rows"]],
                             ["flat_voltage","valid","invalid_voltage_metadata","valid","missing_response"])
