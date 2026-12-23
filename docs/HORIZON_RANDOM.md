# HR2 · Can a clock solve the memory test?

Development protocol. [HR1](HORIZON_STREAM.md) showed that a clock and the first slot alone can recover roughly 62.5% of four-way answers on a fixed-delay two-value schedule. HR2 changes the question to independent probe selection at fixed occupancy. Neither benchmark is a judge receipt. No official eligibility, model import from user text, external evidence or score.

## Prespecified exposure

For each K = 64, 128, 256, 512 and five worlds 0…4, CPython 3.12 Random uses seed 824000 + 1000 × world + K. Each continuous stream has eight packets, no resets, no prior label feedback. Each packet writes K distinct, fresh 30-bit addresses, each with an independent fair payload in 0…3, then reads 250 times with replacement. Across packets no **written** address is reused. During each read block the live set stays fixed. The evaluator secretly scores a random 125 of 250 slots per block. Remaining reads are indistinguishable, drawn by the same rule, and never provide labels. Never expose request number, score mask, position, age, payload or seed to read(). An adapter knows K and can track its own calls. Initial addresses, values and score slots match across schedules. Setup uses separate RNG streams for keys, payloads, score slots, probe indices and control execution order. Disclose the resulting program and seeds. Do not claim secrecy against code that recognizes a public generator.

* **Ordered calibration.** Slot j from zero requests position j modulo K. This deliberately predictable foil can probe a nonuniform subset of positions. It is not a matched prevalence estimator.
* **Random test.** Select a position uniformly and independently for each slot, with replacement. Thus conditional on the clock a given insertion position has probability 1/K. Given slot j and position i, exactly K − 1 − i + j intervening commands separate write and query. Ages consequently cannot be independent of both positions. Log all scored slot and position histograms, age histogram, minimum and maximum, and the joint exposure digest. Include write and read counts and digests of every public command and scored outcome. Same exposure across procedures within each cell and schedule.

## Learners and evidence gate

Use one new instance per schedule, world, K and arm. Public trusted factory interface: factory(K), write(key,value), read(key) returning a prediction and optional source, bytes() reporting charged persistent bytes. An associative learner updates a four-by-30 matrix of signed 8-bit counters only on writes, one row per class. Add each key bit as ±1 to the observed class's row, saturating at ±7. Predict the largest row dot product with the signed key, lowest tie. There is no address table or packet reset. Each write touches 30 counters and each read uses 120 signed terms. Negative control presents the identical learner with only zero-valued query **keys**, preserving the training stream and arithmetic. No numerical tuning. These are transparent design choices, not estimates of neural fidelity.

* Exact insertion-ordered store of K entries and capped store of min(128,K). Lookup does not refresh. On miss return zero. Each write has a global zero-based insertion index. Require exact stores to return this source on a hit and no source on a miss. Check source, value and retention against the evaluator's independent eviction rule. Default guesses are correct only when label zero. On random probes expected capped hit fraction p = min(128,K)/K and expected accuracy p + (1−p)/4. Also replay exact K lookup with all incoming read keys replaced by the out-of-pool key zero. The evaluator cannot infer actual internals in untrusted code.
* Clock comparator stores only K payload bytes and returns the insertion at j modulo K. Frequency comparator tracks only the current packet histogram and returns the lowest maximal class. These controls ignore addresses. For random probes even optimal address-blind prediction is limited **in expectation** by the largest realized class frequency, which exceeds 25% for many finite packets. Store that expected ceiling and compare observed rates. Also cycle an address-free counter by global read number modulo four.
* The above eight procedures share one call path. Non-tables must omit source and have unavailable hit metrics, never fabricated misses or hits. Generic external models make no source claims. Reject Boolean, fractional, out-of-range, missing and stale or wrong-source reports, malformed outputs and nonpositive state sizes. Abort if exposure digests differ within a condition, ordered clock fails, exact table fails, ablated exact lookup hits, or actual capped key hits differ from independently predicted membership. Preserve failures.

## Analysis and costs

Publish 1,000 scored decisions per arm and cell, per-arm confusion, slot and age exposure, lookup hits, misses and correct defaults, prediction hashes, adapter calls, instrumented call time and state bytes. Report shallow slotted object and all owned container storage plus charged live integer fields and tuple contents (28 bytes per small integer even if cached). The learner uses one packed 120-byte counter array plus object overhead. Record whole-run wall, CPU and peak working set when available. Timers include dispatch and clock cost. No subtraction, energy meter, GPU, isolation or speed ranking.

Primary contrasts are random minus ordered accuracy, random learner minus zero-key learner and random clock minus frequency. Also compare random capped versus exact, and random exact versus ablated exact. Mean paired differences and marginal accuracies by K use all five worlds with exhaustive 3,125 world resamples, sorted indices 78 and 3046 for descriptive limits. Windows CPU-only single thread, randomized execution order, one supervised acquisition under 120 seconds after source freeze. Synthetic off-panel tests, including adversarial receipts, precede the panel. Deposit a separate receipt and refresh only related evidence in the scope ledger, retaining HR1 as the registered horizon proxy.

## Results

