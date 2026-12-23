# HR1 · Horizon, occupancy and interference

Development-only engineering control for the horizon setting in [D1](BNS13_PROTOCOL.md). No submitted system, sealed data, independent judge, eligibility, ranking or accepted metric. This study asks whether a longer wait or the extra distinct writes during that wait displace an address. All tables are explicit auxiliary storage. The lag control has a privileged clock.

## Registered schedule

Use Python 3.12, one CPU thread. Level L pairs baseline H = 100 with H = 100 × 2^ceil(L/2) for L = 1…12. Five public world indices 0…4 per level. The two levels at each load are independent draws, not harder causal structures. Seed 817000 + 100 × world + level defines each matched cell. Separate pseudorandom streams generate keys, values, layout and arm order. The H setting counts complete events strictly between a write and its read. Report actual event and scored decision rates, not a single delay called throughput.

Each arm starts empty, has no reset, and receives exactly H + 2,000 events, one by one. Even ticks 2i write two address/value pairs in fresh random order. One key is the target and the other a distractor, with independent uniform values 0…3. Odd ticks query a single address. The first H/2 odd ticks query never-written keys with no scoring. Tick 2i + H + 1 queries the target of tick 2i, for i = 0…999. Writes continue while recalls are scored. The response is scored before processing the next event. No feedback, target index, future command, timer or correctness reaches a model. The input of a query contains only its address. No resulting target sequence is given to the predictors.

The evaluator assigns keys without replacement by sampling 12,600 unique 30-bit addresses per cell and indexing three disjoint spans of 4,200. This fixed evaluator-side pool is never adapter state. Generate values on the fly and maintain an evaluator-only pending queue bounded by H/2 + 1. Do not materialize command histories. Use identical first 1,000 target keys, values and layout across every arm of a cell, with two interference conditions:

* **Unique** uses distinct distractor keys every time.
* **Overwrite** rewrites the same distractor key with new values. Its repetition can expose role. Interpret this arm as a workload control, never as role-blind evidence.

The causal mechanism is eviction under distinct writes. A separate idle control for each cell and lag inserts one pair, reads unrelated keys H times without writing, then checks the target remains in the capped table. This is an invariant check only. It does not add scored decisions.

## Procedures and decision checks

* **Bounded** keeps the 128 most recently written distinct keys. **Sized** uses the same ordered dictionary with limit H + 2. Lookup does not refresh order. Missing values default to 0. Both must return exact address hits whenever retained, independently of accidental correct defaults.
* **Lag first** keeps a ring with the first slot's value from each pair for H/2 + 1 writes. It ignores addresses. Under random slot assignment its expected accuracy is 1/2 + 1/2 × 1/4. This is a timing shortcut, not proof of association.
* **Latest** returns the most recent first slot. **Counter** cycles values by query count, including warm reads. Neither can access the target by time alone. Chance is 1/4. For analysis, split accuracy by the original target slot, and retain target histograms, confusion, lookup hit counts where applicable, stream digests and matched response digests.
* Randomize execution order within each cell. With distinct writes the older slot has H + 1 newer keys before lookup and the newer slot H. With overwrites there are H/2 new target keys and one recent competing key. Therefore sized must hit every probe. Bounded must hit all at H=100, only overwrite at H=200 and neither at H≥400. Reject any disagreement, schedule misalignment, mismatched target digest or idle failure. Retain errors, no tuning or substitutions.

## Measurements

For each arm report elapsed stream time including command generation, instrumentation, hashing and judging, CPU time, and the sum of individually timed adapter calls with their clock overhead. Measure the latter with perf_counter_ns, no overhead subtraction. Include queries during fill and all writes, report total scored decisions and processed events per elapsed second, adapter events per second, logical writes and reads, replacements and evictions, and observed resident counts. Report peak ordered-dictionary shallow bytes after events including its internal links and capacity plus 28 bytes for each live 30-bit key and 28 for each value on 64-bit CPython with 28-byte small integers. This convention conservatively charges cached integers repeatedly. Include the corresponding shallow bytearray for the ring and fixed object/slot fields for all controls. Report harness process high water separately if available. Exclude interpreter, temporaries, transient allocator peaks, evaluator, shared code and untracked infrastructure from adapter bytes. No joule or GPU measurements. No claim of process isolation.

Keep all raw aggregate cells. Give per-level means and paired contrasts for scaled minus base accuracy, unique minus overwrite accuracy at scaled load, scaled/base event rates, decision rates and memory ratios. Use each world once and exhaustive size-five world resampling with replacement (sorted indices 78 and 3046 of 3,125) for descriptive intervals. No independent-item inference, cost correction or score. Tests use off-panel inputs before the one registered run with a 120-second timeout. Include implementation and evidence locks separately and leave official coverage empty.

