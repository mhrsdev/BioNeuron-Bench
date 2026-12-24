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
