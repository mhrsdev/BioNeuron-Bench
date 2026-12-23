# CO2 • Computation with every input visible at entry

**Development protocol.** CO1 changes the number of observations consumed. Here all arms see the complete same finite input before doing any work. This is an algorithmic calibration, without neural capability claims. It shares no official score.

## Task

Five new worlds, NumPy default_rng([24107,index]) for indices 0–4. Per world draw 512 independent difficulty flags using random() < .5 for hard, then uniform [0,1) entries of a (512,8,8) tensor, normalized along its last axis into row-stochastic transition matrices P. Draw reward vectors r uniformly on [−1,1) of shape (512,8). Discount γ is .5 on easy and .92 on hard. Given P, r and γ, predict whether state 0 has strictly positive value in v = r + γPv. No feedback, label, seed, flag or future example reaches the algorithm. A zero ties to class zero. Score via independent direct float64 linear solve and check residual infinity norm below 1e−10. Abort on an ill-resolved reference margin ≤1e−10. Time the direct route including system assembly separately, avoiding any claim that iterative evaluation is optimal.

## Arms

Start v at zero. A step is one full synchronous iteration of the supplied recurrence in float64. After k steps the return tail in absolute value is bounded by γ^k/(1−γ), since transition rows preserve the sup norm bound and absolute rewards are ≤1. Use a strict absolute state 0 estimate above the bound plus 1e−10 as the sign certificate. Check all certified predictions against the independent target. Report uncertified and tie counts including those consuming all 40 steps. Retain all examples, even uncertified ones.

Eco, Normal, Boost, Turbo and Extreme use exactly 1, 4, 8, 20 or 40 iterations. Adaptive stops at first certificate or 40. Yoked control rotates realized adaptive iteration counts by one item within a world, using the previous item's length with wraparound, an offline reference requiring a pilot. Evaluate the same bound updates and comparisons on every step in every mode.

Each step includes a dense 8×8 matrix-vector multiply (64 products and 56 additions), eight scale operations and eight reward additions. Separately charge one bound multiplication, absolute value, guard addition, magnitude comparison and stop-policy test per step, one final comparison per decision, and one subtraction and division per request for bound setup. All modes perform the stop check, but only Adaptive may exit early. Report logical operations, measured latency and matched count deltas. Controller arithmetic is matched across the pair. Python dispatch and scheduling can differ. Keep controller overhead explicit in operations, without isolating it by subtracting noisy timings.

## Guards and reporting

Use the CO1 40-step limit, finally-based restoration of the Normal budget, one-shot CPU settings, watchdogs, no device changes or energy estimates, same order rotation and one artificial warmup per arm plus one for direct solve. Bound the panel at 17,920 iterative decisions, 716,800 iterations and 2,560 direct solves plus warmup. Record temporary cap, consumed iterations, prediction, hits, final certificate, tie and request time per item. Record direct timings and maximum residual. Report memory, easy/hard and aggregate accuracy, accuracy changes vs Normal, steps, correct decisions per 1,000 iterations, zero-valued ties, p50/95/99 latency, control including pilot, and descriptive 95% adaptive minus yoked accuracy intervals across five paired world indices using the public bootstrap. No tuning or rerunning based on outcome.
