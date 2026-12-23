# EM1 · External process metering for development

Registration. The [stream engine](../bioneuron_bench/engine.py) has in-process CPU time and sampled RSS. [D2](NEC_BNS.md) separates timed events and logical costs. [MD1](NEC_DISCLOSURES.md) distinguishes auxiliary storage, and [RG1](NEC_RELEASE_GATE.md) authenticates supplied receipts under externally pinned keys. None of those substitutes for a parent process observing the evaluator. EM1 measures fresh processes without modifying participant evidence. No scores, thresholds, energy estimates or releases.

## Frozen workloads

Launch fixed trusted package code through the current Python interpreter in isolated mode, single numerical thread, no shell. No user-selected executable, model file or import. On this host perform five blocks. In each block rotate the order of idle, CPU, resident-memory and NEC by one place from the preceding block. Fresh interpreter each time. Load the same workload modules before every ready barrier. No discarded warm-up. Run one block at a time, no host clock, frequency, priority, affinity, driver or power changes. Host order and competing activity are limitations.

* Idle waits 150 ms. CPU hashes a fixed 1 MiB buffer 256 times, verifying the fixed work count. Resident memory allocates 32 MiB, touches one byte per 4096 bytes and retains it through at least 150 ms. All three are local sensitivity checks. Require median paired CPU minus idle process time ≥20 ms and median resident-minus-idle sampled RSS growth ≥16 MiB. These are coarse instrumentation checks, not accuracy standards. Flag a failing host, preserve its evidence, never tune on it.
* NEC runs public D2 worlds 160–164, arms A then B per world, all five stages and the original adapter. Include event generation, execution, digest and behavior checking in the work window. Exclude the D2 compressed archive, MD1 replay, sensitivity analysis and report export. Keep the exact observation count, charged operations and behavior digest. Require equality across repetitions. This is a fixed timing subset, never a substitute for complete D2.
* A separate optional single child runs the RG1 receipt verifier on an external, pinned synthetic bundle using the existing test factory. Accept only its verified-but-blocked fixture result. This is verifier overhead including temporary evidence replay. Do not use it as a participant cost, add it to NEC, or compare magnitudes across workloads. No real credentials, submissions or sealed inputs.

## Boundaries and acceptance

Record wall time in the parent using a monotonic clock from before spawn to process exit and separately from releasing the ready barrier through receipt of completion. Include synchronization latency. Sample the one direct child with psutil at a nominal 5 ms cadence and at both work barriers. Record actual sample count and maximum gap. Record RSS at ready, work peak including ready, end and sampled process peak through the completion barrier. Growth is sampled work peak minus ready RSS, not an allocation count. Separately record OS lifetime high-water through completion when available. Report child user and kernel CPU deltas across work barriers, cumulative CPU through completion, work I/O byte deltas if supported and parent process CPU over the launch. Do not infer energy from times or CPU utilization. Energy, GPU counters, exact learner-only allocation and hardware operation counts remain unavailable.

Reject missing required samples, malformed results, negative counter deltas, child error, timeout, observed descendants, sampled RSS ≥512 MiB or inconsistent workload receipts. Use a 180 s external watchdog for all primary measurements. No retained background child. Test resource boundaries with synthetic adverse fixtures, then lock source before actual measurements. Report all repetitions and median/range summaries, paired controls and implementation digest in public JSON, CSV, HTML and Markdown. Keep release and efficiency gates closed. Comparisons are limited to the same execution context and cannot correct for clock granularity, filesystem caches, contention, unobserved transients or worker tampering. This is not sandboxing.

## Windows launch check

