# J1 · Separate judge boundary for a frozen classifier

This is a development conformance test only. It does not alter alpha tasks, participant rules, previous scores or eligibility. Only the reviewed constant-width example can be launched by the CI job. Never use this prototype to evaluate an unreviewed image.

## Freeze and data custody

Freeze a submission image, two-field task contract, scoring code, dataset digest and attempt policy externally. The example uses a fixed binary decision with exactly eight bounded integer input coordinates. Balanced accuracy is half the sum of class recalls. Reject either absent class. Generate a new secret 32-byte order seed only after the freeze. Supply the seed as 64 lowercase hex digits plus LF on the controller's private input pipe. No command argument, environment field, log, report or file contains the seed. An external judge must keep any replay secret, witness the commitment, prevent reuse and retain the release and attempt schedule.

The judge reads one canonical data file before launching the adapter. On Linux it requires a previously opened private directory descriptor, current ownership, owner-only read and search permissions and a read-only, owner-only regular file with exactly one link. The entry name is fixed. A pinned digest must match all bytes. Freeze 16–4,096 unique observations with labels in memory. No host file or mount reaches the model. Only independent static tasks allow shuffling. Sequence or feedback learning requires a separately validated protocol.

## Input and score boundary

The model receives an object with just x, an array of eight integers in [−100,100]. It returns just prediction, an integer zero or one. One ASCII canonical JSON line per message with LF only. No target, metadata, original order, task identifier, seed, file or score is transmitted. Hold feedback entirely. Reject extra output, partial lines, bad types, timeouts or a nonzero process exit. Run a separate isolated Python scorer on the host only after successful completion and prediction commitment. It imports no submitted code, consumes a bounded private pipe and discloses only aggregate counts, derived accuracy and digests.

## Acceptance

The fixed CI fixture has 32 entries, equal classes and four known disagreements, two per class. Expect 28 correct and balanced accuracy 0.875 independent of permutation. Check all public fixture receipts without running a contestant. Test stale digest, path alias, write access, oversized frame, duplicate key, hidden field, reordering, incomplete ledger and score injection rejection. Broken trials must preserve a failure result. Never rank a fixture.

## Boundaries still open

A memory snapshot plus a trusted precommitment detects substitution. Filesystem mode checks alone cannot defend the judge from its administrator. Anonymous pipes and local hashes need independently controlled hosts and witnessed, append-only external receipts. Logs cannot prove the absence of side channels. This development test does not establish adversarial isolation, live image measurements, seed custody, hostile-code safety, online learning, deployment parity or hardware fairness.
