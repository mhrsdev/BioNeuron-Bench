# GI1 · Identifying a cue before interpreting reversal

Public diagnostic only. No score change. [MIT1](GENERALIZATION_MITIGATION.md) separated two possible sign assignments. [CS1](COMPOSITION_SPATIAL.md) found apparent reversal success when a signal transform undid a label change. [X1a](EXTREME.md) changes a hidden offset on declared replicated symbols. [X3](EXTREME_X3.md) checks balanced programs without an invariant-selection problem. None alone checks whether an observer can identify a cue and then respond to semantic change under unseen joint rendering.

## Registration

Use 20 development indices 0–19 and levels 1–12, depths 1,1,2,2,…,32,32. NumPy default_rng([523941,index,level]), X3 public 24 permutations. Models see two binary flags, four start symbols and a program, never a role, seed, environment or future label.
* Draw hidden uniform bias and fixed channel offsets by permuting 0–3. Two consecutive support environments each have 16 independent uniform base symbols per flag pair 00,10,01, shuffled within environment. Teach all 96 labels after prediction. Repeated support uses four copies of the base. Varied support adds the channel offsets in environment two only. Hold bases, programs and ordering fixed across comparisons.
* Each of 48 probes has an independent random permutation of four semantic symbols, flags 11 and an independent program. Render support and probes by adding f+g mod four to each symbol, then inverting a uniform iid program to get the starts. Programs may repeat locally and globally, necessarily at depth one. Only the joint flag pair is held out. Both arms receive identical probes.
* Target = semantic value at selected role plus hidden bias mod four. For every role cross all four probe-only semantic shifts 0–3. No label quotas. Frozen controls receive no probe feedback. Adaptive arms select probe feedback independently with probability .7 using one shared mask and deliver after scoring t + floor((level−1)/2), dropping out-of-window deliveries.
* Support solver assumes composition and additive rendering, but estimates role, intercept and both flag effects from consistency of revealed labels per channel and flag. Take first exactly consistent channel. Spurious control uses the first inconsistent channel with coefficients from its first observations (first channel when all consistent). Raw control uses the selected channel and fitted intercept, ignoring flags. Marker-only predicts support mode, tie smallest. Delayed solver adds last released residual (zero initially). Feedback-only predicts last revealed label, initially final support label.
* Primary contrast is varied minus repeated frozen accuracy at shift 0 averaged over roles. Require four surviving channels versus one, respectively repeated versus varied, 25% versus 100% on the primary contrast and identical repeated frozen predictions across roles. At shift 2 require raw control cancellation on varied support, 100% despite 0% at shift 0, opposite to the aligned frozen solver. Require exactly 25% across shifts before delayed probe feedback and 100% for the varied delayed solver after first delivery. Fail on discrepancies. Record paired integer hits, signed excess (accuracy−.25)/.75, 95% percentile intervals via 10,000 world resamples, pooling levels within index first for overall estimates.
* Run once after source lock, one CPU thread, 120 s cap. Report wall time and sampled RSS. Energy, physical work and GPU metering unavailable. Tests use off-panel indices. This tests a small algebraic family by construction. Exact paired symmetries are acceptance checks rather than noise-robust learning estimates.

## Results and use

