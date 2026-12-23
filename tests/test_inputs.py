from hashlib import sha256
from pathlib import Path
import struct
import tempfile
import unittest
import wave

import numpy as np

from bioneuron_bench.inputs import command_wav, events, idx, physiology, check_file


class Inputs(unittest.TestCase):
    def test_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = root/"group_nohash_2.wav"
            with wave.open(str(f),"wb") as wav:
                wav.setparams((1,2,16000,2,"NONE","none"))
                wav.writeframes(struct.pack("<hh",16384,-16384))
            check_file(f,sha256(f.read_bytes()).hexdigest())
            self.assertRaises(ValueError,check_file,f,"x")
            item = command_wav(f,1,frames=3)
            np.testing.assert_array_equal(item.signal,[.5,-.5,0.])
            self.assertEqual(item.group,"group")
            self.assertRaises(ValueError,command_wav,f,1,hz=8000)
            image,label = root/"x",root/"y"
            image.write_bytes(struct.pack(">IIII",2051,1,1,2)+bytes([1,2]))
            label.write_bytes(struct.pack(">II",2049,1)+bytes([7]))
            [example] = idx(image,label,["example"])
            np.testing.assert_array_equal(example.signal,[[1,2]])
            self.assertEqual(example.label,7)
            f = root/"trace.csv"
            f.write_text("time_s,input_pA,voltage_mV\n0,5,-60\n0.001,5,-59\n")
            a,b = physiology(f,1000)
            self.assertIsNone(a.base)
            self.assertIsNone(b.base)
            np.testing.assert_array_equal(a,[5,5])
            self.assertRaises(ValueError,physiology,f,500)

    def test_duplicate_contacts(self):
        a = events([0,0,.1],[0,0,1],channels=2,bins=2,dt_s=.1)
        np.testing.assert_array_equal(a,[[2,0],[0,1]])
        self.assertRaises(ValueError,events,[.2],[0],channels=2,bins=2,dt_s=.1)
