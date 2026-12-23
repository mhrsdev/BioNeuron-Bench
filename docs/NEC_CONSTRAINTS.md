# NS2 · Matched three-relation feasibility pilot

Public development registration. This bounded diagnostic replaces the constraint family only in a separate experiment. [NS1](NEC_SHORTCUT.md), D1, A0 and released scores stay unchanged. The NS1 serialization finding motivates the design, but the tasks differ and any comparison is descriptive.

## Fixed construction

A badge has a color a, shape b and symbol c, each numbered 0–3. Three visible relations require b = p(a), c = q(b), a = r(c). Each relation is one of the 24 permutations of 0–3 in lexicographic order, with decimal codes 10–33. Every compact ASCII observation has form `["cycle",[10,10,10]]` with three two-digit codes. A single feasible badge is answerable. Zero badges are inconsistent and exactly two are underspecified. Detect either unresolved state as positive. No status, assignment, seed, pairing or feedback accompanies a check query.

For each desired return map t, enumerate all 576 ordered (p,q) and set r so r(q(p(a))) = t(a) for all a. The generator derives labels and complete assignments by following fixed colors of t. The control independently enumerates all 64 badges against only the three decoded relations. Require exact assignment-set equality. With t fixed, specifying any two relations uniquely determines the third. Every pair and single field must therefore have identical normalized frequencies within each status. Check this exhaustively along with template, byte length and arity. For each (p,q) the eight observations differ only in r. Measure whether **both** decisions are correct over all 4 × 4 answerable/unresolved pairs per (p,q). No control gets a pair ID.

## Exposure and controls

Public worlds 40–59 fit, 60–79 check. In lexical order within each fixed color, put its first unique map in fit and its second in check. Split each of the remaining pools by alternating index starting with fit. They are the six odd derangements, three even derangements and six two-fixed-color maps. Use NumPy default_rng([61040, world]) to choose one odd and one even derangement and two distinct two-fixed-color maps in the appropriate split. Include the four unique maps, concatenate blocks in that order with the unique maps first and shuffle rows uniformly. Each world has 4,608 rows, half unique, one quarter inconsistent and one quarter underspecified. Verify unique rows within each world and zero overlap of ordered triples across splits. Reuse across worlds within a split is intentional. Independent presentation and sampling draws do not give independent semantic populations.

For each feature separately fit a frequency lookup on all fit rows. Predict unresolved only for strictly more positives than negatives, default answerable for ties and unseen. Freeze all controls before check. Features are opcode, compact length, arity, each field, all three pairs separately, pairwise comparison signs jointly, unordered sorted triple, full ordered triple, per-edge fixed-point counts jointly, product parity of all three permutations, presentation index, and index modulo 8. Presentation index is a public running counter only. In addition to the exhaustive solver, run a causal omission check by dropping each relation independently. Require four feasible badges and hence no unique answer in every such case.

## Gates and reporting

Before opening check outcomes lock protocol, then implementation and off-panel tests. Use one CPU thread with numerical libraries capped at one, 180 s timeout and 512 MiB sampled RSS guard. Record wall time, sampled process peak, fitted lookup slots and observation hashes. Energy unavailable. Save per-world integer counts, balanced accuracy (BA), specificity for unique cases, sensitivities for each unresolved subtype, matched both-correct fraction and signed 2 BA − 1. Report mean and descriptive 95% percentile bootstrap over the 20 check worlds with the existing interval routine, keeping pairs together. Intervals condition on these pools and fitted controls. No leaderboard claim.

Exact marginal and solver gates are mandatory. Flag secondary shortcuts at ≥55% mean BA, or ≤45% in the reverse direction. Report every control regardless of flag and do not tune. Parity uses all three fields and relation semantics, so its success would show a partial reasoning shortcut even with perfect pair balance. Exact single/pair matching cannot rule out higher-order cues or imply general reasoning. No hidden evaluations, new score or release.


## Observed results

