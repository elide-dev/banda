## Upstream builds on darwin-arm64 · Apple M5 Max

2026-12-30 UTC · `3d9593756e01` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.10 · JDK 25.0.2+10-69 · rules_elide `091d8906e786` · Elide 1.7.0-rc.4

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Post-GC RSS

**Banda · 175.7 MiB** vs 525.2 MiB for stock across target medians. Banda had lower post-GC RSS on 10/10 targets.

**Banda + Elide · 202.9 MiB** vs 540.4 MiB for stock across target medians. Banda + Elide had lower post-GC RSS on 6/6 targets.

Post-GC RSS measures the Bazel server alone after a confirmed GC request and 12 seconds idle. Peak RSS is the highest reading across the three timed builds in each trial. Arrows show stock → candidate medians in MiB. Δ vs control is the median paired post-GC difference.

| Project | Candidate | Post-GC RSS | Δ vs control | Peak RSS | Before GC | At return | RSS change after GC |
|---|---|---:|---:|---:|---:|---:|---:|
| guice | Banda | 535.1 → 174.9 | -360.2 | 772.1 → 393.5 | 772.7 → 178.9 | 783.8 → 173.3 | -226.2 → -3.6 |
| guice | Banda + Elide | 535.1 → 200.6 | -333.1 | 772.1 → 445.2 | 772.7 → 205.4 | 783.8 → 197.8 | -226.2 → -4.3 |
| flogger | Banda | 545.6 → 183.2 | -362.5 | 782.5 → 426.3 | 766.9 → 185.5 | 776.0 → 181.2 | -221.3 → -2.4 |
| flogger | Banda + Elide | 545.6 → 205.2 | -355.3 | 782.5 → 458.5 | 766.9 → 212.6 | 776.0 → 203.4 | -221.3 → -5.4 |
| trufflecel | Banda | 564.4 → 192.2 | -372.2 | 752.2 → 456.7 | 750.1 → 197.0 | 759.4 → 189.6 | -184.0 → -4.9 |
| trufflecel | Banda + Elide | 564.4 → 202.6 | -359.3 | 752.2 → 470.8 | 750.1 → 207.1 | 759.4 → 199.6 | -184.0 → -4.2 |
| closure-compiler | Banda | 561.9 → 194.7 | -367.2 | 756.3 → 421.6 | 742.0 → 199.2 | 749.1 → 190.8 | -180.0 → -4.5 |
| closure-compiler | Banda + Elide | 561.9 → 208.5 | -353.4 | 756.3 → 456.4 | 742.0 → 216.7 | 749.1 → 206.1 | -180.0 → -8.1 |
| dagger | Banda | 526.3 → 177.0 | -349.4 | 765.4 → 397.0 | 752.7 → 179.6 | 761.1 → 175.0 | -226.4 → -2.2 |
| dagger | Banda + Elide | 526.3 → 203.1 | -323.1 | 765.4 → 472.0 | 752.7 → 209.3 | 761.1 → 200.7 | -226.4 → -6.0 |
| flogger-checks | Banda | 524.1 → 176.5 | -347.6 | 755.0 → 396.3 | 760.0 → 179.5 | 766.6 → 175.1 | -227.6 → -2.8 |
| flogger-checks | Banda + Elide | 524.1 → 199.1 | -325.6 | 755.0 → 443.3 | 760.0 → 205.5 | 766.6 → 197.1 | -227.6 → -7.1 |
| brotli | Banda | 387.8 → 150.1 | -237.7 | 419.8 → 339.9 | 422.5 → 150.7 | 432.5 → 148.5 | -32.8 → -0.2 |
| snappy | Banda | 394.4 → 150.3 | -244.4 | 451.2 → 328.4 | 457.2 → 150.9 | 467.2 → 148.3 | -62.7 → -0.5 |
| re2 | Banda | 438.9 → 153.9 | -285.0 | 695.4 → 359.9 | 692.7 → 155.9 | 699.9 → 152.5 | -253.8 → -1.2 |
| abseil-cpp | Banda | 437.9 → 168.8 | -269.2 | 656.3 → 393.6 | 652.8 → 170.9 | 659.8 → 166.3 | -209.0 → -2.5 |

Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is the median of settled minus pre-request RSS for each server. Negative values mean less resident memory. This includes idle work and page release and does not measure the size of discarded objects.

### Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower peak RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 8/10 | 10/10 | 8/10 |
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
| Banda | cold | 9073.0 → 7046.8 | 1.29× [1.20–1.91] | 744 → 393 | -351 |
| Banda | warm | 1058.4 → 987.6 | 1.10× [1.05–1.15] | 771 → 239 | -532 |
| Banda | hot | 101.9 → 40.3 | 2.50× [2.24–2.62] | 772 → 263 | -508 |
| Banda + Elide | cold | 9073.0 → 13873.0 | 0.66× [0.51–0.97] | 744 → 445 | -299 |
| Banda + Elide | warm | 1058.4 → 703.3 | 1.50× [1.50–1.55] | 771 → 252 | -517 |
| Banda + Elide | hot | 101.9 → 43.6 | 2.07× [1.45–2.51] | 772 → 278 | -490 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7988.0 → 8036.8 | 0.97× [0.97–2.16] | 729 → 426 | -302 |
| Banda | warm | 265.1 → 161.3 | 1.59× [1.41–1.67] | 778 → 245 | -534 |
| Banda | hot | 132.0 → 45.9 | 2.88× [2.12–2.92] | 783 → 278 | -505 |
| Banda + Elide | cold | 7988.0 → 12948.5 | 0.66× [0.60–0.97] | 729 → 458 | -279 |
| Banda + Elide | warm | 265.1 → 146.5 | 1.69× [1.52–1.84] | 778 → 277 | -515 |
| Banda + Elide | hot | 132.0 → 45.6 | 2.19× [1.86–2.89] | 783 → 305 | -497 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10987.6 → 9501.0 | 1.16× [0.81–1.21] | 745 → 457 | -283 |
| Banda | warm | 957.6 → 905.3 | 1.06× [1.00–1.07] | 748 → 255 | -494 |
| Banda | hot | 100.5 → 42.0 | 2.46× [2.39–2.92] | 750 → 269 | -478 |
| Banda + Elide | cold | 10987.6 → 16123.5 | 0.67× [0.64–0.69] | 745 → 471 | -275 |
| Banda + Elide | warm | 957.6 → 846.5 | 1.13× [1.07–1.19] | 748 → 283 | -466 |
| Banda + Elide | hot | 100.5 → 47.4 | 2.22× [2.06–2.66] | 750 → 303 | -447 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14990.4 → 13151.7 | 1.14× [0.81–1.21] | 726 → 422 | -304 |
| Banda | warm | 4701.6 → 4584.2 | 1.03× [1.01–1.04] | 745 → 252 | -494 |
| Banda | hot | 103.4 → 50.1 | 2.06× [1.36–2.38] | 756 → 243 | -513 |
| Banda + Elide | cold | 14990.4 → 20653.0 | 0.77× [0.69–0.77] | 726 → 456 | -275 |
| Banda + Elide | warm | 4701.6 → 5011.7 | 0.94× [0.94–0.95] | 745 → 297 | -464 |
| Banda + Elide | hot | 103.4 → 53.6 | 1.86× [1.83–2.22] | 756 → 252 | -507 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9384.7 → 8430.0 | 1.17× [0.81–1.24] | 754 → 397 | -355 |
| Banda | warm | 766.7 → 665.4 | 1.14× [1.13–1.38] | 763 → 219 | -543 |
| Banda | hot | 125.8 → 41.1 | 3.06× [2.13–3.65] | 761 → 233 | -528 |
| Banda + Elide | cold | 9384.7 → 12267.6 | 0.76× [0.66–0.77] | 754 → 472 | -277 |
| Banda + Elide | warm | 766.7 → 312.3 | 2.59× [2.40–2.80] | 763 → 265 | -498 |
| Banda + Elide | hot | 125.8 → 44.2 | 2.95× [1.38–3.36] | 761 → 289 | -479 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 6533.7 → 4750.7 | 1.34× [1.33–1.38] | 744 → 396 | -347 |
| Banda | warm | 163.5 → 93.1 | 1.78× [1.74–1.85] | 751 → 210 | -540 |
| Banda | hot | 96.0 → 41.8 | 2.42× [2.15–2.44] | 755 → 223 | -532 |
| Banda + Elide | cold | 6533.7 → 11513.9 | 0.57× [0.55–0.60] | 744 → 443 | -300 |
| Banda + Elide | warm | 163.5 → 55.9 | 2.96× [2.90–3.02] | 751 → 253 | -499 |
| Banda + Elide | hot | 96.0 → 41.4 | 2.38× [2.25–2.47] | 755 → 269 | -489 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10224.2 → 8363.4 | 1.33× [1.06–1.34] | 396 → 340 | -57 |
| Banda | warm | 219.1 → 150.4 | 1.43× [1.39–1.46] | 415 → 190 | -225 |
| Banda | hot | 76.9 → 36.9 | 2.29× [1.98–2.39] | 420 → 199 | -227 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9110.1 → 7615.3 | 1.19× [1.17–1.21] | 404 → 328 | -68 |
| Banda | warm | 390.0 → 319.4 | 1.21× [1.20–1.23] | 436 → 169 | -267 |
| Banda | hot | 77.1 → 33.7 | 2.29× [2.26–2.34] | 451 → 180 | -276 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 27750.0 → 28392.7 | 0.98× [0.96–1.05] | 672 → 360 | -312 |
| Banda | warm | 547.4 → 469.9 | 1.14× [1.04–1.17] | 692 → 356 | -336 |
| Banda | hot | 80.1 → 36.7 | 2.24× [2.11–2.43] | 695 → 356 | -340 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 13737.2 → 12013.2 | 1.11× [1.08–1.58] | 599 → 394 | -207 |
| Banda | warm | 653.7 → 587.6 | 1.11× [1.06–1.13] | 646 → 227 | -418 |
| Banda | hot | 77.8 → 34.3 | 2.29× [2.21–2.39] | 656 → 229 | -419 |