The [registered source](https://github.com/mhrsdev/BioNeuron-Bench/blob/afdeb0276ea242f4b8c9b913cfa44496f79c4bc2/bioneuron_bench/extreme_invariance.py) passed all four off-panel tests and all registered checks. Reproduce in a checkout containing this module with one numerical thread and new output path.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m unittest discover -s tests -p test_extreme_invariance.py
python -B -m bioneuron_bench.extreme_invariance gi1-replay.json
```

**A high reversal score can be produced by a frozen wrong decoder.** The raw control ignores the learned flag effects. At held pair 11 that leaves an unwanted +2. A semantic shift of +2 makes this wrong rule exactly correct. The observed reversal-only result of 100% therefore requires no adaptation. By contrast, no pre-feedback predictor can tell which of the four shifts holds for the same visible history.

Accuracy percentages across the 20 world indices and 12 levels are below. Every combination has 46,080 paired probes per column. The repeated row shows the same accuracy for every shift. Intervals in the [raw receipt](extreme-demo/gi1.json) are on signed excess unless explicitly labeled as a difference of accuracies.

| Support | Shift | Frozen aligned | Frozen raw | Spurious | Marker | Delayed content | Last label |
|---|---:|---:|---:|---:|---:|---:|---:|
| Repeated | Each | 25.00 | 25.00 | 25.00 | 25.00 | 47.81 | 24.70 |
| Varied | 0 | 100.00 | 0.00 | 0.00 | 25.29 | 100.00 | 24.76 |
| Varied | 1 | 0.00 | 0.00 | 33.38 | 25.24 | 91.82 | 24.74 |
| Varied | 2 | 0.00 | 100.00 | 33.23 | 25.01 | 91.82 | 24.66 |
| Varied | 3 | 0.00 | 0.00 | 33.39 | 24.45 | 91.82 | 24.65 |

The primary accuracy difference was +75 percentage points [75, 75]. The degeneracy follows from the construction. Under repeated support every role has the same training history and each probe assigns distinct symbol values to the four roles. Thus each frozen decision succeeds exactly once per paired quartet. With varied support only the real role retains a consistent label offset at every training flag. The solver adds together the flag effects estimated from the three observed settings. The probe's missing joint setting is predictable **under that additive prior**. Arbitrary interactions at 11 would remain unidentified.

Before the first probe label reached the learner, delayed content and last-label controls both attained 3,768/15,072 across paired shifts per environment treatment. After delivery, content with varied support attained 169,248/169,248, versus 84,360/169,248 with repeated support and 41,768/169,248 for last-label under either treatment. The latter repeated-support content advantage is consistent with selecting the right channel in one role out of four and sometimes matching the residual in the other roles. One correct channel plus one revealed example suffices to estimate a constant modular shift. No complex adaptation is required. The mask selected 8,022 of 11,520 base probe positions. Only 7,591 could deliver feedback before stream end, including any delivery after scoring the final query.

### Evidence structure and limitations

* Each index-level tuple has two support conditions. Within each, the frozen fit is shared across the four counterfactual probe shifts per role. There are 96 labeled exposures per fit, 1,920 fits and 368,640 paired query positions per control. Those positions reuse 11,520 base probe draws. Resampling uses world indices only.
* Read `cells[i].arms[a].hits[role][shift]` in the order specified by `names`. Denominators are 48 for full rows, `before` for probes up to and including first delivery, and `48-before` afterward. Digests cover support and probe observations, role-specific labels and decisions, and the release mask. The four support predictions per observation are candidate estimates recorded before label use, outside probe accuracy. `levels[0]` pools the twelve levels. `levels[l].signed[a][shift][j]` records the first six controls. Convert to accuracy with .25 + .75 × signed excess. The registered primary contrast uses raw accuracy units.
* The reference run took 5.30 s with maximum sampled host RSS 39,710,720 bytes. This covers generation, controls, hashing and interval calculation before writing the receipt. It is not a deployment latency measure.
* Use **both** the unshifted held-pair contrast and the before/after delivery counts when diagnosing reversal. Averaging shifts alone forces every frozen predictor to chance under identical paired histories, masking the difference between correct and wrong alignment. Do not rank participants on either that average or a single favorable shift. The four-symbol program always reduces to one permutation, multiple cues are exact and noise-free, and the solver knows the family. A broader benchmark would require independently held schemas, realistic imperfect signals, variable change points and calibration on generic learners. GI1 adds a regression test to the [acceptance ledger](EXTREME_GATES.md) without superseding a benchmark or authorizing a score.
