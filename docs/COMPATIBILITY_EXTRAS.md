# CP2 • Optional dependency regression

[CP1](COMPATIBILITY.md) found ten skipped entries on the baseline Windows installation. CP2 tests the nine optional cases on the same development package. It preserves the original skips, hardware, permissions, checkout tests, model outputs and historical release guard. No new model panel, intake or ranking.

## Prospective method

Use the exact CP1 development wheel SHA-256 `d344ce408ce36ba2ee767d4a9d19e4d073b9dbc8650983aea529596c0766b0e4` and separate fresh CPython 3.12.13 virtual environments. Resolve binary packages offline from the reviewed cache with NumPy 2.2.6, psutil 7.0.0 and jsonschema 4.25.1. Stop on any unavailable dependency or inconsistent environment. Verify the installed wheel metadata for the named extras. Preserve failed checks and report every skip.

| Extras | Version pins | Checks |
|---|---|---|
| None | Baseline | Reuse the amended CP1 discovery, no rerun |
| measured | h5py 3.16.0 | Voltage and cohort synthetic HDF5 tests |
| studio | Matplotlib 3.10.8 | Headless report rendering |
| gate | cryptography 49.0.0 | Signature and two-party audit cases, except full replay |
| measured + studio + gate | All three above | Full isolated regression with the opt-in synthetic gate replay enabled once |

The three individual installations probe only their relevant previously skipped tests. Confirm the two unused optional modules are absent in each. For all extras run [the installed-suite launcher](../audit/compatibility_tests.py) with `RG1_FULL_FIXTURE=1`. Its synthetic gate expects verified receipts to remain blocked from release and rejects a changed file. A platform skip for creating a symbolic link is acceptable only if explicitly recorded. Do not enable privileges. Use one thread, an isolated writable plotting cache, no network or new data and a 240-second ceiling per invocation. Capture durations for operations, never as performance scores. The matrix covers five of eight possible feature combinations. No two-extra-only combination is tested.

## Offline cache amendment before tests

The first installation sequence stopped at the gate environment before any tests. The primary offline cache resolved the measured and studio installations and both passed dependency and module-presence checks. It had no resolution for cryptography 49.0.0. Preserve the empty interrupted environment. A second approved local cache was identified from the existing public signature-gate installation. Install the baseline and, where applicable, graphics and HDF5 from the original cache in two new environments. Then install only cryptography 49.0.0 with its pinned dependencies cffi 2.1.1 and pycparser 3.12 from the retained second cache. Verify consistency and module availability before tests. Keep the same wheel digest, execution limits, test list and offline restriction.

## Results

All four new environments passed dependency checks. The installed distribution declared the three expected extras. Each single-feature environment contained the requested module and neither of the other two modules.

| Environment | Passed | Skipped | Failed | Suite time |
|---|---:|---:|---:|---:|
| Base from CP1, complete discovery | 298 | 10 | 0 | 25.597 s |
| Measured only, selected | 2 | 0 | 0 | 0.128 s |
| Studio only, selected | 1 | 0 | 0 | 2.673 s |
| Gate only, selected | 5 | 0 | 0 | 0.158 s |
| All extras and full fixture, complete discovery | 307 | 1 | 0 | 42.044 s |

All nine previously skipped dependency checks passed in the combined environment. The eight selected checks overlap with the complete suite. The ninth was the opt-in end-to-end synthetic release gate. It returned `receipts_verified_release_blocked` as required and rejected a changed memory plan. Neither the successful rejection nor these regression counts confer release approval. The measured checks use synthetic HDF5 fixtures and provide no new physiological evidence.

Windows still denied creation of the test directory symlink in `test_submission.Submission.test_path`. No permission changes were made. Preserve the skip on this host. The [separate Linux checkout test](https://github.com/mhrsdev/BioNeuron-Bench/actions/runs/51498948107) passed this exact case.

## Reproduction

Use the [CP1 installation procedure](COMPATIBILITY.md) with a fresh baseline virtual environment for each row. Install the listed extra pins from the reviewed binary caches, leaving the other optional features absent in each single-feature environment. Check each with `uv pip check --offline --python "$PY"`. The test launcher requires the trusted checkout root as the working directory. Use absolute interpreter paths, a writable temporary folder and no third-party Python search path. In a POSIX shell the following commands reproduce the test selection.

```sh
set -eu
unset PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONNOUSERSITE=1 PYTHONSAFEPATH=1 MPLBACKEND=Agg
export MPLCONFIGDIR="$SCRATCH/mpl"
probe='import os,sys,unittest;sys.path.append(os.path.abspath(sys.argv.pop(1)));unittest.main(module=None)'
"$MEASURED_PY" -I -B -c "$probe" tests -v \
  test_measured_cohort.TestDB3.test_hdf5 test_measured_voltage.TestMeasured.test_drives_only
"$STUDIO_PY" -I -B -c "$probe" tests -v test_studio.TestStudio.test_render
"$GATE_PY" -I -B -c "$probe" tests -v \
  test_nec_release.SignatureChecks.test_valid_authentication \
  test_nec_release.SignatureChecks.test_role_swap_and_pins \
  test_nec_release.SignatureChecks.test_bad_chronology \
  test_nec_release.SignatureChecks.test_substitution_and_duplicates \
  test_rg1_audit.EnvelopeAudit.test_two_party_binding
RG1_FULL_FIXTURE=1 "$ALL_PY" -I -B audit/compatibility_tests.py
```

A next integration check is to run this installed-suite launcher inside a fresh Linux virtual environment in addition to checkout discovery. Current [development CI](../.github/workflows/extreme.yml) runs isolated package commands, but its full unit discovery uses the checkout. That distinction matters when a wheel omits a module or resource. The alpha inventory policy remains separate.
