# ER2 • Learning curves under a hidden task switch

## Registered development design

[ER1](RESOURCE_PARITY.md) measured two signals under a stationary law. This separate exercise tests a persistent learner on a changed law and its return. Provide an editable readout within a shared public input and memory envelope. No inference about arbitrary programs' physical resource equality, no private data, hardware change, score conversion or release.

Draw 20 fresh worlds w=0…19. Use NumPy default_rng([881042,w,i]) with source 1 for 1,920 independent eight-dimensional signs via 2*integers(2,size=(1920,8))−1, source 2 for the first four distinct indices of permutation(8), and source 3 for one Gaussian projection of shape (256,8) divided by sqrt(8). Use its first H rows for H=64,256. Rule A multiplies the first two selected sign coordinates. Rule B multiplies the last two. The fair independent inputs make agreement of these rules 50% in expectation. There are no fixed per-block label quotas.

### Causal intervention

Cross two schedules (stable A–A–A, switch A–B–A) with two readout features (spike and clip as in ER1), with fresh initialization per arm and **no reset** across three 640-event phases. Randomize traversal with source 4 calling permutation(4) once per width in ascending order over schedule-major, feature-minor arms. During the first 512 positions per phase predict, score, then release the active target and update. For the last 128 positions predict only, continuing the hidden dynamics. Provide no phase or switch flag. A feedback gap and known callback count reveal phase boundaries. No decision has access to its own label. The changed targets alone distinguish the treatments and may be inferred from subsequent errors.

Keep eight 64-step prequential bins and two 64-step evaluation bins per phase, with exact predictions, zero-drive counts and frozen-window scores against both A and B. Check identical hidden exposure and first-phase outputs within each feature pair. The two obvious controls are the unchanged schedule, and the inactive rule evaluated on the same choices. Count actual A/B agreements and split switch-sensitive versus insensitive performance to expose lucky overlap.

For each H and feature the primary comparison is the paired change in active accuracy from first to last **training** bin of phase 2 under switch minus that under stable. Separately report the initial deficit (switch minus stable), phase 2 end deficit, first-bin return cost and withheld accuracy in each phase. Include all curves and pooled frozen-window counts. Bootstrap 5,000 matched whole-world draws via default_rng(881043).integers(20,size=(5000,20)) for primary and secondary effects, with central 95% intervals. No aggregation across widths or readouts. Improvement after a switch may reflect a lower starting point. Return to A allows relearning, so the end of phase 3 cannot establish forgetting resistance by itself.

### Participant scope

The trusted local starter implements a scalar drive and a supervised readout update, using the supplied width-H float64 weight vector, feature vector and scratch vector. Initialize readout weights at zero. Compute a dot product, threshold at zero (positive tie), and use the same fixed correction as ER1, (label − drive) × (0.5/H) times features. A factory can decline a width before testing. A declared unsupported width receives no estimates. Invalid drives, malformed storage, inconsistent deterministic replay controls, or failed accounting abort the run. No implicit code import in the command.

Keep the same evaluator arrays as ER1, totaling 113H bytes including 80H persistent. Compute the firing and clipped vectors for every event. Charge the evaluator 9H multiply-add equivalents for projection and integration, 3H threshold and clipping comparisons, plus spike resets. The starter adds H multiply-add equivalents per decision and H per update, two scalar operations and H dense weight writes per update. Require a fixed declaration meeting this readout envelope. The runner controls visible state size and call counts. The operation and auxiliary-state declarations are **not enforceable** in a trusted Python process. Additional allocations, alternate backends, caches, alternate update costs or hidden optimizers would break comparability. Record elapsed loop time including observer and callback overhead. Do not infer runtime parity, hardware efficiency or energy use.

After source lock exercise one installed starter run only, with one numerical thread and a 180 s process cap. Validate the recorded decisions independently against the known starter. Keep source and decision digests and all phase counts. Publish aggregate records for this public development check only. No ER1 reruns or parameter search.

## Inspect and run a readout

Use the exact development revision in a fresh environment. Limit numerical libraries to one thread each. In an empty working directory export the trusted local starter.

```sh
python -I -B -m bioneuron_bench.resource_switch init learner.py
```

Read the file. Run only code you trust. After inspection generate one new result.

```sh
python -I -B learner.py local.json
```

A local factory receives H and returns an independent deterministic readout with three methods. The runner calls the factory once per arm. The model is never passed the schedule name, phase index or rule label directly. Timing gaps, array contents and update frequency can still reveal useful information.

1. `declaration(h)` returns the exact integer fields in the starter. A width-level refusal is expressed by raising `bioneuron_bench.api.Unsupported` in the factory for every arm at that width.
2. `drive(weights, features)` takes two read-only float64 arrays of length H and returns one finite Python float. The runner commits a positive decision at zero.
3. `update(weights, features, scratch, q, label)` receives the sign label after the decision only on authorized ticks. Change weights in place using the same-sized cleared scratch. Return None. The feature array remains read-only. Do not retain array references across calls or access evaluator state.

The starter implements one particular learning rule. The source hash identifies the script bytes. It does not authenticate dependencies or weights. This Python interface is for trusted research only. No process isolation or general callback cost verification is claimed.

### Read the record