[Protocol](https://github.com/mhrsdev/BioNeuron-Bench/blob/6642c4a8714f3c5b0b4259cab6bd4de22129791c/docs/HORIZON_RANDOM.md) · [measurement source](https://github.com/mhrsdev/BioNeuron-Bench/blob/2eb73340f586a233c65ca8cec4d2cba7da4dfbf4/bioneuron_bench/horizon_random.py) · [full receipt](extreme-demo/horizon-random.json) · [scope](RELEASE_SCOPE.md)

**The clock comparator answered 20,000 of 20,000 predictable reads correctly and 5,077 of 20,000 randomized reads correctly (25.39%).** Each randomized column below contains 5,000 scored decisions per load. The exact table answered every random probe correctly, with a verified source. Blocking its read address produced zero hits and 4,920 correct defaults over 20,000 random probes.

| K | Clock | Counter | Most frequent | Expected blind optimum | Learner | Masked learner | Learner gain in percentage points, descriptive interval |
|---:|---:|---:|---:|---:|---:|---:|---|
| 64 | 26.22% | 24.68% | 31.02% | 31.52% | 53.68% | 24.54% | +29.14 [27.36, 30.92] |
| 128 | 24.02% | 24.90% | 28.68% | 28.75% | 48.72% | 23.72% | +25.00 [23.30, 26.48] |
| 256 | 25.54% | 25.44% | 28.42% | 27.89% | 41.70% | 25.54% | +16.16 [13.12, 19.86] |
| 512 | 25.76% | 25.64% | 28.16% | 27.67% | 35.82% | 24.50% | +11.32 [9.00, 13.32] |

In a fixed packet, the best guess without the address is the payload with the largest count. Its expected success is that count divided by K. Realized draws can exceed the expectation. Repeated probes and a shared packet make an independent-item confidence interval inappropriate. The learner benefited from matching query keys under this protocol. Zeroing the keys changes their distribution, so the contrast alone cannot establish what a different learner would store. All non-table hit fields remain null.

### The cost of keeping an address

| K | Capped hits | Correct defaults | Total correct | Exact table charged bytes | Capped table charged bytes |
|---:|---:|---:|---:|---:|---:|
| 64 | 5,000 | 0 | 5,000 | 17,920 | 17,920 |
| 128 | 5,000 | 0 | 5,000 | 35,592 | 35,592 |
| 256 | 2,476 | 650 | 3,126 | 70,912 | 35,592 |
| 512 | 1,267 | 925 | 2,192 | 141,576 | 35,592 |

The counter learner charged 240 bytes at each K including a 120-byte array payload. At K = 512 the five randomized streams involved 20,480 writes and 10,000 reads, including unscored reads. The sum of instrumented adapter times was 295.10 ms for the Python learner, 283.14 ms for its masked twin, 9.15 ms for exact lookup and 8.91 ms for capped lookup. This compares one interpreter and its built-in containers, with individual calls timed and the evaluator excluded. It does not measure hardware-level computation or energy. The JSON contains individual call-time totals, state proxies, paired contrasts and exposure histograms. The random read design rules out deterministic address inference by a simple clock. It still permits frequency guessing and repeated reads, uses a disclosed finite workload and does not certify retention at arbitrary lags.

### Receipt and terminal failure

The single registered launch wrote and closed the complete JSON, SHA-256 `9b7920d9b46c66e589f063f05a79784cfbae503561489898574660eb0d5b387c`. The subsequent terminal summary failed with a missing `json` import. **Whole-run wall time, total CPU time and process high water are unavailable.** The retained 320 procedure records already include adapter times. There was no replacement run. The current CLI adds the missing import, with a stubbed terminal regression test. The scope lock binds this corrected package and the original receipt, whose source revision is linked above.

## Use the trusted adapter

Install the matching checkout and call the API directly in a reviewed Python process. A participant supplies a callable, never an import path, shell string or serialized code. This illustrative no-memory example claims no lookup hit. The evaluator runs `factory(K)` once per stream. It passes positive keys on normal reads and zero only in the ablation.

```python
from sys import getsizeof
from bioneuron_bench.horizon_random import evaluate

class Constant:
    __slots__ = ()
    def __init__(self, capacity):
        pass
    def write(self, key, value):
        pass
    def read(self, key):
        return 0, None
    def bytes(self):
        return getsizeof(self)

exposure, record = evaluate(Constant, 128, 99, "random")
assert record["hits"] is None
```

Use `capacity=N` only for exact latest-N-key retention. A hit must return `(payload, insertion_index)`. The first write has index zero. A miss must return `(0, None)`. The gate checks every response before aggregation, including unscored probes. The generic route requires `(prediction, None)`. Mutable adapter code, process inspection, undeclared storage or false byte declarations remain outside this trusted-process check. A validated source is evidence that a claim matches the evaluator's memory policy. It cannot reveal how a black box arrived at that claim.

To regenerate from a matching checkout with package dependencies, use a fresh output name. Timing naturally varies. Compare exposure fields and outputs separately.

```sh
python -B -m unittest discover -s tests -p test_horizon_random.py
python -B -m bioneuron_bench.horizon_random replay-hr2.json
```
