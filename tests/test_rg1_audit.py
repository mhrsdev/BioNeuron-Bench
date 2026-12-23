"""Independent conformance check for public RG1 signed envelopes, synthetic only."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
except ImportError:
    Ed25519PrivateKey = None


def pack(data):
    return json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


@unittest.skipIf(Ed25519PrivateKey is None, 'optional gate dependency')
class EnvelopeAudit(unittest.TestCase):
    def test_two_party_binding(self):
        from bioneuron_bench import nec_release as rg
        keys = [Ed25519PrivateKey.generate() for _ in range(2)]
        first,second = [dict(id=role,key=key.public_key().public_bytes_raw().hex())
                        for role,key in zip(('registrar','observer'),keys)]
        def issue(i,claim):
            sig=keys[i].sign(b'BioNeuron-Bench/RG1/offline/v1\0'+pack(claim))
            return pack(dict(claim=claim,signature=sig.hex()))
        initial = ['base_plan.json','d2_plan.json','memory_plan.json','declaration.json']
        final = ['submission.json','base_review.json','panel.json','d2_review.json',
                 'memory_review.json','trace.jsonl.gz']
        records = {k:pack({'example':k}) for k in initial+final}
        common=dict(version='RG1-draft',scope='fixture',run='c'*64,freeze=5,
                    implementation=rg.implementation())
        start=dict(**common,event='commit',authority=first,reviewer=second,
                   inputs={k:sha(records[k]) for k in initial})
        records['commit.json']=issue(0,start)
        trust=dict(**common,registrar=first,reviewer=second,commit_sha256=sha(records['commit.json']))
        times=dict(start=6,finish=7,review=8)
        end=dict(**common,event='review',authority=second,previous=trust['commit_sha256'],
                 inputs={k:sha(records[k]) for k in final},times=times,resources={})
        records['closure.json']=issue(1,end)
        self.assertEqual(rg.authenticate(trust,records),(times,{}))
        # Signed placeholder records are never evidence of successful execution.
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            bundle=root/'bundle'
            bundle.mkdir()
            for k,raw in records.items():
                (bundle/k).write_bytes(raw)
            path=root/'trust.json'
            path.write_bytes(pack(trust))
            code,doc=rg.execute(bundle,path,sha(pack(trust)))
            self.assertEqual(code,2)
            self.assertEqual(doc['blockers'],['provenance_or_evidence'])
            self.assertFalse(doc['eligible'])
            self.assertIsNone(doc['bns'])
