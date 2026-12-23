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
