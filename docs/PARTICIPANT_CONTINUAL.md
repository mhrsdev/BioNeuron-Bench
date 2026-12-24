# CX8 • Participant continual learning

## Development contract

This trusted local adapter reuses the exact public [CL1 edit](CONTINUAL_EDIT.md) and [CL2 induction](CONTINUAL_INDUCTION.md) event generators, with their disclosed structural priors and public seeds. No data acquisition, hidden worlds, combined score, ranking or additional official coverage. Existing reference panels stay unchanged. The variant below permits explicit per-decision abstention even for CL1. Keep that distinction in any comparison.

### Exposure and declarations

Test one participant at sizes 10, 100 and 1,000 on worlds 0…19, both CL1 change and sham and all four CL2 crossed demonstration and revision conditions. Start a fresh model per lifetime via a trusted factory receiving only the protocol name and the protocol's constant initialization seed. Neither the condition nor the world, task count, phase, answer or future observation is passed at prediction. Use the same 24N prediction calls and 16N (CL1) or 17N (CL2) feedback calls as the registered streams. Scoring and committing each action precedes release of any current label.

The participant returns a built-in integer 0…7 or None at prediction. None means an explicit abstention. The factory may instead raise Unsupported before a lifetime, equivalent to declining all scheduled decisions in that lifetime without running them. All other errors abort. A participant reports its compact payload size in bytes after each event. Record only the declared maximum for the lifetime. This estimate excludes interpreter and hardware overhead and cannot be independently verified.

### Evidence and coverage

Preserve one byte per decision (255 for abstentions) as canonical base64, the released-input digest, trial identity, calls and peak declaration. No performance-dependent exclusions, interpolation, script execution in verification, or substitution of missing scores. During replay regenerate every supported event, recheck bounded lengths and types, and recompute all phase totals and four exports offline from decisions. A declined lifetime has a required explicit record. Reject missing, extra, reordered, malformed or stale evidence. This verifies arithmetic and file binding only. A malicious author could substitute a consistent trace. Runtime behavior, hidden state and actual learning are unauthenticated.

For each protocol × size × condition × phase, count tested lifetimes out of 20. If fewer than 20 tested, mark partial or unsupported and suppress performance. Otherwise publish correct, scheduled, answered and abstained counts plus correct/scheduled, answered/scheduled and correct/answered. The last is unavailable with no answers. An all-abstaining participant has complete execution coverage, zero unconditional success and zero answer coverage. An unsupported one has no success or answer rate. Keep unaffected, revised and delayed probes distinct. The [CX7 index](PARTICIPANT_SUMMARY.md) includes CX8 only on explicit custom inclusion, preserving the original four-track layout for other bundles.

### Frozen smoke

The new starter admits the first 128 distinct tasks in a lifetime on first authorized feedback. It uses CL1 family or CL2 selector only on admitted keys, returning None for unadmitted predictions. Once full, no eviction or further admission. It charges four bytes per admitted key in addition to each reference payload. Its fixed limit is a demonstration of incomplete response coverage, without tuning. It is a known-family lookup procedure. This policy differs from CL1 and CL2 collision caches.

After independent source lock, run one fresh installed trusted starter only. Validate the same stored decisions via CX8 and the custom CX7 workflow, never rerunning the participant. Each process is limited to one numerical thread and 240 s. Test partial support, all abstentions, constructor rejection, invalid answer/type, truncated records, source binding and altered evidence with small fixtures. Keep prior reference results intact. Retain the raw receipts locally and publish only reviewed aggregate summaries.
