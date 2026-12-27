## Upstream builds on darwin-arm64 · Apple M4 Max

2026-12-27 UTC · `66fbff69bfd5` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.7 · JDK 25.0.2+10-69

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler.

**Experimental settings.** Banda uses `--host_jvm_args=-Dpolyglot.engine.FirstTierCompilationThreshold=5000`. Stock Bazel keeps its defaults.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower server RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 10/10 | 10/10 | 10/10 |
| Banda | warm | 10/10 | 10/10 | 10/10 |
| Banda | hot | 10/10 | 10/10 | 10/10 |

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9357.1 → 7577.6 | 1.24× [1.22–1.25] | 712 → 513 | -180 |
| Banda | warm | 1199.1 → 1108.3 | 1.09× [1.06–1.09] | 747 → 513 | -215 |
| Banda | hot | 108.5 → 46.6 | 2.33× [2.31–2.34] | 778 → 514 | -244 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 8453.8 → 6571.9 | 1.29× [1.29–1.29] | 978 → 669 | -322 |
| Banda | warm | 278.3 → 206.6 | 1.34× [1.34–1.54] | 1043 → 671 | -385 |
| Banda | hot | 115.3 → 50.8 | 2.19× [1.44–2.35] | 1047 → 671 | -389 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 11891.7 → 10054.5 | 1.18× [1.17–1.20] | 1069 → 627 | -442 |
| Banda | warm | 1109.6 → 999.8 | 1.11× [1.08–1.11] | 1070 → 628 | -443 |
| Banda | hot | 131.6 → 45.0 | 2.92× [2.53–3.05] | 1065 → 628 | -437 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 16525.6 → 14594.2 | 1.13× [1.13–1.14] | 1005 → 563 | -447 |
| Banda | warm | 5801.7 → 5724.0 | 1.01× [1.01–1.01] | 1026 → 565 | -464 |
| Banda | hot | 119.3 → 53.3 | 2.29× [2.16–2.60] | 1023 → 566 | -463 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9880.4 → 8023.0 | 1.23× [1.22–1.24] | 684 → 537 | -132 |
| Banda | warm | 838.2 → 736.5 | 1.14× [1.12–1.14] | 720 → 538 | -159 |
| Banda | hot | 105.9 → 44.0 | 2.41× [2.35–2.54] | 748 → 538 | -188 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 6952.2 → 5159.2 | 1.35× [1.34–1.36] | 737 → 504 | -189 |
| Banda | warm | 198.6 → 99.4 | 2.04× [1.81–2.07] | 782 → 505 | -222 |
| Banda | hot | 116.5 → 46.1 | 2.53× [1.59–2.95] | 826 → 505 | -254 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9940.1 → 8280.2 | 1.20× [1.20–1.20] | 410 → 319 | -84 |
| Banda | warm | 252.3 → 184.6 | 1.38× [1.31–1.45] | 434 → 321 | -108 |
| Banda | hot | 90.0 → 38.6 | 2.32× [2.23–2.34] | 439 → 321 | -114 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9652.7 → 8099.4 | 1.20× [1.19–1.20] | 397 → 314 | -83 |
| Banda | warm | 457.6 → 391.5 | 1.17× [1.16–1.18] | 415 → 316 | -95 |
| Banda | hot | 87.0 → 39.0 | 2.26× [2.20–2.29] | 423 → 316 | -103 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 33560.4 → 32076.1 | 1.05× [1.05–1.06] | 696 → 394 | -302 |
| Banda | warm | 650.9 → 574.5 | 1.12× [1.10–1.15] | 723 → 395 | -327 |
| Banda | hot | 97.3 → 40.9 | 2.38× [2.31–2.41] | 747 → 395 | -348 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 15858.8 → 14444.2 | 1.10× [1.07–1.13] | 592 → 466 | -121 |
| Banda | warm | 873.9 → 800.5 | 1.08× [1.08–1.11] | 618 → 467 | -150 |
| Banda | hot | 92.2 → 39.9 | 2.30× [2.26–2.31] | 639 → 467 | -168 |
