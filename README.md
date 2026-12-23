# BioNeuron-Bench

## Extreme X1a · v1 development candidate

**No stable v1 or official score.** This branch extends the earlier alpha with continuous, compositional and delayed evaluation, independent audit scripts and a [proposed score](docs/EXTREME_BNS.md) corrected in [X1a](docs/EXTREME_BNS_UPDATE.md). The package still reports the inherited version 0.2.0a1. Clone this exact branch in a new environment. A release archive or package version alone will not identify these sources.

[Master roadmap](MASTER-ROADMAP.md) · [Get started and connect a model](docs/EXTREME_START.md) · [Core results](docs/EXTREME_RESULTS.md) · [Evidence and acceptance gates](docs/EXTREME_GATES.md) · [Participation rules](RULES.md)

### Earlier alpha overview

**v0.2.0-alpha.1 · public development draft · No official ranking**

Compare how learning systems respond to the same synthetic stream. Inspect predictions before feedback, replay paired seeds and check reported outcomes. Start with the seven [built-in models](docs/BASELINES.md) or implement the [Python adapter](bioneuron_bench/api.py) for your own reviewed code.

## New in this prerelease

- [Independent scoring boundary](judge/ACCEPTANCE.md) and [causal feedback test](judge/ONLINE.md) reproduced the reviewed centroid decisions in 665 synthetic cells.
- [Matched interference](docs/R1_RESULTS.md), [mechanism calibration](docs/M1_RESULTS.md) and [signed score diagnostics](docs/R2_RESULTS.md) run separately. They cannot change a historical score or grant a biological claim.
- The Python distribution is `0.2.0a1`. The unchanged prediction protocol, sample model and [submission wire format](SUBMISSION.md) retain version `0.1.0a1`. The [example report](examples/submission/REPORT.md) retains its original provenance.

## First run

Check out the release tag explicitly. The default branch may point to an earlier release.

```sh
git clone --branch v0.2.0-alpha.1 --depth 1 https://github.com/mhrsdev/BioNeuron-Bench.git
cd BioNeuron-Bench
python -I -B audit/freeze.py
```

Use Python 3.12 and a fresh virtual environment. From a clean clone run these commands. The example schedules two level-one exercises and five public seeds per exercise. Expect ten tested cells. Use a new output directory on each run.

```sh
python -m pip install .
bioneuron-bench list
bioneuron-bench run --model statistical --axes pattern,logical --levels 1 --seeds 5 --out results
bioneuron-bench verify results
python -I -B audit/verify.py results/report.json
```

Open `results/index.html` locally. The bundle also contains a JSON ledger, per-run and per-observation CSVs, and checksums. Verification checks consistency with the public generator. Anyone able to replace the entire bundle can also replace its checksums. Run only trusted models.

See the [alpha release notes](RELEASE_NOTES.md), [acceptance report](ACCEPTANCE.md), [knowledge results](docs/KAR_RESULTS.md) and [judge handoff](JUDGE.md).

## Participant guide

| Question | Where to look |
|---|---|
| Which systems may be compared? | [Eight tracks, prohibited practices and appeals](RULES.md) |
| What evidence is required? | [Sixteen controls and trial design](SPECIFICATION.md) |
| How do tasks and scores work? | [Exercises](bioneuron_bench/tasks.py) and [four draft scales](docs/SCORING.md) |
| How can I reproduce the review? | [Independent checks and logs](audit/README.md), [test workflow](.github/workflows/test.yml) |
| Where do I propose changes? | [Contribution guide](CONTRIBUTING.md) and [public issues](https://github.com/mhrsdev/BioNeuron-Bench/issues) |
| How do I report sensitive concerns? | [Security policy](SECURITY.md) |

## Setup on Windows and Linux

Follow the [Windows and Linux installation guide](INSTALLATION.md). In an activated Python 3.12 virtual environment run `python -m pip install .` to install NumPy, psutil, jsonschema and the package. The references use CPU. A custom adapter may place tensors on a GPU and implement synchronize(). No built-in accelerator benchmark or GPU ranking is available.

## Connect a model

The [API](bioneuron_bench/api.py) provides reset, predict and learn. The runner supplies one observation at a time, records a decision, then delivers allowed feedback. This minimal example uses the shipped LIF feature model with a centroid classifier.

```python
from bioneuron_bench import run
from bioneuron_bench.baselines import LIF

report = run(LIF, axes=["pattern"], levels=[1], seeds=5, name="lif")
print(report["partial_predictive_index"])
```

Replace LIF with a zero-argument factory for reviewed code. Put any trained state inside the adapter and declare all external resources. Do not execute unknown code. The [reference models](docs/BASELINES.md) explain why a spiking encoder alone does not qualify as a pure spiking classifier.

## Full development evaluation

```sh
bioneuron-bench run --model lif --seeds 5 --out full
bioneuron-bench verify full
python -I -B audit/verify.py full/report.json
python -m bioneuron_bench.kar --out knowledge
python -I -B audit/kar_check.py knowledge
```

The main runner covers pattern, logical, temporal, spatial, memory, adaptation, online and transfer tasks plus resource probes. The separate [knowledge acquisition and retention protocol](docs/KAR.md) tests recall, reasoning, correction, interference and process restart. See the [reference table](docs/DRAFT.md) and [independent audit](audit/PANEL.md). These are public examples, never an official leaderboard. The clipped index can change model ordering relative to raw balanced accuracy.

## Results and submission

[Quickstart](QUICKSTART.md) · [Benchmark guide](BENCHMARK_GUIDE.md) · [Model adapter](MODEL_ADAPTER.md) · [Scoring](SCORING.md) · [Methodology](METHODOLOGY.md) · [Reproduce](REPRODUCIBILITY.md) · [Report template](REPORT_TEMPLATE.md) · [Limitations](LIMITATIONS.md)

The local runner emits a human-readable report, numerical evidence and checksums. Generate a mandatory [submission bundle](SUBMISSION.md) and validate it against a separately trusted receipt. Inspect the [sample report](examples/submission/REPORT.md). **Leaderboard intake is closed.** A future independent judge must verify artifacts, evidence and track eligibility. No pull request or local command assigns a rank.

## What is ready

The local CPU runner, example adapters, synthetic probes, descriptive intervals, audit bundle and development checks are runnable. Partial predictive summaries have limited scope. No global score or ranking exists. Unsupported mechanism checks and unaudited resource estimates cannot earn points. Passive features with a classifier do not validate living neurons.

The [owner reports that all participants approved RULES.md](ASSENT.md). Formula ratification and independent final audit remain separate. Hidden judge seeds after freeze, external execution controls, matched resource accounting, biological reference validation and an independently supervised replay remain open [release gates](ROADMAP.md). The [container profile](docker/README.md) is a development aid only.

Code and original documentation use the [Apache License 2.0](LICENSE). Third-party resources keep their own terms.
