# SX1 | Mini Speech Commands waveform control

[Protocol and attribution](EXTREME_SX1.md) · [Source 7239907](https://github.com/mhrsdev/BioNeuron-Bench/commit/7239907ccf141a78baead420bce754927a3d3934) · [Verified input](extreme-demo/sx1-input.json) · [Per-order confusion and timing](extreme-demo/sx1.json)

The raw PCM perceptron achieved **15.00% at one second**. A control seeing only the padding mask achieved 12.50%. The paired difference was 2.50 percentage points with a descriptive 95% speaker interval from −1.88 to 7.50. **No clear advantage over the mask was established.** This is a development check of the interface and one weak baseline. It establishes neither a competitive speech result nor an upper bound on waveform learning.

### Observations

The verified archive contains eight selected commands. From the 8,000 WAV member names we reconstructed 1,399 training, 177 validation and 174 excluded test speaker keys. An independently reproduced membership receipt locked 768 training keys and 96 development keys, exactly 96 and 12 per class respectively, one clip per key. All selected PCM fingerprints were unique. No excluded test waveform was decoded. No names, voice clips or per-speaker vectors are distributed. File grouping cannot establish that two different keys always represent different individuals. The official test list and corpus-level representativeness were not established.

The raw model sees signed PCM / 32768, right-padded to the observation clock. The padding-only model sees ones on recorded samples and zeros on padding. Prefixes start at sample zero without onset detection, feature extraction or gain normalization. The same 96 development examples were evaluated after each of five training orders. Class-stratified bootstrap resamples development keys after averaging predictions' correctness within key across orders. These intervals do not quantify new-training-corpus uncertainty.

| Clock ms | Raw % (speaker interval) | Mask % | Raw − mask pp (interval) | Padded train / dev | Raw %, unpadded dev |
|---:|---:|---:|---:|---:|---:|
|50|8.96 (5.83, 12.71)|12.50|−3.54 (−6.67, 0.21)|0 / 0|8.96|
|100|11.46 (7.71, 15.62)|12.50|−1.04 (−4.79, 3.12)|0 / 0|11.46|
|200|13.33 (8.75, 18.13)|12.50|0.83 (−3.75, 5.62)|0 / 0|13.33|
|300|9.79 (6.46, 13.33)|12.50|−2.71 (−6.04, 0.83)|0 / 0|9.79|
|500|14.79 (10.00, 19.79)|12.50|2.29 (−2.50, 7.29)|1 / 1|14.95|
|1000|15.00 (10.62, 20.00)|12.50|2.50 (−1.88, 7.50)|109 / 13|13.98|

The constant class-zero control always achieved 12.50% on the complete balanced set. Excluding padded recordings changes that mix. The last column is a sensitivity diagnostic on a selected subset.

### Single-thread CPU profile

Each entry is the median of five per-order measurements. The first latency starts with a ready vector. The second starts with in-memory PCM and includes prefix preparation and prediction. Neither includes waiting for samples, file access or decoding. End-user latency would also require the observation window. Timer overhead and concurrent system activity can affect microsecond intervals.

| Clock ms | Ready P50/95/99 µs | With preparation P50/95/99 µs | Train 768 clips ms |
|---:|---:|---:|---:|
|50|3.00 / 3.30 / 3.83|6.60 / 7.15 / 8.41|6.34|
|100|3.60 / 3.85 / 8.41|8.00 / 8.90 / 12.88|7.77|
|200|5.00 / 5.30 / 6.28|11.40 / 12.38 / 17.34|11.33|
|300|6.40 / 6.70 / 7.58|14.50 / 15.00 / 16.44|13.78|
|500|9.00 / 9.50 / 10.93|19.95 / 21.25 / 27.95|18.92|
|1000|14.50 / 20.00 / 28.41|33.00 / 45.15 / 58.54|30.30|

Input verification and decode took 0.44 s. The measured in-process run including this stage took 1.41 s. Peak sampled resident memory was 80.04 MB. These are local timing observations, with no audited energy or BNS result.

### Replay

Credit Pete Warden, Google and Speech Commands contributors. The [TensorFlow tutorial](https://www.tensorflow.org/tutorials/audio/simple_audio) identifies the mini excerpt. [The dataset paper](https://arxiv.org/pdf/1804.03209) describes [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes for this analysis include speaker selection, split reconstruction, prefix cuts, fixed scale and right padding.

With a local copy of the pinned archive, run one CPU and BLAS thread and verify the aggregate JSON structure before scoring. Line endings are immaterial to the parsed comparison.

```sh
python -B -m bioneuron_bench.extreme_mini mini.zip --out local-input.json
python -B -m bioneuron_bench.extreme_mini mini.zip --approved-input docs/extreme-demo/sx1-input.json --out local-results.json
```

The loader reads selected PCM bytes in memory without filesystem extraction. Each of the 90 order-level confusion matrices was checked for 12 observations per class. All mean accuracies agree with the corresponding confusion counts.
