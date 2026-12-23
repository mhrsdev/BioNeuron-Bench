# Connect a trusted model to Extreme X1a

Run this Python example from the installed checkout. It uses a label counter to check the interface. It reads no input features and cannot learn the composition rules. The two chosen tracks avoid long memory workloads.

```python
from bioneuron_bench.extreme import run


class Frequency:
    def reset(self, seed, input_dim, n_classes):
        assert (input_dim, n_classes) == (40, 4)
        self.counts = [0] * n_classes

    def predict(self, x):
        return self.counts.index(max(self.counts))

    def learn(self, tick, x, label):
        self.counts[label] += 1

    def resources(self):
        return {"label_counters": len(self.counts)}


report = run(
    models={"frequency": Frequency},
    tracks=("composition", "adaptation"),
    feedback="partial",
    out="local-frequency",
)
assert len(report["rows"]) == 120
assert report["official"] is False and report["bns"] is None
print(report["summary"])
```

## What crosses the boundary

| Method | Contract |
|---|---|
| Constructor | A zero-argument factory produces a fresh instance. Each public run is trusted Python code in the host process. |
| `reset(seed, input_dim, n_classes)` | Initialize every weight, random generator, cache and pending model state. Each level gets a new instance except the twelve Grand levels within a world, which share one lifetime. |
| `predict(x)` | Consume one copied, read-only, length-40 int16 vector. Return one integer from 0 through 3, including on unscored writes. Boolean, float, vector and out-of-range responses fail. |
| `learn(tick, x, label)` | Called only for released labels after the current prediction. Tick and copied input identify the original example. |
| `synchronize()` | If using asynchronous execution, complete queued work before the timer ends. |
| `resources()` | Optional JSON-compatible declaration. Include auxiliary state, classifier and operation scope. Independent metering is still required. |

Use `learn` for credit to the original observation. A zero-delay delivery still follows the committed prediction. Pending delayed feedback can cross levels within Grand. On a new stream discard all old state. A participant must never inspect the host generator, future observations or unreleased labels. Declare all pretraining, auxiliary stores, learned readouts, preprocessing and problem-specific rules, including operations encoded by hand. The [encoding](docs/EXTREME.md) and [runner](bioneuron_bench/extreme.py) specify permitted information.

The example produces a partial profile only. The supplied core replay checks named built-in controls. For a new adapter save the complete configuration and raw bundle, independently replay input and update order, and compare clean resets and continuous checkpoints. Never import unreviewed participant code into a trusted runtime.

## Historical alpha adapter

The development API instantiates a **trusted** zero-argument factory per run. It is not a sandbox. Do not import arbitrary submissions into this process. The CLI accepts built-in names only.

```python
from bioneuron_bench import run
from bioneuron_bench.baselines import LIF

class Example(LIF):
    """Reference demonstration using an explicitly declared rate readout."""
    def reset(self, seed, input_dim, n_classes):
        super().reset(seed, input_dim, n_classes)

    def predict(self, x):
        return super().predict(x)

    def learn(self, x, y):
        super().learn(x, y)

report = run(Example, axes=["pattern", "noise"], levels=[1, 3],
             seeds=5, out="lif-example", name="lif-demo")
print(report["partial_predictive_index"])
```

Implement [Model](bioneuron_bench/api.py) directly for a different architecture. Only current data crosses the prediction interface. Reset clears the entire run state. Predict receives a private copy of a read-only one-dimensional float64 array and must return a single integer class from zero through K−1. Boolean values, logits, arrays and fractional labels fail. The built-in rate model resets membrane state for every example, then learns a conventional centroid on spike rates. A recurrent adapter can retain state throughout a run. Disclose that policy, update cost, ties, preprocessing, caches, training data and randomness. Implement `learn(x, y)` to consume a released current label after prediction. Evaluation-only probe calls do not invoke learn. Raise `Unsupported` for an unavailable capability. The continual extension also requires faithful deep copy of all state and RNGs.

Implement `synchronize()` to wait for queued device work before timing ends. A GPU adapter must run on a declared device, perform host/device transfers explicitly, synchronize both predict and learn, and arrange an external GPU profiler. The supplied references do not launch GPU kernels. Raw device counters stay null without measurement. The generic timer cannot verify asynchronous implementations by itself.

