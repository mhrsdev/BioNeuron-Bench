"""Public synthetic exercises. Model seeds are never used by this module."""
from dataclasses import dataclass
import numpy as np

AXES = ("pattern", "online", "continual", "short_memory", "long_memory", "retention",
        "few_shot", "generalization", "rule_discovery", "reversal", "adaptability",
        "temporal", "spatial", "logical", "transfer", "sequence_prediction", "multisensory",
        "noise", "fault_tolerance", "self_organization", "structural_adaptation",
        "efficiency", "scalability", "biological_fidelity")
LEVELS = ("Basic", "Intermediate", "Advanced", "Expert", "Dynamic Environment",
          "Extreme Generalization", "Unseen Compositional Problems")
MECHANISMS = {"self_organization", "structural_adaptation", "biological_fidelity"}


@dataclass(frozen=True)
class Trial:
    x: np.ndarray
    target: int
    score: bool
    feedback: bool
    phase: str


def balanced(rng, n):
    return rng.permutation(np.repeat([0, 1], n))


def generate(axis, level, data_seed, width=16):
    if axis not in AXES[:-1] or level not in range(1, 8):
        raise ValueError("unknown exercise or invalid level")
    if width not in (16, 64, 256) or (width != 16 and axis != "scalability"):
        raise ValueError("invalid observation width")
    if axis in MECHANISMS:
        raise ValueError("use direct observation protocol")
    rng = np.random.default_rng(data_seed)
    polarity = int(rng.integers(2))
    rule = int(rng.integers(3))
    radius = [0., .04, .08, .12, .12, .18, .15][level-1]
    stream = []

    def put(x,y,score=False,feedback=False,phase="context"):
        sample = np.zeros(width)
        sample[:16] = np.clip(x,-1,1)
        stream.append(Trial(sample,int(y)^polarity,bool(score),bool(feedback),phase))

    def base():
        return rng.uniform(-radius, radius, size=16)

    def draw(y,query,i):
        x = base()
        side = 2*int(y)-1
        if axis in ("logical","multisensory"):
            bits = 2 if level<3 or axis=="multisensory" else 3
            signs = rng.choice([-1,1],bits)
            signs[-1] = side*int(np.prod(signs[:-1]))
            x[np.arange(bits)*4] += .7*signs
            if axis=="multisensory":
                x[1:4] += .5*signs[0]
                x[5:8] += .5*signs[1]
        elif axis=="rule_discovery":
            signs = rng.choice([-1,1],3)
            signs[rule] = side
            x[:3] += .7*signs
        elif axis=="spatial":
            start = int(rng.choice([0,1,3,4]))
            x[[start,start+(3 if y else 1)]] += .8
        elif axis=="temporal":
            pulses = np.sort(rng.choice(8,2,replace=False))
            x[pulses] += np.array([side,-side])*.75
        elif axis=="sequence_prediction":
            x[:6] = rng.choice([-1,1],6)*.7
            x[6] = x[5]*side
        elif axis in ("noise","fault_tolerance"):
            x[:7] += .55*side
            if query:
                damaged = rng.choice(7,1+level//3,replace=False)
                x[damaged] *= -1 if axis=="noise" else 0
        elif axis=="transfer":
            # Same signed concept, source code on channel one and target on two.
            start = 4 if query else 0
            x[start:start+3] += .6*side
            x[9] = float(query)
        elif axis=="adaptability":
            x[[0,1]] += .65*np.array([side,-side])*(1 if not query else -1)
            x[9] = float(query)
        else:
            x[:3] += side*(.65 if not query else .57)
            if axis=="generalization":
                x[4:8] += side*(.75 if not query else -.75)
        if level==5:
            x[15] = (i//8)%2
            x[:9] *= 1-.35*x[15]
        if level==6:
            x[12:15] = rng.uniform(.2,.8,3)*(-1 if query else 1)
            x[:9] *= .5 if query else 1.
        if level==7:
            f,g = (1,1) if query else ((0,0),(1,0),(0,1))[i%3]
            x[12:14] = f,g
            x[:9] *= (-1 if f else 1)*(.5 if g else 1)
        return x

    if axis in ("short_memory","long_memory","retention"):
        gap = {"short_memory":level,"long_memory":16*level,"retention":8*level}[axis]
        for i,y in enumerate(balanced(rng,16)):
            # Different cue families are exposed before the scored recall sequence.
            put(draw(y,False,i),y,False,True,"example")
        for i,y in enumerate(balanced(rng,16)):
            cue = draw(y,True,i)
            cue[10] = -.5
            put(cue,y,phase="cue")
            for j in range(gap):
                delay = np.zeros(16)
                distractor = 0
                if axis=="long_memory":
                    delay = base()
                elif axis=="retention":
                    distractor = int(rng.integers(2))
                    delay = draw(distractor,False,j)
                delay[10] = -1
                put(delay,distractor,feedback=axis=="retention",phase="delay")
            query = np.zeros(16)
            query[10] = 1
            put(query,y,True,False,"recall")
        return stream
    if axis=="continual":
        for task in range(3):
            for query in (False,True):
                for i,y in enumerate(balanced(rng,8)):
                    x = draw(y,query,i)
                    x[9:12] = np.eye(3)[task]
                    put(x,int(y)^(task%2),True,not query,f"task_{task}")
        return stream
    n = max(1,8-level) if axis=="few_shot" else 24
    pre = axis in ("online","efficiency","scalability")
    for i,y in enumerate(balanced(rng,n)):
        put(draw(y,False,i),y,pre,True,"support")
    for i,y in enumerate(balanced(rng,24)):
        label = int(y)^int(axis=="reversal")
        adapt = pre or axis in ("adaptability","reversal")
        put(draw(y,True,i),label,True,adapt,"query")
    return stream


def oracle(axis,level,data_seed,observations):
    """Constructive ceiling with privileged generator key. Reads inputs only."""
    rng = np.random.default_rng(data_seed)
    polarity = int(rng.integers(2))
    rule = int(rng.integers(3))
    cue = None
    for i,x in enumerate(observations):
        s = x[:9].copy()
        if level==7:
            s *= (-1 if x[12] else 1)*(2 if x[13] else 1)
        if axis in ("short_memory","long_memory","retention"):
            if x[10]==-.5:
                cue = s[0]>0
            if x[10]==1:
                label = cue
            elif x[10]==-1 and axis!="retention":
                label = 0
            else:
                label = s[0]>0
        elif axis in ("logical","multisensory"):
            label = np.prod(s[:(5 if level<3 or axis=="multisensory" else 9):4])>0
        elif axis=="spatial":
            low,high = sorted(np.argsort(s)[-2:])
            label = high-low==3
        elif axis=="temporal":
            first = min(np.argsort(np.abs(s[:8]))[-2:])
            label = s[first]>0
        elif axis=="sequence_prediction":
            label = s[5]*s[6]>0
        elif axis in ("noise","fault_tolerance"):
            label = np.sign(s[:7]).sum()>0
        elif axis=="transfer":
            label = s[4 if x[9] else 0]>0
        elif axis=="rule_discovery":
            label = s[rule]>0
        elif axis=="adaptability":
            label = int(s[0]>0)^int(x[9])
        elif axis=="continual":
            label = int(s[0]>0)^int(x[10])
        else:
            label = int(s[0]>0)^int(axis=="reversal" and i>=48)
        yield int(label)^polarity


def content_stress(data_seed,width):
    """Separate width-scaled causal parity fixture outside the frozen score."""
    if width not in (16,64,256):
        raise ValueError("unsupported scale")
    rng = np.random.default_rng(data_seed)
    stream = []
    for i,y in enumerate(balanced(rng,48)):
        x = rng.choice([-1.,1.],width)
        x[-1] = (2*y-1)*np.prod(x[:-1])
        stream.append(Trial(x,int(y),True,True,"stress"))
    return stream
