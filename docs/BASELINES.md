# Seven development references

All adapters process one normalized vector at a time. The public development runner calls predict before learn. A reset discards previous learning and resets the random generator. Apart from the random baseline, class-score ties resolve to the lowest index. All readouts here are engineering choices. No adapter is certified for a competition track.

| Name | Mechanism | Limitation |
|---|---|---|
| random | Uniform class draw with an independent model seed | Finite samples fluctuate around chance |
| statistical | Online Euclidean class centroids | Ignores classes until first observed |
| lif | Signed channels, 12 leaky threshold and reset steps, class centroids on rates | Conventional readout |
| adaptive | Same rate encoding with decaying threshold increments | Within-example adaptation only |
| mlp | Dense tanh layer with 24 units and single-example softmax SGD | Supervised gradients |
| local_snn | Signed LIF rates, target-gated moving averages, leaky output counts | Label-gated teacher, rates rather than spike timing plasticity |
| biophysical | Passive conductance response with synthetic electrical units, then class centroids | No active channels or biological validation |

The passive model solves C dV/dt = gL(EL−V) + g(0−V) for a constant input from rest and returns (V−EL)/(0−EL) after 20 ms. It uses C = 100 pF, EL = −65 mV, gL = 10 nS and input conductance from 0 to 8 nS. No empirical parameter estimates are implied.

Resources report array payload including the class count buffer. Interpreter state, allocator overhead, random generator state, temporary arrays and library allocations are excluded. Operations are unverified and reported as unknown. Do not award an efficiency score. These are transparent reference points without hyperparameter search.
