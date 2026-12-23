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
