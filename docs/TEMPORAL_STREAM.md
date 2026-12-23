# TS2 · Delayed order and true next-symbol prediction

Development registration. [TS1](../bioneuron_bench/causal_streams.py) covers binary order and short recurrent streams at seven lags with repeated initializations. TS2 supplies a four-class online adapter, paired continuous streams and an explicit shortcut ceiling. Only temporal is a [D1](BNS13_PROTOCOL.md) endpoint. Sequence prediction is supplementary. No score, ranking, unseen challenge or official status.

## Exposure

* Levels 1–12 use disclosed lags d = 2, 3, 4, 6, 9, 13, 20, 30, 45, 68, 102, 153 steps, hence d−1 intervening observations. Each public replicate index 0–4 uses CPython 3.12 Random(943000 + 100 × world + level). Draw d + 1 independent uniform symbols x[0]…x[d] in 0…3. For t = d…d+999, draw a fresh uniform input u[t] in 0…3 independent of all prior draws. The temporal response is y[t] = (x[t] − x[t−d]) mod 4. The actual next symbol is x[t+1] = (y[t] + u[t]) mod 4.
* Both tracks use the same symbol trajectory. Each fresh instance receives track and lag, then one current immutable symbol per call. Temporal sees no u. Sequence receives the current u on each scored call. Never supply teacher, generator, future chunk, seed or target. Score before delivering the next symbol. Deliver final x[d+1000] as an unscored call. Each stream has d warm calls, 1,000 scored calls and one final call. All calls require an integer decision. No reset within a stream or state transfer between streams.
* The innovation is a disclosed exogenous input. This is not a forecast from symbols alone. Conditional on previous symbols before seeing u, the next symbol is uniform. The temporal targets are jointly uniform because given the prefix, y[t] uniquely determines x[t]. No finite quotas. Sequence labels are revealed naturally at the following call. A solver remembering the correct lag can predict the next symbol before emission.

## Controls and evidence

Use identical exposures. Controls are (1) a d-symbol ring computing the known difference, (2) reversed endpoints, (3) sorted endpoints using larger minus smaller, (4) a ring one step short, (5) current symbol as difference, (6) zero difference, (7) clock modulo four independent of content, and (8) a streaming estimate. Add the visible innovation to the first six for sequence. The estimate predicts the missing symbol on temporal by the running mode of prior symbols. On sequence it learns the modal next symbol for each (current, innovation) pair from the next observation, choosing lowest ties.

Exhaust all 16 endpoint pairs × 4 innovations. Reversal changes the response exactly for odd differences. Given only the unordered endpoint pair and innovation, even differences are identified and odd differences leave two equiprobable outcomes. Thus the best expected accuracy under this restriction is 75%. Sorting attains it. This bound does not apply to additional history or positions. Current-only and wrong-lag procedures have expected 25% success. Reject invalid responses, mismatched exposures, unsupported reference arms, solver errors or a reversal match count different from the number of even differences. Unsupported external capabilities stay unavailable.

Run once on one CPU thread with a 120-second timeout after source freeze. Exercise a trusted factory on off-panel fixtures. Report counts, confusion, symbol and observation digests, predictions including unscored, parity, state bytes at initialization, peak and final (self-report, object plus owned containers and charged integers). Record total time and peak working set separately if available. Energy unmeasured. Give per-level accuracy, signed (4 × accuracy − 1)/3 and paired accuracy gap from the solver. Use equal-world means with all 3,125 size-five resamples with replacement, descriptive limits at sorted indices 78 and 3046. No independent-event inference or autonomous forecasting claim. Update scope for temporal only and preserve prior receipts.

## What the sequence test measures

The conditioning prefix for the uniformity statement is x[0] through x[d−1]. The first scored x[d] remains random. Given that prefix, the map from the next 1,000 symbols to 1,000 temporal differences is triangular and invertible. Conditional on the past **including** x[t−d], the target is computable once the current symbol arrives. No claim is made that it is unpredictable given this history.

