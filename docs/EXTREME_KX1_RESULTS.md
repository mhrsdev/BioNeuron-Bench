# KX1 | Explicit storage and composition

[Design](EXTREME_KX1.md) · [Source 67eded4](https://github.com/mhrsdev/BioNeuron-Bench/commit/67eded45307a85aeb549d7084f2f7f2408072656) · [Per-world digests, counts and intervals](extreme-demo/kx1.json)

An explicit indexed table returned every taught fact in all 25 worlds. It also evaluated every selected expression exactly using 128 demonstrated entries across two hidden ternary operations. **This is an auxiliary storage ceiling.** The solver already knows graph evaluation and addressing. It gets a complete truth table through teaching. No internal-learning, independent semantic inference or BNS claim follows.

| Original N | Cold % | Fact + table bytes after interference | Missing leaf reasoning % | Missing leaf transfer % |
|---:|---:|---:|---:|---:|
|100|26.00|328|25.00|25.25|
|1,000|25.50|2,128|26.56|26.75|
|10,000|24.82|20,128|23.96|24.50|
|100,000|24.96|200,128|24.17|23.00|
|1,000,000|25.02|2,000,128|27.19|24.38|

Each row averages five worlds, six reasoning depths or five transfer depths. There are 32 queries per depth. Each complete program condition reached 100%. The largest bank has 2,000,000 nominal independent bits in the original N labels and a second bank of the same size. The implementation uses one byte per value. This excludes interpreter overhead and scratch arrays. Four schema names are categorical address conventions (residue mod four). All operate on identical random categorical values. They do not simulate distinct natural modalities.

All 8,800 program instances passed all 924,000 root-change tests. The largest tree requires 97 unique leaves and 48 instructions across a maximum path depth of 32. Treat substitutions within a query as dependent. The first-leaf control at one million scored 24.79% on reasoning and 26.38% on transfer. The untouched operator fallback and constant baseline are the same zero predictor. The mask replaces a uniformly selected input by zero, so exact agreement occurs when the hidden value was already zero.


All delayed and disjoint retrievals, authorized changes and unchanged records were correct. The contradiction probe includes only actual conflicts. Perfect detection here measures sensitivity alone and cannot demonstrate specificity. A separate post-check shows those proposals did not change previously accepted values. A trusted flag distinguishes correction from conflict. There is no autonomous judgment of reliability. A single fresh Python process reloaded all 25 binary snapshots, returning canonical fact and operator prediction digests equal to the expected outputs.

Reproduce with `python -B -m bioneuron_bench.extreme_kar --out result.json`. A temporary directory holds raw uint8 snapshots only during the run. Compare the stored order, label, design and restoration digests and confusion counts. Timings vary and the implementation vectorizes direct lookup. The observed 2.45 seconds includes synthesis and child verification and excludes JSON serialization. It cannot estimate per-fact causal latency of an online neural adapter.
