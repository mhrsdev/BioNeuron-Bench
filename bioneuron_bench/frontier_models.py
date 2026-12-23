"""X1 calibration fixtures. No task parser, protocol metadata or future labels."""
from functools import partial
import numpy as np

NAMES = ("random", "linear", "lif", "adaptive_lif", "mlp", "recurrent",
         "associative", "local_snn", "biophysical")
WIDTHS = (32, 128, 512, 2048, 8192, 32768)
SCALE = np.array([2,255,3,32,3,3,16,16]+[3]*32, dtype=float)


class Fixture:
    def __init__(self, name, width=32):
        if name not in NAMES or type(width) is not int or width not in WIDTHS:
            raise ValueError("unknown configuration")
        if name in ("linear","random","associative") and width!=32:
            raise ValueError("no scalable hidden layer")
        self.name, self.width = name, width

    def reset(self, seed, input_dim, n_classes):
        if (input_dim,n_classes)!=(40,4):
            raise ValueError("40 channels and four classes required")
        self.rng = np.random.default_rng(seed)
        self.steps = self.feedback = self.macs = self.events = self.updates = 0
        self.spikes = self.touches = 0
        self.traces = {}
        self.hidden = self.name not in ("linear","random","associative")
        n = self.width if self.hidden else 40
        self.out = np.zeros((4,n)) if self.name!="random" else np.empty((0,0))
        self.counts = np.zeros(4)
        self.project = (self.rng.normal(0.,.22,size=(n,40))
                        if self.hidden else np.empty((0,0)))
        self.state = np.zeros(n if self.hidden else 0)
        self.adapt = np.zeros(n if self.name=="adaptive_lif" else 0)
        if self.name=="biophysical":
            self.state.fill(-65.)

    def encode(self, u):
        if not self.hidden:
            return u
        z = self.project @ u
        self.macs += self.project.size
        n = self.width
        self.touches += n
        if self.name=="mlp":
            return np.tanh(z)
        if self.name=="recurrent":
            self.state = np.tanh(z+.7*np.roll(self.state,1))
            self.macs += n
            return self.state.copy()
        if self.name=="biophysical":
            # V in mV, one ms, 50 pF, leak 5 nS at -65, channels at 0 and -80.
            exc, inh = np.maximum(0,z)*8, np.maximum(0,-z)*8
            conductance = 5.+exc+inh
            equilibrium = (-325.-80.*inh)/conductance
            self.state = equilibrium+(self.state-equilibrium)*np.exp(-conductance/50.)
            return (self.state+65.)/20.
        self.state *= .75
        self.state += z
        mask = self.state >= (1.+self.adapt if self.adapt.size else 1.)
        self.state[mask] = 0.
        if self.adapt.size:
            self.adapt *= .9
            self.adapt += .4*mask
        self.spikes += int(mask.sum())
        return mask.astype(float)

    def predict(self, x):
        if x.shape!=(40,) or x.dtype!=np.int16:
            raise ValueError("int16 vector required")
        n = self.steps
        self.steps += 1
        if self.name=="random":
            return int(self.rng.integers(4))
        h = self.encode(x/SCALE)
        if self.name=="local_snn":
            # Sparse fan-out into IF units. Fixed latency tie to smallest index.
            drive = self.out[:,np.flatnonzero(h)].sum(axis=1)
            self.events += 4*int(h.sum())
            self.touches += 4
            crossed = drive>=1.
            self.spikes += int(crossed.sum())
            p = int(np.argmax(np.where(crossed,drive,0.)))
        elif self.name=="associative":
            delta = self.out-h
            distance = (delta*delta).sum(axis=1)
            self.macs += self.out.size
            p = int(np.argmin(np.where(self.counts>0,distance,np.inf)))
        else:
            p = int(np.argmax(self.out @ h))
            self.macs += self.out.size
        self.traces.pop(n-6,None)
        self.traces[n] = (x.copy(),h,p)
        return p

    def learn(self, tick, x, label):
        if type(tick) is not int or type(label) is not int or not 0<=label<4:
            raise ValueError("invalid feedback")
        if self.name=="random":
            self.feedback += 1
            return
        if tick not in self.traces or not np.array_equal(self.traces[tick][0],x):
            raise ValueError("feedback without matching prediction")
        _,h,p = self.traces.pop(tick)
        self.feedback += 1
        if self.name=="associative":
            self.counts[label] += 1.
            self.out[label] += (h-self.out[label])/self.counts[label]
            self.updates += h.size
        elif p!=label:
            if self.name=="mlp":
                grad = (self.out[label]-self.out[p])*(1.-h*h)
                self.project += .01*np.outer(grad,x/SCALE)
                self.updates += self.project.size
            if self.name=="local_snn":
                fired = np.flatnonzero(h)
                self.out[label,fired] += .25
                self.out[p,fired] -= .25
                self.updates += 2*len(fired)
            else:
                self.out[label] += .1*h
                self.out[p] -= .1*h
                self.updates += 2*h.size

    def resources(self):
        arrays = (self.project,self.out,self.counts,self.state,self.adapt)
        trace = sum(x.nbytes+h.nbytes for x,h,_ in self.traces.values())
        extra = self.width if self.name=="recurrent" else 0
        return dict(steps=self.steps,feedback=self.feedback,hidden_units=len(self.state),
                    synapses=self.project.size+self.out.size+extra,
                    trainable_parameters=self.out.size+(self.project.size if self.name=="mlp" else 0),
                    dense_macs=self.macs,synaptic_events=self.events,spikes=self.spikes,
                    unit_steps=self.touches,weight_updates=self.updates,
                    state_bytes=sum(a.nbytes for a in arrays)+trace,energy_j=None)


def create(name, width=32):
    return Fixture(name,width)


REGISTRY = {name:partial(Fixture,name) for name in NAMES}
