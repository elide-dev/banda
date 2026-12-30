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
| Stock, daemon | 385.95 | 502.61 | 413.86 | 416.72 | -29.26 |
| Banda, daemon | 146.68 | 293.09 | 211.96 | 145.80 | -64.95 |
| Banda interpreter, daemon | 143.49 | 327.75 | 203.39 | 142.60 | -60.09 |
| Baseline 1, daemon | 161.44 | 269.79 | 269.34 | 162.53 | -107.80 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 5,903.83 | 5,874.85 | 10,006.91 | 62,128.87 | 502.61 | 177.54 | 16.88 |
| Banda, daemon | 4,611.90 | 4,562.77 | 8,694.56 | 6,100.60 | 293.09 | 93.11 | 15.38 |
| Banda interpreter, daemon | 4,712.27 | 4,603.46 | 8,750.57 | 6,075.57 | 327.75 | 92.21 | 15.39 |
| Baseline 1, daemon | 4,625.20 | 4,574.52 | 8,707.63 | 8,475.94 | 269.79 | 93.15 | 15.41 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 67.96 | 64.45 | 71.95 | 2,210.76 | 417.45 | 162.73 | 16.50 |
| Banda, daemon | 20.68 | 19.93 | 22.52 | 177.11 | 211.96 | 73.35 | 13.66 |
| Banda interpreter, daemon | 20.99 | 20.44 | 22.12 | 176.95 | 203.39 | 73.47 | 13.60 |
| Baseline 1, daemon | 21.85 | 21.44 | 23.93 | 215.21 | 269.35 | 73.73 | 13.67 |
