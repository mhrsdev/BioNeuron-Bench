# AV2 · Agreement between a spoken word and a written bit

Public development design. The registered protocol is followed by the completed development results below. [AV1](AV1.md) tests coincidence on synthetic pulses. [SX1](EXTREME_SX1.md) tests recorded speech alone. AV2 evaluates whether agreement can be predicted from independently sourced public speech and handwriting. We deliberately construct the pairing and assign no = 0, yes = 1. There is no natural audiovisual alignment or shared speaker/writer identity. This is not a synchronization test, a semantically open task, a fresh speech corpus or an official result.

## Provenance and isolation

* Reuse the pinned [TensorFlow mini Speech Commands subset](https://www.tensorflow.org/tutorials/audio/simple_audio) under the exact [SX1 protocol](EXTREME_SX1.md). Credit Pete Warden, Google and Speech Commands contributors ([paper](https://arxiv.org/abs/1804.03209), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). No new recordings. Use only the existing SX1 training and development selections restricted to no and yes, preserving speaker separation and the prior excluded test bucket. This gives 96 training examples and 12 development examples for each word, with one speaker key per selected utterance. Clips never leave the evaluator. Different IDs cannot establish different persons. This is reused development material.
* Use only E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [original format](https://archive.ics.uci.edu/ml/machine-learning-databases/optdigits/optdigits-orig.names) already centers and normalizes the 32 × 32 binary bitmaps. Do not request compressed variants or test files. Retrieve only the direct public [training](https://archive.ics.uci.edu/ml/machine-learning-databases/optdigits/optdigits-orig.tra) and [validation](https://archive.ics.uci.edu/ml/machine-learning-databases/optdigits/optdigits-orig.cv) text files using HTTPS, capped at 3 MiB per file. Retain outside version control. Record their exact hashes before evaluation. The original split need not isolate writers. Make no writer-disjoint or human population claim.
* Require 1,934 training and 946 validation images, including respectively (189, 198) and (87, 97) examples for digits (0, 1). Within each split and class sort by SHA-256 of the 1,024 row-major bytes valued 0 or 1 and take the first 96 training or 12 validation. Stop on any selected duplicate or cross-split exact overlap. Publish aggregate counts and digests only. No images, audio, filenames identifying people, per-item labels, raw adapter predictions, downloads from code, playback or generated media. Freeze a separate input receipt before prediction.

## Fixed comparison

Use every combination of 24 validation images and 24 validation recordings, 576 decisions including 288 positives. A trial is positive iff digit and word map to the same bit. Every individual clip and every individual image occurs in exactly 12 positive and 12 negative trials. Consequently a deterministic memoryless procedure using only one channel is exactly at 50% on this design. This proof does not cover systems that remember evaluation order, metadata or a prior example. The 576 decisions are emphatically not 576 independent speakers.

The reference learns a separate binary nearest-centroid rule on each modality with class labels provided only on its own training split. Use float64 Euclidean distance and choose zero for exact ties. This supervised factorization includes the semantic pairing rule as a prior. Apply equality to the two predicted bits. No classifier sees a filename, key, future frame, suffix length beyond its visible prefix, paired test labels or per-item result. Give trusted users a direct pure comparison API on fresh copies, with explicit unsupported output when capabilities are missing.

* Visual input is a 32 × 32 array of 0/1 pixels, available immediately. Audio prefixes at 50, 100, 200, 300, 500 and 1,000 ms start at sample zero, signed PCM / 32768, right-padded with zeros. Reset training for every prefix. No onset alignment, suffix access for a model, resampling, learned features, gain adjustment or tuning.
* Raw route uses all visible samples directly. A separate derived representation applies a 400-sample Hann window, hop 160, no centering, only complete frames, 512-point real FFT, log(1 + magnitude) and temporal mean per bin. This derived route cannot count as a raw-only learner. A padding control sees ones on available samples and zeros on the padded tail instead of PCM.
* Require paired joint, zero-image, zero-waveform and both-zero comparisons per route. For validation ablate channels at the model input without changing training. Preserve all joint failures. Report component hits, agreement confusion, balanced counts and differences. Include a correspondence null by shuffling the 24 audio outputs as a block using five fixed NumPy generator seeds 60201–60205 against original labels, leaving images and pair counts unchanged. These are diagnostics, not additional worlds.
* Estimate uncertainty by resampling validation speakers within word and images within digit independently with replacement, then crossing resampled groups. Use identical source indices across all models and prefixes. Use 5,000 replicates with NumPy default_rng(60300) and central percentiles for accuracy and paired differences. This preserves repeated-item dependence but does not measure writer clustering, variation across training splits or uncertainty from model selection. No significance threshold or post hoc model choice.
* Require input-only verification and independent split and hash reconstruction, source freeze and one CPU thread. Allow 120 seconds each for input census and evaluation. Retain failures without retries, substitutions or new audio. Keep the existing 12-level alignment and waveform scope records separate. No eligibility gain.

## Transport clarification before any input processing

Both uncompressed URLs above returned HTTP 404 with no usable payload. Header probes found that UCI serves the same original 32 × 32 files individually using Unix compress. Only the [training .tra.Z](https://archive.ics.uci.edu/ml/machine-learning-databases/optdigits/optdigits-orig.tra.Z) and [validation .cv.Z](https://archive.ics.uci.edu/ml/machine-learning-databases/optdigits/optdigits-orig.cv.Z) resources are allowed. This amends transport only. Never request the 8 × 8 features, other splits or a bulk archive. Do not substitute a different cohort.

Limit each transport and each decoded output to 3 MiB. Check the Unix compress header, use a local reviewed decompressor with fixed arguments, reading from standard input and outputting to standard output with a bounded reader. No paths are taken from the payload. Require complete clean exit and a single expected NIST text file with the correct split size and shape. Record compressed and decoded SHA-256 digests. Reject decoding failures, mislabeled data, wrong sizes, duplicate examples or unknown bytes. The scoring module only reads pinned local files. No recordings or images are redistributed.

## Results on the locked development subset

[Initial design](https://github.com/mhrsdev/BioNeuron-Bench/blob/4e3e0cff/docs/AGREEMENT.md) · [transport amendment](https://github.com/mhrsdev/BioNeuron-Bench/blob/592dc2fbb6cf9c2719cc87c9fd88c432f502fc0e/docs/AGREEMENT.md) · [evaluator source](https://github.com/mhrsdev/BioNeuron-Bench/blob/fa72ad593368867b8ac80f81f9110b9b18d2dda2/bioneuron_bench/agreement.py) · [input receipt frozen before prediction](https://github.com/mhrsdev/BioNeuron-Bench/blob/188777516ffc783a036514c253b2825b70c52c9a/docs/extreme-demo/agreement-input.json) · [complete results](extreme-demo/agreement.json)

**The visual centroid classified all 24 development images correctly.** Thus agreement accuracy exactly matched speech accuracy on this sample. At one second the raw route classified 16 of 24 utterances correctly (384 correct pairs), the fixed spectrum route 22 of 24 (528 pairs), and padding alone 11 of 24 (264 pairs). The paired spectrum minus raw difference was +25.0 percentage points, with a descriptive crossed resampling interval of +4.17 to +50.0 points. The raw minus padding contrast was +20.83 points, interval −8.33 to +45.83. These results are exploratory across six overlapping prefixes, with no multiple-comparison correction. They do not establish an advantage of direct PCM over padding.

| Prefix ms | Direct PCM agreement % [interval] | Spectrum agreement % [interval] | Padding correct pairs | Spectrum − PCM, percentage points [interval] |
|---:|---:|---:|---:|---:|
| 50 | 37.50 [20.83, 58.33] | 41.67 [25.00, 62.50] | 288 | +4.17 [−16.67, 25.00] |
| 100 | 45.83 [33.33, 58.33] | 45.83 [29.17, 62.50] | 288 | 0 [−16.67, 16.67] |
| 200 | 54.17 [50.00, 62.50] | 54.17 [33.33, 75.00] | 288 | 0 [−20.83, 20.83] |
| 300 | 50.00 [29.17, 66.67] | 58.33 [41.67, 75.00] | 288 | +8.33 [−16.67, 33.33] |
| 500 | 62.50 [45.83, 79.17] | 70.83 [54.17, 87.50] | 288 | +8.33 [−16.67, 29.17] |
| 1,000 | 66.67 [45.83, 83.33] | 91.67 [79.17, 100.00] | 264 | +25.00 [4.17, 50.00] |

All 54 zero-channel controls (three masks × three routes × six clocks) yielded 288/576 by design. With shuffled one-second spectrum outputs the five agreement counts were 336, 384, 288, 240 and 336. Each shuffle preserves the predicted class totals. None adds new participants. The formula for joint accuracy is A × V + (1−A) × (1−V), where A and V denote single-channel accuracies. Two simultaneous label inversions still give a correct agreement. Consequently a high result can arise from the supplied comparison rule, with no learned cross-modal binding. This benchmark provides no evidence of natural temporal alignment, visual generalization to new writers or robust auditory recognition beyond these words.

### Reproduce locally

The conditional design above was executed after the transport clarification. The [UCI record](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) covers the original bitmaps. Keep source material local. Obtain the pinned mini archive from [SX1](EXTREME_SX1.md) and the two .Z URLs in the amendment. Verify transport digests. Unix compress data are a single stream. Use a reviewed decoder such as `gzip -dc` with standard input and bounded standard output. Name the decoded files `optdigits-orig.tra` and `optdigits-orig.cv` in a new `digits` folder.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| Training .Z | 145435 | `8e0688376b62133bf1db0e93e83570d5a81131a29674accd5e9975220bdebbc6` |
| Training decoded | 2048418 | `b0649058daf39b41da11827b6f9d784333e85e7362539fe7afd26fef517b4a3f` |
| Validation .Z | 72777 | `54cd619b6a18333416b6e02c21732882e88ea48e3e6d73b6a3f9f4a7564cbff6` |
| Validation decoded | 1002146 | `686f79818680b16b5f5618e5f9e3dc792adfe7eb7c1d4ca7efa5d2c29aae3b28` |

Use the reviewed installation, Python 3.12, NumPy 2.2.6 and a single numerical thread. Generate the input receipt first.

```sh
python -I -B -m bioneuron_bench.agreement mini.zip digits local-input.json
```

Verify agreement with the [published record](extreme-demo/agreement-input.json). There were 216 unique selected padded signals, 216 speaker keys and 216 distinct images across the two splits. The input SHA-256 with final LF was `8d65a1b247a273e9a6b0d65b8ebadc779568c2ee71e060de562b6ffc5e508b58`. The result's input field hashes canonical JSON without the final LF.

```sh
python -I -B -m bioneuron_bench.agreement mini.zip digits local-results.json --approved local-input.json
```

A trusted local adapter can call `source, receipt = agreement.inputs(speech_path, digits_path)` with Path arguments, verify the receipt and use `agreement.external(factory, source, ms)`. The no-argument factory produces a model supporting `fit(audio, words, images, digits)` on separate training arrays and `predict(prefix, image)` returning integer 0 or 1 for disagreement or agreement. The model receives independent read-only copies at prediction. A constructor can decline via Unsupported. Purity is assumed. Predictable traversal and model reuse across masks could be exploited by stateful callbacks. Exact 50% ablation performance does not prove isolation. The preset reference factors the pure comparison algebraically without invoking a custom adapter.
