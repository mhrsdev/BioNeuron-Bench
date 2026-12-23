# TS1 • Causal streams for order, prediction and two modalities

Development only. These synthetic checks distinguish dependence on time or both modalities from a static vector proxy. No claims about perception or learned skill.

## Premeasurement design

Use NumPy default_rng([31021, axis index 0–2, level 1–7, seed index 0–19]). Lags L = 2, 3, 5, 8, 13, 21, 34. Expose one observation at a time through a step callback. No labels, seeds, IDs, phase or future buffer reach the callback. One fresh state per order or integration episode, persistent state across predictions within each sequence. Constructive positive controls know the alphabet and task rule. No fitting. Report raw hits and signed 2×accuracy−1 against nominal 50% chance with descriptive public 95% bootstrap intervals over 20 seed indices per level.

1. Order. In each of 16 blocks use three distinct symbols in all six orders, randomized episode order. Insert L irrelevant zeros between successive symbols, with shared random 0–3 tick prefix and suffix per block. Predict odd inversion parity after the final tick. Every single-time marginal and unordered histogram must match across labels. Compare an online permutation-parity accumulator, most recent nonempty symbol parity, and constant zero.
2. Next event. Start four binary streams from L iid bits each. Predict each of the next 32 events before emitting it. The next bit equals XOR of the oldest and newest of the previous L bits. Only after prediction is fixed may the next event enter state. Compare a rolling predictor knowing L to copying the latest observation, constant zero and the same calculation with one less lag. Record degenerate all-zero prefixes and repeated states without filtering. Masking the oldest bit to zero gives the latest-only prediction. No teacher metadata.
3. Asynchronous integration. Per seed and level draw 16 independent quartets. Each has two distinct onset ticks L ticks apart, random modality order and shared leading/trailing slack 0–3 ticks. Cross both signs of a fixed eight-sample alternating waveform with both diagonals on a 2×2 intensity sensor. Add independent bounded background noise in [−.1,.1] shared across each quartet, on unit signals. Label one for differing bits. Both unimodal observation histories must be identical multisets across labels. Compare a thresholded matched-filter sign and diagonal detector retaining both bits against each single modality and a same-frame interaction control with no cross-time memory. These short synthetic blocks are a separate parity test from the [alignment exercise](AV1.md). They are not speech.

Validate all positive controls against separately generated labels. Retain failures and report shortcut performance. The order and cross-channel schedules have exact class quotas without query feedback and isolated invocations. The sequence has no quota and may have empirical label imbalance. Use prespecified controls, no official points. Publish aggregate evidence, timing and input/step counts.

## Observed results

[Source a02b0d9](../bioneuron_bench/causal_streams.py) after preregistration 24bafa1. Run `python -m bioneuron_bench.causal_streams --out ts1.json` from the development tree. [Per-seed records](causal-streams.json) include 581,252 observed ticks, 40,320 decisions and level-specific intervals. The panel took 1.06 s including summaries on one CPU process. No score is official.

The order and asynchronous integration positive controls solved all 13,440 and 8,960 decisions respectively. Every negative control on those tasks had exactly 50% at every level. This is a check of the pairing design. It does not imply a generic model learns either rule. In particular, separated sensor events with a known onset detector require only a few bits of memory.

The lag-aware sequence control solved all 17,920 predictions. All rates below are percentages. The final two columns count events, with 80 streams and 2,560 predictions per lag.

| Lag | Copy last | One step short | Constant 0 | Zero starts | Repeated states |
|---:|---:|---:|---:|---:|---:|
| 2 | 47.27 | 47.50 | 47.50 | 17 | 2354 |
| 3 | 49.88 | 50.20 | 50.12 | 10 | 2060 |
| 5 | 50.04 | 49.80 | 49.96 | 2 | 1260 |
| 8 | 49.69 | 50.31 | 49.14 | 0 | 29 |
| 13 | 49.65 | 49.65 | 50.43 | 0 | 0 |
| 21 | 51.84 | 52.23 | 50.82 | 0 | 0 |
| 34 | 49.92 | 49.73 | 50.04 | 0 | 0 |

Short cycles substantially limit novelty at small lags. Conclusions concern state continuity and bounded rule execution. No independent estimate of learned next-event performance follows from these positive controls.
