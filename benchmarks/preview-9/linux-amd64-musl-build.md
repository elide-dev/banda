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
| Stock, daemon | 353.28 | 366.28 | 353.82 | 358.41 | +3.42 |
| Banda, daemon | 239.00 | 411.98 | 411.98 | 238.23 | -171.68 |
| Banda interpreter, daemon | 234.73 | 398.88 | 398.88 | 235.03 | -167.33 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 2,313.95 | 1,903.63 | 2,885.30 | 43,316.44 | 346.46 | 2.05 | 12.87 |
| Banda, daemon | 533.23 | 463.67 | 545.54 | 4,038.82 | 407.69 | 1.58 | 20.46 |
| Banda interpreter, daemon | 520.65 | 472.21 | 610.75 | 3,971.31 | 396.64 | 1.58 | 20.46 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 125.76 | 76.49 | 143.31 | 1,998.13 | 366.28 | 16.54 | 12.77 |
| Banda, daemon | 20.88 | 18.50 | 671.86 | 94.36 | 411.98 | 8.86 | 20.46 |
| Banda interpreter, daemon | 21.47 | 14.84 | 669.70 | 94.47 | 398.88 | 8.89 | 20.46 |
