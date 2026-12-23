"""Judge-side worlds for NEC-D1. Never hand a judge event to an adapter."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Event:
    stage: int
    kind: str
    task: str
    op: str
    args: tuple
    target: int | None
    feedback: bool = False
    marker: str = ""
    reason: str = ""


LIMITS = (64,64,48,16,12)
STAGES = ("Foundation","Cognitive Load","Interference","Extreme Stress","Endurance Limit")


def schedule(index):
    rng = np.random.default_rng([90731,index])
    facts = rng.integers(2,size=256).tolist()
    theta = int(rng.integers(2))
    output = []
    for s,blocks in enumerate((4,6,8,10,12),1):
        def add(task,op,args,y=None,*,teach=False,feedback=False,mark="",reason=""):
            output.append(Event(s,"teach" if teach else "test",task,op,
                                tuple(map(int,args)),None if y is None else int(y),
                                teach or feedback,mark,reason))

        def draw(n=2):
            return int(rng.integers(n))

        def retrieve(task,key,**kwargs):
            add(task,"read",[key],facts[key],**kwargs)

        if s==1:
            for i,key in enumerate(rng.permutation(32).tolist()):
                retrieve("foundation",key,teach=True,mark="stage" if not i else "")
        if s==3:
            theta ^= 1
        if s==4:
            output.append(Event(s,"fault","perturbation","erase",
                                tuple(map(int,rng.choice(32,8,replace=False))),None,marker="fault"))
        pool = rng.choice(np.arange(32,96),(8,16,32,48,64)[s-1],replace=False).tolist()
        for i,key in enumerate(pool):
            if s>=3:
                facts[key]=draw()
            retrieve("load",key,teach=True,mark="stage" if s>1 and not i else "")
        for j in range(blocks):
            fresh = 100 + draw(32)
            facts[fresh] = draw()
            retrieve("online",fresh,feedback=True)
            a,b = draw(),draw()
            add("rule","xor",(a,b),theta^a^b,feedback=True,
                mark="rule" if s==3 and j==0 else "")
            retrieve("acquisition",fresh)
            for section in rng.permutation(8):
                if section==0:
                    retrieve("knowledge",draw(32))
                    retrieve("continual",int(rng.choice(pool)))
                elif section==1:
                    a,b = draw(),draw()
                    add("transfer","reverse_xor",(b,a),b^a^theta)
                    add("logic","xor_plain",(a,b),int(a!=b))
                elif section==2:
                    x,y,dy,dx = draw(4),draw(4),1,1-2*draw()
                    add("spatial","diagonal",(y,x,(y+dy)%4,(x+dx)%4),int(dx<0))
                elif section==3:
                    y = draw()
                    count = (3,5,7,9,9)[s-1]
                    obs = [y]*count
                    for k in rng.choice(count,(0,1,2,4,4)[s-1],replace=False):
                        obs[k] ^= 1
                    add("noise","vote",obs,y)
                elif section==4:
                    # Causal context ticks. Label is the next physical bit.
                    seq = rng.integers(2,size=3).tolist()
                    for bit in seq:
                        output.append(Event(s,"context","temporal","shift",(bit,),None))
                    for _ in range(s+1):
                        y = int(seq[-1]!=seq[-3])
                        add("sequence","next",(),y)
                        output.append(Event(s,"context","temporal","shift",(y,),None))
                        seq.append(y)
                    add("temporal","order",(),int(seq[-3] < seq[-1]))
                elif section==5:
                    a,b = draw(),draw()
                    output.append(Event(s,"context","multisensory","pulse",(a,),None))
                    retrieve("long_memory",draw(32))
                    add("multisensory","combine",(b,),int(a!=b))
                elif section==6:
                    for _ in range(1+s):
                        c = draw(5)
                        if c==0:
                            y = draw()
                            add("constraint","solve",(0,1,y,-1),y)
                        elif c==1:
                            add("constraint","solve",(0,1,-1,-1),reason="insufficient")
                        elif c==2:
                            add("constraint","solve",(0,1,0,1),reason="contradiction")
                        elif c==3:
                            add("constraint","solve",(1,0,-1,-1),reason="no_solution")
                        else:
                            add("knowledge","read",(224+draw(32),),reason="outside")
                else:
                    for length in (s+1, (7,9,12,14,14)[s-1]):
                        keys = rng.choice(32,length,replace=False).tolist()
                        y = sum(facts[k] for k in keys)%2
                        why = "budget" if 1+2*length>LIMITS[s-1] else "hard"
                        add("composition","parity",keys,y,reason=why)
                    if s>=4:
                        a,b = 2+draw(10),2+draw(10)
                        add("generalization","xor_plain",(a,b),(a+b)%2,reason="ood")
            retrieve("short_memory",fresh)

        for k in range(32):
            retrieve("anchor",k,mark="pre_rest" if s<5 else "probe")
        if s<5:
            output.append(Event(s,"boundary","boundary","boundary",(),None))
            for k in range(32):
                retrieve("anchor",k,mark="post_rest")
    return tuple(output)
