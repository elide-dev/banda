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
| Stock, daemon | 375.50 | 502.35 | 407.48 | 411.41 | -30.23 |
| Banda, daemon | 162.91 | 271.98 | 271.50 | 163.31 | -108.46 |
| Banda built-in, daemon | 154.11 | 253.03 | 252.69 | 154.40 | -98.30 |
| Baseline 1, daemon | 163.43 | 332.52 | 332.20 | 166.12 | -167.27 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 6,111.17 | 5,825.75 | 6,615.94 | 62,107.43 | 502.35 | 211.59 | 16.89 |
| Banda, daemon | 4,811.52 | 4,571.59 | 5,299.33 | 8,716.89 | 271.98 | 104.95 | 15.42 |
| Banda built-in, daemon | 4,812.02 | 4,600.45 | 5,755.13 | 8,041.06 | 253.03 | 92.40 | 15.42 |
| Baseline 1, daemon | 4,958.34 | 4,536.38 | 5,839.23 | 16,116.57 | 332.52 | 119.29 | 15.46 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 67.86 | 64.41 | 83.94 | 2,139.49 | 412.01 | 162.46 | 16.55 |
| Banda, daemon | 20.87 | 19.85 | 22.32 | 226.50 | 271.51 | 72.21 | 13.66 |
| Banda built-in, daemon | 21.36 | 19.20 | 59.31 | 225.37 | 252.69 | 72.19 | 13.70 |
| Baseline 1, daemon | 20.88 | 19.98 | 29.59 | 228.34 | 332.22 | 73.30 | 13.70 |
