# XC1 • Data-only checks for custom X1a reports

## Registered scope

[The public X1a API](EXTREME_START.md) accepts trusted local factories. The [existing reference replay](../audit/extreme_replay.py) checks fixed panels and can compare specified control decisions. XC1 reuses its schedule reconstruction for **consistency only**. A model name supplied in an expected panel is a label, never an identity check, even when identical to a control name. No participant module, serialized object, network source or report-provided path may be loaded as executable code. Use a reviewed checkout, independent trusted installation and stable local files. No judge, ranking or BNS.

The caller must state the ordered model IDs, ordered tracks and feedback policy out of band. Support one through nine distinct X1a identifiers and any nonempty ordered subset of composition, memory, adaptation and grand. Require all five public worlds and twelve levels. Validate the fixed five-file layout with bounded regular files, no links, unique JSON keys, finite numbers and exact types. Compare scored events in order with the regenerated inputs, phases, labels, depths, ticks and permitted feedback releases. Validate complete input hashes, cell lengths, update counts, confusion matrices, prevalence, phase rates, pooled accuracy, equal-phase accuracy, signed diagnostics, quarter curves and the world interval. Reconstruct the three human-facing exports with the trusted renderer in a fresh temporary directory and compare raw bytes, never opening HTML in a browser.

**Evidence limits.** Writes are absent from the scored ledger. A hash over every predicted class can only be checked in a cell with no unscored writes. On other cells validate the hash format and report the missing coverage. Still check the full schedule and every scored response. Never reconstruct absent predictions, infer actual feedback handling, authenticate the adapter or certify causality, hidden state, weights, resets, latency or resources. The claims about costs and environment remain unverified. A consistent fabricated ledger is possible.

## Planned checks

* Reject changed scored classes, Boolean or fractional labels, timing of releases, order, truncation, duplicate JSON keys, nonfinite data, altered metrics and digests, inventory mismatch and modified display files. Include changes with recomputed file digests and explicitly test the uncheckable unscored case.
* Run the existing installed development wheel from [CP2](COMPATIBILITY_EXTRAS.md) outside the checkout. Generate a single trusted input-blind frequency baseline as in the X1a guide with all four tracks and partial feedback. In a separate process, verify the folder with no adapter supplied. Reuse the two archived [CP1](COMPATIBILITY.md) composition and adaptation report folders read-only to exercise both versions without new panels.
* One thread and a 240-second limit per invocation. Preserve failures and record exact counts. No participant submissions, hidden examples or external datasets.

## Using the checker

Use the trusted development checkout containing this audit helper and a matching installed [development environment](COMPATIBILITY.md). The checker imports the reviewed sibling schedule reconstruction and installed verifier dependencies. It reads only `report.json`, `events.jsonl`, `summary.csv`, `REPORT.md` and `index.html` in the supplied folder. Keep that folder separate from the code, without links, extra entries or concurrent writers. Supply the expected inventory independently of the reported claims.

```sh
python -I -B audit/custom_x1a.py /absolute/path/to/frequency-out \
  --models frequency --tracks composition,memory,adaptation,grand --feedback partial
```

Model and track lists are ordered comma-separated tokens without whitespace. Use `none`, `partial` or `full` for the feedback policy. The CLI returns 0 for a consistent ledger and 2 for rejected evidence or invalid arguments. Its JSON result distinguishes `scored` from all `events` and `prediction_digests_checked` from `prediction_digests_unavailable`. The limits are 16 MiB for the report, 64 MiB for the ledger with 4,096 bytes per line, 2 MiB for CSV and 1 MiB each for Markdown and HTML. Local static files are assumed. This is not a sandbox. Exact renderer and floating-point comparisons may reject cross-version or platform differences. Telemetry checks cover structure and plausible bounds only. Require a mapping for declared resources.

### Optional trusted example

Generating an example **executes Python code**. Skip this step for an existing report. Inspect the following tiny control, save it as `frequency.py` in an empty working directory outside the checkout, then run `python -I -B frequency.py` there. Use the preceding verification command in a separate process from the checkout. Never execute participant code to verify data.

```python
from bioneuron_bench.extreme import run


class Frequency:
    def reset(self, seed, input_dim, n_classes):
        self.counts = [0] * n_classes

    def predict(self, x):
        return self.counts.index(max(self.counts))

    def learn(self, tick, x, label):
        self.counts[label] += 1

    def resources(self):
        return {"label_counters": len(self.counts)}


if __name__ == "__main__":
    run(models={"frequency": Frequency},
        tracks=("composition", "memory", "adaptation", "grand"),
        feedback="partial", out="frequency-out")
```

## Installed checks

The first fixture run passed five checks and failed one. The unscored-write fixture supplied in-memory NumPy timing scalars to a checker expecting JSON numbers. The [fixture amendment](https://github.com/mhrsdev/BioNeuron-Bench/commit/ff50eaaf1121f968efe304de4ff09a0d4bf6610e) serialized and decoded that row before verification. No production logic changed. All six tests passed before the single trusted example run.

| Input, partial feedback | Cells | Events | Scored rows checked | Scheduled updates | Unrecorded writes | Prediction hashes checked | Unavailable |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frequency, four tracks | 240 | 1,251,900 | 18,480 | 7,918 | 1,233,420 | 120 | 120 |
| CP1 retained RC, two controls and two tracks | 240 | 23,040 | 23,040 | 7,930 | 0 | 240 | 0 |
| CP1 retained development, same controls and tracks | 240 | 23,040 | 23,040 | 7,930 | 0 | 240 | 0 |

The Frequency scored ledger SHA-256 was `c361433b3eb3b74be260947676c93cdc2ae4114abbcbfde91a45572a734c8468`. The CP1 reports shared the same scored observations, so their agreement is a compatibility check. All three verifier outputs returned `eligible=false` and `bns=null`.

The [adverse fixtures](../tests/test_x1a_custom.py) exercise missing and reordered evidence, duplicate keys, invalid types, changed predictions, labels, feedback, metrics and presentation bytes. The unscored-write fixture deliberately supplies a different well-formed prediction hash. XC1 cannot validate that field from the available evidence. A future full-transcript format would need predictions for every write as well as the scored queries. Even such a transcript would need independent provenance to substantiate a claim about the model.
