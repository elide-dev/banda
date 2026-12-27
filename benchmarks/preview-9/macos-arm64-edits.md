## Native Bazel benchmarks

Darwin · arm64 · Apple M5 Max

Bazel 9.4.0 · TruffleCEL

### Post-GC RSS (MiB)

One sample per configuration. Peak RSS spans all timed edit cycles.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 516.61 | 521.64 | 515.61 | 517.11 | +1.00 |
| default | 138.52 | 225.34 | 225.27 | 139.42 | -86.75 |
| interp | 137.45 | 227.91 | 227.77 | 138.50 | -90.31 |
| jit | 148.38 | 237.44 | 237.16 | 149.86 | -88.78 |
| baseline | 138.83 | 228.95 | 228.84 | 139.36 | -90.02 |
