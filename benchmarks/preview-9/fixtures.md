# Banda Preview 9 release benchmarks

The raw reports include the SHA-256 of each executable. Check them against [Preview 9](../../releases/v9.4.0-trufflestar.9/SHA256SUMS) and [Preview 8](../../releases/v9.4.0-trufflestar.8/SHA256SUMS). [Benchmark source](https://github.com/elide-dev/trufflestar/tree/b73ac5a57f804d6d5c27f7c338405d9e37628733/tools).

## How to read the release comparisons

- The [C++ sample](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/bench_sample.py) compiles a library and links a two-source greeting program. The PGO training suite also uses this fixture. Each trial builds from a fresh daemon and immediately builds again on the same PID. The macOS C++ sample uses eight trials per configuration.
- The [held-out workload](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/bench_project.py) stages a probe rule in a temporary [TruffleCEL checkout](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7). Each configuration repeats 30 cycles of unchanged, BUILD edit and loaded module edit builds on one server. This measures Starlark invalidation. The full TruffleCEL compiler target appears in the upstream suite.
- Timing ranges retain every observation. The 95th percentile is the 29th sorted sample out of 30. Instructions are medians of the sum of client and server counts, in millions.
- Peak memory is the median sampled server peak during each task. The separate post-GC table uses one collection per C++ trial and one after all TruffleCEL cycles for each configuration. Only the Bazel server contributes to RSS. The same ordered info request must increase the GC count before the 12-second idle interval.
- The raw data also includes the TruffleStar interpreter with JIT compilation disabled. The TruffleCEL probe adds a forced-compilation run. The tables compare shipping defaults.

## Local macOS comparison

The Mac is a development machine. All samples contribute to the medians. On a local Apple M5 Max, the median BUILD edit in the held-out TruffleCEL probe took **19.46 ms with Preview 9**, 19.40 ms with Preview 8 and 45.54 ms with stock Bazel across 30 cycles.

### Apple M5 Max · Darwin 25.6.0

[C++ samples](macos-arm64-build.json) · [C++ report](macos-arm64-build.md) · [TruffleCEL cycles](macos-arm64-edits.json) · [TruffleCEL report](macos-arm64-edits.md)

| Task | Version | Median ms | Min–max ms | p95 ms | Peak server MiB | Instructions M |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| First C++ build | Stock | 5,720.92 | 5,531.73–5,970.23 | — | 503.5 | 62,641.5 |
| First C++ build | Preview 8 | 4,529.33 | 4,409.91–4,848.99 | — | 271.8 | 8,564.9 |
| First C++ build | **Preview 9** | 4,490.05 | 4,294.47–4,632.43 | — | 268.5 | 8,558.3 |
| Unchanged C++ | Stock | 65.41 | 62.13–80.57 | — | 425.4 | 2,366.9 |
| Unchanged C++ | Preview 8 | 21.60 | 20.19–22.90 | — | 271.5 | 300.3 |
| Unchanged C++ | **Preview 9** | 21.86 | 19.77–27.59 | — | 268.1 | 299.4 |
| TruffleCEL unchanged | Stock | 40.73 | 37.57–73.44 | 66.20 | 509.0 | 745.2 |
| TruffleCEL unchanged | Preview 8 | 17.12 | 16.46–19.65 | 19.33 | 228.0 | 226.5 |
| TruffleCEL unchanged | **Preview 9** | 17.25 | 16.39–27.13 | 24.82 | 224.9 | 228.1 |
| BUILD edit | Stock | 45.54 | 42.32–66.11 | 62.62 | 508.6 | 755.9 |
| BUILD edit | Preview 8 | 19.40 | 18.76–23.94 | 23.33 | 228.1 | 254.3 |
| BUILD edit | **Preview 9** | 19.46 | 18.81–23.82 | 23.27 | 224.9 | 252.2 |
| Loaded .bzl edit | Stock | 45.71 | 42.77–1,075.17 | 1,063.25 | 509.9 | 830.6 |
| Loaded .bzl edit | Preview 8 | 19.42 | 18.86–23.66 | 23.41 | 228.1 | 253.1 |
| Loaded .bzl edit | **Preview 9** | 19.46 | 18.44–23.41 | 23.09 | 225.0 | 253.1 |

| Version | C++ post-GC RSS (MiB) | TruffleCEL post-GC RSS (MiB) |
| --- | ---: | ---: |
| Stock | 387.5 | 516.6 |
| Preview 8 | 162.6 | 138.8 |
| **Preview 9** | 161.6 | 138.5 |
