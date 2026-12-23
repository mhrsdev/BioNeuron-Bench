# NS3 · Three candidate lists

Independent diagnostic on public synthetic data. This changes the kind of constraint and the split, leaving [NS2](NEC_CONSTRAINTS.md), all original tasks and all scores untouched. No hidden data or external models. Hypothesis: holding out entire unordered families and matching every pair removes several format shortcuts but may leave joint tests cheaper than recovering an answer.

## Task and construction

There are eight objects numbered 0–7. Each visible clue lists exactly four allowed objects. All three clues must hold. Return a unique object when possible. For detection, count zero (inconsistent) or two (underspecified) feasible objects as unresolved. Compact ASCII wire example `["pick",[[0,1,2,3],[0,1,4,5],[0,2,4,6]]]`. Lists are sorted, their order varies. No padding, relation codebook, pairing, labels, public seed, frame or generator coordinates accompany a check question.

Each block assigns the objects bijectively to the eight possible triples of binary attributes (a,b,c), in lexical coordinate order. Construct three tests from a, b and a XOR b, respectively. Independently toggle each by XOR with c or leave it alone. Independently choose which binary result each clue allows. Emit the eight toggle combinations × eight allowed-value vectors × six clue orders, 384 rows. In each toggle cube, changing any one toggle changes answerability. With an odd toggle count, the three results determine c by their joint parity, then a and b. With an even count, only even-parity results are possible and both c values work. Derive the exact answer sets using these equations, independently enumerate all eight objects against the visible lists and require equality. Dropping any clue must leave exactly two candidates.

Require within each block and world 192 unique answers, 96 inconsistent and 96 underspecified per block. Each object must occur equally often as the unique answer. Compare exact normalized counts for each individual list and ordered pair of lists in every position across all three statuses. The third allowed value can always choose either parity, and the third toggle can always choose either dependence state. Verify fixed wire length, opcode, arity, distinct rows, pair intersection size and these marginal invariants exhaustively.

## Allocation and exposure

Represent each clue by the smaller of its eight-bit membership mask and the complementary mask (bit i for object i). Sort the three representatives. All orders, complements and combinations of these operations share one family. Using NumPy default_rng(81630), shuffle the lexicographic list of 8! object assignments once. Greedily keep the first 12 blocks sharing no family with any previously kept block. Stop and report failure if unavailable. Alternate retained blocks between fit and check starting with fit. Require zero family and exact wire overlap. No choice based on control outcomes.

Fresh worlds 80–99 fit and 100–119 check. Per world use default_rng([81630, world]) to sample four of its six blocks without replacement and randomly interleave all 1,536 observations. Shared blocks recur within a split. These are independent presentation and selection draws from small fixed pools. No assumption of semantic independence across worlds. Hold all check outcomes until source and off-panel tests are locked. No feedback in check, no second run or tuning.

## Fixed diagnostics

Fit one count lookup per feature using all fit presentations. Predict unresolved only on a strict unresolved majority, with answerable as the default for ties and unseen keys. Test each of the following.

* Opcode, bytes, arity, each list alone, each pair separately, ordered triple, sorted triple, family, presentation index, index modulo 8.
* Lexical rank permutation of the three lists, its inversion parity, inversion parity of the flattened twelve object IDs (strict comparisons), parity of the sum of all IDs, tuple of per-list sum parities, tuple of permutation parities from placing each sorted list before its sorted complement.
* Sorted counts of occurrences per object including absent objects, union size, and number of distinct three-clue membership patterns over the eight objects. These three joint controls deliberately test partial solution strategies. They see neither the correct object nor the latent toggles.
* A positive solver directly checks every object against each visible list. Separately verify its complete answer sets and each leave-one-out result.

Report integer counts per check world, unique specificity and both unresolved sensitivities, BA, signed 2 BA − 1 and fraction of matched pairs with **both** correct. Pair the two values of each of the three toggles with everything else held fixed, 576 edges per block. Report 95% descriptive bootstrap intervals across 20 check worlds via the existing interval function, conditional on fixed pools and fitted lookups. Flag secondary probes with mean BA at least 55% or at most 45%. No claim of general reasoning even if every control fails. Complete semantic shortcuts, if present, are distinct from serialization leaks.

