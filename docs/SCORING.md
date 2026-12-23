# Public draft 0.1 | Score contract

Four **independent** scales range from 0 to 1000. There is no overall rank, aggregate or award for an unsupported capability. These engineering anchors are declared before baseline runs. They are conventions, not empirical intelligence units. All published draft runs are public development diagnostics. No code in this release issues official scores. No private judge material ships.

## Observation and uncertainty

For each axis, level and independent seed pair record raw predictions, class counts, confusion, updates and resource telemetry. Compute balanced accuracy B as the mean per-class recall over a complete query set. The null predictor ignores the input and guesses uniformly over K classes, so chance is 1/K. Define q = clip((B−1/K)/(1−1/K), 0, 1). Show B even when q floors to zero. Missing classes invalidate the cell. Pair model comparisons by identical split and observation seeds. Require at least five independent seeds for a benchmark run. Resample whole seeds with replacement 10,000 times using NumPy default_rng(271828), reporting the central percentile 95% interval. Average cells within seed before resampling. Intervals at five seeds are descriptive, especially with ceiling saturation. Never count correlated samples or frames as independent trials.

A protocol error, exception or invalid output is a failure. Missing evidence or an unimplemented interface is unsupported. An omitted task is untested. These states have no numeric score and block a complete result on their scale. Suppressing a failed run is prohibited. Zero means tested performance at or below chance. Any partial summaries must display their scope, including exclusions. Compare resource scores only on matched hardware, software, precision, schedule and timing scope.

## Cognitive

1000 × mean of cell q across the 21 capability axes and seven levels, weighting axes, levels and seeds equally. The common supervised schedule is required except for explicitly unlabeled organization. Online and rule-change streams use all declared scored trials, including early mistakes. The organization and structural cells require direct independently reviewed organization or connectivity evidence. Class prediction alone cannot establish either mechanism. Publish predictive probes for diagnosis while these cells remain unsupported. Show a labeled partial predictive index for tested axes 1–19 only, never a complete cognitive score.


## Efficiency

Fixed axis 22 task and feedback schedule, all seven levels. For each cell multiply 1000 q by the geometric mean of four terms 1/(1+c/a). The pairs of cost c and anchor a are ready-input median prediction time / 1 ms, median learning time / 1 ms, resident model bytes / 1,048,576 bytes and mean active arithmetic operations per prediction-update example / 100,000. Include all scheduled device synchronization and model changes. Count one multiply plus one add as two operations. Separately disclose dense MAC estimates, effective synaptic events and uncounted operations. A declared model cost alone does not qualify. Unverified counters, asynchronous timers, missing costs and unavailable learning measurements prevent a score. Energy is separate and unavailable without a meter.

## Scalability

Fixed axis 23. Replay identical first sixteen input coordinates and targets at widths 16, 64 and 256. Add zero padding. For each higher width multiply 1000 q by the geometric mean of min(1, throughput / base throughput) and min(1, base state bytes / state bytes). Throughput counts examples per second for the same prediction and feedback stream. Require audited positive state sizes and comparable clocking. Average over both larger widths, levels and seeds. This probes handling wider inputs and does not demonstrate large-network scaling.

## Biological

Axis 24 is a separate voltage-trace protocol. Use independent experimental references with locked provenance, units, observation intervals, spike threshold and sampling frequency. Detect upward crossings and monotonically pair each at most once within ±2 ms. Pool paired counts within each independent specimen. Event F1 = 2TP/(2TP+FP+FN). Two empty trains provide no event evidence. A completely silent reference cannot support a biological score alone. Voltage agreement = clip(1−RMSE in mV / 20, 0, 1). Equally weight event F1 and voltage agreement, multiply by 1000, average independent specimens equally. No alignment by outcome. Synthetic dynamics checks are conformance tests only. A classifier cannot obtain a biological score by reporting a neuron type.
