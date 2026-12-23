# Independent adjudicator handoff

**No official seeds or data ship here.** The CLI rejects requests for an official run. Local validation checks consistency with a public schedule. It cannot establish prediction origin or absence of tuning.

## Reproduce this reference

1. Resolve the candidate tag to a full commit. Verify release hashes out of band, compare [the rules record](ASSENT.md) and run `python -I -B audit/freeze.py`. Preserve a clean checkout and independent signed copy of the inventory.
2. Use [the clean installation](INSTALLATION.md), run unit tests, independent audits and [sample validation](SUBMISSION.md). Retain all logs. Investigate mismatches before qualification.
3. Review eligibility under [the rules](RULES.md), input provenance, group independence, preprocessing, disclosure, training history and model digests.

## Future official operation

An independent judge must implement the [sixteen controls](SPECIFICATION.md) and pass an adversarial audit. Publish the version, entry deadline, numerical tolerances, resources, exclusions, error handling and appeal schedule. Freeze participant artifacts before generating unpredictable judge-only seeds. Keep data and model randomness independent. Externally commit to the full draw and run schedule before testing. Retain seeds separately with the judge. Never derive them from a public seed.

Run reviewed immutable artifacts under isolated identities. Use only a bounded stimulus channel. Commit each decision to external storage before delivering any explicitly authorized feedback. Prevent read access to future examples, labels, logs and the scoring process. Impose limits, deny network and supervise all descendant processes independently. Preserve failures, interruptions and measured resource use.

Recompute results without participant code. Verify scope and failed attempts. Request a witnessed replay before resolving discrepancies. Keep hidden items out of public dispute records. Release only redacted evidence and final rulings. Follow the appeal process before assigning eligibility. No human-selected score or post-outcome adjustment is permitted.
