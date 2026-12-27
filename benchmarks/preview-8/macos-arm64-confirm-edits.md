## Native Bazel benchmarks

Darwin · arm64 · Apple M5 Max

Bazel 9.4.0 · TruffleCEL

### Post-GC RSS (MiB)

One sample per configuration. Peak RSS spans all timed edit cycles.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 475.23 | 479.70 | 474.42 | 475.92 | +0.81 |
| default | 139.39 | 227.19 | 226.83 | 140.58 | -87.44 |
| builtin | 135.86 | 225.91 | 225.70 | 138.28 | -89.84 |
| interp | 139.19 | 228.97 | 228.48 | 140.55 | -89.30 |
| jit | 148.73 | 237.81 | 237.30 | 150.77 | -88.56 |
| baseline | 145.39 | 231.05 | 230.44 | 147.28 | -85.05 |
