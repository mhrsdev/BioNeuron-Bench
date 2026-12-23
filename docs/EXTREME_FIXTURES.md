# Calibration and timing controls

## Labels and delayed updates

The [cold composition exercise](extreme-demo/frontier/REPORT.md) gave 25.45% for all eight nonrandom readouts because they start at zero and receive no teaching. A cold score says little about capacity to learn. In [P1](FEEDBACK_SANITY.md) the same fixtures saw an easier feature pattern and an independent evaluation block. All eight trainable controls beat both no teaching and shuffled labels by the registered paired criteria. Random guesses were unchanged. Five development worlds, no correction for multiple comparisons.

| Adapter | No labels % | Immediate % | Independent labels % | Delayed % |
|---|---:|---:|---:|---:|
|random|23.83|23.83|23.83|23.83|
|linear|24.22|99.92|34.45|100.00|
|lif|24.22|74.06|21.33|74.22|
|adaptive_lif|24.22|63.44|26.17|61.95|
|mlp|24.22|100.00|29.30|99.84|
|recurrent|24.22|99.30|29.06|99.84|
|associative|24.22|100.00|32.11|100.00|
|local_snn|24.22|75.86|19.92|72.97|
|biophysical|24.22|46.41|25.00|43.75|

[All 180 receipts](p1.json) · [Reference definitions](FRONTIER.md)

## Causal audio and video

A [synthetic chirp and light pulse](AV1.md) are perfectly aligned in half the examples. The comparator uses only the sample prefix. No state, labels, previous predictions or example indices pass between calls. A stateful system that knows the quartet order or receives feedback could exploit that structure. The exact single-channel balance applies only to memoryless decisions under the stated design. No real audio or camera data were used.

| Acquisition ms | All examples % (95% interval) | Identifiable quartets / 1,440 | Identifiable accuracy % |
|---:|---:|---:|---:|
|50|52.88 (52.40–53.37)|83|100|
|100|56.32 (55.76–56.94)|182|100|
|200|62.40 (61.39–63.51)|357|100|
|300|69.24 (68.06–70.73)|554|100|
|500|83.16 (81.60–84.38)|955|100|
|1000|100 (100–100)|1,440|100|

Before the earliest possible cue all four joint inputs in a quartet coincide. Timing inference for those cases is **unsupported**. A fixed guess scores 50% there and remains in the all-example column. Once one possible onset enters a prefix, equality of the two indicator vectors identifies alignment. The comparator exactly attained the per-quartet ceiling independently derived from identical raw byte pairs. Each single-channel control remained at 50%. The subset is defined after evaluation and uses no selection of model answers.

Input duration ranges from 50 ms to one second per example. Offline generation took 0.288 s total and evaluation including hashing and collision analysis took 1.265 s across 34,560 prefix calls. These batch totals exclude real sensor acquisition. [All evidence](av1.json). Reproduce to fresh paths with `python -B -m bioneuron_bench.alignment av-new.json` and `python -B -m bioneuron_bench.feedback_sanity p1-new.json`.
