"""Small reference learners for public development fixtures.

Models receive a numeric vector only. Prediction never updates parameters.
The random control consumes independent draws. No adapter uses task identity.
"""
import numpy as np


class Base:
    def reset(self, seed, input_dim, n_classes):
        self.rng = np.random.default_rng(seed)
        self.d = input_dim
        self.k = n_classes
        self.n = np.zeros(n_classes, dtype=np.int64)

    def learn(self, x, y):
        pass

    def resources(self):
        # Logical array payload only. Python and RNG object overhead excluded.
        size = sum(a.nbytes for a in vars(self).values() if isinstance(a, np.ndarray))
        return dict(state_bytes=size, model_bytes=size, operations=None, precision="float64")


class Random(Base):
    def predict(self, x):
        return int(self.rng.integers(self.k))


class Centroid(Base):
    """Incremental class means with squared Euclidean distance."""
    def reset(self, seed, input_dim, n_classes):
        super().reset(seed, input_dim, n_classes)
        self.mu = np.zeros((self.k, self.d))

    def features(self, x):
        return x

    def predict(self, x):
        distance = np.square(self.mu - self.features(x)).sum(axis=1)
        return int(np.argmin(np.where(self.n > 0, distance, np.inf)))

    def learn(self, x, y):
        v = self.features(x)
        self.n[y] += 1
        self.mu[y] += (v - self.mu[y]) / self.n[y]


class LIF(Centroid):
    """Signed rate code through leaky cells, then nonspiking centroid readout."""
    adaptive = False

    def reset(self, seed, input_dim, n_classes):
        super().reset(seed, input_dim, n_classes)
        self.mu = np.zeros((self.k, self.d * 2))

    def features(self, x):
        drive = np.maximum(np.concatenate([x, -x]), 0)
        v = adapt = count = 0.
        for _ in range(12):
            v = .84*v + drive
            spike = v >= 1. + adapt
            v = np.where(spike, 0., v)
            count = count + spike
            if self.adaptive:
                adapt = .85*adapt + .3*spike
        return count / 12.


class Adaptive(LIF):
    adaptive = True


class LocalSNN(LIF):
    """Local target-gated rate update. Fixed spike-count readout."""
    def predict(self, x):
        currents = self.mu @ self.features(x)
        v = count = 0.
        for _ in range(12):
            v = .85*v + currents
            spike = v >= 1.
            count = count + spike
            v = v - spike
        return int(np.argmax(count))

    def learn(self, x, y):
        rates = self.features(x)
        self.mu[y] += .15*(rates - self.mu[y])


class Conductance(LIF):
    """Passive single compartment with input-dependent conductance.

    C = 100 pF, leak = 10 nS, leak reversal = -65 mV, input reversal
    = 0 mV, peak = 8 nS. Read the exact 20 ms voltage response relative
    to rest, scaled by the 65 mV driving potential. Synthetic constants.
    """
    def features(self, x):
        g = 8.*np.maximum(np.concatenate([x, -x]), 0.)
        return g / (10. + g) * -np.expm1(-.2*(10. + g))


class MLP(Base):
    """A small supervised tanh network with single-example SGD."""
    def reset(self, seed, input_dim, n_classes):
        super().reset(seed, input_dim, n_classes)
        self.w = self.rng.normal(size=(24, self.d)) / np.sqrt(self.d)
        self.b = np.zeros(24)
        self.u = self.rng.normal(size=(self.k, 24)) / np.sqrt(24)
        self.c = np.zeros(self.k)

    def forward(self, x):
        h = np.tanh(self.w @ x + self.b)
        return h, self.u @ h + self.c

    def predict(self, x):
        return int(self.forward(x)[1].argmax())

    def learn(self, x, y):
        h, z = self.forward(x)
        probs = np.exp(z - z.max())
        delta = probs / probs.sum()
        delta[y] -= 1
        dh = (1 - h*h) * (self.u.T @ delta)
        self.u -= .03*np.outer(delta, h)
        self.c -= .03*delta
        self.w -= .03*np.outer(dh, x)
        self.b -= .03*dh


REGISTRY = {
    "random": Random,
    "statistical": Centroid,
    "lif": LIF,
    "adaptive": Adaptive,
    "mlp": MLP,
    "local_snn": LocalSNN,
    "biophysical": Conductance,
}


class AdaptiveOutput(LocalSNN):
    """Keep input code and learning fixed. Adapt only the spiking output."""
    def predict(self, x):
        currents = self.mu @ self.features(x)
        v = count = extra = 0.
        for _ in range(12):
            v = .85*v + currents
            threshold = 1. + extra
            spike = v >= threshold
            count = count + spike
            v = v - threshold*spike
            extra = .85*extra + .3*spike
        return int(np.argmax(count))


# This independent ablation leaves the original seven-reference registry intact.
READOUT_CONTROLS = {'plain': LocalSNN, 'adaptive_output': AdaptiveOutput}
