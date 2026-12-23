# Scientific claims validation

Run `python -m bioneuron_bench.claims --model statistical --out claim-demo`. The output includes raw paired cold-start observations, three learning histories with all probes, a width-dependent parity stress, and **separate synthetic** calibration controls. It never assigns biological credit to reference adapters. No human data is loaded.

| Claim | Required discriminating check | Public evidence status |
|---|---|---|
| Cold start | Independently confirm weights, state and inputs before the first prediction. Compare initial accuracy with chance | Inconclusive |
| Online acquisition without pretraining | Identical reset and data with feedback enabled versus disabled, no replay or external storage | Inconclusive |
| Lifelong learning | Test previous and newest capabilities over expanding schedules, growth and transfer | Inconclusive |
| Resistance to forgetting | Establish initial competence and demonstrate retention after interference | Inconclusive |
| Nonlinear dendrites | Paired branch responses versus the sum of aligned individual responses, control baseline drift | Unverified |
| Independent spine integration | Same and different branches at synchronous and asynchronous delays, independent site perturbations | Unverified |
| Dynamic threshold | Trace threshold, voltage and spikes for matched pairs of pulses under fixed and adaptive dynamics | Unverified |
| Biological generalization | Lock parameters, evaluate multiple independent unseen specimens with measured inputs | Unverified |
| Single-neuron capacity | Audit compartments, synapses, solver, auxiliary states and external memory against matched controls | Unverified |
| Equal-budget intelligence | Pair diverse unseen problems and enforce equal resource budgets, uncertainty and competing explanations | Unverified |

An unverified claim has no qualifying observation. Inconclusive evidence includes limited proxies. Partially Supported requires independently supported predefined subclaims with limitations. Verified Within Tested Conditions requires passing the frozen full protocol and controls. Contradicted requires credible incompatible evidence under the declared claim and scope. No proxy alone promotes any claim.

## Forgetting

Use 10, 100 or 1,000 distinct ten-bit contexts without replacement and a random binary sign mapping per context. For each task, teach eight balanced noisy labeled trials online and probe eight independent balanced examples on a clone with no feedback. At the end probe each task again from a fresh clone of the final state. Each history uses one reset. The 10 and 100 schedules are prefixes of the 1,000 schedule on the same seed. Score old-task loss as initial accuracy minus final accuracy, excluding the newest task. Include the newest task separately.

The centroid reference produced these five-seed diagnostic means.

| Tasks | Initial old % | Final old % | Loss pp (95% interval) | Newest % |
|---:|---:|---:|---:|---:|
| 10 | 71.11 | 60.00 | 11.11 (4.44–17.78) | 60 |
| 100 | 56.77 | 54.95 | 1.82 (0.81–2.63) | 80 |
| 1,000 | 52.93 | 52.09 | 0.84 (0.31–1.37) | 40 |

The smaller loss at 1,000 tasks coincides with poor initial learning. A learner at floor has little left to forget. This does not show lifelong retention.

## Synthetic mechanism checks

The branch API measures two independent unit pulses on the same or separate branches at lags 0, 3 and 15 ms. The linear fixture sums decaying exponentials. The second fixture adds a scaled square within each branch. The same-branch residual declines with lag and vanishes across separate branches. These are known positive and negative controls. They do not model a calibrated anatomical spine.

The threshold API measures two equal current steps at gaps of 2, 8 and 32 time steps. Fixed-threshold and adaptive controls produce different second-spike responses. Record the actual threshold to distinguish this mechanism from passive changes in voltage. See [tests](../tests/test_development.py) for exact checks.

Actual system claims require new data, independently reviewed interventions and a repeatable estimator. The draft never awards these claims automatically.
