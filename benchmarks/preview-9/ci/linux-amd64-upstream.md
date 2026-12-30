# Upstream builds on Linux x86-64 · AMD Ryzen Threadripper PRO 9965WX

[Method and CI status](README.md#method-and-verification) · [Raw trials](linux-amd64-upstream.json) · [Release checksums](../../../releases/v9.4.0-trufflestar.9/SHA256SUMS)

2026-12-27 UTC · `b73ac5a57f80` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.9 · JDK 25.0.2+10-69 · rules_elide `091d8906e786` · Elide 1.7.0-rc.4

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of the three stock-to-candidate time ratios. This can differ from dividing the displayed medians. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

## Hot RSS

**Banda · 197.5 MiB** vs 521.5 MiB for stock across target medians. Banda had lower hot RSS on 10/10 targets.

**Banda + Elide · 225.8 MiB** vs 539.3 MiB for stock across target medians. Banda + Elide had lower hot RSS on 6/6 targets.

Hot RSS measures the Bazel server after a confirmed garbage collection and 12 seconds idle, outside the timed builds. Peak RSS is the highest reading across the three timed builds in each trial. Arrows show stock → candidate medians in MiB. Δ vs control is the median paired difference in hot RSS.

| Project | Candidate | Hot RSS | Δ vs control | Peak RSS | Before GC | At return | RSS change after GC |
|---|---|---:|---:|---:|---:|---:|---:|
| guice | Banda | 527.4 → 197.5 | -331.4 | 525.6 → 721.8 | 525.3 → 721.9 | 529.2 → 198.5 | -3.6 → -524.3 |
| guice | Banda + Elide | 527.4 → 222.7 | -305.1 | 525.6 → 1141.1 | 525.3 → 1141.2 | 529.2 → 223.3 | -3.6 → -917.3 |
| flogger | Banda | 576.6 → 204.6 | -371.7 | 591.4 → 796.8 | 580.5 → 796.8 | 587.2 → 205.2 | -3.3 → -592.7 |
| flogger | Banda + Elide | 576.6 → 228.2 | -345.3 | 591.4 → 1226.1 | 580.5 → 1226.1 | 587.2 → 229.0 | -3.3 → -994.9 |
| trufflecel | Banda | 541.4 → 207.2 | -333.2 | 568.3 → 822.3 | 568.3 → 822.2 | 576.5 → 208.6 | -26.8 → -615.4 |
| trufflecel | Banda + Elide | 541.4 → 224.1 | -317.2 | 568.3 → 1249.6 | 568.3 → 1249.6 | 576.5 → 223.6 | -26.8 → -1026.5 |
| closure-compiler | Banda | 555.8 → 212.8 | -342.4 | 552.7 → 765.4 | 549.6 → 765.5 | 555.5 → 213.0 | 5.0 → -554.4 |
| closure-compiler | Banda + Elide | 555.8 → 232.0 | -325.3 | 552.7 → 1313.2 | 549.6 → 1313.4 | 555.5 → 232.0 | 5.0 → -1081.4 |
| dagger | Banda | 515.6 → 198.2 | -317.4 | 523.5 → 773.3 | 522.0 → 773.3 | 531.8 → 199.3 | -6.4 → -575.1 |
| dagger | Banda + Elide | 515.6 → 227.6 | -290.5 | 523.5 → 1207.0 | 522.0 → 1206.8 | 531.8 → 228.1 | -6.4 → -981.7 |
| flogger-checks | Banda | 537.3 → 197.4 | -341.5 | 544.5 → 698.6 | 541.4 → 698.6 | 549.8 → 198.5 | -13.0 → -498.0 |
| flogger-checks | Banda + Elide | 537.3 → 222.0 | -315.2 | 544.5 → 1130.6 | 541.4 → 1130.6 | 549.8 → 222.9 | -13.0 → -908.0 |
| brotli | Banda | 394.7 → 168.5 | -226.0 | 393.2 → 339.7 | 387.8 → 339.7 | 394.4 → 168.0 | 6.1 → -170.9 |
| snappy | Banda | 396.1 → 167.2 | -228.8 | 395.6 → 348.2 | 390.8 → 348.2 | 396.0 → 167.5 | 5.3 → -181.0 |
| re2 | Banda | 432.0 → 172.2 | -259.0 | 429.1 → 411.6 | 424.9 → 411.3 | 431.7 → 171.3 | 5.5 → -239.3 |
| abseil-cpp | Banda | 443.1 → 184.2 | -259.0 | 458.7 → 481.4 | 451.5 → 481.5 | 459.8 → 185.6 | -8.4 → -296.8 |

Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is the median of settled minus pre-request RSS for each server. Negative values mean less resident memory. This includes idle work and page release and does not measure the size of discarded objects.

## Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower peak RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 10/10 | 2/10 | 2/10 |
| Banda | warm | 10/10 | 3/10 | 3/10 |
| Banda | hot | 10/10 | 3/10 | 3/10 |
| Banda + Elide | cold | 6/6 | 0/6 | 0/6 |
| Banda + Elide | warm | 5/6 | 0/6 | 0/6 |
| Banda + Elide | hot | 6/6 | 0/6 | 0/6 |

## Per-target results

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

Banda + Elide · 473 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 11625.9 → 8607.1 | 1.34× [1.22–1.39] | 501 → 718 | +237 |
| Banda | warm | 1520.5 → 1397.0 | 1.09× [0.99–1.19] | 522 → 719 | +211 |
| Banda | hot | 182.9 → 38.3 | 4.97× [3.00–5.12] | 526 → 722 | +207 |
| Banda + Elide | cold | 11625.9 → 10060.9 | 1.16× [1.14–1.26] | 501 → 1139 | +640 |
| Banda + Elide | warm | 1520.5 → 876.8 | 1.70× [1.50–2.10] | 522 → 1141 | +621 |
| Banda + Elide | hot | 182.9 → 35.7 | 5.12× [2.29–5.77] | 526 → 1141 | +616 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10717.0 → 8465.7 | 1.27× [1.19–1.33] | 567 → 795 | +229 |
| Banda | warm | 299.3 → 234.4 | 1.41× [1.23–1.95] | 591 → 797 | +205 |
| Banda | hot | 137.1 → 41.0 | 2.85× [2.29–5.02] | 587 → 797 | +210 |
| Banda + Elide | cold | 10717.0 → 10017.6 | 1.04× [1.04–1.29] | 567 → 1224 | +657 |
| Banda + Elide | warm | 299.3 → 143.5 | 2.05× [2.00–3.52] | 591 → 1224 | +636 |
| Banda + Elide | hot | 137.1 → 63.1 | 2.17× [0.11–8.58] | 587 → 1226 | +643 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 13127.5 → 10342.1 | 1.27× [1.07–1.35] | 512 → 821 | +308 |
| Banda | warm | 1456.3 → 1172.1 | 1.24× [0.97–1.26] | 555 → 822 | +268 |
| Banda | hot | 142.4 → 36.5 | 3.92× [2.57–4.94] | 568 → 822 | +255 |
| Banda + Elide | cold | 13127.5 → 12652.4 | 1.04× [1.02–1.05] | 512 → 1248 | +738 |
| Banda + Elide | warm | 1456.3 → 1019.3 | 1.43× [1.20–1.56] | 555 → 1250 | +694 |
| Banda + Elide | hot | 142.4 → 44.7 | 2.77× [1.54–3.18] | 568 → 1250 | +681 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 18412.5 → 16758.1 | 1.13× [1.09–1.13] | 516 → 764 | +226 |
| Banda | warm | 5650.1 → 5564.1 | 1.02× [1.02–1.02] | 540 → 765 | +200 |
| Banda | hot | 210.2 → 87.9 | 2.76× [2.39–3.81] | 553 → 765 | +184 |
| Banda + Elide | cold | 18412.5 → 18757.1 | 1.05× [0.94–1.10] | 516 → 1311 | +797 |
| Banda + Elide | warm | 5650.1 → 5924.6 | 0.96× [0.86–0.99] | 540 → 1313 | +777 |
| Banda + Elide | hot | 210.2 → 59.8 | 3.51× [2.79–5.45] | 553 → 1313 | +765 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10394.1 → 8500.3 | 1.22× [1.22–1.29] | 500 → 772 | +258 |
| Banda | warm | 999.6 → 937.8 | 1.10× [1.07–1.11] | 515 → 773 | +233 |
| Banda | hot | 167.0 → 34.0 | 5.06× [4.90–5.41] | 524 → 773 | +233 |
| Banda + Elide | cold | 10394.1 → 7240.5 | 1.49× [1.42–1.52] | 500 → 1206 | +706 |
| Banda + Elide | warm | 999.6 → 357.5 | 2.84× [1.18–3.21] | 515 → 1207 | +692 |
| Banda + Elide | hot | 167.0 → 35.4 | 5.89× [3.63–6.90] | 524 → 1207 | +683 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 8047.1 → 5726.1 | 1.42× [1.31–1.48] | 503 → 696 | +192 |
| Banda | warm | 193.5 → 97.2 | 2.17× [1.49–3.07] | 537 → 697 | +160 |
| Banda | hot | 152.9 → 30.1 | 5.07× [3.45–5.57] | 545 → 699 | +154 |
| Banda + Elide | cold | 8047.1 → 8015.2 | 1.04× [0.95–1.06] | 503 → 1129 | +626 |
| Banda + Elide | warm | 193.5 → 49.0 | 4.78× [3.95–5.99] | 537 → 1131 | +593 |
| Banda + Elide | hot | 152.9 → 35.0 | 4.53× [0.23–4.74] | 545 → 1131 | +585 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 5310.5 → 3393.3 | 1.66× [1.56–2.12] | 358 → 336 | -22 |
| Banda | warm | 442.3 → 326.6 | 1.37× [1.34–1.43] | 393 → 338 | -56 |
| Banda | hot | 110.7 → 23.5 | 4.72× [4.53–4.97] | 392 → 340 | -52 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4601.7 → 2645.5 | 1.74× [1.71–1.79] | 364 → 331 | -28 |
| Banda | warm | 436.5 → 339.7 | 1.28× [1.19–1.32] | 385 → 348 | -38 |
| Banda | hot | 102.4 → 18.8 | 5.45× [4.91–5.88] | 396 → 348 | -44 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 15179.3 → 13460.3 | 1.13× [1.13–1.16] | 393 → 410 | +17 |
| Banda | warm | 700.5 → 632.8 | 1.11× [1.11–1.22] | 425 → 412 | -14 |
| Banda | hot | 116.3 → 22.8 | 5.10× [3.87–5.73] | 429 → 411 | -18 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7855.5 → 5690.0 | 1.37× [1.34–1.38] | 421 → 478 | +57 |
| Banda | warm | 500.8 → 378.9 | 1.32× [1.18–1.68] | 446 → 480 | +33 |
| Banda | hot | 131.6 → 20.3 | 6.39× [3.95–13.64] | 459 → 481 | +26 |
