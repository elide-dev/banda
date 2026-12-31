## Native Bazel benchmarks

Darwin · arm64 · Apple M5 Max

Bazel 9.4.0 · TruffleCEL

### Post-GC RSS (MiB)

One sample per configuration. Peak RSS spans all timed edit cycles.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 477.92 | 482.58 | 476.83 | 478.23 | +1.09 |
| default | 124.22 | 169.75 | 169.22 | 127.30 | -45.00 |
| interp | 125.16 | 167.42 | 167.19 | 126.03 | -42.03 |
| jit | 132.02 | 177.52 | 177.20 | 132.61 | -45.19 |
| baseline | 129.70 | 328.28 | 327.92 | 132.44 | -198.22 |