Sequence prediction is driven. At time t the model knows u[t] and x[t]. It must respond before x[t+1] appears. For any fixed history, adding a fresh uniform input modulo four makes the next symbol uniform to an observer who never sees that input. A correct response thus depends on having enough history and access to the current input. The two panels share a stream and are deliberately related. The six algebraic procedures have the same correctness on both panels because adding the innovation to both sides preserves equality. They supply one paired test, not independent evidence of two abilities.

## Results

[Registration](https://github.com/mhrsdev/BioNeuron-Bench/blob/74f69b70e93dbc8b94f04f8664c9103943bab9e9/docs/TEMPORAL_STREAM.md) · [source](https://github.com/mhrsdev/BioNeuron-Bench/blob/9d00439b5abed0643fad389a65b5030e355c49b3/bioneuron_bench/streaming_time.py) · [complete evidence](extreme-demo/temporal-stream.json) · [scope](RELEASE_SCOPE.md)

Each procedure received 62,335 calls per panel including warm and terminal events. Overall there were 997,360 calls and 960,000 scored responses. The table gives correct counts, each out of 60,000.

| Procedure | Temporal | Driven sequence |
|---|---:|---:|
| Exact ring | 60,000 | 60,000 |
| Reverse | 29,926 | 29,926 |
| Sorted endpoints | 44,892 | 44,892 |
| One step short | 15,084 | 15,084 |
| Current | 14,866 | 14,866 |
| Zero difference | 14,918 | 14,918 |
| Clock | 14,806 | 15,012 |
| Running estimate | 16,757 | 14,939 |

**Ignoring order still yielded 74.82%.** Exhaustive enumeration gives 48/64 optimal answers under the unordered restriction versus 32/64 for reversal. At level 12, sorting achieved 74.74% with a descriptive interval of 73.88–75.46%. A high result on its own is weak evidence of order sensitivity. This sorted procedure still retains the exact lag to extract the pair. It is not memory-free.

The temporal running-mode estimate reached 27.93%. It sees a histogram that includes the missing prior symbol. Even when the generating distribution is uniform, a randomly sampled stream has realized imbalances that this procedure can exploit. Innovation-conditioned transition counts reached 24.90% on driven sequences. The correct ring is supplied with both the lag and the difference rule. Its perfect result is a solvability check, not a learning result.

The local ring reported 171–322 bytes as lag increased. Its charge includes the slotted object, bytearray and two integer fields charged at 28 bytes each. The running estimator follows the same convention with its owned unsigned integer array. These are shallow persistent state estimates. The single Windows harness used 2.769 s elapsed, 2.750 s CPU and a 39,051,264-byte process peak working set. These measurements include generation and checks and cannot certify participant efficiency.

## Trusted adapter

From an installed checkout, a reviewed local program can call the evaluator directly. No code is imported by filename. This one-symbol control ignores the lag and passes through the current symbol.

```python
from sys import getsizeof
from bioneuron_bench.streaming_time import evaluate

class Last:
    __slots__ = ()
    def __init__(self, track, lag):
        pass
    def step(self, symbol, innovation):
        return symbol
    def bytes(self):
        return getsizeof(self)

print(evaluate(Last, "sequence", level=3, world=51))
```

Use `evaluate(factory, track, level, world)` with `track` either `"temporal"` or `"sequence"`. For a complete comparison use all levels 1–12 and worlds 0–4. The output of `step` must be a Python integer 0–3. The innovation is None except for scored sequence calls. The constructor may raise `bioneuron_bench.api.Unsupported` to decline a track. This yields an unavailable row with null counts. Midstream errors are not exclusions. Report a positive integer persistent byte estimate. The harness checks callback order and response format, not program isolation or the truth of declarations.

```sh
python -B -m unittest discover -s tests -p test_streaming_time.py
python -B -m bioneuron_bench.streaming_time replay-ts2.json
```

The output path must be fresh. The archived JSON SHA-256 is `d52b67bab3b601ac3925f3b4ef164a6012bc9f8d734fddbfd2c880bc33c7f4ca`. Object sizes can differ by interpreter. Compare the deterministic symbol, input, prediction and target hashes separately. Each symbol and prediction occupies one byte per call, input pairs append one byte for innovation (4 for None), and target bytes cover scored decisions only.
