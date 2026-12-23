"""Local data boundaries for reviewed public inputs. No fetching or object deserialization."""
import csv
from hashlib import sha256
from pathlib import Path
import struct
import wave
import numpy as np

from .extensions import Example


def check_file(path,expected):
    h = sha256()
    with Path(path).open("rb") as f:
        while chunk:=f.read(1<<20):
            h.update(chunk)
    if h.hexdigest()!=expected:
        raise ValueError("file digest mismatch")


def command_wav(path,label,*,frames=16000,hz=16000):
    """Speech Commands convention. Split on the speaker key across all words."""
    key,sep,take = Path(path).stem.partition("_nohash_")
    if not key or not sep or not take.isdigit() or frames<=0:
        raise ValueError("require speaker_nohash_number.wav")
    with wave.open(str(path),"rb") as wav:
        n = wav.getnframes()
        if (wav.getnchannels()!=1 or wav.getsampwidth()!=2 or wav.getframerate()!=hz
                or not 0<n<=frames or wav.getcomptype()!="NONE"):
            raise ValueError("incompatible WAV")
        pcm = np.frombuffer(wav.readframes(n),dtype="<i2")
        if len(pcm)!=n:
            raise ValueError("short WAV")
    return Example(key,np.pad(pcm,(0,frames-n)).astype(float)/32768,label)


def idx(images,labels,groups):
    """Read uncompressed unsigned byte IDX image/label pairs with externally supplied groups."""
    with Path(images).open("rb") as f, Path(labels).open("rb") as y:
        magic,n,height,width = struct.unpack(">IIII",f.read(16))
        label_magic,m = struct.unpack(">II",y.read(8))
        if (magic!=2051 or label_magic!=2049 or n!=m or n!=len(groups) or
                not 0<n<=10_000_000 or not 0<height*width<=16_777_216):
            raise ValueError("invalid IDX header")
        for group in groups:
            image = np.frombuffer(f.read(height*width),dtype=np.uint8).reshape(height,width)
            yield Example(group,image,int(struct.unpack("B",y.read(1))[0]))
        if f.read(1) or y.read(1):
            raise ValueError("unconsumed IDX payload")


def events(times_s,units,*,channels,bins,dt_s):
    """Convert a per-example event table to counts. Duplicate events are retained."""
    if (type(channels)!=int or type(bins)!=int or channels<1 or bins<1 or
            channels*bins>16_777_216 or not np.isfinite(dt_s) or dt_s<=0):
        raise ValueError("invalid event grid")
    ts = np.asarray(times_s,dtype=float)
    u = np.asarray(units)
    if (u.ndim!=1 or ts.shape!=u.shape or (u.size and u.dtype.kind not in "iu") or
            not np.isfinite(ts).all() or (ts<0).any() or (ts>=bins*dt_s).any()
            or (u<0).any() or (u>=channels).any()):
        raise ValueError("event out of range")
    frame = np.floor(ts/dt_s).astype(int)
    counts = np.zeros((bins,channels),dtype=np.int64)
    np.add.at(counts,(frame,u.astype(int)),1)
    return counts


def physiology(path,hz):
    """One sweep, already calibrated to pA and mV. Never pass recorded voltage as a drive."""
    with Path(path).open("r",encoding="utf8",newline="") as f:
        rows = csv.reader(f)
        if next(rows,None)!=["time_s","input_pA","voltage_mV"]:
            raise ValueError("missing units")
        a = np.asarray(list(rows),dtype=float)
    if (a.ndim!=2 or len(a)<2 or a.shape[1]!=3 or not np.isfinite(a).all()
            or not np.isfinite(hz) or hz<=0
            or not np.allclose(a[:,0]-a[0,0],np.arange(len(a))/hz,rtol=0.,atol=.0001/hz)):
        raise ValueError("missing samples, invalid data or nonuniform sampling")
    return a[:,1].copy(),a[:,2].copy()
