import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import wave
import numpy as np

from bioneuron_bench.extreme_mini import prefix,one,decode,load,select,WORDS


class Corpus(unittest.TestCase):
    def test_pcm(self):
        buf = BytesIO()
        with wave.open(buf,"wb") as f:
            f.setsampwidth(2)
            f.setnchannels(1)
            f.setframerate(16000)
            f.writeframes(np.array([-32768,16384],dtype="<i2").tobytes())
        pcm = decode(buf.getvalue())
        self.assertEqual(prefix(pcm,3,"raw").tolist(),[-1.,.5,0.])
        self.assertEqual(prefix(pcm,3,"padding").tolist(),[1.,1.,0.])
        self.assertEqual(prefix(pcm,1,"raw").tolist(),[-1.])
        self.assertRaises(ValueError,select,{w:[] for w in WORDS})
        with TemporaryDirectory() as root:
            path = Path(root)/"example"
            path.write_bytes(buf.getvalue())
            self.assertRaises(ValueError,load,path)

    def test_frozen_readout(self):
        x = np.array([100],dtype="<i2")
        hits,rec = one(([0],[0,1]),[(x,3)],[(x,2),(x,3)],50,"raw")
        self.assertEqual(hits.tolist(),[0,1])
        self.assertEqual(rec["updates"],1)
