## Upstream builds on darwin-arm64 · Apple M5 Max

2026-12-30 UTC · `3e0146860855` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.10 · JDK 25.0.2+10-69 · rules_elide `091d8906e786` · Elide 1.7.0-rc.4

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Post-GC RSS

**Banda · 171.4 MiB** vs 513.8 MiB for stock across target medians. Banda had lower post-GC RSS on 10/10 targets.

**Banda + Elide · 200.1 MiB** vs 550.7 MiB for stock across target medians. Banda + Elide had lower post-GC RSS on 6/6 targets.

Post-GC RSS measures the Bazel server alone after a confirmed GC request and 12 seconds idle. Peak RSS is the highest reading across the three timed builds in each trial. Arrows show stock → candidate medians in MiB. Δ vs control is the median paired post-GC difference.

| Project | Candidate | Post-GC RSS | Δ vs control | Peak RSS | Before GC | At return | RSS change after GC |
|---|---|---:|---:|---:|---:|---:|---:|
| guice | Banda | 521.5 → 171.1 | -350.6 | 756.2 → 263.3 | 759.5 → 187.6 | 770.1 → 169.6 | -246.1 → -16.8 |
| guice | Banda + Elide | 521.5 → 198.3 | -323.2 | 756.2 → 325.2 | 759.5 → 204.4 | 770.1 → 194.6 | -246.1 → -6.1 |
| flogger | Banda | 556.7 → 179.8 | -376.9 | 772.9 → 283.1 | 760.2 → 195.1 | 768.3 → 177.4 | -227.1 → -13.5 |
| flogger | Banda + Elide | 556.7 → 202.4 | -354.2 | 772.9 → 336.1 | 760.2 → 211.4 | 768.3 → 200.2 | -227.1 → -8.8 |
| trufflecel | Banda | 568.7 → 188.5 | -379.5 | 771.2 → 308.3 | 755.3 → 195.3 | 763.6 → 187.3 | -185.1 → -6.8 |
| trufflecel | Banda + Elide | 568.7 → 199.6 | -369.2 | 771.2 → 334.4 | 755.3 → 215.4 | 763.6 → 196.8 | -185.1 → -15.8 |
| closure-compiler | Banda | 584.2 → 189.6 | -394.6 | 761.8 → 305.6 | 763.0 → 196.1 | 771.3 → 187.6 | -179.0 → -6.9 |
| closure-compiler | Banda + Elide | 584.2 → 205.3 | -378.9 | 761.8 → 337.0 | 763.0 → 215.4 | 771.3 → 202.9 | -179.0 → -9.5 |
| dagger | Banda | 544.6 → 171.6 | -373.0 | 774.6 → 272.0 | 772.3 → 176.6 | 780.2 → 170.5 | -227.4 → -4.7 |
| dagger | Banda + Elide | 544.6 → 200.6 | -357.8 | 774.6 → 342.1 | 772.3 → 209.0 | 780.2 → 198.0 | -227.4 → -8.4 |
| flogger-checks | Banda | 506.1 → 173.2 | -333.5 | 741.4 → 264.5 | 752.0 → 177.4 | 759.4 → 171.2 | -246.9 → -4.2 |
| flogger-checks | Banda + Elide | 506.1 → 197.2 | -308.9 | 741.4 → 326.7 | 752.0 → 204.2 | 759.4 → 194.5 | -246.9 → -6.6 |
| brotli | Banda | 391.4 → 145.7 | -245.7 | 425.7 → 213.6 | 433.8 → 152.4 | 444.2 → 144.2 | -42.4 → -6.8 |
| snappy | Banda | 390.2 → 145.8 | -244.5 | 456.4 → 206.9 | 460.4 → 147.4 | 470.7 → 144.0 | -77.1 → -1.8 |
| re2 | Banda | 430.9 → 140.8 | -291.1 | 686.2 → 219.8 | 683.6 → 173.9 | 692.2 → 148.8 | -250.4 → -23.5 |
| abseil-cpp | Banda | 443.0 → 164.9 | -277.7 | 657.1 → 279.8 | 648.0 → 173.9 | 655.9 → 163.1 | -204.9 → -9.0 |

Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is the median of settled minus pre-request RSS for each server. Negative values mean less resident memory. This includes idle work and page release and does not measure the size of discarded objects.

### Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower peak RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 10/10 | 10/10 | 10/10 |
| Banda | warm | 10/10 | 10/10 | 10/10 |
| Banda | hot | 10/10 | 10/10 | 10/10 |
| Banda + Elide | cold | 0/6 | 6/6 | 0/6 |
| Banda + Elide | warm | 5/6 | 6/6 | 5/6 |
| Banda + Elide | hot | 6/6 | 6/6 | 6/6 |

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

