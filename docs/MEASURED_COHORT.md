# DB3 · Prospective measured-voltage cohort

A separate mouse development pilot following the [DB2 failure](MEASURED_VOLTAGE.md). DB2 stays unavailable. DB3 retains the time grid, window, flatness cutoff and five controls, but uses four fresh subject IDs, a positive-above-holding and baseline check, a channel-independent long-pulse designation and prospectively declared window-level exclusions. It is a different estimand. No human data, spine-local response, model score or qualifying BNS panel.

## Public input commitment

[20250630_AIBS_Patchseq_Mouse](https://doi.org/10.48324/dandi.001455/0.250625.2239), Gonzalez, Sorensen, Gouwens, Wang, Mallory, Budzillo, Dalley, Lee, Gliko, Kuo, Mann, Jarsky and Allen Institute for Brain Science (2025), DANDI Archive, version 0.250625.2239, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Whole-cell recordings from mouse visual cortex slices. Modified here by selecting windows, scaling units and summarizing prediction errors. No source arrays redistributed. The [archive metadata](https://api.dandiarchive.org/api/dandisets/001455/versions/0.250625.2239/) and linked assets provide the original citation and SHA256 values. No affiliation or endorsement implied.

Use the [initial 100-asset listing](https://api.dandiarchive.org/api/dandisets/001455/versions/0.250625.2239/assets/?page_size=100&ordering=path) of that version. Remove DB2's four subject IDs. Sort paths lexicographically, take the first path per remaining subject prefix and choose the first four subject prefixes. The API page can change order. The pinned selection below is authoritative. It used path metadata alone before inspection of the new files. Distinct subject IDs, sessions and hashes are mandatory. These do not establish independent donors, recording batches, protocols or laboratories.

| Partition | Mouse ID | Session | DANDI asset and SHA256 |
|---|---|---|---|
| Calibration | 1033739844 | 1034747154 | [9df8f2e8-28c8-4b76-a539-e464cde2bf4e](https://api.dandiarchive.org/api/assets/9df8f2e8-28c8-4b76-a539-e464cde2bf4e/) `f1acf0d8a67c3f466a348d10ab6bb3588c67c4ff2ae86d3ccedf3ed614f8029e` |
| Calibration | 1033739856 | 1035142547 | [3162de61-e7d4-40e4-bd20-d869f042d827](https://api.dandiarchive.org/api/assets/3162de61-e7d4-40e4-bd20-d869f042d827/) `d4856a81c85fe2044b050e1edd5ab691f489372714c26365130261609340ff68` |
| Held out | 1034878374 | 1034908700 | [20d70c8b-ab57-4046-a81d-2c1e980c6a78](https://api.dandiarchive.org/api/assets/20d70c8b-ab57-4046-a81d-2c1e980c6a78/) `2b80856715707e57a5c23fb10bc2713d33595bd59c84d46c39e105cd37eefee5` |
| Held out | 1034878383 | 1035086524 | [02fec17b-295e-46a9-a9cb-e27c67deba74](https://api.dandiarchive.org/api/assets/02fec17b-295e-46a9-a9cb-e27c67deba74/) `bd272648340d2e5968c74b18f21760735941d867500d4b45a24e469dc3e7edde` |

## Registration

1. **Census before voltage access.** Verify pinned raw bytes and NWB subject IDs. Count every stimulus presentation by series type and description. Consider every current-clamp stimulus whose description matches `^X3LP_Rheo_DA_[0-9]+$`. Report all candidate sweep IDs, decisions, actual command metadata and drive digests where valid, including exclusions. Non-profile counts are separate. All four subjects share the same rule.
2. **Command rule.** Use DB2's SI conversion then offset, pA and mV scaling, numeric vectors, constant 50,000 Hz rate, seconds start time and no resampling. Take the first exact constant plateau at least 9,000 samples long, immediately preceded by at least 1,000 constant samples within 1 pA of the initial command. Require a step >1 pA above both preceding and initial levels. Use the immediately preceding 1,000 and first 9,000 plateau samples. Keep one 10,000-sample window per eligible presentation. Exclude invalid current units, scale, clock, shape, nonfinite drive or missing qualifying plateau. Do not use notes or response values to select a command.
3. **Label-side quality gate.** On labeled access match description, sweep number, current-clamp voltage type, units, scale, rate, start, length and electrode. Exclude missing or unmatched series, malformed clocks, units or numeric metadata, incomplete or nonfinite response window, or any run of ≥1,000 exactly equal voltage values within the window. Preserve sweep-level reason and flat-run length. Never select for model error, spiking, resting voltage, amplitude of the recorded response or annotations. Invalid raw identity, subject mismatch, malformed profile sweep IDs, duplicate matching identities and structural errors prevent the run. No replacements.
4. **Staged release.** Require at least three command-eligible windows per subject for the four-subject census, then at least three valid windows per calibration subject to fit and three per held subject to score. Save all applicable exclusion decisions for both subjects of each phase before applying the arm-wide minimum. If a required subject fails, do not pool a partial result. Freeze commands first. Reconstruct and verify before accessing calibration voltages. Freeze calibration before predicting every eligible held command, without opening held response groups. Preserve prediction digests including forecasts for subsequently excluded commands. Verify all preceding receipts and predictions before any held voltage inspection. Save matched held outcomes and decisions. File-integrity hashing of opaque bytes is distinct from loading response values. One attempt per phase under external digest review, no outcome-driven retries.
5. **Matched controls and metrics.** Same as DB2. Fit a pooled constant, instantaneous change affine model and 20 ms causal exponential affine model by least squares over the identical retained calibration samples. Delayed control shifts that exponential input by 20 ms. Nearest-step retrieval reuses one whole calibration voltage window, tie first by asset order then sweep number. Neither test voltage baseline nor label-derived per-window normalization is provided. No gain adjustment or voltage shift. Report signed prediction minus reference bias, voltage RMSE in mV and upward 0 mV crossing counts with one-to-one chronological matching within ±2 ms, never across windows. F1 unavailable without reference events. Primary effect filtered minus constant RMSE per animal and animal-equal mean. No population interval, post-selection or biological score. Report overlapping commands and actual qualifying counts.
6. **Scope.** One CPU numerical thread, 120 s per phase. Offline apart from separate public acquisition. No energy estimate. Off-data validation and independent replay. No unobserved missingness correction. The stricter window rule may still retain truncated or otherwise problematic recordings below threshold. Exclusions could change the response distribution.

## Observed outcome — insufficient command coverage

The [command-only receipt](extreme-demo/db3-census.json) contains **257** stimulus presentations, including 180 current-clamp presentations and 13 in the registered profile. All 13 profile commands met the timing and step criteria. No waveforms were discarded for voltage quality because the voltage phase was never entered.

| Partition | Subject | All stimuli | Current clamp | Eligible profile sweeps | Approximate steps in pA, sweep order |
|---|---|---:|---:|---|---|
| Calibration | 1033739844 | 79 | 51 | 16, 17 | 100, 90 |
| Calibration | 1033739856 | 49 | 42 | 13, 14, 15, 16 | 70, 70, 70, 80 |
| Held out | 1034878374 | 79 | 43 | 14, 15 | 70, 60 |
| Held out | 1034878383 | 50 | 44 | 17, 18, 19, 20, 21 | 40, 40, 30, 32, 34 |

The first and third subjects had **two** windows each. The required minimum is three per subject. Repeated command amplitudes count as distinct sweeps, not independent interventions. The census failed even under that permissive counting convention. No model was fitted. No forecasts, voltage errors, spike metrics or official scores exist for DB3. No replacement or relaxed threshold was used. The [previous pilot](MEASURED_VOLTAGE.md) remains separately unavailable for a different reason.

Five off-data tests passed, including a 999-versus-1,000-sample flatness boundary, missing response, altered clock, held access blocked on bad prediction commitment, minimum coverage and causal controls. The fitted and scoring paths here have not been exercised on actual DB3 voltages. The **expected stopping point for this cohort is the census**, which returns status unavailable and exit code 2. The later commands are documented solely to specify the interface when all gates are met.

## Reproducibility

Use the pinned [implementation](https://github.com/mhrsdev/BioNeuron-Bench/commit/32b81e72729e98d68beec94d30c056500cf191ef), CPython 3.12, the measured-data dependencies, a fresh workspace and trusted official files. Download the four NWB files by following their DANDI links above, using the UUID followed by `.nwb` as each basename inside a local `data` folder. Check every SHA256 before use. The reader also verifies byte count and checksum before opening an in-memory file. For example in a POSIX shell:

```sh
python -m pip install "bioneuron-bench[measured] @ https://github.com/mhrsdev/BioNeuron-Bench/archive/32b81e72729e98d68beec94d30c056500cf191ef.zip" numpy==2.2.6 h5py==3.16.0
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B -m bioneuron_bench.measured_cohort census --data data --out census.json
```

Inspect the census and independently retain the printed SHA256 before continuing. Use **your own local digests** at the next stage. Apply the same separation to each command. Never proceed on an unavailable status. Every phase requires a fresh destination and reconstructs the earlier receipts byte for byte.

```sh
C='replace-with-preserved-census-digest'
python -I -B -m bioneuron_bench.measured_cohort fit --data data --out fit.json \
  --census census.json --census-sha "$C"
F='replace-with-preserved-fit-digest'
python -I -B -m bioneuron_bench.measured_cohort predict --data data --out predictions.json \
  --census census.json --census-sha "$C" --fit fit.json --fit-sha "$F"
P='replace-with-preserved-predictions-digest'
python -I -B -m bioneuron_bench.measured_cohort score --data data --out results.json \
  --census census.json --census-sha "$C" --fit fit.json --fit-sha "$F" \
  --predictions predictions.json --predictions-sha "$P"
```

The reader converts raw values to SI as raw × conversion + offset, then scales to pA and mV. Quantities stored as float32 metadata can differ slightly from nominal decimal values. Forecast digests represent 10,000 little-endian binary64 values. The summaries contain derived statistics, identifiers, provenance and digests only. The executable uses one HDF5 group for current commands and indexes acquisition only for subjects whose labels are authorized in that phase. A local protocol with public data cannot enforce confidentiality, independent custody or participant honesty. These are reproducibility gates, not adjudication.

[Recording and alignment limits](MEASURED_VOLTAGE.md) also apply. Animal-level summaries would not measure changes within an animal during training. The retrieval comparator stores calibration windows and uses the nearest step size even if the voltage baseline differs. The matched instantaneous and exponential fits only use commanded current change from the recent baseline. They have no explicit spike generator. A silent predictor only earns a zero F1 when there is at least one reference crossing. If there are no reference events, event evidence is unavailable.