[Registration 4151ff0](https://github.com/mhrsdev/BioNeuron-Bench/blob/4151ff056bb0858111af7ab2aee1bab4f2be32d9/docs/NEC_CONSTRAINTS.md) preceded [source lock a1cdfd5](https://github.com/mhrsdev/BioNeuron-Bench/blob/a1cdfd50dafc9f7d2a9caf90f6b19b127bae41b1/bioneuron_bench/nec_constraints.py). The [evidence](nec-constraints.json) contains 20 check worlds with 92,160 presentations after 92,160 fit presentations. There were 6,912 distinct ordered fit triples and 6,336 distinct ordered check triples with no overlap. The 92,160 check presentations reuse relations from a small family. They include 46,080 unique-answer cases, 23,040 inconsistent and 23,040 two-answer cases. The 184,320 check pairs share observations.

All values below are percentages. Specificity is the fraction of unique-answer cases accepted. The next two columns show rejection rates by number of feasible badges. Both measures correct classification of both members of a matched pair. The confidence intervals describe variation in world means with the finite relation pools held fixed.

| Frozen control | BA [95%] | Specificity | Reject 0 | Reject 2 | Both |
|---|---:|---:|---:|---:|---:|
| Opcode, bytes or arity, separately | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Each single field and each pair, separately | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Ordered triple lookup | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Comparison signs | 48.63 [48.38, 48.86] | 61.59 | 35.73 | 35.59 | 16.69 |
| Presentation index | 49.95 [49.58, 50.31] | 58.76 | 40.86 | 41.41 | 24.14 |
| Index modulo 8 | 50.10 [49.80, 50.39] | 62.60 | 37.57 | 37.64 | 23.50 |
| Unordered triple lookup | 83.59 [83.39, 83.80] | 90.45 | 68.44 | 85.03 | 69.34 |
| Fixed-point counts per edge | 67.14 [67.14, 67.14] | 73.44 | 51.91 | 69.79 | 46.92 |
| Combined parity | 87.50 [87.50, 87.50] | 100 | 50 | 100 | 75 |
| Exhaustive solver | 100 [100, 100] | 100 | 100 | 100 | 100 |

**The marginal checks passed. Three shortcuts still passed the warning threshold.** Single and pair lookups saw tied counts, and the ordered triple lookup saw no familiar keys. Their default decisions accepted every case. The solver matched every satisfying assignment in both splits, and every two-relation subset admitted exactly four assignments.

All one-solution return maps are even three-cycles. Two-solution maps are odd transpositions. Half of the inconsistent cases are odd four-cycles and half are even double swaps. Consequently, rejecting odd parity identifies all underspecified and half of inconsistent cases. This uses a valid necessary condition for uniqueness, with only two lookup entries. It does not recover the badge. Likewise, the three local fixed-point counts retain partial information without testing joint satisfiability.

The unordered control uses only the sorted codes, ignoring the semantics and order of the relations. Its 2,368 fitted keys can recur in a different order at check time. Cyclic rotations of an ordered triple preserve solution count. Holding out ordered triples alone leaves this route open. Comparison signs also showed a small negative shift below chance, short of the registered directional warning threshold.

The pilot resolves the narrow length and pair cues for this construction only. It cannot establish general uncertainty detection or support a replacement score. A future assessment would need to separate whole unordered families and address parity across outcomes, then recheck all marginals. Simply reweighting the current pools cannot give a unique solution with odd parity. No such follow-up was measured.

## Reproduction

Run from a source checkout on one CPU thread with OpenBLAS, MKL and OpenMP limited to one thread. Supply a new output filename. Four off-panel tests passed. The measurement used 2.86 seconds of wall time through summary calculation and a peak sampled process RSS of 47,591,424 bytes. Timing and RSS vary across runs. Compare the observation hashes, fitted slot counts and all world results in the JSON.

```sh
python -B -m unittest discover -s tests -p test_nec_constraints.py
python -B -m bioneuron_bench.nec_constraints --out ns2-local.json
```

The [independent audit](../audit/nec_constraints.py) enumerates the ordered triples from scratch, verifies all 40 observation hashes and the fit/check partition, and rebuilds all 16 controls including both-correct counts. Run `python -B -m audit.nec_constraints docs/nec-constraints.json`. It verifies the recorded solver's both-correct count using the known fixed-point classes. The runner separately verifies assignment sets and omitted relations.
