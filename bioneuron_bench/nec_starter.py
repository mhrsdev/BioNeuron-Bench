"""Editable trusted example. Read this file before running it locally."""
import numpy as np
from bioneuron_bench.nec_custom import adapter_cli

# This learner is a supervised associative memory, with no pretrained parameters.
# If you edit the implementation, keep the memory declaration consistent.
MEMORY = dict(regime="internal_lossy", gain=.5, fault="primary_only",
              scalar_fields=["lifetime", "sham"])


class Learner:
    modulation = True

    def __init__(self, *, sham):
        self.lifetime = 0
        self.sham = sham
        self.weights = np.zeros(256, dtype=np.float64)
        self.trace = np.zeros_like(self.weights)

    def buffers(self):
        return self.weights.nbytes + self.trace.nbytes

    @staticmethod
    def slot(op, args):
        # Only the public read address has a dedicated slot.
        return args[0] if op == "read" else 255

    def observe(self, op, args, budget):
        self.lifetime += 1
        value = self.weights[self.slot(op, args)]
        if abs(value) < .125:
            return None, 0., 4, "abstain"
        return int(value > 0), float((1 + abs(value))/2), 4, "answer"

    def update(self, op, args, label, dose):
        # This callback occurs only after a decision with scheduled feedback.
        k = self.slot(op,args)
        before = self.weights[k]
        target = 2*label - 1
        self.weights[k] += (.5 + .5*dose)*(target - before)
        self.trace[k] += .25*(target - self.trace[k])
        return 8, float(abs(self.weights[k]-before))

    def internal(self, kind, args):
        if kind == "fault":
            keys = list(args)
            change = float(np.abs(self.weights[keys]).sum())
            self.weights[keys] = 0
            return len(keys), change
        if kind != "rest":
            raise ValueError("unsupported intervention")
        part = slice(16*args[0],16*(args[0]+1))
        before = self.weights[part].copy()
        after = before + MEMORY["gain"]*(self.trace[part]-before)
        if not self.sham:
            self.weights[part] = after
        return 64, float(np.abs(self.weights[part]-before).sum())


if __name__ == "__main__":
    raise SystemExit(adapter_cli(Learner, MEMORY, __file__))
