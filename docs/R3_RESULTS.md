# How far can label counts go without any input?

[Design and exact expectation](FEEDBACK.md) · [Source at 72e6f863](https://github.com/mhrsdev/BioNeuron-Bench/commit/72e6f863) · [All paired counts](r3.json)

The input-blind strategy reached **58.45% raw accuracy online**. When the same runner supplied independent fair labels on the same observation and feedback schedule it reached **49.73%**. The sampling scheme alone predicts 58.05% and 50% respectively. This is a development diagnostic after inspecting the balanced results. The fair-label comparison was specified before it ran. No existing scores or releases change.

Each row contains 35 matched cells at width 16. Accuracy and balanced accuracy (BA) are percentages. Δ is original minus independent raw accuracy in percentage points. The descriptive 95% intervals resample five world indices after averaging levels. Each arm retains every scheduled event, including teaching before scored events. Only feedback delivered after a prediction can update the counts.

| Exercise | Original | Original BA | Independent | Independent BA | Δ pp (interval) |
|---|---:|---:|---:|---:|---:|
| online | 58.45 | 58.45 | 49.73 | 52.13 | +8.72 (+7.05, +10.89) |
| continual | 56.22 | 56.22 | 48.01 | 51.39 | +8.21 (+5.80, +10.63) |
| reversal | 56.96 | 56.96 | 50.36 | 52.30 | +6.61 (+5.24, +7.62) |
| adaptability | 57.86 | 57.86 | 48.75 | 51.44 | +9.11 (+5.77, +12.14) |
| efficiency | 57.50 | 57.50 | 50.60 | 52.95 | +6.90 (+5.74, +8.01) |
| scalability | 57.74 | 57.74 | 52.02 | 54.03 | +5.71 (+4.73, +6.79) |
| short_memory | 50.00 | 50.00 | 46.70 | 50.00 | +3.30 (+0.80, +6.25) |
| sequence_prediction | 50.00 | 50.00 | 48.15 | 50.00 | +1.85 (−0.30, +3.99) |

With independent labels, reweighting the observed recalls can give BA above 50% in the absence of predictive information. The two lower rows make a constant prediction throughout each scored block. Their BA is exactly 50% in both arms. The short-memory raw interval misses zero even though the blind predictor has the same expected raw accuracy under both generators. This illustrates why these small bootstrap intervals cannot establish discovery across eight contrasts.

The exercise changes labels while holding all inputs fixed, deliberately breaking input–label relations. It isolates the count strategy. It cannot estimate how much any reference adapter relies on label counts. Future protocols should include a feedback-only control alongside the input-aware models and independently sampled labels where prediction must be online. The present efficiency and scalability rows only test predictions on the base stream. They say nothing about relative cost.

## Reproduction

Use an empty output location with CPython 3.12 and NumPy 2.2.6. The stored JSON has SHA-256 `63e1467e39fd36a99dd3ea5cf2782ba858a58b488ea39d8b23bb2d2f257ea236`. Compare confusion matrices and event counts before inspecting summaries.

```sh
python -B -m unittest discover -s tests -p "test_feedback.py"
python -B -m bioneuron_bench.blind --out r3-local.json
```

The tests enumerate every balanced label order through five examples per class. A separate replay using the index of the smallest count (tie to zero) verified all 560 confusion matrices and their scored and feedback denominators.
