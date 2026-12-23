# NEC-A0 • public experimental observation bridge

**Different intervention contract from NEC-D1. No comparable D1 points.** A0 is a binary, CPU, trusted-development experiment over the existing public schedule. No rest, modulation, mapped faults or certified computation budgets. It cannot test failure recovery or prove internal storage.

Before constructing any model, verify published D1 world evidence and all 20 regenerated schedule digests. Skip four internal rest boundaries and one model-specific stage-4 fault per world. Record the omission and retain all 1,810 live observations in order. Never deliver fault indices. No resets between stages. One fresh model per world, with a separately keyed model seed derived from [191402,index]. No feedback outside the original contract.

A0 calls reset(seed,40,2), predict(x), then learn(x,label) only on eligible events after recording the decision. Binary predictions are 0 or 1 and optional abstention is None. No confidence is inferred. Input is a fresh read-only float64 vector of 40 coordinates. Positions 0–12 identify the current visible instruction (see OPS in source), 13–26 contain up to 14 current integer operands divided by 255 and zero padded, 27 gives count divided by 14, and 28–39 are zero. Decode by rounding. This is injective on the current vocabulary. Opcode and arity supply a task-format prior. A learner could exploit range and length cues. Small integer signals can be attenuated by this fixed global scaling. No window, inferred rule, repetition counter, model-specific decoder, auxiliary memory or eligibility flag is added.

## Run with a trusted local factory

```python
from bioneuron_bench.baselines import Centroid
from bioneuron_bench.nec_external import run

report = run(Centroid, "local-a0", "docs/nec-example/worlds.json")
print(report["accuracy"])
```

The output directory must be fresh. The supplied factory returns a new instance with no residual state. Only use trusted local code. This in-process diagnostic does not verify arbitrary resets, cost or external data access. The hash gate verifies the exact [D1 worlds](nec-example/worlds.json), then checks every generated schedule before and after evaluation. The verification file and retrospective rows are never observation inputs. The bridge omits hardware fault tokens entirely, instead of inventing an architecture-dependent erasure.

Across 20 worlds there are 36,200 live observations including 25,400 scored decisions and 5,600 immediate feedback callbacks. The output decision table includes both scored and unscored events. Filter kind=test before computing accuracy. A0 accuracy treats rejected solvable trials as misses, excludes intrinsically unknown queries, and averages within-world rates with the public descriptive bootstrap. Coverage uses all test observations. Selective accuracy counts answers on unknown trials as wrong. The summary also includes per-stage and per-task counts, update counts, encoded input and schedule hashes, and CPU call times. The retrospective table contains targets. Never supply it to a participant. Use the original [NEC guide](NEC_GUIDE.md) to interpret syntax. No official scores, calibrated confidence, fault tolerance or intervention effects are available from this bridge.
