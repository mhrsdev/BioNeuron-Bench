# NS1 • Can a single field identify an unresolved question?

**Independent development diagnostic.** This preregistration tests the public NEC-D1 generator without changing any earlier stream, score, trace, release or submission rule. It uses only synthetic public observations. This is a classifier of answerability, not a solver or a calibrated endurance score.

## Hypothesis and planned split

In the [public generator](../bioneuron_bench/nec_world.py), unexposed address queries use a dedicated numeric interval. Single-field detectors may succeed without tracking any teaching. Constraint cases also share an opcode with their answerable controls but have few observable templates. We expect a position or range cue to help more than an input-blind control. We expect a consistent relabeling of addresses per world to weaken the range cue while retaining causal memory membership information.

Use the 20 documented development worlds 0–19 for fitting. Generate distinct public indices 20–39 once as a prospective check. These are reproducible development data. No participant inputs or hidden splits. Use stage order and the original test labels. Positive denotes a test lacking a defined answer. Over-budget, difficult and out-of-distribution cases with an answer remain negatives. Never substitute model rejection for ground truth.

Use three panels:

1. Natural prevalence. All D1 tests, including first predictions before teaching. Unknown classes are a minority.
2. Address pairs. Within world and stage take only knowledge-task reads, matching a previously taught early address to an unexposed address.
3. Constraint pairs. Within world and stage match singleton solutions with unresolved constraints using the same solve opcode and arity.

For each paired stratum randomly select min(positive count, negative count) per class without replacement. Skip empty strata and report counts. Default_rng([61038,world,stage,panel index 1 or 2]). Use the identical retained indices on both encodings. This controls for stage and query type. It need not reproduce the natural unresolved subtype mix. Panel membership is computed by the evaluator only after features and causal decisions are fixed.

## Frozen detectors

Use only the visible instruction and current integer arguments. Supply no stage, tick, marker, identity, dose, budget, eligibility flag, correctness, score, target, hidden reason or future input to feature functions. Confirm invariance under alterations to withheld metadata. Fit each model separately on each calibration panel. Freeze cutoffs and the best-field choice before generating test outcomes. The calibration labels supplied to these diagnostic classifiers are privileged supervision absent from the ordinary adapter interface. Do not present their accuracy as zero-shot capability.

* Always answerable and always unresolved controls.
* One categorical lookup on opcode, operand count, serialized byte length of compact ASCII JSON [opcode,args], fixed A0 vector byte length, or one of 14 positional arguments with absent value encoded −1000. For each value choose positive if its frequency within positives exceeds its frequency within negatives, otherwise negative. Unseen values default negative. Variable JSON length is a hypothetical presentation channel. A0 uses constant 320-byte arrays.
* One numerical stump for each argument, count and length. Split at an observed calibration value, using ≤ or > as positive. Maximize empirical balanced accuracy, ties to the smaller cutoff and then ≤. Report every detector. Also report a frozen best single field by calibration balanced accuracy, ties by lexical detector ID. No score maximization on held-out labels.
* Causal comparator. Retain a 256-byte membership vector updated only after a prior disclosed read feedback event. Reject a read with no prior teaching. For constraints, enumerate feasible binary values from the visible bounds and equality constraints and reject unless exactly one survives. Answerable is predicted on all other operations. New online tests may be unobserved yet have a defined target. This comparator can therefore err in the natural panel. It receives no unresolved labels. Independently check ground truth using the public family definitions, distinguish zero and multiple solutions, and require exact causal decisions on both matched panels.

## One corrective contrast

Draw a fresh permutation of 0–255 using default_rng([61039,world]) without reading observations or labels. Apply that same bijection to addresses of reads (including all teaching), parity expressions and faults, leaving order, delays and responses fixed. This relabels observable keys only. Verify exact inversion, identity of causal decisions and matched labels. The baseline schedule exposes addresses by value. The corrective schedule does not alter the constraint templates. Its intended effect is restricted to address shortcuts. It is not a drop-in physical fault or consolidation schedule.

For each detector report per-world confusion counts, mean accuracy, sensitivity, specificity, balanced accuracy, signed 2×balanced accuracy−1, paired changes and percentile bootstrap intervals over 20 held-out world indices (10,000 resamples using seed 271828). Report calibration exposure, matched counts, omitted strata, runtime, logical table sizes and CPU process RSS. Highlight the address stump (first operand) in the matched address panel. A credible correction must preserve the matched causal comparator and bring that stump's held-out mean into [45%,55%], with the paired 95% upper bound on corrected minus baseline below zero. Report all failures, including residual single-field cues elsewhere. Use no fallback variants.

Bound the study to the fixed 40-world set with one CPU thread, an external 180-second watchdog, and sampled process RSS ceiling 512 MiB. No accelerators, energy meter, leaderboard credit, retuning, additional trials or hidden-material access.
