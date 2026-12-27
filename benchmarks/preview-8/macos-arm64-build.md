## Native Bazel benchmarks

Darwin · arm64 · Apple M5 Max

Bazel 9.4.0 · release

Wall time range and medians from 8 trials. A dash marks missing counters.
Batch mode reports its single process under Server. RSS peaks are sampled.

### Post-GC RSS (MiB)

Medians across trials. Each trial uses the higher sampled peak of its two builds.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 385.06 | 500.02 | 413.23 | 417.51 | -29.40 |
| Banda, daemon | 163.16 | 271.55 | 271.09 | 164.04 | -107.41 |
| Banda built-in, daemon | 153.65 | 251.05 | 250.59 | 154.33 | -98.24 |
| Baseline 1, daemon | 163.70 | 325.01 | 324.68 | 165.28 | -165.44 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 6,336.96 | 5,767.82 | 12,610.77 | 62,718.71 | 500.02 | 217.64 | 16.95 |
| Banda, daemon | 5,305.87 | 4,767.37 | 8,790.79 | 8,889.24 | 271.55 | 117.02 | 15.38 |
| Banda built-in, daemon | 4,727.98 | 4,330.18 | 7,561.60 | 8,071.23 | 251.05 | 92.40 | 15.44 |
| Baseline 1, daemon | 5,126.13 | 4,655.53 | 10,704.41 | 16,130.45 | 325.01 | 125.04 | 15.43 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 64.92 | 60.70 | 70.73 | 2,031.60 | 426.77 | 162.38 | 16.48 |
| Banda, daemon | 21.44 | 19.68 | 708.35 | 228.98 | 271.09 | 72.63 | 13.65 |
| Banda built-in, daemon | 20.83 | 19.01 | 43.23 | 227.08 | 250.62 | 72.40 | 13.66 |
| Baseline 1, daemon | 20.57 | 19.35 | 25.77 | 227.80 | 324.71 | 73.25 | 13.68 |
