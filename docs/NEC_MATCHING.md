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
