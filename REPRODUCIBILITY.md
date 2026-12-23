# Reproducibility

Start from an immutable revision. Record Git SHA, Python and package versions, OS, device, active libraries, thread counts, command, input digest, seed policy and failed attempts. Use a clean checkout and environment. Use one BLAS thread for public CPU references. Rebuild after changing revisions. Set data, memory and timing limits before accepting evidence.

1. Follow [installation](INSTALLATION.md) and [the reference run](QUICKSTART.md).
2. Run both the native verifier and the [second calculator](audit/README.md). Preserve every attempted directory, including failure logs.
3. Reproduce the [panel and retention arithmetic](audit/PANEL.md).
4. Recheck the [sample](SUBMISSION.md) with the external pin. Rerunning a model changes timings, memory readings, package metadata and therefore receipt hashes. Compare task digests, predictions and raw counts separately. A matching environment is required for strict repeatability.
5. Follow the [knowledge protocol](docs/KAR.md) in a new folder. For full runs use `python -m bioneuron_bench.kar --out worlds` then `python -I -B audit/kar_check.py worlds`. The latter requires six complete controls, five worlds each, and all five stages. A shorter run is a diagnostic only.

## Reproduction evidence

- [Linux clean checkout](https://github.com/mhrsdev/BioNeuron-Bench/actions/runs/51380387871) verified installation, listing, running, checking and independent recalculation.
- [First Linux container test](https://github.com/mhrsdev/BioNeuron-Bench/actions/runs/51380802893) checked a pinned Python base, non-root effective user, zero effective capabilities, no new privileges, read-only root and no visible external network interface. This exercise was restricted to built-ins.
- [Schema and CLI workflow](https://github.com/mhrsdev/BioNeuron-Bench/actions/runs/51382362242) includes a new sample and validation on Linux. The committed sample used the installed package at revision 7a7b964 with Python 3.12.13, NumPy 2.2.6, psutil 7.0.0 and jsonschema 4.25.1 on Windows.
- The paired CSV SHA-256 is `5a872404c18ee450e167b954b520ea782558a220ddcb47c25804155fa2a765c8`. Local verification covered all 6,370 cells. The 735 unsupported rows received no numeric score.

No reference test establishes safety for third-party programs. CI checks repository development code. No participant artifacts or secret evaluation data are accepted in this draft.
