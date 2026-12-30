# Banda Preview 10 fixtures

[Apple silicon C++ trials](macos-arm64-build.md) · [TruffleCEL samples](macos-arm64-edits.json) · [Linux glibc](linux-amd64-glibc-build.md) · [Linux musl](linux-amd64-musl-build.md)

The Mac comparisons used an Apple M5 Max development machine running Darwin 25.6.0. All configurations ran on the same host. In the raw files, baseline refers to [Preview 9](../../releases/v9.4.0-trufflestar.9/SHA256SUMS) and default refers to [Preview 10](../../releases/v9.4.0-trufflestar.10/SHA256SUMS). Stock is upstream Bazel 9.4.0.

## Small C++ build on Apple silicon

Each of eight trials started a fresh server, built a library and executable, then repeated the unchanged build. The server ran the same target during profile training. The table shows medians. Hot RSS measures server memory after a confirmed collection and 12 seconds idle. Peak RSS uses the larger of the two sampled build peaks in each trial.

| Version | Cold (ms) | Unchanged (ms) | Peak RSS (MiB) | Hot RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Stock | 5,903.83 | 67.96 | 502.61 | 385.95 |
| Preview 9 | 4,625.20 | 21.85 | 269.79 | 161.44 |
| Preview 10 | 4,611.90 | 20.68 | 293.09 | 146.68 |

## TruffleCEL on Apple silicon

The [edit loop](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.10/tools/bench_project.py) ran 30 cycles on the same server per configuration. TruffleCEL was held out of profile training. Each entry shows median / 95th percentile wall time in milliseconds. The last column reports one reading after collection. These measurements used default heap settings. The [512 MiB comparison](heap-512) used separate runs.

| Version | Unchanged | BUILD edit | Loaded .bzl edit | Hot RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Stock | 42.50 / 52.12 | 48.20 / 1048.52 | 48.26 / 69.17 | 486.44 |
| Preview 9 | 18.24 / 21.92 | 20.62 / 24.77 | 20.84 / 28.03 | 137.34 |
| Preview 10 | 16.97 / 19.56 | 19.31 / 32.11 | 19.10 / 20.95 | 129.98 |

## Linux x86-64

Each Linux run measured nine trials of the same small C++ build on a dedicated host. Both [glibc](https://github.com/elide-dev/trufflestar/actions/runs/52725495500) and [musl](https://github.com/elide-dev/trufflestar/actions/runs/52725496996) used the verified binaries from their own build jobs. Compare each binary to stock in its own run. The static musl server had lower hot RSS than stock but higher peak RSS. One unchanged build took 691 ms with musl, well above its 14.28 ms median. All trials contribute to the reports.
