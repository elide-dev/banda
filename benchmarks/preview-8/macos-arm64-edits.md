## Native Bazel benchmarks

Darwin · arm64 · Apple M5 Max

Bazel 9.4.0 · TruffleCEL

### Post-GC RSS (MiB)

One sample per configuration. Peak RSS spans all timed edit cycles.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 474.11 | 479.52 | 473.05 | 474.56 | +1.06 |
| default | 130.03 | 225.97 | 225.81 | 141.91 | -95.78 |
| builtin | 138.00 | 225.28 | 225.19 | 139.08 | -87.19 |
| interp | 139.45 | 228.56 | 228.28 | 141.08 | -88.83 |
| jit | 149.03 | 240.91 | 240.73 | 150.17 | -91.70 |
| baseline | 144.73 | 233.11 | 232.67 | 146.20 | -87.94 |
