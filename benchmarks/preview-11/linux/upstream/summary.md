## Upstream builds on linux-x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

2026-12-30 UTC · `3e0146860855` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.10 · JDK 25.0.2+10-69 · rules_elide `091d8906e786` · Elide 1.7.0-rc.4

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Post-GC RSS

**Banda · 196.4 MiB** vs 583.3 MiB for stock across target medians. Banda had lower post-GC RSS on 10/10 targets.

**Banda + Elide · 224.8 MiB** vs 644.1 MiB for stock across target medians. Banda + Elide had lower post-GC RSS on 6/6 targets.

Post-GC RSS measures the Bazel server alone after a confirmed GC request and 12 seconds idle. Peak RSS is the highest reading across the three timed builds in each trial. Arrows show stock → candidate medians in MiB. Δ vs control is the median paired post-GC difference.

| Project | Candidate | Post-GC RSS | Δ vs control | Peak RSS | Before GC | At return | RSS change after GC |
|---|---|---:|---:|---:|---:|---:|---:|
| guice | Banda | 646.7 → 198.5 | -449.0 | 1061.8 → 280.2 | 1069.1 → 272.3 | 1092.6 → 198.3 | -422.4 → -74.3 |
| guice | Banda + Elide | 646.7 → 220.4 | -426.3 | 1061.8 → 355.1 | 1069.1 → 332.3 | 1092.6 → 223.2 | -422.4 → -111.9 |
| flogger | Banda | 641.5 → 204.4 | -437.4 | 1237.1 → 308.6 | 1228.4 → 296.1 | 1252.9 → 205.5 | -586.9 → -90.3 |
| flogger | Banda + Elide | 641.5 → 227.1 | -415.2 | 1237.1 → 364.4 | 1228.4 → 320.2 | 1252.9 → 228.3 | -586.9 → -93.2 |
| trufflecel | Banda | 588.1 → 205.5 | -382.6 | 1207.0 → 323.4 | 1205.9 → 276.8 | 1237.5 → 205.7 | -616.9 → -71.8 |
| trufflecel | Banda + Elide | 588.1 → 224.4 | -365.0 | 1207.0 → 362.5 | 1205.9 → 335.3 | 1237.5 → 223.7 | -616.9 → -110.9 |
| closure-compiler | Banda | 678.4 → 207.8 | -470.2 | 1236.7 → 336.3 | 1230.6 → 255.0 | 1266.5 → 205.3 | -550.4 → -47.4 |
| closure-compiler | Banda + Elide | 678.4 → 232.0 | -446.3 | 1236.7 → 375.4 | 1230.6 → 284.8 | 1266.5 → 230.8 | -550.4 → -52.8 |
| dagger | Banda | 648.4 → 197.3 | -451.1 | 1039.1 → 281.1 | 1050.2 → 253.7 | 1076.6 → 197.4 | -413.6 → -55.7 |
| dagger | Banda + Elide | 648.4 → 225.2 | -411.4 | 1039.1 → 375.1 | 1050.2 → 304.2 | 1076.6 → 227.0 | -413.6 → -73.9 |
| flogger-checks | Banda | 578.4 → 195.4 | -383.0 | 977.0 → 290.8 | 975.9 → 244.7 | 999.0 → 195.3 | -400.3 → -48.7 |
| flogger-checks | Banda + Elide | 578.4 → 220.6 | -358.2 | 977.0 → 356.9 | 975.9 → 293.8 | 999.0 → 220.5 | -400.3 → -73.2 |
| brotli | Banda | 493.2 → 161.9 | -331.3 | 530.3 → 225.5 | 533.6 → 175.3 | 556.6 → 160.8 | -46.7 → -13.2 |
| snappy | Banda | 500.1 → 162.6 | -337.6 | 567.1 → 221.5 | 568.2 → 186.0 | 588.8 → 161.8 | -78.0 → -23.5 |
| re2 | Banda | 565.7 → 172.6 | -395.3 | 856.0 → 235.2 | 851.7 → 234.2 | 874.3 → 172.2 | -272.0 → -60.7 |
| abseil-cpp | Banda | 547.0 → 182.1 | -366.4 | 791.1 → 285.8 | 787.0 → 220.6 | 809.8 → 181.2 | -246.1 → -38.1 |

Before GC and At return bracket the untimed `bazel info` request. RSS change after GC is the median of settled minus pre-request RSS for each server. Negative values mean less resident memory. This includes idle work and page release and does not measure the size of discarded objects.

### Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower peak RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 10/10 | 10/10 | 10/10 |
| Banda | warm | 10/10 | 10/10 | 10/10 |
| Banda | hot | 10/10 | 10/10 | 10/10 |
| Banda + Elide | cold | 6/6 | 6/6 | 6/6 |
| Banda + Elide | warm | 5/6 | 6/6 | 5/6 |
| Banda + Elide | hot | 6/6 | 6/6 | 6/6 |

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

