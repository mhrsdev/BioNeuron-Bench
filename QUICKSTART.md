# Quickstart

Follow [installation](INSTALLATION.md) first. Run from a reviewed clean checkout with its virtual environment active. Choose an unused output directory each time.

```sh
bioneuron-bench list
bioneuron-bench env
bioneuron-bench run --model statistical --axes pattern,logical --levels 1 --seeds 5 --out results
bioneuron-bench verify results
python -I -B audit/verify.py results/report.json
```

Expect 10 scheduled, 10 tested and 10 independently recomputed cells. In the reference run, the mean partial predictive index was 625.0 with a five-seed bootstrap interval of 512.5–737.5. This is a diagnostic on two exercises only. It is not an official score. Open `results/index.html` locally. Check raw balanced accuracy before interpreting any clipped index.

For all built-in synthetic axes and levels with one reference model run

```sh
bioneuron-bench run --model statistical --seeds 5 --out full
bioneuron-bench verify full
python -I -B audit/verify.py full/report.json
```

Expect 910 cells including 105 unsupported mechanism cells. For the seven-control development panel and the separate retention exercise, use

```sh
python -m bioneuron_bench.panel reference-panel
python -m bioneuron_bench.claims --model statistical --out reference-claims
python -I -B audit/panel_check.py reference-claims reference-panel
```

The full panel takes more time and storage. Preserve any partial directories after an error. Do not select favorable seeds or overwrite a failed run. Follow [submission packaging](SUBMISSION.md) for a supported slice and [reproduction](REPRODUCIBILITY.md) for independent checks.
