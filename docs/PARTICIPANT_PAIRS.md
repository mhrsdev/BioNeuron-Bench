# CX6 • Trusted participant models for paired local inputs

## Development contract before smoke testing

Extend the [participant command](PARTICIPANT.md) with `pairs`. Use [AV2](AGREEMENT.md) binary agreement on a full cross of speech-like PCM and binary images. An item in category 1 agrees with any opposite-channel item in category 1, likewise for 0. This evaluates agreement over independent collections. It lacks natural audiovisual synchrony and cannot establish general multisensory ability. Ground truth resides with the evaluator. This is a local development tool, with no ranking, official coverage or release credit.

Two offline input routes are accepted. The AV2 route requires the exact reviewed input manifest and rechecks all data and selection digests. The local route requires an explicit manifest, provenance, usage permission, fixed shape, balance and disjoint split checks described below. No network, player, audio generator, executable payload in manifests, dynamic adapter loading or bundled data. Never supply confidential data, holdout items or material you lack permission to use. The launcher creates a starter script for explicit review. Only execute a script you have inspected and trust in your local environment. In-process code can inspect data, labels and files despite narrow callback arguments.

### Local data format

Place `manifest.json` and regular, single-link data files in a local directory. Encode the manifest as UTF-8 JSON with these exact keys.

```json
{
  "version": "CX6-local",
  "provenance": {
    "audio": {"source": "Public collection and revision", "license": "License identifier"},
    "image": {"source": "Public collection and revision", "license": "License identifier"}
  },
  "permitted": true,
  "items": []
}
```

Populate the items list with exact keys `channel` (audio or image), `split` (train or dev), `label` (integer 0 or 1), `group` (64 lowercase hex characters, anonymous source group), `sha256` (64 lowercase hex characters for the raw bytes). Each file is named by its SHA-256 followed by `.bin`. One audio file contains 1 to 16,000 little-endian signed int16 samples at a declared 16 kHz mono with no header. Each image contains 1,024 uint8 values, each 0 or 1 in row-major order on a 32 × 32 grid. Within each channel and split include equal positive counts per class, at most 96 per class in training and 12 in development. Preserve the declared order. No repeat content within each channel, including right-padded audio. No group crossing train and development within a channel. Group correctness, actual acquisition rate, independence, permissions and provenance are user declarations. A manifest digest binds the declaration without exporting the individual hashes or source text.

### Adapter and timing

For each prefix 50, 100, 200, 300, 500 and 1,000 ms independently construct a trusted model. Use AV2 raw arrays from `materialize`. Audio is float64 PCM divided by 32,768, cut to the initial prefix and right-padded with zeros when short. Images are float64 binary pixels. Call `fit(audio, words, images, digits)` once with copies of unpaired training arrays and integer labels. Call `predict(prefix, image)` on read-only copies, without names, indices, masks or labels. Return a built-in integer 0 or 1. Use AV2's four masks and traversal. The constructor may decline an entire prefix by raising `Unsupported`. A partial run cannot receive credit. For tested prefixes require half correct on all omission controls, and identical decisions across indistinguishable pairs under each omission. The check assumes pure deterministic prediction. Predictable ordering or state could still subvert the design. No stateful or untrusted adjudication.

The starter is a component nearest-mean comparator on these inputs with class 0 ties. Each component is supervised. A perfect image route can reduce agreement to speech performance. Report denominators and full confusion counts, signed twice-accuracy-minus-one, actual callback counts, constructor plus fit duration, per-mask callback P50/P95/P99 and loop wall time including copies. Report evaluator input-array bytes separately from model memory, which is unavailable as are energy and hardware-normalized comparisons. A single smoke timing provides no deployment guarantee.

### Evidence boundary

Export results.json, cells.csv, report.md and index.html. Bind package scope, input digest and starter or supplied source digest. The offline verifier validates inputs, aggregate accounting and exports. It never imports submitted code. Without per-item logs, it cannot authenticate model decisions, omission consistency or reported timings. No source strings, usernames, raw inputs, per-item decisions or group IDs in exports. Keep reports local by default. Repeated pairs share the same source items.

