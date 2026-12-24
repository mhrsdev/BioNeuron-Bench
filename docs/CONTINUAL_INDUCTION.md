# CL2 • Identifying a hidden law before applying a correction

## Prospective public development study

[CL1](CONTINUAL_EDIT.md) supplied a single fixed rule. This separate study asks whether another labeled example can identify **which of four known laws** a task uses. Identify the law on a new coordinate before revising anything, then measure retention of the direct edit and propagation to a different unlabelled pair. Family selection, explicit storage and binary uncertainty about answerability remain distinct from unconstrained rule learning. No score conversion, sealed evaluation or ranking.

### Synthetic family and ambiguity

Each task has latent row codes a[0…7] and column codes b[0…7]. Set both origins to zero and independently permute 1…7 on each remaining axis. Independently draw h uniform on 0…3 per task. Return

    Q_h(a,b) = (a + b + 2 h (a mod 2)(b mod 2)) mod 8.

The fifteen labelled axis anchors reveal the codes but leave all four laws observationally identical. For any odd/odd pair the four outputs are distinct. Conditional on the anchors and the family, a legal forced guess among those outputs has chance 1/4 (two bits of unobserved law). A uniform guess among all eight values has chance 1/8. A demonstration at a distinct odd/odd pair identifies h uniquely. An odd/even demonstration cannot distinguish the laws. Neither demo coordinate nor edit assignment depends on h. The labels, not the choice of pair, carry the new law information. The edit assigns a different odd code independent of h, with no permutation constraint afterward.

### Fresh paired lifetime generation

For N in 10, 100, 1,000 use worlds 0…19 and NumPy default_rng([861031,N,w,i]) with i = 1 for positive 30-bit task keys drawn one by one without replacement, 2 for codes, 3 for h, 4 for training and immediate probe order, 5 for delayed order. Per task draw a and b via permutation(7)+1. In coordinate order designate the four odd rows as edited, collateral, demo and first-check. Take the four odd columns in order for demo, first-check, near and far. For the nonidentifying control use the first even column above zero in place of the demo column. The fourth odd row's code replaces the edited code on authorized change. Sham rewrites the same value. This identifiable design leaks structural roles. It reveals neither h nor the unreleased answer within the four-way equivalence class.

One model per lifetime in each of four matched combinations (informative vs decoy, change vs sham). Fixed initialization seed 17002. No resets, model seeds derived from data, phase markers or predictions used as feedback. Generate and score the following sequence for each task.

1. Shuffle all 15 anchors with permutation(15) using CL1 order. Predict each answer before teaching.
2. Predict the demonstration, then teach it. Test the never-taught first-check pair without feedback.
3. Predict the previous edited-row anchor. Then teach its new or sham value.
4. Probe the edited anchor, edited-row near pair and collateral near pair in permutation(3) order, without teaching.
5. Only after all tasks, draw a fresh task permutation and for each a fresh permutation(3) of the same direct anchor and two far pairs. No teaching.

Each lifetime has 24N predictions and 17N training calls. Every non-direct query uses a coordinate pair outside training for its task. The near and far columns differ. The near collateral row's code and every other nonedited row stay fixed. No transfer across natural domains is tested.

### Registered procedures

* **select** stores fifteen anchors and one four-bit version mask per key. Eliminate inconsistent h on the demonstration. Answer if the remaining labels agree and abstain otherwise. Unknown anchors abstain.
* **ignore** uses identical storage and inference but consumes the old value when rewriting the edited anchor. The unmodified control sees the same demonstration and writes equally often.
* **fixed** always assumes h=0, updates anchors correctly and does not filter by the demo. Unknown anchors abstain.
* **bounded** uses select with 32 direct-mapped slots, index key modulo 32, evict on write only.
* **exact** memorizes all taught triples, overwrites on correction and abstains on a miss.

A separate structural oracle enumerates counterfactual answers for each unlabelled query with all four h, holding every other latent value fixed. Check that released evidence varies only on the informative demonstration. Require unique identification after the informative demonstration and exactly four possible answers after the decoy. This checks identifiability under a uniform taskwise prior, not cryptographic obscurity. Public code and seeds prevent adversarial certification. No participant receives the oracle, ground truth tables or h.

### Metrics and gates

Report unconditional correct / scheduled (abstentions count as no success), answered / scheduled and selective correct / answered (null if zero), by phase. Include old-answer intrusions separately on changed dependent far queries, direct near-to-far losses among initially correct anchors, explicit state payload excluding Python overhead, prediction and update counts, visible and reply digests and total wall time. Energy unavailable. Primary comparison per size is the paired **informative minus decoy** unconditional first-check success for select minus that difference for fixed, averaged across both change and sham. Secondary contrast compares select versus ignore on changed relative to sham dependent far success under informative support. Use central 95% bootstrap intervals for both contrasts and affected far unconditional success, 5,000 resamples of whole worlds using default_rng([861032,N]).integers(20,size=(5000,20)). Do not treat arms as independent.

