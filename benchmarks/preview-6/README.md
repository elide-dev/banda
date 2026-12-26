# Banda Preview 6 on Apple silicon

On one Apple M5 Max, Banda took **5.11 s** for the first build of a small C++ executable and **32.24 ms** to repeat it without changes. Stock Bazel 9.4.0 took **6.14 s** and **69.55 ms**. Banda's server used less memory during the first build and more during the repeat.

| Workload | Stock median | Banda median | Stock server MiB | Banda server MiB |
| --- | ---: | ---: | ---: | ---: |
| C++ first build | 6,142.35 ms | 5,107.92 ms | 501.6 | 454.1 |
| C++ unchanged | 69.55 ms | 32.24 ms | 414.8 | 472.1 |
| TruffleCEL unchanged | 48.35 ms | 40.67 ms | 483.6 | 766.9 |
| TruffleCEL BUILD edit | 56.54 ms | 45.96 ms | 486.5 | 775.5 |
| TruffleCEL .bzl edit | 56.11 ms | 45.30 ms | 487.2 | 783.2 |

On the incremental probe, the faster edits came with higher memory use. During a module edit, the median sampled peak was **783 MiB** for Banda versus **487 MiB** for stock. See [all 212 observations for these two binaries](darwin-arm64.csv).

## Method

The run on 2026-12-26 used macOS arm64, Darwin 25.6.0, the [published Preview 6 binary](../../releases/v9.4.0-trufflestar.6/SHA256SUMS) and stock Bazel 9.4.0. Banda used its default workspace evaluator. Both were timed alongside a Preview 7 development build. The table isolates the two published binaries.

- Each of eight C++ trials used a fresh Bazel output base and primed downloads. The unchanged build reused the same daemon. The order rotated after each trial. The C++ project also served as a PGO training workload.
- The held-out probe added a rule to a pinned TruffleCEL archive and built that target alone. Each daemon ran 30 cycles of an unchanged build, a BUILD edit and a .bzl edit. The configurations ran sequentially, so host load may differ. The harness checked the output and daemon PID after each invocation.
- Wall time includes client startup through exit. Memory is the median of sampled peak server RSS for each command. Sampling can miss short peaks and excludes the client and compiler subprocesses.

[Reproduction commands, controls and raw JSON](https://github.com/elide-dev/trufflestar/blob/fb8d187bc8e67b31958bf959d94809a2d81593c3/integration/native/results/release.md) include the candidate comparison, full ranges and p95 edit latency. These results apply to the measured targets on this host. The [older Linux measurements](../preview-3/README.md) used different binaries and evaluator settings.
