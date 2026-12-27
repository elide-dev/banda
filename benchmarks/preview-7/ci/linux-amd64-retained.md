## Upstream builds on linux-x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

2026-12-27 UTC · `6cc1a9d0b65b` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.7 · JDK 25.0.2+10-69

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler.

**Experimental settings.** Banda uses `--host_jvm_args=-Dpolyglot.engine.FirstTierCompilationThreshold=5000`. Stock Bazel keeps its defaults.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Post-GC RSS

**Banda · 197.6 MiB** vs 526.2 MiB for stock across target medians. Banda had lower post-GC RSS on 10/10 targets.

Post-GC RSS measures the Bazel server alone after a confirmed GC request and 12 seconds idle. Peak RSS is the highest reading across the three timed builds in each trial. Arrows show stock → candidate medians in MiB. Δ vs control is the median paired post-GC difference.

| Project | Candidate | Post-GC RSS | Δ vs control | Peak RSS | Before GC | At return | RSS change after GC |
|---|---|---:|---:|---:|---:|---:|---:|
| guice | Banda | 541.7 → 197.0 | -343.7 | 577.0 → 752.4 | 575.8 → 752.4 | 581.7 → 198.6 | -32.8 → -554.4 |
| flogger | Banda | 559.5 → 205.4 | -354.4 | 597.3 → 810.2 | 593.8 → 810.2 | 601.8 → 204.5 | -20.1 → -604.9 |
| trufflecel | Banda | 553.0 → 207.5 | -346.9 | 567.0 → 822.4 | 562.5 → 822.3 | 574.6 → 206.4 | -9.5 → -614.8 |
| closure-compiler | Banda | 584.8 → 212.6 | -372.2 | 568.6 → 798.8 | 582.1 → 798.8 | 585.4 → 213.2 | 6.9 → -584.9 |
| dagger | Banda | 533.5 → 198.1 | -334.3 | 532.7 → 779.3 | 534.9 → 779.0 | 541.8 → 198.6 | 5.6 → -581.1 |
| flogger-checks | Banda | 518.9 → 198.9 | -320.6 | 555.0 → 742.9 | 550.4 → 742.8 | 557.1 → 199.2 | -32.1 → -543.9 |
| brotli | Banda | 385.9 → 166.7 | -219.4 | 384.0 → 347.9 | 380.9 → 347.9 | 385.6 → 165.8 | 5.8 → -181.2 |
| snappy | Banda | 384.3 → 166.9 | -218.9 | 386.0 → 343.6 | 378.2 → 343.2 | 384.2 → 166.3 | 6.1 → -176.3 |
| re2 | Banda | 446.4 → 171.5 | -274.9 | 448.1 → 409.4 | 440.1 → 409.4 | 446.3 → 170.8 | 5.7 → -238.0 |
| abseil-cpp | Banda | 468.9 → 184.1 | -284.8 | 463.3 → 480.3 | 461.9 → 480.1 | 468.3 → 183.5 | 6.8 → -297.1 |

Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is the median of settled minus pre-request RSS for each server. Negative values mean less resident memory. This includes idle work and page release and does not measure the size of discarded objects.

### Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower peak RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 10/10 | 3/10 | 3/10 |
| Banda | warm | 10/10 | 3/10 | 3/10 |
| Banda | hot | 10/10 | 3/10 | 3/10 |

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10048.1 → 8284.9 | 1.23× [1.21–1.45] | 515 → 751 | +236 |
| Banda | warm | 1384.1 → 1273.7 | 1.09× [1.06–1.09] | 565 → 752 | +187 |
| Banda | hot | 86.6 → 25.7 | 3.37× [3.03–4.78] | 577 → 752 | +175 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9281.6 → 7333.3 | 1.27× [1.26–1.28] | 577 → 810 | +271 |
| Banda | warm | 268.8 → 189.1 | 1.38× [1.30–1.74] | 597 → 810 | +253 |
| Banda | hot | 95.3 → 34.0 | 2.77× [2.62–3.76] | 596 → 810 | +251 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 12035.9 → 10318.0 | 1.17× [1.15–1.21] | 534 → 822 | +287 |
| Banda | warm | 1214.6 → 1101.4 | 1.07× [1.03–1.17] | 551 → 822 | +272 |
| Banda | hot | 106.6 → 30.9 | 3.05× [2.24–3.46] | 567 → 822 | +254 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 18170.1 → 16390.9 | 1.11× [1.10–1.15] | 545 → 795 | +251 |
| Banda | warm | 5622.7 → 5464.4 | 1.02× [1.01–1.03] | 567 → 797 | +230 |
| Banda | hot | 176.7 → 85.7 | 1.83× [1.78–2.36] | 569 → 799 | +232 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10311.4 → 8452.4 | 1.22× [1.20–1.23] | 506 → 779 | +264 |
| Banda | warm | 971.4 → 916.6 | 1.06× [1.04–1.09] | 529 → 779 | +241 |
| Banda | hot | 112.0 → 30.9 | 3.65× [3.10–5.95] | 533 → 779 | +237 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7488.3 → 5706.6 | 1.31× [1.30–1.36] | 507 → 742 | +245 |
| Banda | warm | 187.5 → 94.3 | 2.01× [1.73–2.05] | 538 → 743 | +205 |
| Banda | hot | 129.6 → 27.7 | 4.30× [4.07–4.73] | 555 → 743 | +188 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4853.5 → 3140.9 | 1.56× [1.53–1.56] | 359 → 347 | -14 |
| Banda | warm | 372.7 → 315.3 | 1.18× [1.15–1.24] | 379 → 348 | -34 |
| Banda | hot | 70.9 → 17.1 | 4.41× [3.30–4.45] | 384 → 348 | -38 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4291.4 → 2591.7 | 1.66× [1.61–1.67] | 365 → 342 | -26 |
| Banda | warm | 383.4 → 321.2 | 1.19× [1.18–1.19] | 379 → 344 | -38 |
| Banda | hot | 69.3 → 16.4 | 4.16× [4.14–4.86] | 386 → 343 | -46 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14148.4 → 12740.2 | 1.11× [0.93–1.12] | 420 → 409 | -11 |
| Banda | warm | 690.2 → 620.9 | 1.11× [1.11–1.11] | 439 → 409 | -30 |
| Banda | hot | 75.7 → 18.1 | 4.18× [3.95–4.29] | 448 → 409 | -39 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7214.6 → 5411.0 | 1.33× [1.33–1.41] | 432 → 479 | +48 |
| Banda | warm | 442.3 → 372.1 | 1.19× [1.17–1.19] | 457 → 480 | +24 |
| Banda | hot | 76.6 → 17.1 | 4.62× [4.17–5.27] | 463 → 480 | +17 |