After source lock and CPU release, smoke test a clean installed wheel with the approved AV2 development inputs only, the standard demonstration, an inspected starter and a deliberate constructor decline. Compare counts with [AV2 raw](extreme-demo/agreement.json) and check the offline verifier. One thread, 120 seconds per process. No new datasets or tuning. Use small inert fixtures to exercise local format rejection and rendering before the smoke.

## Run locally

Install the project into an isolated environment, then use a new output directory for every run. Review the starter before executing it. Replace its factory with your own trusted model factory to participate.

```sh
python -I -B -m bioneuron_bench.participant pairs demo demo --local inputs
python -I -B -m bioneuron_bench.participant pairs verify demo --local inputs
python -I -B -m bioneuron_bench.participant pairs init learner.py
```

After inspection, run the separate Python script yourself. Verification only reads the script as bytes.

```sh
python -I -B learner.py external --local inputs
python -I -B -m bioneuron_bench.participant pairs verify external --source learner.py --local inputs
```

To reproduce the public smoke, replace `--local inputs` in every command above with `--av2 mini.zip digits agreement-input.json`. Follow [AV2 data preparation and attribution](AGREEMENT.md). The final argument is the [approved input receipt](extreme-demo/agreement-input.json). No recordings ship with the package. Each run prints a canonical report digest. Compare it with its own verification digest. Timings change on new runs, so compare accuracy, denominators and omissions separately across runs.

Read `index.html` offline for the timing table and `cells.csv` for the full confusion counts. A declined prefix produces four unsupported rows, zero calls and missing accuracy. It is never counted as zero correct. The two application modes share AV2's `fit` and `predict` interface. A model can infer the prefix from the input shape during fitting. The constructor receives no task label or duration argument. The integer classes denote disagreement (0) and agreement (1). A positive timing record has no bearing on score eligibility.

## Clean installed smoke

Protocol `e47641ef0df455301bfc8c409f1c2ad7bc58df2d`, package `3b0d442d54547c6a1ba19eb675b621bc9f3ca971`. In an isolated wheel install, both the demo and the reviewed starter made 13,824 predictions each. Every omitted-modality condition returned 288/576 correct, including the all-zero condition. A separate trusted starter replacing `return Nearest()` with `raise Unsupported()` made no predictions and correctly produced 24 unsupported rows. All three output folders passed offline verification.

| Prefix (ms) | Joint correct / 576 | Signed | Callback P50 / P95 / P99 (µs) | Loop (ms) | Fit (ms) |
|---:|---:|---:|---:|---:|---:|
| 50 | 216 | −0.250 | 14.10 / 17.23 / 22.05 | 18.23 | 1.12 |
| 100 | 264 | −0.083 | 15.20 / 18.75 / 25.35 | 10.96 | 1.61 |
| 200 | 312 | +0.083 | 17.60 / 24.35 / 31.58 | 13.46 | 2.53 |
| 300 | 288 | 0.000 | 19.90 / 23.98 / 29.25 | 14.34 | 3.49 |
| 500 | 360 | +0.250 | 23.80 / 33.10 / 41.43 | 17.92 | 5.50 |
| 1,000 | 384 | +0.333 | 33.10 / 39.30 / 50.30 | 23.83 | 9.98 |

These timings are from one external starter run on Windows with one numerical thread. They exclude source loading, interpreter startup and report generation. Each prefix reuses 24 development speech keys crossed with 24 images. Perfect image classification reduces this starter’s joint accuracy to its speech accuracy on this selection. The table validates the interface on known results. It provides no new estimate of generalization.

These local check digests bind the timing records.

* Demo `3c4f8fc71f5f859a6ea5525cc94c17c301116678c0983c6dd6c4ae58f517ec3b`
* External `fae7e5f63cc7424c2eef5dc9280d88ab21b99b3b028e259f34e2382421eec5a6`
* Declined `94d01278dc34b5cf261e0423aca7d01d1d1a96f34b69a2a1153d8b4e8fe7ccf4`

For independent comparison with the AV2 raw baseline, use a checkout and keep `demo`, `external`, `omitted`, `learner.py` and `decline.py` together in PATH_TO_SMOKE_ROOT. The last script is the separately inspected decline variant and generates the omitted directory. Run `python -I -B audit/participant_pairs.py PATH_TO_SMOKE_ROOT`. The audit checks aggregates and consistency across all 12 report files without needing the recordings.
