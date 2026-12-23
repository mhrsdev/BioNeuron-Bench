# EM2 · Paired inspection cost

OFF still checks barriers. No energy attribution or participant rank.
Child wall and CPU in ms, parent CPU in s, memory in bytes. Gap is percent of OS peak.
Capability flags = os_hwm=True, process_io=True, child_cpu=True, parent_cpu=True, endpoints=True, polling_on=True, polling_off=False, full_descendant_detection=False, isolation=False, metered_energy=False, gpu_attribution=False, learner_only=False

NEC · median paired ON minus OFF

Work change 2.5460% [range -1.4887, 5.4897].
ON first 0.1161%, OFF first 3.2992%.
95% paired median interval (%) = -0.1511, 4.5524
Child wall 11.3290, child CPU 15.6250, parent CPU 0.7031.

| Mode | Child wall | Child CPU | Parent CPU | Sampled peak | OS peak | Gap |
|---|---:|---:|---:|---:|---:|---:|
| on | 442.1931 | 437.5000 | 0.7656 | 50382848.0000 | 50382848.0000 | 0.0000 |
| off | 435.3831 | 437.5000 | 0.0625 | 47042560.0000 | 50448384.0000 | 6.6629 |

RG1 · median paired ON minus OFF

Work change 3.5953% [range -2.2207, 7.3702].
ON first 7.3702%, OFF first 0.6873%.
95% paired median interval (%) = N/A
Child wall 363.3621, child CPU 343.7500, parent CPU 8.2031.

| Mode | Child wall | Child CPU | Parent CPU | Sampled peak | OS peak | Gap |
|---|---:|---:|---:|---:|---:|---:|
| on | 10470.0881 | 10390.6250 | 8.3438 | 108589056.0000 | 125652992.0000 | 13.5802 |
| off | 10108.5771 | 10109.3750 | 0.2812 | 56176640.0000 | 125460480.0000 | 55.2236 |
