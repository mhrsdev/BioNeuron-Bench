# Acceptance report for v0.2.0-alpha.1

**Decision on 23 December 2026** · Development prerelease only. Public testing and peer review may proceed. Stable acceptance, official scoring and ranking remain closed.

| Review | Observation | Limit |
|---|---|---|
| Rule integrity | [Owner-reported approval](ASSENT.md), immutable file digest enforced by [the inventory check](audit/freeze.py) | No independent attestations or formula ratification |
| Installation and CLI | Python 3.12 clean install, list, ten-cell run, verification and independent recomputation | CPU reference path |
| Main panel | [6,370 scheduled cells](audit/PANEL.md), 5,635 tested, 735 explicitly unavailable | No invented zeroes or hardware score |
| Knowledge | [150 reference records](docs/KAR_RESULTS.md), independent arithmetic from ledger fields, paired public worlds | Grammar provided, assisted retrieval separate, repeated worlds correlated |
| Submission | [Example report](examples/submission/REPORT.md), schema, trusted receipt, per-observation replay, malformed and altered input tests | No execution of submitted code, no proof of model origin |
| Operational checks | [Workflow](.github/workflows/test.yml) tests reviewed examples, including offline read-only Linux container smoke on main | No hostile program certification, independent judge or secret data |

See [independent model isolation and scientific controls](judge/ACCEPTANCE.md). The Linux channel exercises a fixed public model outside the scoring process. It is for trusted conformance checks. Alpha scoring and the versioned example remain unchanged. Read the [new workflow](.github/workflows/isolated.yml) for this branch.

## Check this decision

Match the checkout to the release commit. Inspect the [inventory](FREEZE.json), run `python -I -B audit/freeze.py`, and follow [the reproducibility steps](REPRODUCIBILITY.md). Compare the exact commit in [CI](https://github.com/mhrsdev/BioNeuron-Bench/actions) with the source revision. Inspect skipped checks as well as failures. A changed manifest requires an independent comparison to the release digest.

Clipping below-chance estimates produces positive bias near chance. Read raw paired results alongside diagnostic indices. Scientific validation of mechanisms, wider adapter evidence and resource accounting block a stable engineering release. The [additional operational gates](LIMITATIONS.md) and [judge procedure](JUDGE.md) apply before any official use.
