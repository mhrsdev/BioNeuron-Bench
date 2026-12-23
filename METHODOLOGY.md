# Measurement methodology

[Scoring](SCORING.md) · [Guide](BENCHMARK_GUIDE.md) · [Claims](docs/CLAIMS.md) · [Knowledge acquisition](docs/KAR.md) · [Threats](LIMITATIONS.md)

A task is an operational probe. Several biological mechanisms can implement a behavior, and an algorithm can pass without any such mechanism. Report behaviors, mechanism evidence and resource use separately.

## Public stream

A cell uses one fresh adapter, a private-to-the-runner problem RNG and a separate model initialization RNG. Public data seeds and selection logic are reproducible and predictable. They are unsuitable for hidden adjudication. Future judging requires independently generated, unpredictable seeds with no mapping from any seed exposed to the participant. See [the isolation requirements](SPECIFICATION.md).

Each example is delivered exactly once in causal order as an isolated numeric vector. The evaluator obtains one prediction, synchronizes the model if requested, records the answer and scores enabled rows. Only then can the adapter receive the current sample and label in learn(). The no-feedback condition suppresses all learn calls. Test predictions can evolve state without labels. Adapters must declare such changes.

Exercises use two classes and a world-specific random polarity. Query counts are balanced. Each task has a 100% constructive ceiling **given the generator key and correct phase state**. An untrained policy guessing uniformly has 50% expected accuracy. This does not imply every online problem is identifiable before feedback. Guessing the first unknown polarity or predicting a hidden reversal can be unavoidable. The [constructive oracle](bioneuron_bench/tasks.py) reads stimulus vectors and the privileged generator key. It never receives target labels. Tests check its reconstruction across levels and seeds. Its privileged ceiling is excluded from the reference board.

## Exercise inventory

Default support has 24 examples per class, with current labels after prediction and no scoring. Query has 24 per class, with scoring and no label. Overrides follow. Numbers refer to one-based axis order from the CLI.

| Axis | Actual task | Limitation or control |
|---|---|---|
| 1 pattern | Discriminate a noisy signed triple | One coordinate can suffice |
| 2 online | Score and update on both halves | Report the first mistake and trajectory |
| 3 continual | Three successive one-hot contexts with a middle polarity switch. Each has 16 scored support and 16 scored test trials | Longer interference test below |
| 4 short memory | Recall a signed cue after L blank marker steps | A query vector alone is uninformative |
| 5 long memory | Recall after 16L independent jitter steps | The first level uses zero jitter |
| 6 retention | Recall after 8L labeled intervening examples | Intervening learning can conflict with storage |
| 7 few-shot | 8−L labeled examples per class | Binary concept, one per class at level seven |
| 8 generalization | Stable signed triple with opposite nuisance correlation at test | Compare against the stable-coordinate oracle |
| 9 rule discovery | Identify one of three sign coordinates selected per world | Simple feature selection, finite support does not guarantee unique identification |
| 10 reversal | Label meaning switches after support. Query feedback enabled | The change point is predictable in the public generator |
| 11 adaptability | An announced sensor swap reverses the sign code. Query feedback enabled | Task identity can aid adaptation |
| 12 temporal | Distinguish opposite pulse orders in eight ordered bins | Sorting the level-one observations removes the signal |
| 13 spatial | Horizontal versus vertical neighbors in a 3×3 field | Boundaries and row/column statistics are potential shortcuts |
| 14 logical | Product of two or three independent signs | The task isolates parity, not general deduction |
| 15 transfer | Translate a three-coordinate code to a different input location | Requires a translation prior |
| 16 sequence prediction | Last two signs determine the next symbol | Order-two local rule |
| 17 multisensory | Joint parity of two replicated sign channels | Synthetic binding, no real sensor acquisition |
| 18 noise | Invert 1+floor(L/3) channels in a sevenfold code at query | Majority vote solves it |
| 19 fault tolerance | Zero the damaged channels instead | Input damage only |
| 20 self-organization | Requires direct unlabeled representation and cluster evidence | Unsupported by generic classification |
| 21 structural adaptation | Requires audited connection births, deaths and retention | Unsupported by generic classification |
| 22 efficiency | Matched online workload with timing | Scores require audited costs |
| 23 scalability | Width 16, 64 and 256 matched zero-padded workload | Separate dense parity stress changes effective dimension |
| 24 biological fidelity | Sample-aligned independent voltage and event comparisons | Requires reviewed experimental reference data |

L is the level. Memory probes start with 32 labeled examples then 32 cue-delay-recall sequences. Only the identical recall vectors are scored. The calibration, cue and delay markers are observable. All reference classifiers currently lack a dedicated recurrent cue store. A zero normalized score in these probes is plausible even when ordinary classification succeeds.

Levels one through four use uniform bounded coordinate jitter of radii 0, .04, .08 and .12. Level five changes the gain every eight samples with a context marker and radius .12. Level six introduces extra nuisance coordinates with a sign shift plus a factor-of-two gain shift on query and radius .18. Level seven exposes signed inversion and halved amplitude separately, reserving their conjunction for query, with radius .15. Composition flags are visible. In few-shot support at level seven, two samples cannot show every component, so domain knowledge may be needed. Online streams can learn from earlier query feedback. The split excludes the combination from support. It does not imply every scored row is an unadapted zero-shot test. Difficulty is a design factor. Monotonic performance ordering has not been assumed.

## Evidence and related protocols

- [NeuroBench](https://arxiv.org/abs/2304.04640) separates algorithmic and system evaluation. We report measured latency separately from declared operation estimates.
- [Gama et al.](https://doi.org/10.1007/s10994-012-5320-9) motivate test-before-update evaluation. [GEM](https://arxiv.org/abs/1706.08840) motivates old-task evaluation after subsequent tasks. Our forgetting unit is a percentage-point drop.
- [Matching Networks](https://proceedings.neurips.cc/paper/2016/hash/90e1357833654983612fb05e3ec9148c-Abstract.html) motivate support/query separation. These binary probes are not comparable few-shot leaderboards.
- [The Speech Commands paper](https://arxiv.org/abs/1804.03209), [Spiking Heidelberg datasets](https://zenkelab.org/resources/spiking-heidelberg-datasets-shd/), [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) and [Allen Cell Types](https://alleninstitute.github.io/AllenSDK/cell_types.html) illustrate real modalities with distinct split, sampling and licensing requirements. See [the local loader boundary](MODEL_ADAPTER.md). No real data is bundled or scored on this board.
- [Gidon et al.](https://pubmed.ncbi.nlm.nih.gov/31896716/) motivate studying branching and local integration. The synthetic branch checker does not replicate their recordings.
- The bootstrap uses paired independent units. As emphasized in [Demšar](https://jmlr.org/papers/v7/demsar06a.html), the experimental unit matters. Five synthetic worlds do not capture researcher choice, domain shifts or independent human participants.

These are original public fixtures. No external benchmark result or institutional endorsement is claimed.
