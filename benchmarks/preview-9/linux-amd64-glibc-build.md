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
| Stock, daemon | 357.39 | 367.80 | 354.19 | 358.46 | +4.57 |
| Banda, daemon | 154.52 | 327.83 | 327.83 | 153.88 | -174.04 |
| Banda interpreter, daemon | 148.84 | 318.19 | 318.19 | 148.10 | -168.23 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 2,311.19 | 1,947.38 | 2,350.08 | 43,954.22 | 345.96 | 2.06 | 12.87 |
| Banda, daemon | 519.55 | 473.10 | 534.69 | 4,042.77 | 327.44 | 1.63 | 11.64 |
| Banda interpreter, daemon | 512.09 | 461.18 | 543.42 | 4,037.78 | 317.77 | 1.62 | 11.52 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 140.02 | 77.64 | 479.55 | 2,062.60 | 367.80 | 16.53 | 12.77 |
| Banda, daemon | 16.66 | 12.53 | 24.58 | 93.79 | 327.83 | 11.43 | 11.41 |
| Banda interpreter, daemon | 17.34 | 11.97 | 20.21 | 93.41 | 318.19 | 11.41 | 11.28 |