The [initial source](https://github.com/mhrsdev/BioNeuron-Bench/blob/e53e1dd8f72ddc3a074dcb6db3355df8c1ba721e/bioneuron_bench/nec_meter.py) rejected the first Windows idle launch before the ready barrier. The registered no-descendant guard detected a separate process. A PID-only check confirmed that the virtual-environment launcher spawned the actual interpreter while the base interpreter executed directly. No workload was released, no timings were retained and no verifier ran in this attempt. The failed invocation took about five seconds including generation of the temporary RG1 fixture.

The correction uses the same base Python executable on Windows virtual environments with isolated mode, bytecode writes disabled and automatic site loading disabled. Only the active environment's verified package directory and the same trusted project are added. It refuses divergent environment paths. A ready receipt must match the launched PID, interpreter identity and version, platform, package versions and evaluator source digest. The descendant guard remains in effect. A separate inert process fixture verifies the identity and absence of descendants. The same registered workloads and acceptance criteria apply after this correction.

## Results on one Windows host

[Registration 38ec927](https://github.com/mhrsdev/BioNeuron-Bench/blob/38ec927a5a1aca63cac3faf25e8f250d0c797584/docs/NEC_METER.md) and the [corrected source 93f610f](https://github.com/mhrsdev/BioNeuron-Bench/blob/93f610fde0d2824ccb5da5c3106cdcea19d2886d/bioneuron_bench/nec_meter.py) preceded the completed run. All five off-panel tests passed including the isolated child identity check. The [report](nec-meter-example/report.md), [HTML source](nec-meter-example/index.html), [trial rows](nec-meter-example/trials.csv) and [JSON receipts](nec-meter-example/meter.json) retain the full result.

Both coarse controls passed. The median CPU increase against idle was 0.125 seconds. The resident growth increase was 33,558,528 bytes, 4,096 bytes above the intended 32 MiB allocation. These deltas are checks of sensitivity in this session, not a correction to subtract from other workloads.

All five NEC repetitions had the same behavior digest, 18,430 ticks including 18,100 live observations and 121,842 modeled operations per repetition. Median work duration was 466.22 ms (453.39–491.60 ms), with 0.4375 CPU seconds. Median setup time to release was 509.48 ms and median spawn-to-exit duration 1,023.06 ms. Separate medians need not sum. Median ready RSS was 41,902,080 bytes and median sampled process peak was 50,155,520 bytes. These include the runtime, solver, schedule and judge. The measurements cannot establish the standalone latency or memory size of a submitted model.

**Sampling missed an important peak.** One separate synthetic verifier processed 257,380 rows. Work took 10.56 s, child CPU was 10.50 s, and release remained blocked. Sampled peak RSS was 106,643,456 bytes, compared with the OS lifetime high-water of 125,251,584 bytes at completion. The difference was 18,608,128 bytes (14.9% of the latter). A sampled peak alone is unsuitable for certifying hard limits. A high-water value covers the process lifetime and cannot identify which work phase produced a spike.

The observer was expensive. Median parent CPU time over an NEC launch was 0.750 s and it used 8.422 s for the separate verifier. This is independent of the child CPU measurement and includes polling and descendant checks. There was no uninstrumented matched trial to identify the timing distortion. Median maximum sample gap on NEC was 23.31 ms, reaching 27.14 ms, and the verifier's maximum gap was 40.23 ms. A requested 5 ms sleep thus did not deliver 5 ms sampling. The worker and observer can run concurrently even with one numerical thread. The observed RSS limit and sampled child list cannot enforce containment between samples.

No process-attributed energy meter was available in this protocol. CPU time, machine-wide power counters and wall time cannot supply that measurement. Hardware energy, learner attribution, external custody and isolation remain [release blockers](NEC_RELEASE_GATE.md). No result enters the BNS calculation or replaces a signed resource receipt.

## Reproduction

Use the trusted package in an isolated current environment. Set numeric thread limits to one and apply an outer 180-second timeout. For the default registered NEC and controls only:

```sh
python -B -m unittest discover -s tests -p test_nec_meter.py
python -B -m bioneuron_bench.nec_meter --out em1-local
```

To run all five blocks plus the optional verifier in a single invocation, use the gate extra and the [synthetic test fixture](../tests/nec_release_fixture.py) from the same checkout. This example constructs local throwaway test identities. They never represent independent production approval.

```python
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, "tests")
from nec_release_fixture import build, save

with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    folder, policy, pin = save(root, *build(root))
    subprocess.run([
        sys.executable, "-B", "-m", "bioneuron_bench.nec_meter",
        "--out", "em1-with-verifier", "--bundle", str(folder),
        "--trust", str(policy), "--pin", pin,
    ], timeout=180, check=True)
```

The launch identity covers the interpreter implementation, exact version, platform, NumPy and psutil versions and the declared source digest. It does not attest the full machine or package supply chain. The digest of a newly created verifier fixture will differ because the test keys and signatures are fresh. Compare NEC behavior within and across matched runs separately from costs. CSV empty cells represent unavailable counters. A failed sensitivity check writes a flagged report and exits nonzero. Other hard failures can stop before export. Retain their diagnostics and never treat a missing report as a successful check.
