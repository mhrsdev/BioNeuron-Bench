# EM1 · Direct process measurements

Sensitivity controls passed.
Fresh processes, five paired blocks. No participant ranking or official score.
Median [minimum, maximum]. Wall is in ms, CPU in seconds, RSS in bytes.
Energy, GPU usage and hardware operations are unavailable.

| Workload | Work wall | Launch to exit | Work CPU | Sampled process peak RSS |
|---|---:|---:|---:|---:|
| idle | 172.4886 [170.8581, 177.2303] | 716.1141 [713.1566, 774.7738] | 0.0000 [0.0000, 0.0000] | 46063616.0000 [42471424.0000, 46546944.0000] |
| cpu | 150.3366 [147.3266, 152.7903] | 693.1155 [667.7159, 699.6874] | 0.1250 [0.1250, 0.1406] | 43810816.0000 [42905600.0000, 46239744.0000] |
| resident | 195.8757 [193.3560, 197.3932] | 746.8396 [710.0034, 763.4641] | 0.0000 [0.0000, 0.0312] | 75751424.0000 [75272192.0000, 76693504.0000] |
| nec | 466.2169 [453.3902, 491.6012] | 1023.0550 [989.8082, 1033.3056] | 0.4375 [0.4219, 0.4688] | 50155520.0000 [50049024.0000, 50651136.0000] |

Median CPU minus idle = 0.12500 s.
Median added resident growth vs idle = 33558528 bytes.
The NEC slice includes judge work. RSS includes runtime overhead and shared pages.
The registered sampling cadence is nominal. See trials.csv for gaps and process counters.

One separate synthetic RG1 verification, release blocked.
Work 10560.507 ms, CPU 10.5000 s, sampled process peak 106643456 bytes.
