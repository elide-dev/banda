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
| Stock, daemon | 355.17 | 365.32 | 351.76 | 356.85 | +4.12 |
| Banda, daemon | 155.36 | 327.50 | 327.50 | 154.53 | -172.44 |
| Banda built-in, daemon | 147.14 | 309.74 | 309.74 | 146.52 | -162.27 |

### Cold build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 1,930.36 | 1,916.00 | 2,139.20 | 41,947.09 | 344.39 | 2.07 | 12.89 |
| Banda, daemon | 475.65 | 461.65 | 493.54 | 4,104.22 | 327.14 | 1.64 | 11.55 |
| Banda built-in, daemon | 459.69 | 451.69 | 557.40 | 3,902.70 | 309.48 | 1.63 | 11.46 |

### Unchanged build

| Configuration | Median (ms) | Min (ms) | Max (ms) | Server instructions (M) | Server peak RSS (MiB) | Client instructions (M) | Client peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock, daemon | 81.92 | 77.00 | 534.41 | 1,727.99 | 365.32 | 16.55 | 12.77 |
| Banda, daemon | 14.20 | 12.25 | 19.62 | 93.21 | 327.50 | 11.44 | 11.42 |
| Banda built-in, daemon | 14.80 | 12.56 | 17.04 | 93.29 | 309.74 | 11.44 | 11.43 |
