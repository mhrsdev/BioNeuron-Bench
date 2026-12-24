# RG1 · Offline D2 and MD1 receipt validation

Engineering registration only. No award, points, promotion, hidden panel, ranking or change to D1, D2 or MD1. The [earlier development gate](../bioneuron_bench/admission.py) covers another inventory. [D2](NEC_BNS.md) and [MD1](NEC_DISCLOSURES.md) check internal consistency and replay locally retained events. Their self-issued receipt constructors do not authenticate an independent observer.

## Review boundary

The relying party obtains a trust file **outside** the bundle and its SHA-256 through an independently authenticated channel. Pin one run ID, scope (fixture or review), implementation, exact signed commitment envelope digest, freeze time and two distinct named authorities with distinct Ed25519 public keys. Reject actor and key reuse. The registrar signs the prospective inputs. The reviewer separately signs the closure including the preceding commitment, resulting artifacts, timing and resource receipt. Verify canonical typed messages with the [cryptography Ed25519 interface](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/). No signing service or private key is distributed. No automatic key discovery. The test factory generates ephemeral keys in memory for public synthetic fixtures only.

Require an externally pinned freeze before start and strictly increasing start, finish and review times. Verify elapsed duration fits inside the claimed interval. This attests what the authorities signed. It does not prove chronology, independence of human operators, integrity of the executing host, truthful accounting, key custody or anti-replay across processes. Never accept a participant-chosen trust file and pin as independent accreditation.

## Frozen gates

* Fixed bounded file inventory, no executable input, no links, no unknown files or duplicate JSON fields. Reject malformed signatures, digest mismatch, mixed roles, versions, runs, scopes or receipts. Hash exact bytes and parse a consistent read snapshot.
* Require full D1 submission, plan and review, D2 panel, commitment and receipt, MD1 declaration, commitment and receipt, plus the original compressed judge trace. Reuse D2 arithmetic, profile checks and MD1 replay. No reimplementation of their scores. Require matching model, class, policy, precision, runtime, hardware identity, exact memory regime, positive scalar inventory and retained judge custody.
* Bind the resource report to observed stage counts, operations, managed time, resident bytes, RSS, run duration, budgets, exact environment and custody. Require consistency with the applied limits. Distinguish D1 measurements from D2 workload values. Do not backfill missing NEC energy from unrelated measurements.
* Emit only validation status, controlled failure messages, public receipt digests, blockers and resource summaries. Nonzero exit for failed verification **and** any release blockers. D2 has no audited energy channel and lacks complete adjudication, so even the fully consistent fixture must result in a blocked release. The separate fixture harness may return success when the expected blocks are verified.
* Positive and negative controls include independent test authorities, role swaps, duplicate keys, unsigned replacement, broken sequencing and time order, stale pins, file substitution, mismatched policy, memory declaration and budget evidence, broken source binding, missing dependencies and incomplete evidence. Use one bounded all-synthetic end-to-end case with the public generator, generated constant responses and the existing arithmetic fixture. No participant or sealed inputs. One numerical thread and 240-second outer watchdog. CI may replay. Only synthetic identities and temporary disposable keys are permitted in tests. No production trust material or fabricated claims of review.

The gate is additive and local. No route enables official results. Institutional custody, externally checked meters, isolation, full coverage and scientific ratification remain prerequisites outside this validator.

## Running RG1

Use the optional gate dependencies in an isolated installation. Provide a new output directory, not the bundle itself. This command verifies local evidence only. There is no download, code import from the evidence directory, credential import from the participant or automatic upload.

```sh
python -m pip install '.[gate]'
python -B -m bioneuron_bench.nec_release --bundle evidence --trust policy/trust.json --pin "$APPROVED_TRUST_SHA256" --out check-01
```

Obtain the pin separately from a trusted registry. It covers the exact bytes of the small external trust file. Do not calculate a pin from a file handed to you with the evidence. The paths must resolve to regular local files without links. The package and interpreter must themselves be trusted and installed separately from participant content. Use a read-only input area with stable permissions, no concurrent writers, a private temporary directory and a bounded process. Expect nonzero exit codes.

| Exit | Meaning |
|---|---|
| 2 | Rejected. Check the reported gate, dependency installation, output destination and argument syntax. No release. |
| 3 | Both receipts and the replay passed their consistency checks. Release remains blocked. |
| 0 | No success route for release validation. Standard CLI help is informational. |

Fresh report locations contain `report.json` and `report.md` when writable. Reject a missing report or any other process failure. Always inspect the scope. A valid fixture is still a fixture. A fresh output path matters because the command refuses to overwrite existing verdicts.

### Input inventory

The [validator](../bioneuron_bench/nec_release.py) consumes one flat directory with **exactly** the following files. D1 input is the existing full inventory even in arithmetic-only fixtures. The retained D2 file is the original compressed event stream, not its public stage summary. A historical D2 demonstration cannot be retroactively converted to independently reviewed data.