Stop on failed oracle or schedule checks, non-identical exposure across procedures, pre-edit dependence on later change, wrong identified select answers, unresolved select guesses, unexpected exact-combination answers or ignored corrections that fail to retain the stale answer under informative support. No change to CL1 or coverage. One deterministic single-thread CPU run with 180 s timeout after independent lock, no tuning. Expose a trusted Python factory for custom local replay.

## Reproduce

Install this development revision, limit numerical libraries to one thread each and use a new local path.

```sh
python -I -B -m bioneuron_bench.continual_induction local-results.json
```

The [aggregate record](extreme-demo/continual-induction.json) lists phase order explicitly. In each world, `correct` and `answered` are vectors in that order. A phase has N trials except axes with 15N. The `rates` triples pool all equal-size worlds per phase and give unconditional success, coverage and conditional success. A null conditional rate means no answer was attempted. The `primary`, `secondary` and `far` triples give the paired mean or rate followed by lower and upper bootstrap endpoints. The direct loss count includes abstentions after a correct direct near probe.

Each task slot charges 4 key bytes, 15 byte-valued anchors and a one-byte law mask. The direct-mapped version reserves 640 bytes. Exact charges 7 bytes per memorized triple and label. The accounting describes compact payload. It excludes Python overhead, executable rules, evaluator state and machine memory. The evaluator buffers delayed queries. One pass through the participant API requires no rewind.

### Local participants

```python
from bioneuron_bench.continual_induction import Selector, evaluate

def factory(seed):
    return Selector("bounded")  # substitute only trusted local code

for info in (True, False):
    for change in (True, False):
        print(evaluate(factory, 100, 0, info, change))
```

Implement `predict((key,row,column))` returning a built-in integer 0…7 or None to abstain, `learn((key,row,column), label)` and `payload_bytes()` returning a nonnegative integer. A factory may raise `bioneuron_bench.api.Unsupported` before the stream to decline a whole lifetime. The decision precedes any release. The visible digest concatenates a little-endian four-byte key followed by one byte each for row, column and release (255 when withheld). Reply hashes use 255 for abstention. The pre hash covers decisions from initial axes through the old anchor prediction, before the revised value is disclosed. Do not use this in-process interface to assess untrusted code.

## Outcome

At 1,000 tasks the full selector answered every novel first-check question correctly with informative support. With the decoy it **answered none**, so its conditional accuracy there is undefined. The fixed h=0 prior answered every time and succeeded on 25.09% in either condition. That is consistent with choosing one of four possible answers. The informative case checks identification before any change. A correct answer at this stage alone says nothing about retaining a later correction.

| Tasks | Changed far queries | Fixed-prior success | Bounded successes / scheduled | Bounded 95% interval | Direct losses after a correct near answer |
|---|---:|---:|---:|---:|---:|
| 10 | 200 | 23.50% | 175/200 | 83.00–91.50% | 25 |
| 100 | 2,000 | 24.60% | 615/2,000 | 30.45–31.05% | 1,385 |
| 1,000 | 20,000 | 25.09% | 640/20,000 | 3.20–3.20% | 19,360 |

The table uses informative support and changed anchors. The bounded selector answered correctly whenever it answered. Its 1,000-task success rate of **3.20%** reflects 32 retained tasks per world. Every slot was occupied in all 20 worlds, so the resampled interval collapsed. A small selective-error rate alone would hide the missing 96.80%. Elapsed time and overwrites were not isolated.

* The full selector was correct throughout the informative dependent probes. Under the decoy it declined those probes while still retaining the direct answer. The exact lookup retained the direct answer in both conditions but never attempted the novel combinations.
* The ignore control identified the law correctly. Under informative support it still produced the stale value on every changed dependent far query, including all 20,000 such queries at 1,000 tasks. Its collateral answers were intact. Under sham feedback it answered the same affected far combinations correctly.
* Both registered contrasts were +1.00 [1.00, 1.00] at each size. The primary contrast counts abstention as no success and the fixed procedure never changes its choice of h. The secondary contrast deliberately opposes an updating rule to one that ignores the edit. These extremes follow from the family and scoring definitions. They validate the control logic and cannot establish broad reasoning, calibrated confidence, or an advantage over a different learning algorithm.

With 1,000 tasks the compact state estimates were 20,000 bytes for the full selector, 640 for the bounded selector and 112,000 for exact lookup. The registered panel used 10,656,000 prediction calls and 7,548,000 feedback calls. Single-thread elapsed time including generation and bootstrap was 54.56 s, excluding startup and result encoding. These are workload counts. The arms reuse each underlying world.

Protocol `3c592b48c1a02d4dd5d5e1c6ecfd8cf4493a5f96`, source `4ad069ff3c029cfdec57fc2ef414584ca1ab3043`, original receipt SHA-256 `fa0aff130d4b14098a227bc3bbcbf1e77b2a98c448f314855a0ca791e20a1cf3`.

[Independent verification](../audit/induction.py) uses closed-form predictions from the latent tables and the last occupant of each slot. Run `python -I -B audit/induction.py` to check the archived evidence and intervals.
