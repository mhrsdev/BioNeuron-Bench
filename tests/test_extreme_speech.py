from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wave
import numpy as np
from bioneuron_bench.extreme_speech import evaluate,validate,Clip,PREFIX_MS


def sample(root,name,n):
    path = root/name
    path.parent.mkdir(exist_ok=True)
    values = np.zeros(16000,dtype="<i2")
    values[800:] = n
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1)
        f.setframerate(16000)
        f.setsampwidth(2)
        f.writeframes(values.tobytes())
    return Clip(name,sha256(path.read_bytes()).hexdigest())


class Audio(unittest.TestCase):
    def test_synthetic_only(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            words = ("no","yes")
            rows = [sample(root,f"{w}/{s}_nohash_0.wav",1+i+2*j)
                    for j,s in enumerate(("abc","def")) for i,w in enumerate(words)]
            self.assertRaises(ValueError,validate,root,words,rows[:2],rows[1:])
            duplicate = sample(root,"no/xyz_nohash_0.wav",1)
            self.assertRaises(ValueError,validate,root,words,rows[:2],[duplicate,rows[3]])
            self.assertRaises(ValueError,validate,root,words,rows[:2],[Clip(rows[2].name,"0"*64),rows[3]])
            sizes,learns = [],[]
            class Spy:
                def reset(self,seed,size,k):
                    sizes.append(size)
                def predict(self,x):
                    if x.base is not None or (len(x)==800 and x.any()):
                        raise AssertionError("prefix leakage")
                    return 0
                def learn(self,t,x,y):
                    learns.append(y)
            r = evaluate(Spy,root,words,rows[:2],rows[2:],model_seed=121,order_seed=338)
            self.assertEqual(sizes,[16*k for k in PREFIX_MS])
            self.assertEqual(len(learns),12)
            self.assertEqual(len(r["prefixes"]),12)
            self.assertIsNone(r["bns"])
