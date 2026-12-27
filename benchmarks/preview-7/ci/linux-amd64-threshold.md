## Upstream builds on linux-x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

2026-12-27 UTC · `b7eba8b09cbd` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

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
| Banda | cold | 10/10 | 2/10 | 2/10 |
| Banda | warm | 10/10 | 2/10 | 2/10 |
| Banda | hot | 10/10 | 3/10 | 3/10 |

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10145.0 → 8204.4 | 1.24× [1.21–1.26] | 529 → 753 | +225 |
| Banda | warm | 1379.5 → 1286.1 | 1.07× [1.07–1.12] | 563 → 753 | +191 |
| Banda | hot | 96.6 → 23.3 | 4.07× [3.56–5.65] | 564 → 754 | +191 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9300.8 → 7335.1 | 1.27× [1.26–1.28] | 612 → 845 | +233 |
| Banda | warm | 264.2 → 174.9 | 1.51× [1.27–1.70] | 632 → 846 | +214 |
| Banda | hot | 95.4 → 38.2 | 2.55× [2.50–2.89] | 635 → 846 | +211 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 12406.1 → 10267.8 | 1.21× [1.19–1.21] | 521 → 819 | +298 |
| Banda | warm | 1268.8 → 1120.6 | 1.13× [1.01–1.16] | 547 → 819 | +272 |
| Banda | hot | 100.4 → 35.0 | 3.14× [2.42–3.81] | 546 → 822 | +275 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 18147.5 → 16559.4 | 1.10× [1.06–1.10] | 530 → 787 | +257 |
| Banda | warm | 5632.5 → 5523.7 | 1.02× [1.01–1.03] | 569 → 788 | +221 |
| Banda | hot | 141.0 → 87.5 | 1.65× [1.61–1.90] | 577 → 791 | +214 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10372.5 → 8455.9 | 1.23× [1.20–1.24] | 492 → 763 | +273 |
| Banda | warm | 1012.1 → 903.3 | 1.12× [1.10–1.12] | 512 → 764 | +260 |
| Banda | hot | 118.4 → 30.4 | 3.91× [3.77–4.50] | 513 → 764 | +253 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7550.1 → 5684.4 | 1.35× [1.30–1.35] | 508 → 727 | +221 |
| Banda | warm | 194.3 → 95.7 | 2.03× [1.89–2.07] | 551 → 728 | +176 |
| Banda | hot | 154.2 → 26.2 | 6.03× [5.49–6.10] | 561 → 728 | +166 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4908.8 → 3168.3 | 1.55× [1.49–1.59] | 371 → 341 | -30 |
| Banda | warm | 379.7 → 320.0 | 1.20× [1.19–1.20] | 390 → 340 | -50 |
| Banda | hot | 75.3 → 19.0 | 3.95× [3.82–5.34] | 408 → 340 | -57 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4279.8 → 2631.8 | 1.63× [1.49–1.68] | 371 → 342 | -35 |
| Banda | warm | 391.2 → 323.9 | 1.21× [1.19–1.23] | 392 → 342 | -56 |
| Banda | hot | 65.2 → 14.4 | 4.46× [4.39–5.12] | 394 → 342 | -57 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14225.8 → 12510.4 | 1.14× [1.11–1.14] | 388 → 408 | +20 |
| Banda | warm | 696.8 → 624.9 | 1.12× [1.09–1.12] | 406 → 409 | +2 |
| Banda | hot | 84.5 → 14.7 | 5.37× [4.79–6.11] | 414 → 409 | -6 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7529.4 → 5664.9 | 1.32× [1.30–1.42] | 420 → 489 | +72 |
| Banda | warm | 440.7 → 372.3 | 1.18× [1.18–1.25] | 435 → 491 | +57 |
| Banda | hot | 77.6 → 18.4 | 4.04× [3.89–58.36] | 441 → 491 | +51 |
