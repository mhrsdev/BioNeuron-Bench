"""AV2 aggregate audit. Optional independent offline replay with approved local files.

Usage: python -I -B audit/agreement.py [MINI_ZIP OPTDIGITS_FOLDER]
No downloads. No extraction. No individual decisions or paths printed.
"""
from pathlib import Path
from hashlib import sha256,sha1
from collections import Counter
from zipfile import ZipFile
from io import BytesIO
import wave,json,sys
import numpy as np

D=Path(__file__).resolve().parents[1]/'docs/extreme-demo'
raw=(D/'agreement-input.json').read_bytes()
assert sha256(raw).hexdigest()=='8d65a1b247a273e9a6b0d65b8ebadc779568c2ee71e060de562b6ffc5e508b58'
receipt=json.loads(raw)
report=json.loads((D/'agreement.json').read_bytes())


def aggregates():
    assert report['inputs']==sha256(raw.rstrip()).hexdigest()
    assert report['score'] is report['energy_j'] is None and report['eligible'] is report['official'] is False
    assert report['speakers']==report['images']==24 and report['pairs']==576
    assert [r['prefix_ms'] for r in report['rows']]==[50,100,200,300,500,1000]
    for r in report['rows']:
        assert set(r['routes'])=={'raw','spectrum','padding'}
        for v in r['routes'].values():
            assert set(v['conditions'])=={'joint','zero_image','zero_audio','both_zero'}
            for k in ('audio','image'):
                assert [sum(pair) for pair in v[k]]==[12,12]
            image,spoken=[sum(np.diag(v[k])) for k in ('image','audio')]
            expected=image*spoken+(24-image)*(24-spoken)
            for mode,res in v['conditions'].items():
                assert res['n']==576 and [sum(row) for row in res['confusion']]==[288,288]
                assert res['correct']==sum(np.diag(res['confusion']))==(expected if mode=='joint' else 288)
            assert np.allclose(np.subtract(v['accuracy_ci'],.5),v['joint_minus_single_ci'])
    print('AV2 aggregate agreement, balance and ablation counts verified')


SPLIT=('train','development')
def selected():
    assert SOURCE.stat().st_size==182082353 and not SOURCE.is_symlink()
    h=sha256()
    with SOURCE.open('rb') as fp:
        for block in iter(lambda:fp.read(1048576),b''):
            h.update(block)
    assert h.hexdigest()=='49650f2341b26d886b46b3f4fb8fed59e30300b17550f1ee4a768b3106cf93a0'
    original=json.loads((D/'sx1-input.json').read_bytes())
    with ZipFile(SOURCE) as z:
        names=[n for n in z.namelist() if n.startswith('mini_speech_commands/') and n.endswith('.wav')]
        assert len(names)==len(set(names))==8000
        used=set()
        signatures=set()
        for phase in SPLIT:
            group=[]
            n=96 if phase=='train' else 12
            for word in ('down','go','left','no','right','stop','up','yes'):
                options=sorted([v for v in names if v.split('/')[1]==word],key=lambda v:sha256(v.split('/')[-1].encode()).digest())
                count=0
                for entry in options:
                    s=entry.split('/')[-1].split('_nohash_')[0].encode()
                    x=int.from_bytes(sha1(s).digest(),'big')%(1<<27)
                    if not (10*x<2**27-1 if phase=='development' else 5*x>=2**27-1):
                        continue
                    if s in used:
                        continue
                    used.add(s)
                    count+=1
                    group.append((sha256(s).digest(),word,entry))
                    if count==n: break
                assert count==n
            members=sha256()
            for _,_,entry in sorted(group): members.update(entry.encode()+b'\n')
            assert members.hexdigest()==original[phase]['membership']
            records=[]
            for _,word,entry in sorted(group):
                if word not in ('no','yes'):
                    continue
                with wave.open(BytesIO(z.read(entry)),'rb') as w:
                    assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==16000 and w.getcomptype()=='NONE'
                    raw=w.readframes(w.getnframes())
                assert 0<len(raw)<=32000
                signature=sha256(raw.ljust(32000,b'\0')).digest()
                assert signature not in signatures
                signatures.add(signature)
                records.append((int(word=='yes'),raw,entry,signature))
            assert len(records)==n*2
            assert sha256(b''.join(bytes([a])+b for a,_,_,b in records)).hexdigest()==receipt['speech'][phase]['signals']
            yield phase,records


