# Required submission format

**Development intake only.** The package version is 0.2.0a1. Wire version 0.1.0a1 supports complete, successful binary development exercises from the main runner. Do not upload files to an issue. No official leaderboard is open. No local action grants eligibility. Separate KAR, biological traces and external data panels have distinct evidence requirements and cannot be smuggled in as scored binary tasks.

## Try the reference

After [installation](INSTALLATION.md), validate the [public sample](examples/submission/REPORT.md) from the checkout.

```sh
bioneuron-submit validate examples/submission --expect b9f7b9b723794cb785b4011bb5aa0aefe01e73db2eaae53f9d66ee412edd3cfa
```

Build a fresh calibration example. In a POSIX shell use

```sh
pin=$(bioneuron-submit sample --commit "$(git rev-parse HEAD)" --out submission)
bioneuron-submit validate submission --expect "$pin"
```

In PowerShell use

```powershell
$pin = bioneuron-submit sample --commit (git rev-parse HEAD) --out submission
bioneuron-submit validate submission --expect $pin
```

The pin is SHA-256 of the canonical checksum list. Exchange it out of band through the judge before results are reviewed. A pin obtained from an untrusted bundle does not establish origin. Keep all original run reports, execution logs, artifacts and attempted runs available for independent adjudication. A complete local forgery can be internally consistent. This verifier never executes submitted code.

## Export a reviewed adapter

Run the Python API with a declared name and a supported scope. Start with [the sample manifest](examples/submission/manifest.json). Supply your own 40-hex source revision, exact model SHA-256, architecture, developer attribution, resource inventory, preprocessing, memory, training, failures and limitations. A single immutable archive can represent a model with multiple files. An array of unique key/value strings defines the declared parameters. For example, save `[{"key":"distance","value":"Euclidean"}]` as parameters.json. Supply an unused destination with an existing parent.

```sh
bioneuron-submit pack --run results/report.json --manifest manifest.json --parameters parameters.json --model model.bundle --hardware "CPU reference" --accelerator none --out submission
```

The model artifact is hashed locally and omitted from the public receipt. Never provide private or restricted material to a public repository. The input file and aggregate output bounds are each 96 MiB. Use smaller declared scopes when necessary. Do not split away a failed attempt. Only new, trusted local directories are supported. No links, parent traversal or unexpected entries. This path validation cannot protect against a concurrent local writer.

## Required files

| File | Evidence |
|---|---|
| manifest.json | Declared identity, versions, inventory, limitations and failure disclosures |
| model_config.json | Parameter strings, axes, levels, feedback mode and replicate count |
| environment.json | Runtime, hardware class, installed versions, RAM and accelerator declaration |
| evidence/receipt.json | Source digest, seed commitment, per-cell model/data seeds, widths, input hashes, memory, energy and row counts |
| per_sample_results.jsonl | One chronological row per decision with class, truth, phase, feedback and timing in ns |
| metrics.csv | Accuracy, balanced accuracy and normalized quality per run |
| learning_curves.csv | Cumulative scored hits and denominators within cells |
| resource_usage.csv | Sampled RSS, optional VRAM bytes, prediction and update ns totals, optional energy J |
| results.json | Recomputed cell outcomes, seed means, sample deviation, central 95% interval and failure count |
| REPORT.md and REPORT.html | Plain and inert summaries |
| checksums.sha256 | Canonical SHA-256 list covering every other required file |

Six bundled [Draft 2020-12 schemas](bioneuron_bench/schemas) close object keys. Unknown quantities use null, rendered as empty CSV cells. The code regenerates public trials and recomputes the sample-weighted within-class recall, class-balanced mean, seed-level cell mean, sample standard deviation and 10,000 whole-seed percentile draws. The summary is descriptive. A seed index is paired across conditions by design. Repetition inside a condition, changed schedules and missing trials fail verification.
