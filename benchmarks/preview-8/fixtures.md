# Controlled Bazel workloads

These small tests isolate startup and steady-state changes. The [upstream suite](https://github.com/elide-dev/trufflestar/tree/main/tools/upstream) covers ten real targets. Each executable is identified by its SHA-256 in the raw data. The server RSS protocol is identical for stock, Preview 7, Preview 8 and the extra diagnostic configurations.

## Linux release builds

Both [glibc](https://github.com/elide-dev/trufflestar/actions/runs/52161472077) and [static musl](https://github.com/elide-dev/trufflestar/actions/runs/52161472887) ran on the dedicated Linux x86-64 Ryzen Threadripper PRO 9965WX host. Each got its own stock control in the same job. The four columns show medians across nine trials.

| Binary | Post-GC RSS | Peak RSS | First C++ build | Unchanged C++ |
| --- | ---: | ---: | ---: | ---: |
| Stock in the glibc run | 355.2 MiB | 365.3 MiB | 1,930.4 ms | 81.9 ms |
| [Preview 8 glibc](linux-amd64-glibc-build.md) | 155.4 MiB | 327.5 MiB | 475.7 ms | 14.2 ms |
| Stock in the musl run | 355.4 MiB | 362.6 MiB | 1,919.0 ms | 78.2 ms |
| [Preview 8 musl](linux-amd64-musl-build.md) | 241.6 MiB | 415.0 MiB | 473.4 ms | 16.4 ms |

[glibc samples](linux-amd64-glibc-build.json) · [musl samples](linux-amd64-musl-build.json)

Both builds retained less memory than their stock controls. The static build reached a higher peak. The two distributions use different runtime libraries and native integrations. These trials cannot attribute the difference to libc alone.

## How to read the release comparisons

- The [C++ sample](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.8/tools/bench_sample.py) compiles a library and links a two-source greeting program. The PGO training suite also uses this fixture. Each trial builds from a fresh daemon and immediately builds again on the same PID. The tables below use eight trials per configuration.
- The [held-out workload](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.8/tools/bench_project.py) stages a probe rule in a temporary [TruffleCEL checkout](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7). Each configuration repeats 30 cycles of unchanged, BUILD edit and loaded module edit builds on one server. This measures Starlark invalidation. The full TruffleCEL compiler target appears in the upstream suite.
- Timing ranges retain every observation. The 95th percentile is the 29th sorted sample out of 30. Instructions are medians of the sum of client and server counts, in millions. Linux measures user instructions from counter attachment. Compare instruction counts within one host.
- Peak memory is the median sampled server peak during each task. The separate post-GC table uses one collection per C++ trial and one after all TruffleCEL cycles for each configuration. Only the Bazel server contributes to RSS. The same ordered info request must increase the GC count before the 12-second idle interval.
- The optional built-in evaluator, interpreter and forced compilation controls remain in the raw samples. All tables here use the released defaults.

## Local macOS comparison

The Mac is a development machine with other activity. One unchanged Preview 8 build took 708.35 ms in the first pass. A separate confirmation repeated the entire comparison. Its eight unchanged Preview 8 builds took 19.85–22.32 ms. Both passes are shown independently.

### First pass

#### Apple M5 Max · Darwin 25.6.0

[C++ samples](macos-arm64-build.json) · [C++ report](macos-arm64-build.md) · [TruffleCEL cycles](macos-arm64-edits.json) · [TruffleCEL report](macos-arm64-edits.md)

| Task | Version | Median ms | Min–max ms | p95 ms | Peak server MiB | Instructions M |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| First C++ build | Stock | 6,336.96 | 5,767.82–12,610.77 | — | 500.0 | 62,926.8 |
| First C++ build | Preview 7 | 5,126.13 | 4,655.53–10,704.41 | — | 325.0 | 16,250.1 |
| First C++ build | **Preview 8** | 5,305.87 | 4,767.37–8,790.79 | — | 271.5 | 9,006.4 |
| Unchanged C++ | Stock | 64.92 | 60.70–70.73 | — | 426.8 | 2,194.4 |
| Unchanged C++ | Preview 7 | 20.57 | 19.35–25.77 | — | 324.7 | 300.9 |
| Unchanged C++ | **Preview 8** | 21.44 | 19.68–708.35 | — | 271.1 | 301.4 |
| TruffleCEL unchanged | Stock | 40.77 | 37.27–63.10 | 47.69 | 468.9 | 716.8 |
| TruffleCEL unchanged | Preview 7 | 15.94 | 14.91–21.12 | 18.99 | 225.9 | 225.9 |
| TruffleCEL unchanged | **Preview 8** | 20.39 | 15.50–75.41 | 50.98 | 224.2 | 227.2 |
| BUILD edit | Stock | 46.24 | 42.65–65.30 | 61.87 | 466.7 | 788.2 |
| BUILD edit | Preview 7 | 18.25 | 16.92–24.58 | 22.80 | 225.9 | 252.6 |
| BUILD edit | **Preview 8** | 22.09 | 18.10–50.61 | 45.37 | 224.5 | 254.0 |
| Loaded .bzl edit | Stock | 45.94 | 43.07–64.30 | 60.71 | 470.6 | 856.3 |
| Loaded .bzl edit | Preview 7 | 18.61 | 17.22–22.30 | 22.05 | 226.2 | 252.5 |
| Loaded .bzl edit | **Preview 8** | 21.29 | 17.93–54.64 | 50.80 | 224.5 | 255.7 |

| Version | C++ post-GC RSS (MiB) | TruffleCEL post-GC RSS (MiB) |
| --- | ---: | ---: |
| Stock | 385.1 | 474.1 |
| Preview 7 | 163.7 | 144.7 |
| **Preview 8** | 163.2 | 130.0 |

### Confirmation

#### Apple M5 Max · Darwin 25.6.0

[C++ samples](macos-arm64-confirm-build.json) · [C++ report](macos-arm64-confirm-build.md) · [TruffleCEL cycles](macos-arm64-confirm-edits.json) · [TruffleCEL report](macos-arm64-confirm-edits.md)

| Task | Version | Median ms | Min–max ms | p95 ms | Peak server MiB | Instructions M |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| First C++ build | Stock | 6,111.17 | 5,825.75–6,615.94 | — | 502.4 | 62,325.1 |
| First C++ build | Preview 7 | 4,958.34 | 4,536.38–5,839.23 | — | 332.5 | 16,237.0 |
| First C++ build | **Preview 8** | 4,811.52 | 4,571.59–5,299.33 | — | 272.0 | 8,821.8 |
| Unchanged C++ | Stock | 67.86 | 64.41–83.94 | — | 412.0 | 2,301.8 |
| Unchanged C++ | Preview 7 | 20.88 | 19.98–29.59 | — | 332.2 | 301.4 |
| Unchanged C++ | **Preview 8** | 20.87 | 19.85–22.32 | — | 271.5 | 299.1 |
| TruffleCEL unchanged | Stock | 39.78 | 36.59–65.48 | 53.06 | 467.4 | 715.5 |
| TruffleCEL unchanged | Preview 7 | 16.16 | 15.00–21.05 | 17.85 | 224.1 | 223.9 |
| TruffleCEL unchanged | **Preview 8** | 16.22 | 15.13–21.73 | 20.51 | 225.2 | 222.9 |
| BUILD edit | Stock | 44.88 | 41.59–65.23 | 59.84 | 468.9 | 819.3 |
| BUILD edit | Preview 7 | 18.39 | 17.26–24.88 | 23.87 | 224.1 | 251.8 |
| BUILD edit | **Preview 8** | 18.65 | 17.10–27.00 | 24.47 | 225.2 | 250.6 |
| Loaded .bzl edit | Stock | 45.40 | 41.71–64.84 | 63.95 | 470.8 | 833.9 |
| Loaded .bzl edit | Preview 7 | 18.68 | 17.19–22.74 | 22.18 | 224.2 | 252.1 |
| Loaded .bzl edit | **Preview 8** | 18.66 | 17.52–27.95 | 23.78 | 225.2 | 249.9 |

| Version | C++ post-GC RSS (MiB) | TruffleCEL post-GC RSS (MiB) |
| --- | ---: | ---: |
| Stock | 375.5 | 475.2 |
| Preview 7 | 163.4 | 145.4 |
| **Preview 8** | 162.9 | 139.4 |
