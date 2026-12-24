# XC2 • Optional complete X1a prediction record

## Registered contract

[XC1](X1A_CUSTOM_CHECK.md) verifies the scored ledger but cannot establish the prediction hash in a cell containing writes. For **new public development runs only**, observe each prediction at the adapter interface and write one byte per event, including unscored writes. The released runner, scoring, five native report files, existing datasets and earlier results stay unchanged. Missing past responses cannot be recovered.

**Trusted capture.** Use one or more reviewed, uniquely named custom factories in the explicit XC1 order. Wrap their reset, predict and learn methods without giving them any additional fields, future events or labels. Forward synchronization and resource declarations. Restrict this helper to custom models. It is not a replacement for the built-in reference runner's factory-specific checks. The optional observation introduces time, storage and I/O overhead. The resulting timing is unsuitable for direct comparison with uninstrumented runs.

Create a fresh folder with native output in `report/`, a flat `predictions.bin` in model, world, track, level and tick order, and `capture.json` written last. Only integer classes 0–3 are valid bytes. The canonical manifest binds the declared scope, exact native report digest, byte stream digest, callback chronology digest and reset, prediction and update counts. Retain its SHA-256 independently. An interrupted run without a complete, matching manifest is invalid.

**Chronology.** Start SHA-256 with ASCII `XC2/1` and a line feed, then the canonical JSON scope and line feed. Scope fields are models, tracks and feedback in the exact requested order. Use ASCII marker bytes, little-endian unsigned 32-bit ticks and seeds, one-byte class labels and 40 little-endian signed 16-bit input coordinates. A reset R records seed, width and class count, the latter two as single bytes. A prediction P records current tick, observation and committed prediction. Each delayed feedback L follows the corresponding current prediction and records current tick, original tick, originally presented observation and released class. The Grand clock continues across levels. Other tracks reset per cell. Preserve all due updates in original order.

**Data-only verification.** Require the expected inventory, feedback and independently supplied manifest digest. Reuse the XC1 verifier, then regenerate event and release order from the installed public generator. Check each recorded prediction against every available scored row and the full native per-cell digest. Require exact length, exact chronology, bounded regular files and a stable local directory. Never load a submission or execute report content. A caller who regenerates all files and pins can fabricate consistency. Pinning is not operator authentication or evidence of genuine internal learning, isolation, real resets or truthful costs. No combined score or eligibility.

## Prospective checks

* Use small controlled fixtures for omitted, inserted, reordered and invalid bytes, changed scored or unscored answers, a stale pin, metadata and chronology changes. Include repinned mutations. Exercise interrupted capture and delayed-feedback order.
* After source review, use one clean installed CP2 environment and the XC1 trusted Frequency control once with all four tracks, partial feedback and the original five public worlds. Verify independently in a different process without the control. Check native scored events against the existing XC1 digest and compare native prediction digests without changing XC1. Measure sidecar storage in bytes. Bound each invocation to one CPU thread and 240 seconds. Retain any failure.

## How to capture and check a new run

Use a trusted development checkout and the installed development virtual environment described in [CP2](COMPATIBILITY_EXTRAS.md). The helpers are checkout tools. Run them from the reviewed checkout, with output under a new directory outside it. These POSIX commands assume `WORK` is an existing private working directory for local test output and `PY` is the absolute interpreter path.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$PY" -I -B audit/capture_x1a.py --frequency-demo "$WORK/packet" > "$WORK/pin.txt"
```

This step runs the supplied Frequency example. Protect the single-line digest in a trusted location before handing off the packet. In a separate process, provide that retained value and your original inventory. Do not accept a digest supplied only by the packet under review.

```sh
"$PY" -I -B audit/complete_x1a.py "$WORK/packet" --models frequency \
  --tracks composition,memory,adaptation,grand --feedback partial \
  --expect "$(cat "$WORK/pin.txt")"
```

The verifier never asks for the training code. It uses the trusted [XC1 checker](../audit/custom_x1a.py) and the installed public generator. Its only accepted packet entries are the original report directory, the binary stream and a canonical manifest of at most 4,096 bytes. XC1 limits apply inside the report directory. Verification requires exactly the regenerated event count in bytes, at most 12 MiB. A mismatch returns exit 2. A consistent result returns exit 0 with explicit evidence limits. Use [XC1](X1A_CUSTOM_CHECK.md) directly for a legacy report without the optional files.

For your own trusted [X1a model](EXTREME_START.md), use the Python function in [capture_x1a.py](../audit/capture_x1a.py) in place of the usual runner call. Supply the factory directly in a trusted Python program with the reviewed audit helper importable. There is no dynamic adapter import by name. For example, with your reviewed `MyFactory` already defined and the reviewed checkout on the import path, call

```python
from audit.capture_x1a import capture

pin = capture(models={"mine": MyFactory}, out="new-packet",
              tracks=("composition", "adaptation"), feedback="partial")
print(pin)
```

An existing destination is rejected. Observer and file costs are additional. In the manifest, JSON keys are sorted, ASCII escaped, separated by commas and colons without spaces, and the file ends with one line feed. The manifest and byte stream contain no secret authenticators.

## Observed development check

The [source-locked helpers](https://github.com/mhrsdev/BioNeuron-Bench/tree/ad74a4f5b8ccf565b76cf1b2ff6938a34e484d33/audit) passed all five [controlled tests](../tests/test_x1a_complete.py) before capture. The test-only Grand fixture shortens the gaps to ten and uses full feedback. In each world it expects 1,147 of 1,152 direct feedback events, dropping only the five that fall beyond the final level. It also changes the array supplied to the learner after delivery to check that the observation is bound before mutation. The actual Frequency demonstration used the original public gaps and partial feedback.

| Evidence | Original XC1 record | New XC2 run |
|---|---:|---:|
| Scheduled events | 1,251,900 | 1,251,900 |
| Scored predictions in native JSONL | 18,480 | 18,480 |
| Write predictions available to replay | 0 | 1,233,420 |
| Cell prediction hashes independently checkable from records | 120 of 240 | 240 of 240 |
| Supplemental bytes | 0 | 1,252,364 |

The new file stores 1,251,900 class bytes, including scored positions. The manifest adds 464 bytes. Its chronology covers 185 resets and 7,918 scheduled deliveries. The verifier ran in a separate process. All 240 native input hashes and all 240 native prediction hashes matched their counterparts in the earlier XC1 report. Matching earlier hash strings does not restore the missing bytes to XC1. No earlier file was altered.

| Digest | SHA-256 |
|---|---|
| Scored ledger, unchanged | `c361433b3eb3b74be260947676c93cdc2ae4114abbcbfde91a45572a734c8468` |
| Complete prediction stream | `2ffb38501a3f7d6a121777dff542390ff49e1968081dd995f24eb49903f00472` |
| Ordered callback record | `8024549be2d159b3e69a65426386ce0134e1b91ee023df751c33bb1c4f232655` |
| Separately retained manifest pin | `24f1c7032fb23cdf760e07538db7bf75fa6fda4ab7b40452c7e99ba990092f16` |

The manifest binds the native report including machine-specific telemetry. Repeated runs need their own pins. The consistency receipt remains ineligible, with BNS unavailable.
