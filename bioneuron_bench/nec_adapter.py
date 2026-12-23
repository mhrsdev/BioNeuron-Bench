"""Trusted local reference adapter. No label, reason, stage or seed at inference."""
import numpy as np


class Adapter:
    modulation = True

    def __init__(self):
        self.weights = np.zeros(256)
        self.trace = np.zeros(256)
        self.shift = self.pulse = 0
        self.lifetime = 0

    def buffers(self):
        return self.weights.nbytes+self.trace.nbytes

    def internal(self, kind, args):
        if kind=="rest":
            part = slice(args[0]*16,(args[0]+1)*16)
            before = self.weights[part].copy()
            self.weights[part] += .25*(self.trace[part]-before)
            return 16*4, float(abs(self.weights[part]-before).sum())
        if kind=="fault":
            change = float(abs(self.weights[list(args)]).sum())
            self.weights[list(args)] = 0.
            return len(args), change
        raise ValueError(kind)

    def observe(self, op, args, budget):
        self.lifetime += 1
        used = 1
        confidence = .95
        if op=="shift":
            self.shift = (self.shift*2 + args[0]) & 7
            return None,0.,3,"context"
        if op=="pulse":
            self.pulse = args[0]
            return None,0.,1,"context"
        if op=="read":
            w = self.weights[args[0]]
            if abs(w)<.2:
                return None,0.,3,"request"
            y = int(w>0)
            confidence = .5 + .5*abs(w)
            used = 4
        elif op=="solve":
            low,high,left,right = args
            feasible = [v for v in (0,1) if low<=v<=high and left in (-1,v) and right in (-1,v)]
            if not feasible:
                return None,0.,9,"invalid"
            if len(feasible)>1:
                return None,0.,9,"request"
            y,used = feasible[0],9
        elif op=="parity":
            if 1+2*len(args)>budget:
                return None,0.,1,"limit"
            y = 0
            for key in args:
                used += 2
                if abs(self.weights[key])<.2:
                    return None,0.,used,"request"
                y ^= int(self.weights[key]>0)
        elif op in ("xor","reverse_xor","xor_plain"):
            y = (args[0]^args[1])&1
            if op!="xor_plain":
                w = self.weights[200]
                confidence = .5 + .5*abs(w)
                y ^= int(w>0)
            used = 4
        elif op=="diagonal":
            i,j,a,b = args
            y = int((a-i)%4 != (b-j)%4)
            used = 6
        elif op=="vote":
            y = int(sum(args)*2>len(args))
            used = len(args)+2
        elif op=="combine":
            y = self.pulse^args[0]
            used = 2
        elif op in ("next","order"):
            p,q = self.shift>>2, self.shift&1
            y = p^q if op=="next" else int(p<q)
            used = 4
        else:
            raise ValueError(op)
        return y,float(confidence),used,"answer"

    def update(self, op,args,label,dose):
        if op=="xor":
            key = 200
            label ^= args[0]^args[1]
        elif op=="read":
            key = args[0]
        else:
            raise ValueError(op)
        before = self.weights[key]
        self.trace[key] = 2*label-1
        self.weights[key] += min(1.,.6*(1+dose))*(self.trace[key]-before)
        return 8,abs(float(self.weights[key]-before))


class Standard(Adapter):
    modulation = False


class Constant(Standard):
    """State-agnostic decision baseline with no learning."""
    def observe(self, op,args,budget):
        self.lifetime += 1
        return 0,.5,1,"answer"

    def update(self, op,args,label,dose):
        return 0,0.

    def internal(self,kind,args):
        return 0,0.


class Reject(Constant):
    def observe(self,op,args,budget):
        self.lifetime += 1
        return None,0.,1,"abstain"
