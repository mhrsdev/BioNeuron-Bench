# BioNeuron-Bench v0.2.0-alpha.1

**Development prerelease. No official scoring or ranking.** This version adds a Linux model boundary, a separate scorer and three synthetic diagnostics. No previously published score changes. The participation rules remain [unchanged](ASSENT.md).

## What changed

- The [online reference run](judge/ACCEPTANCE.md) reproduced all 174,440 choices across 665 cells using the exact statistical reference in a restricted container. The controller waited for scoring receipts before sending authorized teaching bits. Model seeds, labels of probes and future observations remained outside the container.
- [R1](docs/R1_RESULTS.md) compares interference with new balanced observation layouts. All seven paired intervals included zero.
- [M1](docs/M1_RESULTS.md) includes direct organization and structural calibration fixtures. Synthetic positive controls do not establish capabilities of a submitted model.
- [R2](docs/R2_RESULTS.md) exposes how chance clipping changes the diagnostic summary. Signed results coexist with the archived index.

## Compatibility

Install from the named release archive or check out tag `v0.2.0-alpha.1` explicitly. Use Python 3.12, run `python -I -B audit/freeze.py`, then `python -m pip install .`. The package version is `0.2.0a1`. The unchanged benchmark contract and submission wire version remain `0.1.0a1`, including the [sample report](examples/submission/REPORT.md) and [receipt checks](SUBMISSION.md).

Read [acceptance](ACCEPTANCE.md) and [the remaining gates](LIMITATIONS.md). No unreviewed image admission. Matched hardware, biological comparability, independent controls and third-party adjudication remain open.
