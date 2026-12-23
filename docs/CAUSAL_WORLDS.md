# CR1 · When do interventions identify a counterfactual?

Public development protocol. No participant, judge approval, hidden data, score, adaptation, or ranking. This diagnostic uses the dimensions of the [D1 reasoning inventory](BNS13_PROTOCOL.md). Its restricted causal family and trusted in-process controls cannot qualify that endpoint.

## Question and estimand

Can passive observations alone tell which end of an isolated binary pair causes the other to change? Can a controlled intervention on the opposite endpoint identify the answer in another context? The causal model class is disclosed. The root direction and sign of each equation are hidden. We consider a simple structural causal model with modular replacement of one equation, holding the exogenous context fixed within each before/after pair. For the intervention versus observation distinction see [Pearl, Causality, §3](https://www.cambridge.org/core/books/abs/causality/causal-diagrams-and-the-identification-of-causal-effects/5353E736C46B19565AAEE8C871E6F3C1). These artificial equations describe no living system.

At level L there are 2L independent pairs indexed by arbitrary addresses. Each pair has a fair root side and a fixed fair sign bit s. Its root is fair in each context, and its child is root XOR s. Concretely, sample a fair left value b and use (b, b XOR s) as the baseline. Either possible orientation can produce this exact sample by selecting the corresponding exogenous value at the root. Thus the two graphs induce identical passive joint distributions even with unlimited observations.

Provide one calibration baseline per pair and one do-intervention that flips a uniformly chosen side. If that side was the root, its partner changes too. If it was the child, the partner remains fixed. Provide a new independent query baseline for every pair. Choose two distinct ordered addresses uniformly. In each selected pair the query flips the side opposite the calibration intervention. Predict the resulting value at its partner. The two outputs in query order define the four-class code 2 × first + second. Rows are independently permuted in calibration and query tables. No orientation, exogenous value, outcome, source seed, trial index or feedback enters a decision.

The swap means that a naive copy of the observed response direction is wrong. An alternative decision rule that complements each measured effect before applying it to the new baseline is algebraically exact in this family. Consequently perfect performance need not reflect discovery of a causal graph. Levels increase address binding and distraction, never graph depth.

## Frozen design

* Five public replicate indices 0–4, levels 1–12. Python 3.12 Random seeded by 631900 + 100 × replicate + level per cell. Generate 1,000 fresh independent tasks per cell. Each has fresh equations and contexts. No finite quotas, no state across cases and no teacher. Each response bit is marginally fair and independent of the other. Interventions and baselines remain visible as specified in each control.
* For each case also enumerate all four orientations of the two selected pairs, holding the entire passive record, query and nuisance mechanisms fixed. These siblings are **off stream**, never extra scored examples. Verify four different labels, one shared passive view and two equivalence classes when retaining just one queried response. Verify every sibling against the constructive decision procedure. Severe errors stop the run, with no rerun or selection.
* Frozen procedures comprise the constructive opposite-side solver, a constant zero, seeded random (seed + 100000), passive unchanged baseline, the first queried response only (second unchanged), same-direction reuse of both calibration effects, address-shifted calibration effects (cyclic successor by sorted ID), and a context shortcut copying the initial calibration value of each requested partner. Passive views exclude all postintervention values. The one-response view also excludes the second postintervention row. A shift is a deterministic wrong join. At level 1 it swaps the two effects and can be jointly correct half the time. Interpret it separately from independent rejection controls.
* Primary measurements are counts correct, confusion, accuracy, signed (4 × accuracy − 1)/3 and paired accuracy differences from the solver. For each level give equal-world means and descriptive percentile intervals by enumerating all 3,125 size-five resamples with replacement of the paired world indices, using sorted indices 78 and 3046. Report the whole grid and exposure and decision digests, no threshold tuning. The independent analytic checks imply exact 1/4 passive and 1/2 single-response ceilings over each sibling set. Transparency of the toy rules precludes broad causal ability claims.
* The visible calibration tuple contains (address, flipped side, before pair, after pair). The query contains (address, before pair) for every address and two ordered (address, side to flip) requests. All indices begin at zero. Canonical JSON records use sorted keys, no spaces, one line per example and SHA-256. Only digests and aggregate results are published. The random control gets its own generator. The orientation and target remain entirely inside the evaluator, which calls controls with plain visible data only.
* One CPU thread, no network, GPU or energy meter. Stop before 120 seconds via a supervised process. One public measurement after source lock. Tests use off-panel examples. Harness wall and CPU time and peak process memory where available describe only the harness and are recorded separately from deterministic receipts. No scoring-policy change.

## Results

[Protocol freeze](https://github.com/mhrsdev/BioNeuron-Bench/blob/cf2fb37a1a9cbb2eb4d00771660aab43bacce058/docs/CAUSAL_WORLDS.md) · [source freeze](https://github.com/mhrsdev/BioNeuron-Bench/blob/d686769fcf01d860254ca2e63efbdb9c23f7d085/bioneuron_bench/causal_worlds.py) · [full results](extreme-demo/causal.json) · [scope](RELEASE_SCOPE.md)

The 60,000 scored cases have independent contexts and equations. Across their 240,000 **unscored** sibling variants, the unchanged-baseline rule recovered exactly one of four labels, the masked solver two and the complete solver four for every case. Each sibling set has one passive record, two records when one response is visible, and four when both responses are visible. No deterministic rule on a passive record can separate its four different answers. The one-response rule meets the analogous bound of two. This is a construction check under equally likely orientations.

| Procedure | Correct of 60,000 | Accuracy | L1 accuracy | L12 accuracy |
|---|---:|---:|---:|---:|
| Opposite-side solver | 60,000 | 100% | 100% | 100% |
| Constant | 14,997 | 25.00% | 24.12% | 25.72% |
| Independent random | 14,987 | 24.98% | 24.80% | 24.72% |
| Passive unchanged | 14,914 | 24.86% | 24.16% | 24.66% |
| Only first response | 29,991 | 49.99% | 48.66% | 50.20% |
| Same direction | 0 | 0% | 0% | 0% |
| Wrong address | 16,329 | 27.22% | 49.22% | 25.20% |
| Initial calibration copy | 14,871 | 24.79% | 25.60% | 24.60% |

Wrong-address predictions at level 1 exploit a structural dependency. Swapping two fair effect bits still succeeds whenever they match, which has probability 1/2. With at least four pairs a single cyclic shift cannot exchange both requested addresses. The two required equality constraints then have joint probability 1/4. The level 1 wrong-address interval was 47.62–50.80%, falling to 23.98–26.30% at level 12. These are descriptive intervals over five worlds. They neither constitute a test of significance nor certify a learning effect. The JSON stores all per-level intervals and per-world confusion matrices with true labels on rows, predicted labels on columns.

For a worked case, take a calibration pair (0, 1) changing to (1, 0) under a left flip. Its right partner moved, so the left side is the cause. In a new baseline (1, 0) the query flips the right side. The left stays at 1. This inference uses the known two-node model. A shortcut based on complementing the old effect yields the same answer. No claim is made about transfer to confounded systems, observational discovery, unfamiliar mechanisms, learned causal reasoning, or long chains. Even the strongest result here is a narrow solvability control.

## Reproduction

From the matching checkout, in a single-thread environment with package dependencies and Python 3.12, use a fresh file. The first command checks off-panel cases only.

```sh
python -B -m unittest discover -s tests -p test_causal_worlds.py
python -B -m bioneuron_bench.causal_worlds replay-cr1.json
```

The canonical JSON SHA-256 was `adc6ca55f24c91c5297b6d2558be7598b0631d906245b57e1adb0eb3314088fe`. The single Windows run took 9.319 s wall and 9.281 s process CPU for generation, all procedures, sibling checks, interval estimates and export after imports. Peak process working set was 38,793,216 bytes including the runtime. Joules are unavailable. Do not interpret harness timing as per-model latency. No changes to D1 eligibility or scoring.
