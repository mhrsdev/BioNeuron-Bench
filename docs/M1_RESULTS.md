# M1 | Mechanism calibration results

[Protocol](MECHANISMS.md) · [Source 288d573f](https://github.com/mhrsdev/BioNeuron-Bench/commit/288d573f) · [Assignments, snapshots and event histories](m1.json)

Run `python -m bioneuron_bench.mechanisms --out m1-local.json` from the research checkout. Only synthetic positive and negative calibration cases are included. No capability is awarded to a submitted model.

The unlabeled prototypes started with one assignment group. After 96 observations, their adjusted Rand index on 48 independent probes reached 1 in each of five development worlds. The constant null remained at zero throughout. The label-permutation check returned −0.0281, −0.0118, 0.0127, 0.0249 and −0.0036. The planted clusters are widely separated by design.

The two coactivity adapters each formed 48 directed edges in phase one. After the switch, the plastic version removed all 48 and formed all 48 new edges. Peak occupancy during updates was 50 or 51 despite having 48 edges at the phase boundary. The matched frozen adapter retained the original edges. The difference in second-phase recall was one in every world. Precision and recall were both one after complete plastic updates and zero on the frozen model's disjoint phase-two target. These exercises have no biological contact assignments.

Both primary calibration differences are constant across the five worlds, so the bootstrap intervals collapse to their point estimates. They cannot establish robustness outside these controls. Replaying the graph ledger checks internal consistency of supplied events and snapshots. It does not independently observe mutations occurring entirely between snapshots. In particular, matching snapshots do not certify unchanged physical state. A judge would need independent instrumentation.
