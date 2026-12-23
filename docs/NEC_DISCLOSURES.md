# MD1 · Memory disclosure and evidence retention gate

Prospective, unapproved public D2 companion. No new model measurements or changes to existing observations, scores, thresholds or releases. [D2](NEC_BNS.md) demonstrates why omitted memory accounting matters. [AC1](NEC_REPLAY.md) identifies a retained signed label as the source of the apparent recovery on that adapter.

## Registered contract

Separate the **model trace**, which is persistent state available under a declared access policy, from the **judge trace**, a retrospective event log unavailable to the model. Require an explicit declaration of model and configuration, adapter source digest, class, track, feedback, reset, CPU, OS, runtime, precision, device settings, software, timing context, primary bytes, auxiliary memory type, source, addressing, capacity, bits per entry, overhead, location, retention, fault exposure, retrieval, gain and scalar state. Count every replay or retrieval tick and retain the full compressed judge trace with a digest and custody scope. Missing physical inventory or energy remains unavailable. No free hidden state or zero substitution. Preserve the narrower meaning of D2's array-only limit.

Use distinct regimes for no auxiliary store, internal exact labels, internal lossy traces and external exact labels. The published built-in experiment must disclose two independent binary64 banks with 256 addresses each, an exact signed last supervised value per written trace key, both surviving across stages, no new labels in rest, gain .25 and the fault touching only the eight affected primary addresses. Not every entry corresponds to a distinct learned fact. A and C still carry and write the backup even without rest. B and D read it to update primary state. S reads it and discards the update. Z and R allocate the same arrays but never learn. Never equate no rest, a sham update or an erased subset with having no auxiliary storage.

## Evidence and comparison

1. Run D2 validation without replacing its arithmetic. Recompute retained compressed byte count and SHA-256. Rebuild every expected observation position, arm, teaching indicator, predictions, hit flags, per-stage evidence, live digest and fault-probe counts against the schedule. Reject truncation, excess rows and mismatches. Replay means checking records, not recovering a model checkpoint. No network or inference.
2. A review requires an externally frozen declaration bound to adapter, full D1 identity, D2 schedule, environment and policy. Require an independent receipt binding that declaration, the D2 panel and actual trace. Missing disclosure, custody, identity, state accounting, source audit or review blocks readiness. A generated digest is not a signature. The historical D2 run lacks a prospective MD1 declaration, full hardware identity, per-scalar allocation and metering. Report its known lower bound without estimating missing values. No hidden evaluation, ranking or official eligibility.
3. Allow paired behavioral comparisons only within a fixed evidence panel, or between prospectively reviewed panels with matching schedule, device, software, timing, limits, architecture, policy and state disclosures. Classify different auxiliary regimes separately. Do not award a generic advantage across regimes. A declared one-factor storage intervention requires its own matched design and explicit comparison of capacities and label access. This companion does not pool studies or grant cross-regime rankings.
4. On the stored D2 demonstration only, report matched affected and unaffected recall by arm before and after stage 4 rest and at the end, mean 20-world paired differences B−S, B−A, D−C and S−A with the existing 95% bootstrap, exact operation counts, measured times and state boundaries. No model choice. Relate changes to published AC1's intact, erased and rotated controls independently. Do not mix their denominators. Retain static Markdown, HTML, CSV and JSON reports.

Lock code and positive and adversarial fixtures before the single full replay of published evidence. One numerical CPU thread, 240-second external timeout and bounded gzip input. CI may independently repeat the check. The public compact evidence does not contain the full historical event log.

## Observed retrospective audit

