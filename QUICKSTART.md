# Quickstart for v1.0.0-rc.1

Follow [installation](INSTALLATION.md). Run from a reviewed checkout with a new output directory each time. All examples use trusted code and public inputs.

## A small model run

```sh
python -B -c "from bioneuron_bench.extreme import run; r=run(tracks=('composition',),out='local-tiny'); print(len(r['rows']),r['summary'])"
```

Expect 120 rows from two controls, five worlds and twelve levels. Inspect `local-tiny/index.html`. The structured control has explicit program knowledge. To connect your own factory see the [worked adapter](MODEL_ADAPTER.md).

## The complete X1a development core

```sh
python -B -m bioneuron_bench.extreme --feedback partial --out local-partial
python -B -m audit.extreme_replay core local-partial partial
python -B -m bioneuron_bench.extreme --feedback full --out local-full
python -B -m audit.extreme_replay core local-full full
python -B -m bioneuron_bench.extreme --feedback none --out local-none
python -B -m audit.extreme_replay core local-none none
```

Each directory contains a separate 480-cell panel. The replay expects both controls and all four tracks. Compare all feedback treatments on the same worlds. Full permits every eligible release. Query-only tasks still withhold answers. None removes teaching. The same model persists across Grand levels. [Reference results](docs/EXTREME_RESULTS.md) give expected behavior and costs.

| File | Contents |
|---|---|
| `events.jsonl` | Scored predictions, labels, releases and input digests in order |
| `report.json` | Counts including unscored writes, hashes, phase scores, timings and summary |
| `summary.csv` | Tabular export |
| `REPORT.md` and `index.html` | Human-readable summaries |

The [scoring walkthrough](SCORING.md) generates and verifies a separate synthetic example.

## Additional public diagnostics

```sh
python -B -m bioneuron_bench.composition_spatial --out cs1.json
python -B -m bioneuron_bench.causal_streams --out ts1.json
python -B -m bioneuron_bench.address_composition --out ax1.json
python -B -m bioneuron_bench.admission --help
```

These are separate development checks. They cannot automatically supply evidence for the [candidate score](SCORING.md) or admission. Use one numerical thread. Keep results from distinct exercises separate.

## Historical alpha commands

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
