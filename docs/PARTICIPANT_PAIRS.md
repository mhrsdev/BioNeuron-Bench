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