Each row has 30 consecutive bins of 64 decisions. In a bin, the seven counts are correct on the active rule, correct against A, correct against B, exact zero drives, A/B agreements, active hits when the rules agree, and active hits when they disagree. Divide the final two counts by their own agreement and disagreement denominators. A zero denominator leaves the conditional rate undefined. When A and B agree, accuracy cannot distinguish the two rules.

The last two bins of each ten-bin phase receive no feedback. These are **withheld-label windows**. Hidden state continues to advance, and the first-bin estimate on returning to A already includes 64 online decisions. Relearning affects that estimate. Digests use one byte per prediction (1 positive, 0 negative) and native float64 spike then clip arrays per tick. Exact hidden digests are meaningful within a matching numerical environment. Array, operation and time counts apply to one full run of the arm. Timing includes validation and hashing. The numerical budget excludes scratch clearing, copies, checks, Python overhead and allocations internal to libraries.

## Outcome

The switch reduced early accuracy in every comparison. The gap narrowed over the next 448 training steps, but a narrower gap does not establish full recovery. At width 256 with spike features, the switched model rose from 50.00% to 70.00% while the stable model rose from 72.03% to 76.02%. The adjusted improvement was +16.02 percentage points. **The switched model still finished the training phase 6.02 points behind.**

### Phase 2 learning curves

Each cell is percent correct during one consecutive 64-step training bin (1,280 decisions across 20 worlds). The stable task stays on A and the switched task receives B. Each model continues from its earlier state. All ten bins for all three phases, including the withheld windows, are in the [aggregate record](extreme-demo/resource-switch.json).

| Width and feature | Schedule | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 spike | stable | 63.9 | 65.9 | 65.1 | 64.8 | 67.9 | 68.1 | 67.2 | 68.0 |
| 64 spike | switch | 49.1 | 57.3 | 56.3 | 57.7 | 59.5 | 63.1 | 63.4 | 64.6 |
| 64 clip | stable | 60.0 | 62.1 | 64.8 | 60.2 | 64.0 | 63.7 | 64.1 | 64.8 |
| 64 clip | switch | 50.7 | 53.4 | 55.3 | 54.7 | 57.2 | 58.4 | 63.7 | 62.3 |
| 256 spike | stable | 72.0 | 72.7 | 72.3 | 74.5 | 71.5 | 75.0 | 74.7 | 76.0 |
| 256 spike | switch | 50.0 | 54.1 | 57.7 | 59.1 | 62.1 | 66.9 | 68.6 | 70.0 |
| 256 clip | stable | 63.6 | 63.7 | 67.3 | 66.2 | 66.8 | 69.9 | 68.1 | 69.6 |
| 256 clip | switch | 48.7 | 51.6 | 54.6 | 55.8 | 59.2 | 59.8 | 65.6 | 65.6 |

### Paired changes

All gaps are switched minus stable in percentage points. The primary contrast subtracts the initial gap from the late gap. The return column is the gap on the first 64 positions after switching back to A. The intervals resample matched worlds and carry no adjustment for multiple comparisons.

| H | Feature | Initial | Late | Primary [95% interval] | Return [95% interval] |
|---:|---|---:|---:|---:|---:|
| 64 | spike | −14.77 | −3.36 | +11.41 [5.78, 17.34] | −9.61 [−13.13, −6.25] |
| 64 | clip | −9.30 | −2.50 | +6.80 [−0.16, 13.20] | −12.03 [−14.14, −9.84] |
| 256 | spike | −22.03 | −6.02 | +16.02 [11.80, 20.23] | −13.28 [−16.09, −10.39] |
| 256 | clip | −14.92 | −3.98 | +10.94 [6.80, 14.69] | −11.41 [−13.98, −8.83] |

### Did the active rule matter?

During the switched phase's withheld window, A and B gave identical labels on 1,296 of 2,560 decisions. Only the remaining 1,264 distinguish following B from continuing to follow A.

| H | Feature | All B probes | A and B agree | A and B differ | Median full switched loop |
|---:|---|---:|---:|---:|---:|
| 64 | spike | 64.02% | 72.38% | 55.46% | 37.62 ms |
| 64 | clip | 60.90% | 66.67% | 54.98% | 37.37 ms |
| 256 | spike | 69.41% | 82.64% | 55.85% | 44.07 ms |
| 256 | clip | 63.83% | 73.61% | 53.80% | 43.85 ms |

Performance was substantially lower on the distinguishing cases. These splits reuse the same observations. The teaching rule and the grading target change simultaneously. The shared prefix and the stable control isolate a schedule effect within this specific experiment.

The 160 arms used 307,200 decisions and 245,760 authorized learning calls. The full evaluator allocation is 7,232 or 28,928 array bytes per arm. The readout declarations match the reviewed starter's dense arithmetic. Callback transients, host overhead, and checks are outside that budget. Timings include observer costs. There is no hardware or energy ranking.

Protocol `5930c95fa57a2a27163f1ff4d122e01998a5eff7`, clean install `78c3857d118aa95332ef4142f6a6a4ad307d1af5`, reviewed starter SHA-256 `d1434e292567ddbff1043a146b79ad43fdca05fecaa29f1247f8ddfc379f763d`, receipt SHA-256 `0061eb1da337b2e32f3777267aeee54c711093697b0b149de002b681693e2607`.

[Independent verification](../audit/resource_switch.py) reproduced all 307,200 decisions and paired estimates. On the original numerical stack all 160 native hidden activity hashes matched. Run `python -I -B audit/resource_switch.py` to check this retained record. This check covers the supplied starter only.
