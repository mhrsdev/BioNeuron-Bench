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
