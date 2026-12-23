# Benchmark guide

Install the package from this checkout in a clean environment following [Installation](INSTALLATION.md). The command examples use the active interpreter. All models supplied here run on CPU without external downloads. No command configures an independent judge.

## Start with one question

To see whether the statistical baseline uses feedback on the online stream, run both commands from the same environment. Choose fresh output paths.

```sh
python -m bioneuron_bench env
python -m bioneuron_bench list
python -m bioneuron_bench run --model statistical --axes online --levels 1 --out labeled
python -m bioneuron_bench run --model statistical --axes online --levels 1 --no-feedback --out frozen
python -m bioneuron_bench verify labeled
python -B audit/verify.py labeled/report.json
```

Compare the five matching seed pairs. Check that the first prediction agrees before learning and that learning calls are absent in the frozen arm. A difference after the initial prediction is evidence on this stream only. The independent replay tool requires the repository checkout. It recalculates scores and checks timing consistency, seeds, task traces and coverage. File checksums detect file changes when the manifest is trusted. They do not authenticate an untrusted report.

## Run the panel

```sh
python -m bioneuron_bench run --model lif --axes temporal,spatial --levels 1,7 --seeds 5 --out two-exercises
python -m bioneuron_bench run --model statistical --out all-exercises
python -m bioneuron_bench.panel full-panel
```

A full single-model schedule spans 24 axes and seven levels. Each of five replicates includes two additional widths for the scaling axis. A full panel can produce hundreds of megabytes as it retains per-observation timing and predictions. Set the thread counts before launching and avoid competing work for latency comparisons. Larger public seed prefixes up to 100 are available on the single-model CLI. Never select seeds by outcome.

## Examine the output

Each model writes a local directory. Open `index.html` in a browser. Its tiny curves show cumulative raw accuracy across scored observations averaged across seeds. The dashed-reference equivalent is the horizontal 50% line. The table reports balanced accuracy and a percentile interval. For exact values inspect the following files.

| File | Scope |
|---|---|
| report.json | Complete cell records, seeds, hashes, reset cost, latency distributions, memory, resources and status |
| runs.csv | Per-run raw and normalized metrics, confusion rows by true class and columns by prediction |
| observations.csv | Trial order, current class, prediction, scoring and feedback flags, prediction, boundary and update times in ns |
| manifest.json | SHA-256 over generated artifacts |

The development bundle is distinct from the [submission package](SUBMISSION.md). Do not turn a partial index into a full score. A failed cell sets a nonzero run exit code. Unsupported mechanism cells remain visible even if all classification cells succeeded.

## Additional protocols

```sh
python -m bioneuron_bench.claims --model statistical --out claim-demo
python -m bioneuron_bench.evidence docs/arithmetic.json
python -m bioneuron_bench.kar --out short-kar --last 100
python -m bioneuron_bench.kar --out full-kar
```

The [claim suite](docs/CLAIMS.md) includes three continual histories, paired learning, direct mechanism calibrations and an effective-content scaling probe. The [calculator](SCORING.md) tests arithmetic only. Even a short [knowledge acquisition](docs/KAR.md) run constructs the full nested world for stable first-stage inputs. The complete panel includes 150 fresh-process persistence checks. Inspect the [sample charts and limitations](docs/KAR_RESULTS.md) before interpreting the index. Energy stays unavailable without a meter.

For custom models and local real data, use [the adapter guide](MODEL_ADAPTER.md). Read the [methodology](METHODOLOGY.md) before interpreting the [draft table](docs/DRAFT.md).
