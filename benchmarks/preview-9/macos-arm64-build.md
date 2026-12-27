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
| Stock, daemon | 387.46 | 503.52 | 411.44 | 415.12 | -28.81 |
| Banda, daemon | 161.62 | 268.54 | 268.07 | 162.19 | -107.12 |
| Banda interpreter, daemon | 155.84 | 264.29 | 263.82 | 156.66 | -108.07 |
| Baseline 1, daemon | 162.65 | 271.84 | 271.47 | 163.85 | -109.75 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 5,720.92 | 5,531.73 | 5,970.23 | 62,464.57 | 503.52 | 177.07 | 16.87 |
| Banda, daemon | 4,490.05 | 4,294.47 | 4,632.43 | 8,465.37 | 268.54 | 92.35 | 15.41 |
| Banda interpreter, daemon | 4,464.01 | 4,354.30 | 4,503.47 | 8,390.18 | 264.29 | 92.45 | 15.40 |
| Baseline 1, daemon | 4,529.33 | 4,409.91 | 4,848.99 | 8,469.50 | 271.84 | 94.05 | 15.41 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 65.41 | 62.13 | 80.57 | 2,203.71 | 425.36 | 162.93 | 16.48 |
| Banda, daemon | 21.86 | 19.77 | 27.59 | 225.43 | 268.14 | 73.72 | 13.67 |
| Banda interpreter, daemon | 21.25 | 20.23 | 23.10 | 224.51 | 263.89 | 73.59 | 13.67 |
| Baseline 1, daemon | 21.60 | 20.19 | 22.90 | 225.73 | 271.49 | 74.86 | 13.65 |
