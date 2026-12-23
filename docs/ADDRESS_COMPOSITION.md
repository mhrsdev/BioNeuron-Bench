# AX1 • Addressed memory and hidden composition

**Fresh public development proposal.** No hidden adjudication data, published-task changes or official scores. This diagnostic tests whether a system retrieves current values and recombines taught primitives. Separate labeled teaching from all scored queries.

## Locked split and falsification

Use public NumPy default_rng([24108, variant, index, size, source]) for table generation, fact writes and queries (source 0,1,2). Both variants run once without adaptation between them. Variant 0 teaches even parity triples of operator IDs. Variant 1 is a prospective holdout with new worlds and the opposite triple split. Each has five indices 0–4 and sizes 16, 64 and 256. The holdout is public and reproducible. It is not sealed.

Reuse the two hidden Latin-based ternary tables from [KX1](EXTREME_KX1.md). Reveal every primitive by 64 examples, one per triple. A complete program uses seven distinct addressed inputs a–g and three operator IDs i,j,k in {0,1}. Teach only the balanced form k(i(a,b,c),j(d,e,f),g) with i XOR j XOR k equal to the variant bit. Vary i,j evenly. Reserve k(j(i(a,b,c),d,e),f,g) as a different tree shape unseen during teaching. Hold out the opposite operation triples by toggling k, keeping operator marginals balanced within every cell. Validate distinct functions for all 16 shape/triple combinations over all 16,384 assignments to seven inputs. Reject table pairs with collisions up to 100 attempts, publish rejection counts and abort if exhausted. This ensures functional disjointness for ordered leaves. It does not exclude all equivalences under arbitrary permutations of leaf identities.

## Release-candidate extension

Before any implementation or measurement, increase independent indices to 0–19 in **each** variant. This supersedes the earlier five-index count only. Keep intervals over the 20 paired indices, retaining all original arms and disjoint assignments. Raw records may be compact arrays. Report model-specific memory for the learned table, bounded cache and lookup controls separately. All operator IDs and independent keys are public-development only. No benchmark score.

## Paired panel from the original plan

Restated before implementation because the seed extension omitted the panel paragraph from the earlier plan. No changes to the controls or outcomes.

Generate independent uniform 4-valued facts for all addresses, writing them in random order. Designate a random quarter of addresses for a second write. Draw 128 distinct ordered address tuples each with exactly one designated address, at a uniformly chosen position, and six other distinct addresses without replacement. Teach 64 composite examples on the first half with the above balanced shape and split. No composite test feedback. Rewrite designated keys in identical order with unchanged values in one arm and a random different value in the other. Use the [MA2 controls](MA2.md) as design precedent.

For each source example score the Cartesian product of original or corresponding novel key tuple, taught or opposite triple split, and balanced or chain shape. Cross these with both rewrite arms. Separate exact repetition from transfer. Require each target to change under the paired overwrite and every single-parent nonzero rotation to alter each target.

Use the KX1 Bank with all demonstrated tables and latest values as a disclosed auxiliary solver. Contrast last 32 distinct write addresses with default zero for missing values, stale first writes, masked first operand, exact composite-example lookup defaulting to zero, and constant zero. Compare 4-class accuracy (25% chance), paired target-change tracking, actual auxiliary payload bytes and per-index mean levels separately by size, novelty and variant. Use the public percentile bootstrap over the 20 paired indices. No empirical target, tuning or substitution after measurement.

## Results

The [implementation](../bioneuron_bench/address_composition.py) at 6efebeb follows the 20-index protocol and restored panel wording (1e3ceaf). Run `python -m bioneuron_bench.address_composition --out ax1.json` under a single numerical thread. The [ledger](address-composition.json) holds integer counts per 64 decisions. Each variant and address count has 20 world records. Hits are indexed by rewrite (same, changed), then cell, then model. The eight cells are binary triples (novel key tuple, opposite operator parity, unseen chain shape) in lexical order. The six models in order are latest writes, 32 distinct recent writes, first writes, masked first operand, exact lookup and constant zero. Change counts measure whether predictions differ across rewrites. Both-correct counts require both predictions to match their respective target. Intervals use the 20 matched worlds within each size and variant.

**Every changed address altered its program's target.** Each learner made 122,880 predictions across 120 worlds. All 2,580,480 individual rotations of leaf values changed the correct output. Every world had 16 distinct ordered-input functions, without a table-pair rejection. The full latest-write interpreter answered every query correctly. It has perfect access to explicit addresses, stored primitive demonstrations and the graph grammar. Its success checks solvability under those assumptions.

| Split | Live keys | Recent 32 % | Mask first % | Exact lookup % | Constant % | Recent 32, all three novelty factors % | Recent 32 both correct % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Even source | 16 | 100 | 25.43 | 28.04 | 24.91 | 100 | 100 |
| Even source | 64 | 24.81 | 24.86 | 28.18 | 25.00 | 26.25 | 14.24 |
| Even source | 256 | 25.15 | 25.12 | 28.24 | 25.32 | 26.09 | 6.30 |
| Odd source holdout | 16 | 100 | 29.73 | 28.12 | 25.00 | 100 | 100 |
| Odd source holdout | 64 | 25.04 | 26.56 | 28.32 | 25.28 | 23.71 | 15.21 |
| Odd source holdout | 256 | 25.62 | 25.00 | 28.41 | 25.20 | 24.69 | 6.88 |

Holding first writes gave 100% on identical rewrites and 0% on changed rewrites, regardless of program. Exact lookup did the same on repeated examples, defaulting to zero on all novel combinations. Those results separate retention of demonstrated answers from application of a stored rule. Chance is 25% for a single independent uniform guess. Do not assume independent paired errors or treat overlapping programs as independent trials.

Measured array payloads for the latest, stale and masked interpreters were 160, 256 and 640 bytes at 16, 64 and 256 addresses respectively, each including the 128-byte primitive table and the original two-bank allocation. The 32-entry cache used 256 bytes including primitives, even when a dense table would be smaller. Exact lookup used 704 bytes. Constant zero has no table. These figures exclude fixed code, query scratch, interpreter objects and the evaluator. Combined panel and summaries took 8.11 s on one CPU process.

The full interpreter saturates by construction, while cache performance falls to roughly chance above its capacity. The sparse load grid cannot estimate a precise capacity threshold. A future assessment should cover intermediate loads and independently test rule acquisition from incomplete demonstrations. No adjudicated capability follows from this diagnostic.
