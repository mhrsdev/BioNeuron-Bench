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
