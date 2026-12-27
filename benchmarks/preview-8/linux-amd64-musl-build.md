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
| Stock, daemon | 355.39 | 362.57 | 351.22 | 355.73 | +4.29 |
| Banda, daemon | 241.61 | 415.00 | 415.00 | 240.88 | -170.99 |
| Banda built-in, daemon | 232.59 | 393.29 | 393.29 | 231.97 | -161.50 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 1,918.96 | 1,902.36 | 1,933.95 | 41,375.82 | 344.22 | 2.05 | 12.87 |
| Banda, daemon | 473.37 | 463.46 | 477.41 | 4,073.68 | 411.00 | 1.58 | 20.45 |
| Banda built-in, daemon | 460.81 | 457.57 | 470.19 | 3,912.33 | 392.95 | 1.59 | 20.46 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 78.18 | 74.62 | 731.10 | 1,678.32 | 362.57 | 16.55 | 12.78 |
| Banda, daemon | 16.41 | 14.70 | 21.15 | 94.43 | 415.00 | 8.87 | 20.45 |
| Banda built-in, daemon | 15.50 | 14.89 | 766.38 | 94.56 | 393.29 | 8.89 | 20.45 |
