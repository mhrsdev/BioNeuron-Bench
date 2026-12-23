# CX1 | Explicit storage under task interference

[Protocol](EXTREME_CX1.md) · [Source 99d0865](https://github.com/mhrsdev/BioNeuron-Bench/commit/99d0865da3bcfa9faecd4fd609742deff4be4a46) · [180 rows, paired worlds, learning curves and intervals](extreme-demo/cx1.json)

Each mapping has eight symbols and a distinct context key. All controls start at 12.5% first-exposure accuracy. The blind and no-feedback controls remain at 12.5%. With immediate teaching the 128-slot cache and full dictionary both reach 100% on immediate recall. Under re-exposure at the end, key collisions increasingly displace older tasks from the bounded store. The dictionary remains perfect. These are explicit storage controls. This setup cannot diagnose biological or neural forgetting mechanisms.

| Tasks | Cache final, full % | Initially correct items lost % | Perfect tasks lost % | Partial teaching, immediate → final % |
|---:|---:|---:|---:|---:|
|10|98.25|1.75|2.00|59.00 → 58.25|
|100|72.00|28.00|32.00|56.75 → 42.43|
|1,000|23.70|76.30|87.20|56.13 → 18.16|
|10,000|13.62|86.38|98.72|56.20 → 13.06|

The full dictionary with partial teaching preserves the immediate result. A missing symbol defaults to zero, yielding occasional correct answers without retrieval. A perfectly retained chance response has retention ratio 1. Report absolute accuracy alongside forgetting. An absence of perfect tasks makes perfect-task forgetting undefined. Summaries retain null when any world lacks that denominator.

At 10,000 tasks with immediate teaching, median times for the cache and dictionary were 158.54 and 165.83 ms per 240,000 decisions. Of those, prediction accounted for 59.00 and 66.88 ms, teaching 26.02 and 24.96 ms. The residual includes event iteration, timing calls and recordkeeping. These descriptive CPU times exclude generation. Shared host conditions and interpreter overhead preclude a speed claim.


Payloads at 10,000 tasks were 1,536 and 120,000 bytes (four bytes per tag plus eight symbol bytes). This excludes Python dictionaries and process memory. End-of-row median resident process memory was 50.32 and 50.68 MB, respectively. These totals include shared runtime and generator arrays. GPU and metered energy were unavailable.

Run `python -B -m bioneuron_bench.extreme_continual --out results.json`. An independent count reconstruction from the latest written task per slot reproduced every prediction hash across 11,998,800 decisions. Arrays for each digest are uint8, in first/immediate/final order, then task arrival index, then symbol. Use the matching schedule digest to check actual presentation order. These open development streams confer no official score.