Banda + Elide · 473 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 8565.4 → 6761.5 | 1.28× [1.25–1.31] | 742 → 263 | -477 |
| Banda | warm | 949.1 → 894.5 | 1.07× [1.06–1.47] | 755 → 233 | -522 |
| Banda | hot | 110.1 → 47.8 | 2.30× [1.87–3.51] | 756 → 257 | -499 |
| Banda + Elide | cold | 8565.4 → 12780.5 | 0.67× [0.50–0.67] | 742 → 325 | -420 |
| Banda + Elide | warm | 949.1 → 608.5 | 1.59× [1.55–2.01] | 755 → 251 | -503 |
| Banda + Elide | hot | 110.1 → 44.3 | 2.48× [2.05–3.86] | 756 → 274 | -483 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7919.7 → 6004.9 | 1.32× [1.24–1.32] | 739 → 283 | -456 |
| Banda | warm | 246.2 → 154.6 | 1.59× [1.24–2.89] | 768 → 244 | -524 |
| Banda | hot | 98.7 → 59.1 | 1.59× [1.51–1.81] | 773 → 281 | -492 |
| Banda + Elide | cold | 7919.7 → 14077.7 | 0.56× [0.49–0.59] | 739 → 336 | -400 |
| Banda + Elide | warm | 246.2 → 135.6 | 1.68× [1.65–3.04] | 768 → 279 | -488 |
| Banda + Elide | hot | 98.7 → 44.5 | 2.36× [1.58–2.36] | 773 → 300 | -466 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10269.8 → 8825.0 | 1.16× [1.16–1.16] | 759 → 308 | -442 |
| Banda | warm | 1027.0 → 830.4 | 1.09× [1.09–1.32] | 771 → 252 | -519 |
| Banda | hot | 89.1 → 37.9 | 2.32× [1.51–2.49] | 759 → 272 | -495 |
| Banda + Elide | cold | 10269.8 → 15574.8 | 0.67× [0.65–0.67] | 759 → 334 | -425 |
| Banda + Elide | warm | 1027.0 → 773.6 | 1.17× [1.07–1.45] | 771 → 283 | -488 |
| Banda + Elide | hot | 89.1 → 56.7 | 1.57× [1.38–1.85] | 759 → 315 | -443 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14721.7 → 12640.1 | 1.16× [1.09–1.18] | 743 → 306 | -443 |
| Banda | warm | 4460.0 → 4391.0 | 1.02× [0.93–1.03] | 761 → 250 | -513 |
| Banda | hot | 104.2 → 49.1 | 2.04× [1.85–2.41] | 762 → 237 | -530 |
| Banda + Elide | cold | 14721.7 → 20685.5 | 0.73× [0.71–0.79] | 743 → 337 | -406 |
| Banda + Elide | warm | 4460.0 → 4872.5 | 0.94× [0.89–1.09] | 761 → 296 | -471 |
| Banda + Elide | hot | 104.2 → 52.0 | 1.98× [1.97–2.06] | 762 → 256 | -507 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9326.3 → 8018.9 | 1.23× [1.13–1.35] | 761 → 272 | -495 |
| Banda | warm | 708.5 → 686.8 | 1.12× [0.96–1.16] | 775 → 214 | -559 |
| Banda | hot | 98.0 → 40.0 | 2.45× [1.74–2.84] | 774 → 226 | -547 |
| Banda + Elide | cold | 9326.3 → 12407.5 | 0.77× [0.75–0.83] | 761 → 342 | -424 |
| Banda + Elide | warm | 708.5 → 294.3 | 2.46× [2.27–2.63] | 775 → 260 | -513 |
| Banda + Elide | hot | 98.0 → 42.6 | 2.30× [1.49–2.75] | 774 → 286 | -489 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7148.7 → 4784.9 | 1.54× [1.35–1.69] | 729 → 265 | -466 |
| Banda | warm | 170.3 → 86.5 | 1.97× [1.89–2.91] | 740 → 211 | -529 |
| Banda | hot | 98.1 → 41.2 | 2.42× [2.18–3.28] | 741 → 230 | -511 |
| Banda + Elide | cold | 7148.7 → 11391.1 | 0.61× [0.58–0.73] | 729 → 327 | -398 |
| Banda + Elide | warm | 170.3 → 53.0 | 3.00× [2.94–5.07] | 740 → 254 | -487 |
| Banda + Elide | hot | 98.1 → 41.0 | 2.41× [2.19–3.36] | 741 → 276 | -464 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10603.1 → 7586.1 | 1.38× [1.23–1.40] | 396 → 214 | -180 |
| Banda | warm | 207.4 → 150.2 | 1.43× [1.35–1.64] | 415 → 190 | -226 |
| Banda | hot | 78.2 → 39.8 | 1.96× [1.96–2.33] | 425 → 203 | -224 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9230.4 → 8043.4 | 1.20× [1.15–1.22] | 406 → 207 | -199 |
| Banda | warm | 373.2 → 301.5 | 1.23× [1.20–1.24] | 437 → 175 | -263 |
| Banda | hot | 81.5 → 30.6 | 2.62× [2.50–2.66] | 456 → 176 | -281 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 29187.2 → 28081.0 | 1.10× [1.03–1.12] | 663 → 220 | -443 |
| Banda | warm | 582.0 → 450.6 | 1.29× [1.14–1.39] | 681 → 218 | -462 |
| Banda | hot | 92.4 → 35.4 | 2.20× [2.17–2.94] | 686 → 219 | -467 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 13997.0 → 12148.1 | 1.15× [1.07–1.17] | 598 → 280 | -317 |
| Banda | warm | 681.9 → 584.8 | 1.12× [1.11–1.20] | 635 → 224 | -411 |
| Banda | hot | 79.9 → 42.8 | 1.90× [1.75–2.15] | 657 → 242 | -415 |