## Evidence and interpretation

[Registration](https://github.com/mhrsdev/BioNeuron-Bench/blob/3ec56fa2cd8a423018f2e917b2c181742f01cf9d/docs/HORIZON_STREAM.md) · [source](https://github.com/mhrsdev/BioNeuron-Bench/blob/90882f6200c1d87de2c58526d0a4c1f9443b8d46/bioneuron_bench/horizon_stream.py) · [world records and contrasts](extreme-demo/horizon.json) · [scope matrix](RELEASE_SCOPE.md)

**The capped table lost values under competing writes. All 120 idle guards retained their value.** At level 1 with H = 200 the capped table hit every address when one distractor was rewritten and none with fresh distractors. Mean accuracy fell from 100% to 24.82%, a paired change of −75.18 percentage points (descriptive interval −75.84 to −74.52). At H ≥ 400 neither condition retained any target in the capped table. The timing shortcut remained useful despite lacking addresses. It inherited the exact schedule.

The panel processed 3,720,000 command events, including warm reads, across 1,200 uninterrupted streams. Each write event contains two logical writes. The following descriptive totals include matched repeats of the same targets and baseline loads. They count work, not independent evidence. Only the two stores perform address lookup.

| Control | Correct of 240,000 | True key hits | Interpretation |
|---|---:|---:|---|
| Sized | 240,000 | 240,000 | Provisioned to retain the complete live interval |
| Bounded | 157,900 | 130,000 | 27,900 correct defaults despite missing keys |
| Lag first | 150,364 | N/A | About 62.65% without key lookup |
| Latest | 60,086 | N/A | About 25.04% |
| Counter | 59,588 | N/A | About 24.83% |

### Local cost example

At level 12, unique writes, the table compares H = 6,400 with its matched H = 100 baseline. Means are of paired scaled/base ratios on the five worlds. Parentheses give the preregistered descriptive interval for the decision-rate ratio.

| Control | Charged peak bytes, base → scaled | Adapter events/s ratio | Entire stream events/s ratio | Scored decisions/s ratio |
|---|---:|---:|---:|---:|
| Sized | 22,588 → 989,652 | 1.313 | 2.041 | 0.510 (0.435–0.648) |
| Bounded | 24,876 → 24,876 | 1.007 | 1.713 | 0.428 (0.411–0.444) |
| Lag first | 220 → 3,370 | 0.900 | 1.730 | 0.432 (0.414–0.459) |

The number of processed events rises fourfold (2,100 to 8,400), while exactly 1,000 queries are scored either way. Fixed setup, including sampling the same size address pool, is amortized over more events. Higher event rates can coexist with lower scored throughput. The fixed-capacity store lost all actual hits here. Comparing speeds without retention would reward a failed lookup.

Each event timer includes call dispatch and timer overhead. The state proxy charges the shallow slotted object and 28 bytes per integer field, plus the container costs described above. For example, the ordered dictionary has three such fields and a separately charged container. A ring has two integer fields plus its bytearray. Its resident count describes filled first-slot values. Only table rows report replacement and eviction counts. Python build, allocator behaviour, scheduling, warmup and instrumentation affect estimates. These bytes cannot substitute for audited physical memory. The single local Windows harness ran in 12.160 s wall, 12.125 s CPU, with process peak working set 42,795,008 bytes. Per-stream process CPU times (the `cpu_ns` field) advanced in 15,625,000 ns ticks on this host. Of 1,200 streams, 522 recorded zero ticks, 672 one tick and six two ticks. Zero means that no clock tick was observed, not that computation was free. The rate comparisons use elapsed wall clocks. No GPU or energy measurement was made.

### Reproduce

Run on 64-bit CPython 3.12 with package dependencies and one thread in the matching checkout. Select a new output path.

```sh
python -B -m unittest discover -s tests -p test_horizon_stream.py
python -B -m bioneuron_bench.horizon_stream replay-hr1.json
```

The archived output SHA-256 is `27fb1055feaf618851113bf5a4e8e0998462797e3f754d6eb14f0b1a077adf07`. Level and cell digests bind observed timing, so a fresh run will differ. Compare the deterministic fields by level, world, horizon, regime and arm, particularly inputs, targets, predictions, slot counts, confusion, hits and evictions. Prediction hashes include unscored reads. Timing and memory comparisons require new local measurements. The public seeds, known lag, binary slot choice and auxiliary tables are deliberate controls. The study cannot establish capacity on arbitrary streams, learned memory, or an official scalability result.
