"""AV2. Offline crossed agreement on public development inputs only."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import numpy as np

from . import extreme_mini as sx
from .api import Unsupported
from .bns13 import canonical, loads, must
from .nec_release import regular, safe_path

ROUTES = ("raw","spectrum","padding")
SEEDS = (60201,60202,60203,60204,60205)
MASKS = ("joint","zero_image","zero_audio","both_zero")


def vector(x,route):
    must(route in ROUTES and x.ndim==1 and x.size>=400)
    if route!="spectrum":
        return x
    frames = np.lib.stride_tricks.sliding_window_view(x,400)[::160]
    f = np.fft.rfft(frames*np.hanning(400),512,axis=1)
    return np.log1p(np.abs(f)).mean(axis=0)


def centroid(train,labels,test):
    must(train.shape[1:]==test.shape[1:] and len(train)==len(labels))
    must(set(labels)=={0,1} and np.isfinite(train).all() and np.isfinite(test).all())
    centers = [train[labels==b].mean(axis=0) for b in range(2)]
    def guess(item):
        a,b = (float(np.square(item-c).sum()) for c in centers)
        must(np.isfinite(a) and np.isfinite(b))
        return int(b<a)
    return np.array([guess(x) for x in test]),guess(np.zeros_like(test[0]))


def cm(y,p):
    must(y.shape==p.shape)
    return np.bincount(2*y.reshape(-1).astype(int)+p.reshape(-1).astype(int),
                       minlength=4).reshape(2,2).tolist()


def crossed(a,y,v,z):
    must(a.shape==y.shape and v.shape==z.shape)
    must(all(x.ndim==1 and set(x)<={0,1} for x in (a,y,v,z)))
    expected = y[:,None]==z[None,:]
    answer = a[:,None]==v[None,:]
    hit = int((answer==expected).sum())
    ac,vc = int((a==y).sum()),int((v==z).sum())
    must(hit==ac*vc+(len(y)-ac)*(len(z)-vc))
    return dict(correct=hit,n=expected.size,confusion=cm(expected,answer))


def cross_predict(predict,signals,pictures,mask="joint"):
    """Trusted pure callback only, with copies and no view of item labels or IDs."""
    must(mask in MASKS)
    result = np.empty((len(signals),len(pictures)),dtype=np.int8)
    for flat in np.random.default_rng(60370).permutation(result.size):
        i,j = divmod(int(flat),len(pictures))
        x = signals[i].copy() if mask in ("joint","zero_image") else np.zeros_like(signals[i])
        v = pictures[j].copy() if mask in ("joint","zero_audio") else np.zeros_like(pictures[j])
        x.flags.writeable = v.flags.writeable = False
        guess = predict(x,v)
        must(type(guess) is int and guess in (0,1))
        result[i,j] = guess
    return result


def external(factory,inputs,ms):
    """Factory can decline. Fit separate channels. Test every pair on fresh arrays."""
    must(type(ms) is int and ms in sx.PREFIX_MS)
    try:
        model = factory()
    except Unsupported:
        return dict(status="unsupported",official=False,eligible=False,n=None,conditions=None)
    (train_a,train_y,test_a,y),(train_v,train_z,test_v,z) = materialize(inputs,ms,"raw")
    model.fit(train_a.copy(),train_y.copy(),train_v.copy(),train_z.copy())
    truth = y[:,None]==z[None,:]
    conditions = {}
    for mask in MASKS:
        result = cross_predict(model.predict,test_a,test_v,mask)
        hits = int((truth==result).sum())
        if mask!="joint":
            must(hits*2==truth.size)
        conditions[mask] = dict(correct=hits,confusion=cm(truth,result))
    return dict(status="tested",n=truth.size,conditions=conditions,official=False,eligible=False)


def resample(y,rng):
    groups = [np.flatnonzero(y==b) for b in range(2)]
    must(len(groups[0])==len(groups[1])>0)
    return np.column_stack([rng.choice(g,(5000,len(g)),replace=True) for g in groups])


def bootstrap(a,y,v,z):
    rng = np.random.default_rng(60300)
    ap = (a==y)[resample(y,rng)].mean(axis=1)
    vp = (v==z)[resample(z,rng)].mean(axis=1)
    return ap*vp+(1-ap)*(1-vp)


def ci(samples):
    return np.percentile(samples,[2.5,97.5]).tolist()


def materialize(inputs,ms,route):
    raw,images = inputs
    def unpack(rows,audio):
        y = np.array([label for _,label in rows],dtype=int)
        if audio:
            data = np.stack([vector(sx.prefix(pcm,ms*16,"padding" if route=="padding" else "raw"),
                                    route) for pcm,_ in rows])
        else:
            data = np.stack([im for im,_ in rows]).astype(np.float64)
        return data,y
    return tuple((*unpack(train,audio),*unpack(dev,audio))
                 for (train,dev),audio in ((raw,True),(images,False)))


def prefixes(inputs):
    rows = []
    for ms in sx.PREFIX_MS:
        samples,results = {},{}
        for route in ROUTES:
            (train_a,ay,dev_a,y),(train_v,vz,dev_v,z) = materialize(inputs,ms,route)
            a,zero_a = centroid(train_a,ay,dev_a)
            v,zero_v = centroid(train_v,vz,dev_v)
            conditions = {}
            for mask in MASKS:
                ap = a if mask in ("joint","zero_image") else np.full_like(a,zero_a)
                vp = v if mask in ("joint","zero_audio") else np.full_like(v,zero_v)
                r = crossed(ap,y,vp,z)
                must(r["n"]==576)
                if mask!="joint":
                    must(r["correct"]==288)
                conditions[mask] = r
            samples[route] = bootstrap(a,y,v,z)
            shuffled = [crossed(np.random.default_rng(seed).permutation(a),y,v,z)["correct"]
                        for seed in SEEDS]
            results[route] = dict(conditions=conditions,audio=cm(y,a),image=cm(z,v),
                                  shuffled=shuffled,accuracy_ci=ci(samples[route]),
                                  joint_minus_single_ci=ci(samples[route]-.5))
        paired = {left+"_minus_"+right:ci(samples[left]-samples[right])
                  for left,right in (("spectrum","raw"),("raw","padding"),("spectrum","padding"))}
        rows.append(dict(prefix_ms=ms,routes=results,paired_ci=paired))
    return rows


SX_SPLITS = {
    "train":"beb0d96a72175d1700499fee53309e9728803db2c3493792ed9421fda138870b",
    "development":"9bdf6d9f81723350a35ee04dfa0094c65dbf15a10031d69b081820cef79e0108",
}


def words(path):
    checked = safe_path(path)
    must(checked.is_file() and checked.stat().st_size==182082353)
    with checked.open("rb") as f:
        h = sha256()
        while data:=f.read(1<<20):
            h.update(data)
        must(h.hexdigest()==sx.PIN)
        seen,speakers = set(),set()
        splits,receipt = [],{"archive":sx.PIN}
        with ZipFile(f) as z:
            full = sx.select(sx.index(z))
            for (subset,pin),entries,count in zip(SX_SPLITS.items(),full,[96,12],strict=True):
                member = sha256()
                signals = sha256()
                rows = []
                for speaker,label,entry in entries:
                    member.update(entry.filename.encode()+b"\n")
                    word = sx.WORDS[label]
                    if word not in ("yes","no"):
                        continue
                    must(speaker not in speakers)
                    speakers.add(speaker)
                    y = int(word=="yes")
                    pcm = sx.decode(z.read(entry))
                    key = sha256(np.pad(pcm,(0,16000-len(pcm))).astype("<i2").tobytes()).digest()
                    must(key not in seen)
                    seen.add(key)
                    rows.append((pcm,y))
                    signals.update(bytes([y])+key)
                must(member.hexdigest()==pin)
                distribution = [sum(y==label for _,y in rows) for label in (0,1)]
                must(distribution==[count,count])
                receipt[subset] = dict(sx1_membership=pin,counts=distribution,signals=signals.hexdigest())
                splits.append(rows)
        return splits,dict(**receipt,distinct_speaker_keys=len(speakers),distinct_signals=len(seen))


PINS = (
    ("tra",1934,(189,198),96,"Training file",
     "b0649058daf39b41da11827b6f9d784333e85e7362539fe7afd26fef517b4a3f"),
    ("cv",946,(87,97),12,"Cross-validation file",
     "686f79818680b16b5f5618e5f9e3dc792adfe7eb7c1d4ca7efa5d2c29aae3b28"),
)


def parse(data,count,role):
    lines = data.decode("ascii").splitlines()
    must(len(lines)==21+33*count)
    must(lines[1]==role and lines[3:6]==["entwidth = 32","entheight = 32","depth = 1"])
    must(lines[8:10]==[f"ntot = {count}",f"ndigit = {count}"])
    for start in range(21,len(lines),33):
        pixels = lines[start:start+32]
        must(all(len(row)==32 and set(row)<={"0","1"} for row in pixels))
        code = lines[start+32].strip()
        must(len(code)==1 and code.isdigit())
        if code in ("0","1"):
            bitmap = np.frombuffer("".join(pixels).encode("ascii"),dtype=np.uint8)-48
            yield sha256(bitmap.tobytes()).digest(),bitmap.reshape(32,32),int(code)


def pictures(folder):
    seen,splits,receipt = set(),[],{}
    for suffix,count,population,limit,role,pin in PINS:
        data = regular(safe_path(folder/("optdigits-orig."+suffix)),3*2**20)
        must(sha256(data).hexdigest()==pin)
        candidates = sorted(parse(data,count,role),key=lambda item:item[0])
        chosen = []
        for y in range(2):
            group = [item for item in candidates if item[2]==y]
            must(len(group)==population[y])
            chosen.extend(group[:limit])
        rows,h = [],sha256()
        for key,image,y in sorted(chosen,key=lambda item:item[0]):
            must(key not in seen)
            seen.add(key)
            rows.append((image,y))
            h.update(bytes([y])+key)
        receipt[suffix] = dict(file=pin,parsed=count,eligible=list(population),
                               counts=[limit]*2,selected=h.hexdigest())
        splits.append(rows)
    return splits,dict(**receipt,distinct_images=len(seen))


def inputs(speech,digits):
    clips,w = words(speech)
    bitmaps,v = pictures(safe_path(digits))
    return (clips,bitmaps),dict(version="AV2-input",official=False,eligible=False,
                                speech=w,images=v,exact_overlap=0)


def run(speech,digits,destination,approved):
    target = safe_path(destination.parent)/destination.name
    must(target.suffix==".json" and not target.is_symlink() and not target.exists())
    source,receipt = inputs(speech,digits)
    if approved is None:
        result = receipt
    else:
        approved_data = regular(safe_path(approved),65536)
        must(canonical(loads(approved_data))==canonical(receipt))
        result = dict(version="AV2",official=False,eligible=False,score=None,energy_j=None,
                      inputs=sha256(canonical(receipt)).hexdigest(),
                      speakers=24,images=24,pairs=576,rows=prefixes(source))
    raw = canonical(result)+b"\n"
    with target.open("xb") as handle:
        handle.write(raw)
    return sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("speech",type=Path)
    parser.add_argument("digits",type=Path)
    parser.add_argument("destination",type=Path)
    parser.add_argument("--approved",type=Path)
    args = parser.parse_args()
    print(run(args.speech,args.digits,args.destination,args.approved))


if __name__=="__main__":
    main()
