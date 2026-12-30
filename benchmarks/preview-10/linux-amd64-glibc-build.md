## Native Bazel benchmarks

Linux · x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

Bazel 9.4.0 · release

Wall time range and medians from 9 trials. A dash marks missing counters.
Batch mode reports its single process under Server. RSS peaks are sampled.
Linux counts user instructions from counter attachment.

### Post-GC RSS (MiB)

Medians across trials. Each trial uses the higher sampled peak of its two builds.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 349.31 | 364.63 | 350.75 | 354.94 | -2.18 |
| Banda, daemon | 144.50 | 325.43 | 325.43 | 144.15 | -181.36 |
| Banda interpreter, daemon | 139.47 | 320.44 | 320.44 | 139.46 | -180.21 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 1,928.82 | 1,904.85 | 1,942.00 | 42,170.52 | 343.62 | 2.06 | 12.87 |
| Banda, daemon | 494.24 | 485.94 | 501.18 | 3,084.92 | 325.09 | 1.63 | 11.57 |
| Banda interpreter, daemon | 533.26 | 523.57 | 539.98 | 3,028.62 | 320.07 | 1.68 | 11.57 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 77.03 | 74.50 | 185.54 | 1,567.50 | 364.63 | 16.54 | 12.78 |
| Banda, daemon | 12.64 | 11.87 | 15.38 | 76.91 | 325.43 | 11.42 | 11.35 |
| Banda interpreter, daemon | 13.06 | 11.87 | 16.66 | 77.08 | 320.44 | 11.45 | 11.47 |
