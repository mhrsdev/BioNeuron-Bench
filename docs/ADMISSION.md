# Release candidate evidence preflight

Install the 1.0.0rc1 distribution. This separate verifier checks a **closed development panel**. It never certifies an official result. The older five-index reports, their file formats, score calculations and wire version identifiers are preserved. Five observations cannot be relabeled as twenty independent observations. Qualified judging remains disabled even when a panel passes this structural check.

```sh
python -m bioneuron_bench.admission --help
python -m bioneuron_bench.admission panel.json --witness witness.json
```

The second command needs two independently obtained records. The executable [synthetic example](../tests/test_admission.py) shows construction and corruption tests with artificial public strings. Never send live judge secrets to this program. The `--official` switch always fails. Missing, malformed or incomplete inputs fail with nonzero exit.

## Prospective judging requirements

1. Establish an external adjudicator. Freeze the complete required axis set, datasets, role-preserving transformations, controls, runtime and submitted bytes using the [witness protocol](INTEGRITY.md). Freeze also covers disclosure of priors and which operations change model state. Require a separate authenticated timestamp before drawing any judge seeds.
2. Draw **at least 20 independent worlds per axis per level**, pair the compared methods within each world, and reserve disjoint random material for other levels, development, reruns and future contests. Commit only after the freeze. Derive one random channel permutation per applicable world, constant throughout that stream. For topology-sensitive tasks preserve geometry and document alternative symmetry controls. Never silently reorder physical dimensions.
3. Capture all predictions before feedback, isolated runtime logs, actual resources, controls, failures and resets. Do not discard unsuccessful or adverse seeds. After closing the entire panel, independently verify every case, opening and trace. Issue the expected freeze digest, ordered commitments and final receipt tip over a separate channel. No published development seed is eligible.

## Closed development fixture format

* The panel has `plan, manifest, openings, records, results`. The witness has `frozen, commitments, tip`. Each opening is a public **retired test pair** of 32-byte lowercase hex strings. Use [canonical encoding](../bioneuron_bench/integrity.py) and SHA-256. File limit 64 MiB each, 100,000 cases combined.
* Plan keys are `revision` (RC1-preflight), `worlds`, `contract` (digest of predeclared conditions) and `axes`. Each axis entry carries `name, levels, classes, count, permutation`, the last either `shuffle` or `preserve`. Use balanced classification panels. Hash the whole plan into manifest.protocol. Cases are hashes of arrays [axis name, one-based level, zero-based world], in declared axis order then increasing level and world.
* Each result has a unique stream digest, a permutation digest or null when preserved, class counts in `balance`, and `hits` with model, baseline, no_learning, shuffled_feedback and, when applicable, permuted. Record the result object digest in the corresponding prediction receipt. See [an exact construction](../tests/test_admission.py).
* For K balanced classes and accuracy p, report (Kp−1)/(K−1) including negative values. Produce signed paired model-minus-baseline differences and per-arm means per level with descriptive 95% percentile intervals from 10,000 resamples of world indices. Triples are mean, lower and upper. Inspect all controls before making a claim.

This validator cannot establish the identity or chronology of a self-issued witness, true independence, correctness of timing or raw predictions, completeness beyond the declared plan, cross-panel seed reuse or a valid semantic permutation. These checks require external review of the original materials. No hidden dataset, secrets or preassigned rankings are included. See [release gates](EXTREME_GATES.md).
