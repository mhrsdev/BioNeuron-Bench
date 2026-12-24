# SC1 · What this development build can demonstrate

**There is no accepted participant panel or official ranking.** This inventory answers two different questions. Can the arithmetic consume a record of the required shape? Has a qualifying implementation actually been evaluated on all of the required evidence? The [fixed D1 inventory](BNS13_PROTOCOL.md) supports arithmetic for every cell. No public example establishes complete, independently judged evidence for any of these endpoint-level rows.

[Browse HTML](release-scope/index.html) · [Read CSV](release-scope/matrix.csv) · [Inspect JSON](release-scope/matrix.json) · [Review the lock](../bioneuron_bench/schemas/release-scope.json)

## Scope

There are 37 endpoints across 13 categories and five domains. Each endpoint has 12 levels and five required replicate indices. The 444 endpoint-level rows expand into 2,220 required evidence rows **for one panel**. They do not represent 2,220 successful trials. The JSON lists required classes, counts, loads and any waveform prefixes separately for each row. An empty verified list means unavailable, never a measured failure or zero performance. Records from different architectures, information regimes and hardware cannot be combined into one submission.

| Domain | Rows | Same level | Same load | Component | Legacy | Synthetic | Stopped | Unsupported comparison |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cognitive | 252 | 84 | 24 | 108 | 36 | 0 | 0 | 0 |
| Knowledge | 72 | 0 | 72 | 0 | 0 | 0 | 0 | 0 |
| Biological | 36 | 0 | 0 | 0 | 0 | 12 | 24 | 0 |
| Efficiency | 60 | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| Scalability | 24 | 12 | 6 | 6 | 0 | 0 | 0 | 0 |
| All | 444 | 96 | 102 | 174 | 36 | 12 | 24 | 0 |

These are counts of inventory rows by relationship, not independent experiments, completion rates or scores. For example, 24 rows tagged stopped refer to [two biological pilots](MEASURED_COHORT.md) that could not supply metrics, not 24 attempts. [CR1](CAUSAL_WORLDS.md) moves 12 causal rows from missing comparison to same-level pilot relative to [the initial SC1 inventory](https://github.com/mhrsdev/BioNeuron-Bench/blob/9b2d69cc55d4a4cffb184e03f99e5c3053014ace/docs/RELEASE_SCOPE.md). CR1 has the requested trial counts, but its solver is given the exact structural family. [HR1](HORIZON_STREAM.md) adds the 12 horizon rows relative to [the CR1 inventory](https://github.com/mhrsdev/BioNeuron-Bench/blob/a76f1e3b19df22a9b96ef4031464db7d237c74bc/docs/RELEASE_SCOPE.md). It tests explicit storage using local timings and estimated object sizes. [HR2](HORIZON_RANDOM.md) tests the timing shortcut at four additional occupancy settings, outside the D1 level grid. It adds no level credit. [TS2](TEMPORAL_STREAM.md) moves the 12 temporal rows from legacy association to a same-level pilot. Its driven next-symbol panel remains separate. [AV2](AGREEMENT.md) crosses recorded speech and handwriting under an imposed agreement rule. It reuses 24 development clips without adding independent speakers or level credit. Having some related evidence for every row does not establish any qualifying submission. Stopped and synthetic controls still supply no measured biological outcome.

* **Level** records a related experiment at that index, such as 96 X3 examples instead of the required 1,000.
* **Load** matches a numerical setting. For example, the one-million-entry bank appears under three target levels. It was tested as one KX1 load, not as three independent replications.
* **Component** records a related test on a different setup. A measured process timer does not establish energy, nor does a width sweep without the required workload ratio establish scaling.
* **Legacy** denotes seven-level historical or companion controls. No extrapolation to 12 levels is intended.
* **Synthetic** and **stopped** distinguish a completed software calibration from a measured protocol that never reached a held outcome. Neither provides experimental voltage errors.
* **Unsupported** identifies a required comparison without an appropriate implementation. In all relations the *full* endpoint remains unsupported for adjudication. The mapping records selected direct examples rather than every possible association with an earlier result.

D2 five-stage evidence has its own section, outside the denominator. The [installed learner](NEC_CUSTOM.md), [repeatability check](NEC_REPEAT.md), [memory disclosures](NEC_DISCLOSURES.md) and [release checks](NEC_RELEASE_GATE.md) do not satisfy the entire Grand trajectory or certify the other domains. Consult the [release ledger](EXTREME_GATES.md) before making a capability claim.

## Commands

Use the installed package to inspect the embedded inventory or export to a new folder.

```sh
python -I -B -m bioneuron_bench.release_scope show
python -I -B -m bioneuron_bench.release_scope export my-scope
python -I -B -m bioneuron_bench.release_scope verify my-scope
```

For the stronger source and evidence check, start at the matching checkout root with its wheel installed.

```sh
python -I -B -m bioneuron_bench.release_scope verify docs/release-scope --checkout .
```

Verification compares the live D1 reference manifest, installed package source files, packaged schema files and all three regenerated exports. With `--checkout` it also compares the corresponding source tree and the exact selected evidence files. It rejects a changed lock binding, missing evidence, malformed panel sizes or duplicate or modified report content. SHA256 over text normalizes CRLF to LF. This detects drift, not authorship. The package-only command does not claim to read an unavailable external checkout.

### Maintenance boundary

For a reviewed revision, run `python -B -m bioneuron_bench.release_scope snapshot review.json --checkout .` in the checkout to prepare an **unapproved** inventory. Compare the reference, receipt IDs, implementation changes, coverage labels and unresolved blockers independently before replacing a package lock or rebuilding artifacts. Creating new digests cannot confer evidence, approve a revision or authenticate an operator. Only the named data receipts, top-level package Python sources and schema files ending in `.schema.json` bind this snapshot. It excludes prose, unrelated results, generated reports and the lock itself. The diagnostic does not replay original model calls, validate external receipts cryptographically or adjudicate eligibility.