An optional `resources()` returns a dictionary with any measured or declared nonnegative fields among `neurons`, `synapses`, `trainable_parameters`, `state_bytes`, `compartments`, `model_bytes`, `operations`, `synaptic_events` and `dense_macs`. Supported `precision` strings are float16, float32, float64, bfloat16, int8, int16, int32 and mixed. Unknown values are null. Model declarations alone never establish resource eligibility.

The reset timer excludes factory construction. Ready time covers model prediction, synchronization and class validation. Boundary time additionally includes input copy and validation. Update time includes the learning copy, model update and synchronization. Throughput includes feedback, row construction and instrumentation. Whole-process RSS is sampled. Missed peaks and interpreter overhead are possible. Signal acquisition, preprocessing and model import are outside the generic vector timer. Include them in separate system-level measurements.

## Local data boundary

The loaders in [inputs.py](bioneuron_bench/inputs.py) accept already authorized, extracted files. They neither obtain data nor verify publication rights. Record original URLs and licenses, immutable versions and exact SHA-256 digests. Check each input against its expected digest with `check_file(path, digest)`. Split by independent source before selection or fitting.

- `command_wav(path, label)` reads a single mono 16 kHz 16-bit PCM WAV with a Speech Commands speaker key. It preserves the 16,000-sample axis, zero pads short clips, rejects long clips and scales by 32768. Exclude background files or provide a separate preregistered policy.
- `idx(images, labels, groups)` streams uncompressed IDX uint8 image-label pairs. Exhaust the iterator to check trailing bytes. Provide honest source groups independently, never fabricate actor identities from image order.
- `events(times_s, units, channels=..., bins=..., dt_s=...)` counts channel events by floor binning after an authorized local export. Repeated events accumulate. This is a transformed representation. Preserve exact event and clock metadata separately.
- `physiology(path, hz)` reads a calibrated CSV with columns time_s, input_pA and voltage_mV. Give only the copied current to the model. Keep the reference voltage on the evaluator side.

Example with user-provided WAV paths and class indices from a locked two-class split.

```python
from bioneuron_bench.baselines import Centroid
from bioneuron_bench.inputs import command_wav
from bioneuron_bench.extensions import grouped

def evaluate_audio(training_rows, probe_rows):
    def read(rows):
        return [command_wav(path, label) for path, label in rows]
    return grouped(Centroid, read(training_rows), read(probe_rows),
                   modality="audio", classes=2, seeds=5)
```

The grouped runner takes fixed-shape real arrays. It flattens in C order with no fitted normalization. Supported metadata names are audio, image, events, spikes, multidimensional, logical and real. It rejects train-test group collisions, identical cross-split signals and inconsistent shapes. These checks cannot establish independence of recordings or catch all duplicates. For large collections, budget memory for validation and copies. The grouped macro accuracy averages within each independent probe group, then over seeds per group and finally across groups. The interval resamples whole groups only if at least five exist.

KAR uses a separate teaching and retrieval interface with atomic bit targets and a declared grammar. The supplied [reference implementation](bioneuron_bench/kar.py) runs in a trusted environment and checks restart in a clean interpreter. Read [the protocol](docs/KAR.md) before comparing any learning or memory mode.

## Custom atomic fact learner

For the [separate KAR-S extension](docs/KAR_ADAPTER.md), supply a callable taking only an initialization seed. It creates a new object per call. This trusted local interface tests associations with the same externally specified question circuit.

```python
from bioneuron_bench.kar_adapter import Readout, panel

class MyLearner(Readout):
    def learn(self, key, target):
        super().learn(key, target)

result = panel(MyLearner)
print(result["summary"])
```

A custom object implements `predict(key) -> int`, `learn(key, target)`, `save() -> bytes` and `load(state)`. Predict receives one scalar symbol, with the two attributes packed into the high and low 14 bits. Return a single bit. Only the supervised arm receives the target in learn after prediction. Use deterministic read-only predictions and include all mutable contents in a stable snapshot. Saving the model must not serialize stimuli, host paths or evaluator state. Use a bounded numerical format with no executable payload. Disclose any auxiliary memory and evaluate it separately. This extension does not certify process-level restart or assign an overall KAR score.
