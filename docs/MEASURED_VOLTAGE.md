# DB2 · Measured mouse current-clamp validation

Public development evidence. [The general specimen calculator](../bioneuron_bench/science.py) accepts caller-provided arrays. It cannot establish units, sampling alignment, specimen identity or held-out separation. DB2 requires pinned experimental files and a locked calibration record. The [synthetic location assay](DENDRITIC_CONTROLS.md) remains separate. These recordings do not supply matched isolated and paired spine conditions.

### Source and partition

[20250630_AIBS_Patchseq_Mouse](https://doi.org/10.48324/dandi.001455/0.250625.2239), Gonzalez, Sorensen, Gouwens, Wang, Mallory, Budzillo, Dalley, Lee, Gliko, Kuo, Mann, Jarsky and Allen Institute for Brain Science (2025), DANDI Archive, version 0.250625.2239, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Whole-cell recordings from mouse visual cortex slices. Modified here by selecting windows, scaling units and summarizing prediction errors. No source arrays redistributed. The [archive metadata](https://api.dandiarchive.org/api/dandisets/001455/versions/0.250625.2239/) and linked assets provide the original citation and SHA256 values. No affiliation or endorsement implied.

Four public assets were fixed using the first occurrence of four distinct subject identifiers in the initial API page, before voltage inspection. The order of later API results need not match. The table is authoritative. This is convenience sampling, not a randomized cohort.

| Partition | Subject | Session | DANDI asset and SHA256 |
|---|---|---|---|
| Calibration | 1005590371 | 1006178448 | [f973c050-045b-4f48-a132-5a934477f65b](https://api.dandiarchive.org/api/assets/f973c050-045b-4f48-a132-5a934477f65b/) `545341690b6f7b7e86f0e049f45ba4ca9b277197cac2271a7c004c95b68d6532` |
| Calibration | 1005590381 | 1006380781 | [97b9da4e-1e22-44cf-8e96-f130e516f673](https://api.dandiarchive.org/api/assets/97b9da4e-1e22-44cf-8e96-f130e516f673/) `b69363e61f3c60f248cfe16d3f29ea17a12a9bbc3a245686875ac2b0a542318c` |
| Held out | 1009188948 | 1010665064 | [34b637ba-dfb0-4b63-8a61-ae7baf99c384](https://api.dandiarchive.org/api/assets/34b637ba-dfb0-4b63-8a61-ae7baf99c384/) `72839ff748540409a8644a1ad82dadbd35533d440b4531289801d3d9f4755f3c` |
| Held out | 1009188957 | 1010965663 | [457f8194-8075-4fbd-ac8f-996410405b74](https://api.dandiarchive.org/api/assets/457f8194-8075-4fbd-ac8f-996410405b74/) `f94673c711bb68b0753ba1353db40f8b53c5fee5f6dc9ac4577d166bfae8fa2a` |

### Metadata inspection allowance

Before the numerical protocol, inspect **only the first calibration file** for current-clamp collection names, stimulus descriptions, type, subject, sweep and electrode references, units, offsets, scale attributes and timing metadata. No voltage DATASET VALUES, sweep outcome filtering, held-out inspection or model fitting. The evaluator must use [NWB conversion followed by offset](https://nwb-schema.readthedocs.io/en/stable/format.html) and distinguish [current-clamp commands from voltage-clamp commands](https://pynwb.readthedocs.io/en/stable/pynwb.icephys.html). File-level integrity checking necessarily reads opaque bytes. Semantic access is limited to the declared phase. The measured voltage protocol and control choices will be recorded below before model fitting.

## DB2 numerical registration

Metadata preflight on the first calibration file found NWB 2.3.0, 13 X3LP_Rheo_DA_0 current-clamp commands with equally timed voltage series, 50 kHz and 280,000 samples each. Only metadata were inspected. This protocol does not assert that every selected command evokes a spike or that all archive sweeps pass physiological quality control.

1. Resolve **only** X3LP_Rheo_DA_0 current-clamp stimuli. Require unique integer sweep numbers, vector shape, seconds start unit, uniform 50 kHz starting-time clock, amperes and volts, finite positive conversion and finite offset. Verify paired sweep, series type, sampling rate, timestamps, length and electrode identity on labeled access. Multiply raw values by conversion then add offset in SI before multiplying by 10¹² pA/A or 10³ mV/V. Use float64. No gain correction, unrecorded holding-current reconstruction, drift correction, junction adjustment, resampling or latency optimization.
2. Use the first exact constant positive-going command segment at least 9,000 samples long preceded immediately by at least 1,000 constant samples and rising by >1 pA. Take 1,000 samples immediately before and 9,000 from onset (20 ms and 180 ms). Score exactly 10,000 values including pre-stimulus per selected sweep. Record all command eligibility decisions and pulse amplitudes. Commands without such a plateau are outside the profile. Nonfinite samples, duplicate sweeps, malformed clocks, no matching command in any required subject, truncated or missing responses or an exact ≥1,000-sample flat voltage run within a selected window block the affected evaluation. Do not replace a subject, silently omit a missing response or publish a partial aggregate.
3. Fit on the two calibration files only. Predict absolute voltages without any held voltage initialization. Share the same current change from pre-step baseline and time grid in all arms. Compare constant pooled calibration mean, affine fit to instantaneous command, affine fit to one 20 ms exponential state (zero initial state, sample t uses drives through t−1) and replay of the calibration window nearest in step size, tie earliest calibration subject then sweep. Ordinary least squares over all eligible calibration samples, unrestricted intercept. Also delay the exponential arm input by 20 ms with zero fill as a timing control using the same fit. The 20 ms constant is a design choice. The replay arm stores calibration voltages explicitly. It is a retrieval comparator with no biological interpretation.
4. Lock code and input hashes, then freeze a calibration receipt including coefficients and voltage window digests. Reconstruct calibration, access held stimulus groups only and lock deterministic prediction digests before inspecting any held response groups. Then open measured held responses once for analysis. File hashes cover opaque bytes, not permission to inspect held labels. Verify pins and exact recomputation at each boundary. No response-derived tuning, selection or retries. Report unavailable fields on failure. Development split only, no confidential evaluation or BNS score.
5. Report per-sweep and per-animal RMSE in mV, absolute prediction bias direction via signed mean prediction minus measurement, and one-to-one chronological upward 0 mV crossings within ±2 ms without cross-sweep matching. Include counts and F1, null if no reference events. Threshold crossings are operational events, without a refractory filter. Do not treat them as a validated physiological spike detector. Primary contrast is one-state RMSE minus constant RMSE per animal, negative favors the one-state fit. Provide equally weighted animal means. With two held animals no population interval or model selection. Disclose overlap of command forms. Individual command windows are not independent animals. Spine locations, paired synaptic measurements, physical cost, simulational fidelity and complete BNS coverage unavailable.
6. One CPU numerical thread, 120 s per command, no network during scoring. Report reference scripts and compact digests only. Independent reviewer may replay in the same order. Missing evidence yields explicit unavailable metrics, never zero credit. Controls against invalid files, current-only phase access, wrong clocks, calibration/held overlap, zero-event traces, delivery lag and receipt edits run before the measurement.

## Observed outcome: unavailable

The [pinned implementation](https://github.com/mhrsdev/BioNeuron-Bench/commit/5e52ff707f179e4dfc5e0d3e987834b073f06c45) passed five off-data checks. The installed calibration command stopped on the **first calibration animal**. The selected voltage interval violated the completeness or flat-run guard in [the reader](https://github.com/mhrsdev/BioNeuron-Bench/blob/5e52ff707f179e4dfc5e0d3e987834b073f06c45/bioneuron_bench/measured_voltage.py#L128). A calibration-only exception diagnostic localized the failure. No calibration parameters, held forecasts or measured errors were produced. Neither held animal was opened for response analysis. The protocol forbids replacing a subject or dropping the failing interval. The [unavailable fit receipt](extreme-demo/db2-fit.json) is therefore the endpoint. A missing measurement is not a zero-quality observation.

The [independent first-file audit](../audit/db2.py) localized the failure to sweep 18. The positive step began at zero-based sample 30,000 and was about +60 pA relative to both initial and preceding command. It was not a rebound to baseline. The measured voltage equaled exactly 0 V at all 5,042 samples from index 33,958 through 38,999 inclusive. The latter is the last sample in the locked window. No conclusion follows about data outside the window or the underlying cause of that run.

These are mouse data. Even a successful run could not validate human-cell generalization or spine-local voltage. The test is deliberately strict, so one compromised window can prevent a full comparison even when other recordings are usable. The command selection criterion is a positive-going transition. It does not on its own establish that the selected plateau is above the initial holding command.

**Expected reproduction:** stop when the fit command emits an unavailable receipt. The later commands below document the conditional interface for a valid fit and must not be used to bypass this failure.

## Reproduce from the public archive

Use the [pinned code](https://github.com/mhrsdev/BioNeuron-Bench/commit/5e52ff707f179e4dfc5e0d3e987834b073f06c45) outside earlier release environments. The evaluator has no downloader and never resolves a model name supplied by a user. Manually download the four original NWB files, using the DANDI asset links and the exact UUID names from the table. Example for a fresh POSIX working directory, using HTTPS with a per-file limit of 35 MB and no decompression.

```sh
mkdir data
for id in f973c050-045b-4f48-a132-5a934477f65b 97b9da4e-1e22-44cf-8e96-f130e516f673 34b637ba-dfb0-4b63-8a61-ae7baf99c384 457f8194-8075-4fbd-ac8f-996410405b74
do
  curl --fail --location --proto '=https' --proto-redir '=https' --max-filesize 35000000 \
    "https://api.dandiarchive.org/api/assets/$id/download/" -o "data/$id.nwb" || exit 1
done
sha256sum data/*.nwb
```

Check all four hashes against the table. The runner verifies the exact size and digest before opening the HDF5 payload. Use a trusted, local, non-symlink directory with a current reader. The commands below assume a new CPython 3.12 environment, one numerical thread and no third-party HDF5 plugins. No raw recordings need to be placed in the repository.

```sh
python -m pip install "bioneuron-bench @ https://github.com/mhrsdev/BioNeuron-Bench/archive/5e52ff707f179e4dfc5e0d3e987834b073f06c45.zip" h5py==3.16.0 numpy==2.2.6
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I -B -m bioneuron_bench.measured_voltage fit --data data --out fit.json
sha256sum fit.json
```

Before exposing the held commands to the predictor, retain the resulting digest and fit receipt independently. Then rerun with the externally preserved local fit digest. Preserve the prediction digest separately before opening measured held responses.

```sh
# Replace these placeholders using the receipts verified on your machine.
FIT_SHA='replace-with-preserved-fit-sha256'
python -I -B -m bioneuron_bench.measured_voltage predict --data data --fit fit.json --fit-sha "$FIT_SHA" --out predictions.json
sha256sum predictions.json
PRED_SHA='replace-with-preserved-prediction-sha256'
python -I -B -m bioneuron_bench.measured_voltage score --data data --fit fit.json --fit-sha "$FIT_SHA" --predictions predictions.json --prediction-sha "$PRED_SHA" --out results.json
```

Exit code 2 with an unavailable receipt means no valid result. Preserve the failure for review. Use a fresh path for every output. The response values themselves are not stored in these reports. Local reproducibility requires the same fit coefficients, window data and clock-relative prediction samples, fingerprinted as little-endian float64. These digests are strict within a run and may vary with platform floating point, source or dependency versions. Across independent implementations verify the source assets, command selections, units, windows and numerical agreement rather than equating small floating-point differences with different recordings. A user can run all phases themselves, so local digests alone do not authenticate an independent holdout.

The calibration-only response lookup explicitly retains one 10,000-sample trace for every qualifying training command. It performs no scaling or time alignment. A matching step size does not imply matching baseline voltage, rheobase, access resistance, adaptation or spike timing. The other fits use no voltage from a test animal. An event match is threshold-specific and temporal overlap need not imply correct shape. No all-silent trace is awarded a score.