PINS={
"tra":("8e0688376b62133bf1db0e93e83570d5a81131a29674accd5e9975220bdebbc6","b0649058daf39b41da11827b6f9d784333e85e7362539fe7afd26fef517b4a3f",1934,(189,198),96),
"cv":("54cd619b6a18333416b6e02c21732882e88ea48e3e6d73b6a3f9f4a7564cbff6","686f79818680b16b5f5618e5f9e3dc792adfe7eb7c1d4ca7efa5d2c29aae3b28",946,(87,97),12)}
def images():
    all_seen=set()
    for key,(pin1,pin2,n,expected,limit) in PINS.items():
        base=FOLDER/('optdigits-orig.'+key)
        assert not base.is_symlink() and base.is_file() and base.stat().st_size<=3*2**20
        data=base.read_bytes()
        assert sha256(data).hexdigest()==pin2
        lines=data.decode('ascii').splitlines()
        assert len(lines)==21+n*33
        assert int(lines[8].split()[-1])==n and int(lines[9].split()[-1])==n
        pixels={k:[] for k in range(10)}
        previous=len(all_seen)
        for i in range(21,len(lines),33):
            assert all(len(f)==32 and not set(f)-set('01') for f in lines[i:i+32])
            sample=bytes(map(int,''.join(lines[i:i+32])))
            digit=int(lines[i+32])
            signature=sha256(sample).digest()
            pixels[digit].append((signature,sample))
            all_seen.add(signature)
        assert len(all_seen)==previous+n
        assert tuple(len(pixels[k]) for k in (0,1))==expected
        records=[(k,v,h) for k in (0,1) for h,v in sorted(pixels[k])[:limit]]
        ordered=sorted(records,key=lambda row:row[-1])
        assert sha256(b''.join(bytes([a])+b for a,_,b in ordered)).hexdigest()==receipt['images'][key]['selected']
        yield key,ordered


def fit(rows, transform):
    def data(rs):
        return np.stack([transform(x) for _,x,*_ in rs]).reshape(len(rs),-1),np.array([a for a,*_ in rs])
    a,y=data(rows[0])
    b,z=data(rows[1])
    c0,c1=[a[y==value].mean(0) for value in [0,1]]
    guesses=((b-(c0+c1)/2)@(c1-c0)>0).astype(int)
    zero=int(c1@c1<c0@c0)
    return z,guesses,zero

def run():
    sounds=[v for _,v in selected()]
    imgs=[v for _,v in images()]
    z,v,absent_v=fit(imgs,lambda raw:np.frombuffer(raw,dtype=np.uint8).astype(float))
    for row in report["rows"]:
        n=row['prefix_ms']*16
        ht=(1-np.cos(2*np.pi*np.arange(400)/399))/2
        stats={}
        for key,entry in row['routes'].items():
            def read(raw):
                wave=np.frombuffer(raw,dtype='<i2').astype(float)[:n]/32768
                if key=='padding':
                    wave=np.ones(len(wave))
                pcm=np.pad(wave,(0,n-len(wave)))
                if key!='spectrum':
                    return pcm
                frames=pcm[np.arange(0,n-399,160)[:,None]+np.arange(400)]
                magnitude=abs(np.fft.fft(frames*ht,512,axis=-1)[:,:257])
                return np.log1p(magnitude).mean(0)
            y,a,absent_a=fit(sounds,read)
            def cm(labels,votes):
                return [[sum((labels==k)&(votes==j)) for j in (0,1)] for k in (0,1)]
            assert cm(y,a)==entry['audio'] and cm(z,v)==entry['image']
            truth=(y[:,None]==z).ravel()
            for mask,m in entry['conditions'].items():
                response=((np.full(24,absent_a) if mask in ('zero_audio','both_zero') else a)[:,None]==(np.full(24,absent_v) if mask in ('zero_image','both_zero') else v)).ravel()
                assert cm(truth,response)==m['confusion'] and (response==truth).sum()==m['correct']
            rng=np.random.default_rng(60300)
            def correct(y,a):
                return sum((a[y==b]==b)[rng.integers(12,size=(5000,12))].sum(1) for b in (0,1))
            n1,n2=correct(y,a),correct(z,v)
            intervals=stats[key]=(n1*n2+(24-n1)*(24-n2))/576
            np.testing.assert_allclose(np.percentile(intervals,[2.5,97.5]),entry['accuracy_ci'],rtol=0,atol=1e-13)
            assert [int(((np.random.default_rng(seed).permutation(a)[:,None]==v).ravel()==truth).sum()) for seed in range(60201,60206)]==entry['shuffled']
        for label,bands in row['paired_ci'].items():
            a,b=label.split('_minus_')
            np.testing.assert_allclose(np.percentile(stats[a]-stats[b],[2.5,97.5]),bands,atol=1e-13)
        print(n//16,[c['conditions']['joint']['correct'] for c in row['routes'].values()])


if __name__=='__main__':
    assert __debug__ and len(sys.argv) in (1,3)
    aggregates()
    if len(sys.argv)==3:
        SOURCE,FOLDER=map(Path,sys.argv[1:])
        run()
