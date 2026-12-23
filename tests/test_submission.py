import json
from pathlib import Path
import tempfile
import unittest
import os

from bioneuron_bench.submission import sample, check, encode, sha, safe, schema


class Submission(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name) / 'valid'
        cls.lock = sample(cls.base, 'a'*40)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_valid_and_altered_anchor(self):
        self.assertFalse(check(self.base, self.lock)['official'])
        with self.assertRaises(ValueError):
            check(self.base, 'b'*64)

    def test_schema(self):
        for key in ['manifest','receipt','sample','results','model_config','environment']:
            validator = schema(key)
            validator.check_schema(validator.schema)

    def test_malformed(self):
        import shutil
        for name, transform in [
            ('manifest.json',lambda v:dict(v,extra=True)),
            ('manifest.json',lambda v:dict(v,official=True)),
            ('results.json',lambda v:dict(v,mean=0.123)),
            ('model_config.json',lambda v:dict(v,seed_count=4)),
            ('evidence/receipt.json',lambda v:dict(v,cells=[v['cells'][0]]*5)),
            ('evidence/receipt.json',lambda v:dict(v,cells=v['cells'][:-1])),
            ('evidence/receipt.json',lambda v:dict(v,cells=[dict(c,data_seed=0) for c in v['cells']]))
        ]:
            with tempfile.TemporaryDirectory() as temp:
                p = Path(temp)/'bad'
                shutil.copytree(self.base,p)
                file = p/name
                file.write_bytes(encode(transform(json.loads(file.read_bytes()))))
                self.reject_rehashed(p)

    def reject_rehashed(self, p):
        paths = sorted(f.relative_to(p).as_posix() for f in p.rglob('*')
                       if f.is_file() and f.name != 'checksums.sha256')
        data = ''.join(f'{sha((p/k).read_bytes())}  {k}\n' for k in paths).encode()
        (p/'checksums.sha256').write_bytes(data)
        with self.assertRaises(ValueError):
            check(p,sha(data))

    def test_missing_and_mutated_samples(self):
        import shutil
        for mode in ('missing','extra','changed','delete'):
            with tempfile.TemporaryDirectory() as temp:
                p = Path(temp)/'bad'
                shutil.copytree(self.base,p)
                file = p/'per_sample_results.jsonl'
                rows = file.read_bytes().splitlines(keepends=True)
                if mode == 'delete':
                    file.unlink()
                else:
                    if mode == 'missing':
                        rows.pop()
                    if mode == 'extra':
                        rows.append(rows[-1])
                    if mode == 'changed':
                        m = json.loads(rows[-1])
                        rows[-1] = encode(dict(m,prediction=1-m['prediction']))
                    file.write_bytes(b''.join(rows))
                self.reject_rehashed(p)

    def test_path(self):
        with self.assertRaises(ValueError):
            safe(self.base/'..'/'valid')
        path = self.base.parent/'aliased'
        try:
            os.symlink(self.base,path,target_is_directory=True)
        except OSError:
            self.skipTest('OS disallows creation of test symlink')
        with self.assertRaises(ValueError):
            check(path,self.lock)
