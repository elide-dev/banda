## Native Bazel benchmarks

Darwin · arm64 · Apple M5 Max

Bazel 9.4.0 · TruffleCEL

### Post-GC RSS (MiB)

One sample per configuration. Peak RSS spans all timed edit cycles.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 486.44 | 490.92 | 485.14 | 486.70 | +1.30 |
| default | 129.98 | 327.45 | 327.30 | 131.62 | -197.31 |
| interp | 127.47 | 327.06 | 326.81 | 129.59 | -199.34 |
| jit | 137.53 | 336.59 | 336.41 | 139.95 | -198.88 |
| baseline | 137.34 | 226.53 | 226.12 | 138.09 | -88.78 |