The [registration](https://github.com/mhrsdev/BioNeuron-Bench/blob/ca37980322dde9d5a35008cf586dfeeacc4800b5/docs/NEC_DISCLOSURES.md) and [source lock](https://github.com/mhrsdev/BioNeuron-Bench/blob/25b0195aec1219d888334c49de2059636efb25b0/bioneuron_bench/nec_disclosure.py) preceded one replay. The [visible report](nec-disclosure-example/report.md), [HTML source](nec-disclosure-example/index.html), [140 trajectory records](nec-disclosure-example/worlds.csv) and [JSON summary](nec-disclosure-example/summary.json) contain no model rerun. The retained compressed file had 9,318,713 bytes and SHA-256 `14f31ddc37ea7e365b9aa0b426f486ce34a5e969177c6906eae2b5dddf551b95`. All 257,380 rows reconciled against the development panel. The full event log remains outside this repository.

B and D recovered 160/160 affected addresses, compared with 0/160 in A, C and S after the fourth rest. The 480 spared addresses were correct throughout these arms at the three probe times. S discarded exactly as many computed rest updates as B applied. The secondary array was allocated even when no rest was scheduled. This comparison isolates access to that backup within this program. On **different worlds**, the [AC1 record](NEC_REPLAY.md) showed that erasing the same secondary slots stopped recovery, and rotating them transferred all 66 changed signs into wrong answers. Neither study measured a model trained without an auxiliary array. Neither establishes a speed advantage or biological recovery.

## Local use

From a source checkout run the following with a fresh output folder and the original complete D2 folder. The CLI accepts only the built-in historical adapter and verifies its local source bytes. Use matching source revision and line endings. The CLI checks files and never imports a submitted implementation. If a complete original folder is unavailable, generate an independent D2 run using the [local procedure](NEC_BNS.md). Its timing, RSS and compressed digest will differ.

```sh
python -B -m unittest discover -s tests -p test_nec_disclosure.py
python -B -m bioneuron_bench.nec_disclosure --d2 d2-local --out md1-local
```

The [Python gate](../bioneuron_bench/nec_disclosure.py) accepts an explicit panel, retained compressed file, declaration and optional independent receipts. For cross-run checking, validate both complete inputs separately before calling the declaration comparison helper. That helper only compares fields. It neither replays files nor verifies the signer's independence. Equal strings cannot authenticate hardware, ownership or the absence of unreported storage. Only predeclared, independently reviewed records with matching machine, model, profile, precision, scalar inventory and custody can be considered for matched review. An unsupported energy reading blocks a combined value. The D2 public interface has no verified energy channel, so this route remains unavailable.

The reader caps compressed input at 64 MiB and each decompressed row at 4,096 bytes. It reads the fixed scheduled row count and checks for trailing data, then rebuilds decisions and counters against the canonical event generator. It does not validate all descriptive rolling fields, sample hidden state, authenticate timing or recover an omitted artifact. A digest records byte identity only. A public panel digest without the corresponding retained bytes cannot clear replay.

## Remaining release gates

| Requirement | Status and evidence |
|---|---|
| Trace reconstruction and protocol checks | Local D2 replay passed. The [independent D2 checker](../audit/nec_bns.py) provides a second reconstruction. [MD1 tests](../tests/test_nec_disclosure.py) include missing, tampered, truncated, unmatched and valid records. |
| Exact storage classification | Reference source uses an [indexed supervised backup](../bioneuron_bench/nec_adapter.py). D2 counted 2,048 + 2,048 array bytes. Scalar and runtime storage were not inventoried then. AC1's separate census cannot fill that gap. |
| Retention, isolation and audit | Unavailable. The original file remains local. There is no independent precommit, signed custody, authenticated storage inventory, inspection of unreported state or isolated judge. |
| Comparable measurements | Unavailable. Hardware identity and timing conditions are incomplete. No metered energy. No accepted cross-regime competition policy. |
| Scientific and coverage review | Unavailable. The [five-stage registration](NEC_BNS.md) and [BNS13 inventory](BNS13_PROTOCOL.md) still require common coverage and held-out confirmation. Scripted operations and [remaining shortcut controls](NEC_CERTIFICATES.md) limit interpretation. |
| Ratification and stable release | Unavailable. Weighting and cap remain disputed, with [synthetic sensitivity](nec-bns-example/report.md) only. No official score or stable promotion is permitted by this companion. |