| Role | Exact files |
|---|---|
| Prospective input hashes | `base_plan.json`, `d2_plan.json`, `memory_plan.json`, `declaration.json` |
| Closure hashes | `submission.json`, `base_review.json`, `panel.json`, `d2_review.json`, `memory_review.json`, `trace.jsonl.gz` |
| Signed envelopes | `commit.json`, `closure.json` |

Each authority is represented by an `id` (lowercase ASCII identifier) and `key` (raw 32-byte public key in lowercase hex). The external trust document has fields `version` (RG1-draft), `scope` (fixture or review), `run` (unique 64-character lowercase hex identifier), `registrar`, `reviewer`, `implementation`, `freeze` and `commit_sha256`. Use the exact [implementation digest function](../bioneuron_bench/nec_release.py) in the independently installed package. It commits to the evaluator files and D1 schemas, without covering the whole host, dependencies or its supply chain. Differences in line endings affect these byte hashes. Register only an approved build.

The `claims` helper defines both exact messages. The baseline receipt reviewer must match the reviewer identifier. Times are positive integer seconds on a common clock. The closure declares start, finish and review in that order after freeze. Each signed document contains a claim and its 64-byte signature in lowercase hex. Sign only the output of `message(claim)`, which binds a protocol prefix and canonical JSON. Closure references the exact previous envelope. Public helper functions define expected contents, not independent custody. A new run requires a new independent commitment.

## Reproduction and checks

Run the [unit and CLI checks](../tests/test_nec_release.py) from a checkout with the optional gate dependency installed. The full case writes disposable evidence into a temporary directory, invokes the real CLI twice, and deletes its own fixtures on exit. No real keys, supplied responses or measured submissions are required.

```sh
RG1_FULL_FIXTURE=1 python -B -m unittest discover -s tests -p test_nec_release.py -v
```

PowerShell equivalent in a fresh session:

```powershell
$env:RG1_FULL_FIXTURE = '1'
python -B -m unittest discover -s tests -p test_nec_release.py -v
```

The [registration](https://github.com/mhrsdev/BioNeuron-Bench/blob/88a42f416b48c41d4b5619b21667e85aa8a0f249/docs/NEC_RELEASE_GATE.md) and [validator source](https://github.com/mhrsdev/BioNeuron-Bench/blob/4a91d5aa17f0aabf5e2411968fd3623b6c5383a3/bioneuron_bench/nec_release.py) preceded the integration check. The first full fixture was rejected. A direct diagnostic traced the rejection to its placeholder precision string conflicting with the base plan's float64 value. The [fixture-only correction](https://github.com/mhrsdev/BioNeuron-Bench/blob/83b019e459051c4d46edae9f1e46a6d365ff1c3a/tests/nec_release_fixture.py) takes precision directly from that plan. No gate or scoring logic was relaxed.

The corrected run passed seven tests in 14.604 seconds on the development machine. The 257,380-row synthetic CLI case returned exit 3 with verified receipts, null candidate and blocked release. Replacing the memory precommit without a corresponding independent closure returned exit 2. The numerical values in the constructed cost and response records exercise consistency checks only. They are not model measurements. The tests that require the optional library skip when it is unavailable. The validator instead rejects the request. Check for skips before claiming full coverage.

A [separate envelope check](../tests/test_rg1_audit.py) constructs the two typed messages independently using temporary test identities. It confirms that correctly signed placeholder artifacts still fail the evidence stage. Run `python -B -m unittest discover -s tests -p test_rg1_audit.py -v` with the same dependency. This verifies format interoperability and the separation of provenance from scientific evidence. No external authority took part.

## Candidate preflight

Run the [preflight](../audit/candidate_preflight.py) in a trusted isolated environment with the reviewed installed wheel, signature dependency and checkout. It binds [BI1](BUILD_IDENTITY.md), [SC1](RELEASE_SCOPE.md), the D1 and D2 identity, memory replay and signed RG1 review in one invocation.

An independent reviewer supplies a JSON object with exactly five lowercase SHA-256 digests and authenticates the hash of its exact bytes out of band. Use BI1's `build_sha256` and `scope_sha256`, the RG1 trust file hash `trust_sha256`, the canonical D2 identity digest `identity_sha256` from RG1 resources (model, machine and profile), and the exact signed closure digest `review_sha256`.

```sh
python -I -B audit/candidate_preflight.py --plan approved.json --expect "$PLAN_SHA256" --trust trust.json --bundle bundle
```

Fixture scope, substituted receipts, identity or build mismatch, evidence drift and rejected RG1 inputs exit 2. A matched review exits **3** and preserves every blocker. There is no release-success exit. The current public matrix records zero of 2,220 adjudicated replicates. This post-review binding cannot establish operator independence, calibration or energy measurements.