Use one CPU thread with numerical libraries limited to one, 180 s timeout and 512 MiB sampled RSS guard. Record wall seconds, sampled peak RSS, fit slots, block IDs, exposure and wire digests. Energy unavailable. No repeat of prior studies.


## Observed results

[Registration 0987d38](https://github.com/mhrsdev/BioNeuron-Bench/blob/0987d38ce3cbb7692acb9927b6e7981bf08ea440/docs/NEC_MATCHING.md) and [source 27dcff0](https://github.com/mhrsdev/BioNeuron-Bench/blob/27dcff0ce4e88cc8bdf8314ef0696768a6d7bb81/bioneuron_bench/nec_matching.py) preceded this single run. The [world records](nec-matching.json) include all six blocks of each split. Each split covers 48 families, 384 unordered triples and 2,304 distinct ordered observations in 30,720 presentations. None of these three keys recur across splits. There are 15,360 unique-answer, 7,680 inconsistent and 7,680 underspecified check presentations. The 46,080 matched check pairs share observations.

All values below are percentages. Accept 1 is specificity, Reject 0 and Reject 2 are sensitivities. Both requires correct classification at both ends of a single toggle change. Rows grouping controls show the same metrics for each control individually.

| Frozen probe | BA [95%] | Accept 1 | Reject 0 | Reject 2 | Both |
|---|---:|---:|---:|---:|---:|
| Opcode, length, arity | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Each list, each pair | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Ordered, unordered, family | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Rank, rank parity, flattened inversion parity | 50 [50, 50] | 100 | 0 | 0 | 0 |
| Index | 50.14 [49.73, 50.55] | 58.61 | 41.48 | 41.88 | 24.44 |
| Index modulo 8 | 49.52 [48.86, 50.20] | 49.52 | 49.43 | 49.61 | 24.39 |
| Total ID parity, list sum parities, list permutation parities | 66.88 [63.75, 70.00] | 33.75 | 100 | 100 | 33.75 |
| Occurrence counts, union size, distinct membership patterns | 100 [100, 100] | 100 | 100 | 100 | 100 |
| Exhaustive solver | 100 [100, 100] | 100 | 100 | 100 | 100 |

**Family exclusion held. Joint arithmetic cues remain.** The held-out unordered lookup always used its unseen-key default. This removes that specific memorization route. All one-list and two-list counts matched exactly and their classifiers likewise accepted everything.

For an unresolved case the three list predicates depend on only two independent binary attributes. Every object occurs either an even number of times or every object occurs an odd number of times. The total ID sum is therefore even, since 0 through 7 sum to 28. Odd totals certify some unique cases, with coverage depending on object naming. For an individual sorted list followed by its sorted complement, the inversion count equals the list sum minus (0 + 1 + 2 + 3). Its parity carries the same information as the list sum. These probes share a cue and are not independent confirmations.

**The perfect joint controls compute valid equivalent detection tests.** Inclusion–exclusion gives union size = 3 × 4 − 3 × 2 + intersection size = 6 + intersection size. Sorted occurrence counts reveal the intersection by counting entries equal to three. The number of distinct membership patterns is eight for independent predicates and four otherwise. Each route can detect answerability without naming the unique object. The solver recovered the complete feasible sets for every case. Each omission left exactly two candidates.

These results support a diagnostic of this specific constraint family. They do not establish general uncertainty estimation or warrant an official score. Future work could require a witness on accepted cases, a contradiction or two feasible witnesses on rejected ones, and varied list and pair sizes. Fixed sizes make the union identity unavoidable here. The confidence intervals quantify repeated draws from six check blocks only. No additional construction was tried.

### Reproduction

Use a source checkout, a fresh output filename and one numerical thread (OpenBLAS, MKL and OpenMP limited to one). Four off-panel tests passed. Measurement through summary took 1.53 seconds, sampled peak process RSS was 50,184,192 bytes, and energy was unmetered. Compare the frame list, observation hashes, fitted slot counts and per-world results. Time and memory vary across systems.

```sh
python -B -m unittest discover -s tests -p test_nec_matching.py
python -B -m bioneuron_bench.nec_matching --out ns3-local.json
```

For an independent receipt check run `python -B -m audit.nec_matching` from the checkout. The checker reconstructs the twelve blocks using bit masks, verifies every world digest and recomputes classifier counts, matched edges, intervals and secondary flags without importing the experiment.
