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
| Stock, daemon | 355.38 | 365.28 | 351.04 | 355.63 | -2.23 |
| Banda, daemon | 217.11 | 411.54 | 410.71 | 230.10 | -191.82 |
| Banda interpreter, daemon | 213.59 | 406.54 | 406.54 | 226.75 | -194.91 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 1,899.38 | 1,887.35 | 1,909.11 | 41,639.81 | 343.91 | 2.06 | 12.86 |
| Banda, daemon | 468.22 | 464.36 | 474.93 | 3,049.57 | 411.48 | 1.59 | 20.48 |
| Banda interpreter, daemon | 512.85 | 501.75 | 519.36 | 2,992.17 | 406.46 | 1.60 | 20.48 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 74.39 | 69.04 | 482.78 | 1,575.52 | 365.28 | 16.55 | 12.77 |
| Banda, daemon | 14.28 | 13.12 | 690.77 | 78.10 | 411.54 | 8.89 | 20.48 |
| Banda interpreter, daemon | 16.04 | 13.10 | 665.14 | 78.20 | 406.54 | 8.94 | 20.48 |