Banda + Elide · 473 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9150.7 → 7588.7 | 1.20× [1.20–1.23] | 933 → 280 | -654 |
| Banda | warm | 1197.8 → 1110.8 | 1.08× [1.05–1.08] | 998 → 249 | -754 |
| Banda | hot | 131.2 → 58.9 | 2.23× [2.00–3.03] | 1062 → 272 | -790 |
| Banda + Elide | cold | 9150.7 → 7204.5 | 1.27× [1.27–1.28] | 933 → 355 | -575 |
| Banda + Elide | warm | 1197.8 → 653.7 | 1.83× [1.74–1.84] | 998 → 300 | -697 |
| Banda + Elide | hot | 131.2 → 52.6 | 2.49× [2.39–2.51] | 1062 → 332 | -729 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 8306.3 → 6681.5 | 1.24× [1.22–1.24] | 1192 → 309 | -892 |
| Banda | warm | 324.0 → 186.6 | 1.60× [1.49–1.80] | 1229 → 260 | -964 |
| Banda | hot | 136.8 → 69.3 | 1.95× [1.93–3.05] | 1237 → 296 | -936 |
| Banda + Elide | cold | 8306.3 → 6872.8 | 1.21× [1.19–1.21] | 1192 → 364 | -827 |
| Banda + Elide | warm | 324.0 → 131.6 | 2.51× [2.22–2.54] | 1229 → 291 | -936 |
| Banda + Elide | hot | 136.8 → 39.5 | 3.47× [3.46–3.61] | 1237 → 320 | -915 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 11144.9 → 9545.5 | 1.16× [1.14–1.17] | 1172 → 323 | -845 |
| Banda | warm | 1088.0 → 1005.8 | 1.06× [1.05–1.17] | 1193 → 259 | -932 |
| Banda | hot | 136.5 → 34.6 | 4.09× [3.79–4.21] | 1207 → 276 | -930 |
| Banda + Elide | cold | 11144.9 → 10518.1 | 1.07× [1.03–1.08] | 1172 → 362 | -812 |
| Banda + Elide | warm | 1088.0 → 873.3 | 1.29× [1.16–1.32] | 1193 → 304 | -902 |
| Banda + Elide | hot | 136.5 → 53.0 | 2.48× [2.32–3.71] | 1207 → 335 | -876 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14949.3 → 13446.3 | 1.10× [1.10–1.13] | 1149 → 336 | -826 |
| Banda | warm | 4916.0 → 4893.0 | 1.01× [1.00–1.02] | 1220 → 264 | -959 |
| Banda | hot | 152.3 → 44.9 | 3.30× [3.27–3.59] | 1237 → 255 | -982 |
| Banda + Elide | cold | 14949.3 → 14774.9 | 1.01× [0.99–1.04] | 1149 → 375 | -776 |
| Banda + Elide | warm | 4916.0 → 5443.5 | 0.90× [0.89–0.94] | 1220 → 298 | -921 |
| Banda + Elide | hot | 152.3 → 54.0 | 2.99× [1.97–3.14] | 1237 → 285 | -952 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9745.9 → 8023.9 | 1.21× [1.21–1.22] | 929 → 281 | -651 |
| Banda | warm | 908.6 → 796.2 | 1.13× [1.12–1.24] | 982 → 236 | -746 |
| Banda | hot | 136.4 → 30.9 | 4.35× [4.20–4.80] | 1039 → 253 | -786 |
| Banda + Elide | cold | 9745.9 → 6590.7 | 1.48× [1.47–1.48] | 929 → 375 | -566 |
| Banda + Elide | warm | 908.6 → 308.3 | 3.02× [2.95–3.09] | 982 → 277 | -708 |
| Banda + Elide | hot | 136.4 → 33.6 | 4.06× [4.06–4.22] | 1039 → 303 | -738 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 6891.1 → 5305.2 | 1.30× [1.29–1.30] | 901 → 291 | -617 |
| Banda | warm | 223.7 → 83.9 | 2.63× [2.45–2.66] | 956 → 226 | -730 |
| Banda | hot | 139.4 → 29.0 | 4.86× [4.74–5.07] | 977 → 244 | -734 |
| Banda + Elide | cold | 6891.1 → 6077.0 | 1.14× [1.12–1.15] | 901 → 357 | -543 |
| Banda + Elide | warm | 223.7 → 45.6 | 4.85× [4.48–4.96] | 956 → 268 | -688 |
| Banda + Elide | hot | 139.4 → 30.9 | 4.72× [4.38–4.75] | 977 → 293 | -686 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4818.4 → 3278.8 | 1.47× [1.46–1.47] | 490 → 225 | -264 |
| Banda | warm | 428.5 → 343.2 | 1.25× [1.22–1.96] | 510 → 193 | -316 |
| Banda | hot | 96.7 → 27.1 | 3.57× [3.40–4.04] | 530 → 175 | -357 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4160.6 → 2573.7 | 1.61× [1.60–1.64] | 518 → 222 | -297 |
| Banda | warm | 397.0 → 320.7 | 1.24× [1.24–1.28] | 544 → 176 | -368 |
| Banda | hot | 94.3 → 19.5 | 4.84× [4.46–5.13] | 567 → 185 | -385 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 12705.8 → 11435.1 | 1.11× [1.10–1.13] | 777 → 235 | -542 |
| Banda | warm | 685.6 → 613.8 | 1.12× [1.12–1.12] | 835 → 234 | -600 |
| Banda | hot | 128.1 → 36.2 | 3.58× [3.27–3.64] | 856 → 235 | -621 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 6871.2 → 5293.5 | 1.29× [1.29–1.38] | 716 → 286 | -429 |
| Banda | warm | 439.2 → 356.2 | 1.24× [1.18–1.28] | 770 → 209 | -561 |
| Banda | hot | 106.5 → 28.0 | 3.74× [3.40–4.05] | 791 → 221 | -571 |
