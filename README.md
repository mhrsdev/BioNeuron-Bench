# BioNeuron-Bench

**Public development draft · No official ranking**

Compare how learning systems respond to the same synthetic stream. Inspect predictions before feedback, replay paired seeds and check reported outcomes. Start with the seven [built-in models](docs/BASELINES.md) or implement the [Python adapter](bioneuron_bench/api.py) for your own reviewed code.

## First run

Use Python 3.12 and a fresh virtual environment. From a clean clone run these commands. The example schedules two level-one exercises and five public seeds per exercise. Expect ten tested cells. Use a new output directory on each run.

```sh
python -m pip install .
bioneuron-bench list
bioneuron-bench run --model statistical --axes pattern,logical --levels 1 --seeds 5 --out results
bioneuron-bench verify results
python -I -B audit/verify.py results/report.json
```

Open `results/index.html` locally. The bundle also contains a JSON ledger, per-run and per-observation CSVs, and checksums. Verification checks consistency with the public generator. Anyone able to replace the entire bundle can also replace its checksums. Run only trusted models.

## Participant guide

| Question | Where to look |
|---|---|
| Which systems may be compared? | [Eight tracks, prohibited practices and appeals](RULES.md) |
| What evidence is required? | [Sixteen controls and trial design](SPECIFICATION.md) |
| How do tasks and scores work? | [Exercises](bioneuron_bench/tasks.py) and [four draft scales](docs/SCORING.md) |
| How can I reproduce the review? | [Independent checks and logs](audit/README.md), [test workflow](.github/workflows/test.yml) |
| Where do I propose changes? | [Contribution guide](CONTRIBUTING.md) and [public issues](https://github.com/mhrsdev/BioNeuron-Bench/issues) |
| How do I report sensitive concerns? | [Security policy](SECURITY.md) |

## What is ready

The local CPU runner, example adapters, synthetic probes, descriptive intervals, audit bundle and development checks are runnable. Partial predictive summaries have limited scope. No global score or ranking exists. Unsupported mechanism checks and unaudited resource estimates cannot earn points. Passive features with a classifier do not validate living neurons.

A final release requires participant agreement **and** independent audit. Hidden judge seeds after freeze, external execution controls, matched resource accounting, biological reference validation and an independently supervised replay remain open [release gates](ROADMAP.md). The [container profile](docker/README.md) is a development aid only.

Code and original documentation use the [Apache License 2.0](LICENSE). Third-party resources keep their own terms.
