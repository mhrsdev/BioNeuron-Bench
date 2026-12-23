# Independent NEC-D1 evidence checks

The [public example](nec-example/summary.json) passes **development arithmetic checks only**. The [protocol](NEC.md) was frozen at c27ac69, the tested runner at 7cdc5b2, and the [initial receipt](NEC_RESULTS.md) at 7777124. No change to BNS or RC scores follows.

To check a fresh run from a source checkout, follow the [guide](NEC_GUIDE.md) and keep the complete output together.

```sh
python -m bioneuron_bench.nec --out nec-check-01
python -m audit.nec nec-check-01
python -m unittest discover -s tests -p "test_nec*.py"
```

The [reviewer](../audit/nec.py) imports no runner or model. It reads the local trace, worlds and summary, checks their linked digests and rebuilds correctness from decisions, refusals and targets. It checks the arm and stage clocks, dose schedule, absence of feedback on anchors and absence of observations during rest. The [tests](../tests/test_nec_audit.py) intentionally alter clocks, feedback, gains, probability ranges, decisions and each component. The original trace stays outside the repository. Compare the [receipt](nec-example/manifest.json) only with the original outputs. Latency and memory fields vary on reruns, changing the hashes.

On the full D1 example, all 80 trajectories and 400 stage reports passed. These contain 101,600 scored decisions, 2,560 rest ticks and 3,840 dose ticks. Equal-world accuracy under rehearsal improved by 1.939 percentage points with a paired descriptive 95% interval of 1.873 to 2.006. The gain effect on accuracy and the accuracy interaction were each zero. The confidence term moved despite unchanged choices. The verifier recovers all ten candidate components and the three matched contrasts on accuracy and points.

Unsigned hashes establish consistency within the folder. A party controlling the whole folder could replace both records and hashes. The trace does not reconstruct undisclosed model state or hardware power, and matched event signatures cannot certify the absence of hidden communication. A trusted interpreter can recognize some invalid requests from syntax or length. The deliberately preserved supervised trace makes the fault recoverable. Do not infer biological validity, general memory capacity or a competitive ranking from these controls.
