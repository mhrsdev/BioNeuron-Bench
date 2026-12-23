"""Public development streams. Only observations and due labels cross the interface."""
from dataclasses import dataclass
import numpy as np

TRACKS = ("composition","memory","adaptation","grand")
LEVELS = tuple(range(1,13))
GAPS = (10,10,10,100,100,100,1000,1000,1000,10000,10000,100000)
MODEL_SEEDS = (571,3421,7613,12457,18313)
PERM = ((1,2,3,0),(3,2,1,0),(1,0,2,3),(0,2,1,3))


@dataclass(frozen=True)
class Event:
    x: np.ndarray
    label: int
    phase: str
    delay: int|None


def stream(world,level,track,feedback="partial"):
    if type(world)!=int or not 0<=world<5 or type(level)!=int or level not in LEVELS:
        raise ValueError("invalid development cell")
    if feedback not in ("partial","full","none"):
        raise ValueError("unknown feedback condition")
    rng = np.random.default_rng([28451,world,level,TRACKS.index(track)])
    depth = 1<<((level-1)//2)
    delay = (level-1)//2
    grand = track=="grand"
    changing = track in ("grand","adaptation")
    offset = 0

    def events(kind,slots,values):
        count = len(slots)
        rows = np.full((count,40),-1,dtype=np.int16)
        rows[:,0] = kind
        rows[:,1] = slots
        rows[:,3] = depth if kind else 0
        rows[:,6:8] = rng.integers(-16,17,(count,2),dtype=np.int16)
        if kind!=1:
            rows[:,[2,4,5]] = values[:,None]
            if grand:
                damaged = np.flatnonzero(rng.random(count)<.25)
                cols = rng.choice([2,4,5],len(damaged))
                rows[damaged,cols] = (rows[damaged,cols]+rng.integers(1,4,len(cols)))%4
        if kind:
            rows[:,8:8+depth] = rng.integers(0,4,(count,depth))
        for x,v in zip(rows,values):
            if not kind:
                yield Event(x,-1,"write",None)
                continue
            result = int(v)
            for op in x[8:8+depth]:
                result = PERM[op][result]
            release = None
            if changing and kind==2:
                teach = rng.random()<.7
                if feedback=="full" or (feedback=="partial" and teach):
                    release = delay
            yield Event(x,(result+offset)%4,"recall" if kind==1 else "direct",release)

    def memory():
        addresses = rng.permutation(256)
        values = rng.integers(4,size=10)
        yield from events(0,addresses[:10],values)
        left = GAPS[level-1]-9
        while left:
            count = min(left,4096)
            yield from events(0,rng.choice(addresses[10:],count),rng.integers(4,size=count))
            left -= count
        yield from events(1,addresses[:10],values)

    if track=="memory":
        yield from memory()
        return
    for block in range(4):
        if changing:
            offset = (offset+int(rng.integers(int(block>0),4)))%4
        yield from events(2,rng.integers(256,size=24),rng.integers(4,size=24))
        if grand and block==1:
            yield from memory()


def count(level,track):
    return (0 if track=="memory" else 96)+(GAPS[level-1]+11 if track in ("memory","grand") else 0)
