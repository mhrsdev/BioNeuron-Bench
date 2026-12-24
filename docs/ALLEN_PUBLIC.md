# BioNeuron-Bench 1.1.0 · provenance and reproducibility

## What changed

Credit to Yasin for the Allen-Integrated research fork and for highlighting failure modes in adapter accounting, answerability and transfer. The submitted source tree contains an Apache-2.0 license. This release implements the following ideas independently. No model code, binary artifacts, donor recordings, source patches, supplied results or solver dependencies are bundled from the submission.

The archive SHA-256 is `bee323935b2b8efca9ac9fada845c9e2a2d68549e8fac7bfab47854e6607f2e3`. Comparison uses file bytes under its source root. Relative to [RC1](https://github.com/mhrsdev/BioNeuron-Bench/tree/v1.0.0-rc.1) it adds 134 paths and changes 13 of the 309 originals. Relative to [1.0.0](https://github.com/mhrsdev/BioNeuron-Bench/tree/v1.0.0) it adds 91 paths, changes 25 and lacks 199. Replacing the stable source with the fork would discard working features.

| Area | Adopted here | Outside this release |
|---|---|---|
| Allen and physiology | Command-only extraction, explicit sample alignment and local trace scoring | The submitted response bank, private native solver, participant-specific packing, Atlas and model-specific simulations |
| Recall, generalization and transfer | Public synthetic parameter shifts, intervening distractors, few-label support, matched ablations | Claims that these tests measure biological fidelity or reproduce fork scores |
| Reasoning and NEC | New permutation-uniqueness task, address renaming and paired intervention checks, answer and buffer validation | Changing the D2 schedules or promoting any task into an official category |
| Integrity | Independent trial digests, aggregate and exported table replay, isolated predictor and teacher inputs | Overwriting historical freezes, legacy packet schemas or any release tag |
| Other evidence | Existing public sensory and temporal tasks remain available | Unverified language, agent, audio, physiology and whole-system results, downloaded binaries, assets with uncertain redistribution rights |

## Public controls

Install in a fresh Python 3.12 environment with `python -m pip install ".[measured,gate]"`. Run `bioneuron-bench evaluate --out suite` then `bioneuron-bench replay suite`. Open `suite/stress/index.html`. The new synthetic controls supplement the [five-stage NEC panel](NEC_BNS.md). They do not affect [D2](NEC_BNS.md) or fill unobserved categories. Reproduce earlier packets in the corresponding tagged build because package identities differ.

Each of 20 deterministic public seeds supplies 22 settings, each with a new lifetime per arm. Levels share the same task design and are reported separately. The default learner uses an additive direction for continuous vectors, a keyed register for memory and a task-aware exact relation solver as a positive control. A high score from a control with an explicit prior cannot demonstrate learning. For local trusted comparisons, pass a zero-argument factory to `bioneuron_bench.challenges.evaluate(factory)`. The model implements `predict(x) -> int` and `learn(x, bit)`. It sees immutable tuples and teaching follows the vote. Use `challenges.export(Path("new-folder"), data)` in an existing parent. Custom evidence remains descriptive. The suite replay regenerates only built-in controls. The read interventions use separate fixed registers.

* Composition holds back cyclic token pairs. Confound reverses a competing cue. Spectrum shifts sine phase with independent label-balanced frequencies. Sensors are signed and permuted per world. Projection rotates the signal, and dictionary introduces a competing code on additional channels. The two transfer settings add 8, 6 or 4 support labels before 48 balanced probes. Target-only withholds the 48 source labels while retaining the same source observations.
* Short and long memory interleave 32 writes and 32 probes with random context. The key is visible again at query. Gaps start at 2, 8, 32 or 115, 236, 471 events plus uniform integer jitter from 0 through 7. Last-write and explicit addressing are strong priors here.
* The relation setting uses three observed permutations of five symbols. Exactly one fixed point of their composition is class zero. An involution and its conjugate produce groups of eight examples in which changing any one of three factors reverses the target. All two-factor marginals balance in each group. Sixteen groups teach and sixteen disjoint groups test. Relabeling all colors must preserve the answer.
* Controls include no feedback, shuffled teachers within phase, target-only and a time-only alternating vote. `results.json` records probe decisions, input schedule hashes, paired full-minus-control differences and 95% bootstrap intervals across worlds. Small public samples and multiple comparisons are descriptive.
* For each NEC stage, the register predicts before every read update. Natural and consistently renamed addresses must agree on every test decision. Other arms remove feedback, shuffle it by stage, or apply the scheduled erasure. The shortcut predicts unanswerability using the address range alone, before and after bijective renaming. It reports balanced accuracy only where both classes exist. Two first-stage worlds contain no unanswerable read, so the first comparison uses 18 of 20. Their other measurements remain included. The full NEC score remains separate.

## Local Allen current-clamp comparison

Use only trusted NWB files that you are authorized to process. This optional path reads standard current-clamp groups in NWB1 or NWB2. It requires explicit paths and uses no network or participant-specific model. Prepare a UTF-8 CSV with the exact header below. The sample paths are illustrative. Inspect your NWB hierarchy locally and substitute the actual paired group names. NWB2 voltage groups can sit immediately below `acquisition`.

```csv
sweep,stimulus,response
s1,stimulus/presentation/Sweep_1,acquisition/timeseries/Sweep_1
```

Pin the file and manifest before model selection. Record the licensed source, specimen, fitting exclusions, holdouts and original protocol alongside your local report. Choose complete unpadded sweeps with finite one-dimensional `data` and scalar `starting_time` carrying a `rate` attribute in Hz. A or pA and V or mV units are mandatory. Conversion and offset are applied before conversion to pA and mV. Rates, start times and sample counts must agree exactly. Duplicate trace pairs and unsupported units, external links or irregular time bases fail validation. Use unique alphanumeric sweep names such as `s1`. The aggregate limit is 8 million samples and 512 sweeps.

```sh
bioneuron-bench allen-export --nwb cell.nwb --manifest pairs.csv --out commands.npz
```

For each sweep the NPZ contains the current in pA under the name and Hz under the same name with suffix `__Hz`. It excludes reference voltage. Give the solver only this file. Save its output as one finite floating mV array per original name, with no rate or other fields. This illustrative null control predicts a flat trace.

```python
import numpy as np

with np.load("commands.npz", allow_pickle=False) as commands:
    flat = {k: np.full_like(commands[k], -65.) for k in commands.files if not k.endswith("__Hz")}
np.savez("predictions.npz", **flat)
```

```sh
bioneuron-bench allen-score --nwb cell.nwb --manifest pairs.csv --prediction predictions.npz --out voltage
```

Inspect `voltage/index.html`, `sweeps.csv`, `summary.json`, `metrics.csv` and `report.md`. Crossings at 0 mV are paired one-to-one within 2 ms in each sweep. No observed or predicted spikes yields unavailable F1. Check active-sweep count agreement separately from silent false alarms, pooled RMSE, a constant −65 mV control and a half-trace circular shift. The smoke tests use synthetic HDF5 data. No measured donor outcome or biological score is claimed. Local custody, pairing and exclusion of calibration traces remain the operator's responsibility.
