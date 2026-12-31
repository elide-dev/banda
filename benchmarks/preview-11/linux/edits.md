## Native Bazel benchmarks

Linux · x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

Bazel 9.4.0 · TruffleCEL

### Post-GC RSS (MiB)

One sample per configuration. Peak RSS spans all timed edit cycles.
Post-GC RSS measures the server after a confirmed collection and 12 seconds idle. Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is Post-GC RSS minus Before GC for the same daemon.

| Configuration | Post-GC RSS | Peak RSS | Before GC | At return | RSS change after GC |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 726.29 | 726.14 | 724.06 | 726.36 | +2.22 |
| default | 147.04 | 185.04 | 185.04 | 148.43 | -38.00 |
| interp | 149.08 | 185.81 | 185.81 | 150.52 | -36.73 |
| jit | 154.07 | 192.32 | 192.32 | 153.55 | -38.25 |
| baseline | 161.43 | 351.34 | 351.07 | 162.47 | -189.64 |
