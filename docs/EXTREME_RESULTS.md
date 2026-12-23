# X1a | Timing and feedback controls

[Protocol](EXTREME.md) · [Feedback addendum](EXTREME_BNS_UPDATE.md) · [Code aa70562](https://github.com/mhrsdev/BioNeuron-Bench/commit/aa705624d7e180bb73f51eaae360c523ba6ce580)

The structured control uses a 256-byte auxiliary array, exact operation semantics, redundant-value majority and a single hidden-offset estimate from the last released example. It is a constructive ceiling for the deterministic exercises. It receives no generator or codebook seed. The blind control chooses the least represented class among released labels. It has no access to the input values.

| Control / teaching | Composition | Memory only | Adaptation | Grand direct | Grand recall | Grand 50/50 |
|---|---:|---:|---:|---:|---:|---:|
| Structured [none](extreme-demo/none/REPORT.md) |100.00|100.00|25.42|21.25|21.67|21.46|
| Structured [partial](extreme-demo/core/REPORT.md) |100.00|100.00|85.02|85.00|100.00|92.50|
| Structured [full](extreme-demo/full/REPORT.md) |100.00|100.00|86.41|86.70|100.00|93.35|

Percent accuracy, equal level weights, five paired worlds. Blind partial obtained 25.45%, 22.33%, 25.89% and 24.63% on the first three and combined Grand respectively. Uniform chance is 25%. All 6,360 scored Grand observations had matching input digests, labels and ticks across feedback arms. Differences are causal responses to label availability within these deterministic controls.

### Why Grand recall drops without feedback

Pure memory uses no hidden offset. Grand requires recalling a value, composing its program and applying the current hidden contextual offset. All ten recalls in one stage share that offset. With no labels the structured adapter keeps its estimate at zero. Across 60 stage-world blocks the true offsets 0, 1, 2 and 3 appeared 13, 20, 15 and 12 times. The adapter was right on 130/130 recalls for offset zero and 0/470 for other offsets. Thus (21.25 + 21.67)/2 ≈ 21.46%. The failure is contextual and cannot be attributed to lost memory.


### Replay

Run `python -B -m bioneuron_bench.extreme --feedback partial --out core-local`. Repeat with full and none in distinct output directories. Each adapter consumes 1,251,900 events per arm. Compared observations within a world are dependent. Use the five whole-world intervals in each report. Timings cover the trusted CPU loop including logging. Costs declared by an adapter are cumulative within a lifetime. Missing GPU, energy and independently certified counters stay unavailable. No BNS can be obtained from these four tests.

Each archived directory includes report.json, summary.csv, REPORT.md and index.html. Decompress events.jsonl.gz without changing line endings before checking the events.jsonl digest in report.json. For each cell, hash all rows in chronological order, including writes. Append the little-endian int16 input bytes and then two bytes, label plus one (zero for writes) and delay plus one (zero if unreleased). Prediction digest covers one byte per event including unscored writes. The event log itself includes only scored trials. Pair via world, track, level and tick. The timing values and therefore file checksums can differ on replay.
