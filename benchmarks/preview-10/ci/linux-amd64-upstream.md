## Upstream builds on linux-x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

2026-12-30 UTC · `3d9593756e01` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.10 · JDK 25.0.2+10-69 · rules_elide `091d8906e786` · Elide 1.7.0-rc.4

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Post-GC RSS

**Banda · 183.1 MiB** vs 513.5 MiB for stock across target medians. Banda had lower post-GC RSS on 10/10 targets.

**Banda + Elide · 208.8 MiB** vs 535.7 MiB for stock across target medians. Banda + Elide had lower post-GC RSS on 6/6 targets.

Post-GC RSS measures the Bazel server alone after a confirmed GC request and 12 seconds idle. Peak RSS is the highest reading across the three timed builds in each trial. Arrows show stock → candidate medians in MiB. Δ vs control is the median paired post-GC difference.

| Project | Candidate | Post-GC RSS | Δ vs control | Peak RSS | Before GC | At return | RSS change after GC |
|---|---|---:|---:|---:|---:|---:|---:|
| guice | Banda | 511.1 → 182.2 | -327.6 | 544.7 → 395.2 | 542.1 → 207.6 | 548.4 → 180.4 | -26.4 → -25.4 |
| guice | Banda + Elide | 511.1 → 207.2 | -303.7 | 544.7 → 428.2 | 542.1 → 313.4 | 548.4 → 205.7 | -26.4 → -106.0 |
| flogger | Banda | 570.0 → 190.4 | -379.9 | 612.4 → 401.4 | 607.1 → 279.9 | 615.0 → 190.1 | -37.5 → -89.4 |
| flogger | Banda + Elide | 570.0 → 211.4 | -358.9 | 612.4 → 433.3 | 607.1 → 308.6 | 615.0 → 209.2 | -37.5 → -97.6 |
| trufflecel | Banda | 542.9 → 193.3 | -349.6 | 561.7 → 413.1 | 553.4 → 265.3 | 561.3 → 191.5 | 0.1 → -71.3 |
| trufflecel | Banda + Elide | 542.9 → 208.1 | -334.8 | 561.7 → 438.3 | 553.4 → 274.6 | 561.3 → 206.3 | 0.1 → -66.6 |
| closure-compiler | Banda | 565.0 → 197.5 | -368.2 | 552.5 → 417.3 | 556.0 → 245.2 | 564.9 → 197.0 | 3.5 → -47.0 |
| closure-compiler | Banda + Elide | 565.0 → 214.6 | -351.1 | 552.5 → 445.8 | 556.0 → 269.9 | 564.9 → 212.0 | 3.5 → -55.8 |
| dagger | Banda | 528.4 → 185.6 | -342.7 | 548.3 → 401.4 | 550.6 → 240.9 | 558.8 → 185.2 | -30.2 → -55.3 |
| dagger | Banda + Elide | 528.4 → 209.6 | -318.4 | 548.3 → 441.4 | 550.6 → 285.9 | 558.8 → 208.4 | -30.2 → -76.9 |
| flogger-checks | Banda | 515.9 → 183.9 | -332.0 | 545.1 → 391.6 | 543.2 → 234.3 | 551.9 → 182.7 | -25.6 → -50.4 |
| flogger-checks | Banda + Elide | 515.9 → 206.2 | -309.3 | 545.1 → 428.9 | 543.2 → 280.9 | 551.9 → 204.6 | -25.6 → -74.2 |
| brotli | Banda | 399.0 → 156.0 | -242.9 | 393.6 → 351.9 | 393.0 → 168.5 | 398.1 → 154.2 | 6.0 → -12.2 |
| snappy | Banda | 388.2 → 156.1 | -232.5 | 387.8 → 349.0 | 383.2 → 156.4 | 388.0 → 153.8 | 5.2 → -0.3 |
| re2 | Banda | 445.3 → 161.4 | -284.3 | 442.7 → 352.7 | 439.0 → 284.9 | 444.1 → 160.7 | 5.8 → -122.9 |
| abseil-cpp | Banda | 456.5 → 172.0 | -284.5 | 460.0 → 385.7 | 452.7 → 213.9 | 461.5 → 170.7 | -6.5 → -41.5 |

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
| Banda | cold | 10037.9 → 8233.7 | 1.22× [1.13–1.25] | 481 → 395 | -86 |
| Banda | warm | 1370.4 → 1283.5 | 1.06× [1.06–1.07] | 531 → 242 | -290 |
| Banda | hot | 92.7 → 27.8 | 3.30× [3.23–5.43] | 545 → 207 | -339 |
| Banda + Elide | cold | 10037.9 → 8633.0 | 1.16× [1.13–1.24] | 481 → 428 | -53 |
| Banda + Elide | warm | 1370.4 → 775.5 | 1.78× [1.63–2.15] | 531 → 285 | -242 |
| Banda + Elide | hot | 92.7 → 27.2 | 3.31× [2.99–4.50] | 545 → 309 | -235 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9289.0 → 7305.4 | 1.25× [1.04–1.30] | 591 → 401 | -190 |
| Banda | warm | 248.2 → 163.4 | 1.52× [1.24–1.94] | 612 → 248 | -364 |
| Banda | hot | 112.9 → 36.2 | 3.31× [3.10–3.70] | 609 → 275 | -334 |
| Banda + Elide | cold | 9289.0 → 8536.0 | 1.09× [1.05–1.17] | 591 → 433 | -158 |
| Banda + Elide | warm | 248.2 → 130.4 | 1.91× [1.71–2.17] | 612 → 278 | -336 |
| Banda + Elide | hot | 112.9 → 29.9 | 3.78× [3.55–3.97] | 609 → 304 | -304 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 12317.2 → 10141.1 | 1.22× [1.20–1.24] | 520 → 413 | -107 |
| Banda | warm | 1254.5 → 1112.5 | 1.13× [1.11–1.13] | 549 → 247 | -302 |
| Banda | hot | 113.9 → 42.6 | 2.67× [2.57–3.24] | 557 → 262 | -300 |
| Banda + Elide | cold | 12317.2 → 11809.1 | 1.04× [1.01–1.08] | 520 → 438 | -83 |
| Banda + Elide | warm | 1254.5 → 951.1 | 1.32× [1.28–1.36] | 549 → 246 | -301 |
| Banda + Elide | hot | 113.9 → 34.0 | 3.05× [2.99–3.53] | 557 → 271 | -288 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 18318.4 → 16239.0 | 1.12× [1.12–1.13] | 522 → 417 | -104 |
| Banda | warm | 5687.9 → 5590.3 | 1.02× [1.02–1.03] | 552 → 258 | -292 |
| Banda | hot | 157.1 → 70.8 | 2.22× [2.11–2.51] | 552 → 243 | -310 |
| Banda + Elide | cold | 18318.4 → 17041.0 | 1.07× [1.06–1.08] | 522 → 446 | -76 |
| Banda + Elide | warm | 5687.9 → 5902.1 | 0.96× [0.94–0.97] | 552 → 286 | -266 |
| Banda + Elide | hot | 157.1 → 35.4 | 4.44× [4.23–5.15] | 552 → 270 | -290 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 10400.5 → 8495.0 | 1.21× [1.21–1.25] | 520 → 401 | -123 |
| Banda | warm | 1003.6 → 906.3 | 1.09× [1.09–1.13] | 544 → 221 | -325 |
| Banda | hot | 121.5 → 32.0 | 3.78× [3.07–5.05] | 548 → 239 | -311 |
| Banda + Elide | cold | 10400.5 → 7197.5 | 1.48× [1.21–1.48] | 520 → 441 | -76 |
| Banda + Elide | warm | 1003.6 → 328.8 | 3.08× [2.96–3.11] | 544 → 259 | -286 |
| Banda + Elide | hot | 121.5 → 22.5 | 5.57× [4.12–7.15] | 548 → 278 | -271 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7554.6 → 5592.2 | 1.35× [1.35–1.36] | 494 → 392 | -103 |
| Banda | warm | 188.6 → 94.7 | 1.99× [1.70–2.03] | 530 → 215 | -313 |
| Banda | hot | 140.6 → 24.9 | 5.65× [4.46–5.92] | 545 → 233 | -314 |
| Banda + Elide | cold | 7554.6 → 6891.7 | 1.10× [1.09–1.13] | 494 → 429 | -64 |
| Banda + Elide | warm | 188.6 → 40.2 | 4.67× [4.59–4.72] | 530 → 258 | -272 |
| Banda + Elide | hot | 140.6 → 25.3 | 5.56× [5.22–6.06] | 545 → 281 | -264 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4893.8 → 3139.5 | 1.56× [1.55–1.57] | 370 → 352 | -15 |
| Banda | warm | 381.2 → 313.0 | 1.22× [1.20–1.23] | 388 → 181 | -207 |
| Banda | hot | 74.8 → 15.5 | 5.01× [4.73–5.24] | 394 → 164 | -233 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4203.9 → 2566.8 | 1.63× [1.63–1.66] | 367 → 349 | -18 |
| Banda | warm | 387.9 → 314.2 | 1.23× [1.22–1.25] | 388 → 169 | -219 |
| Banda | hot | 69.1 → 16.1 | 4.29× [4.11–4.65] | 385 → 175 | -207 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14294.0 → 12478.5 | 1.15× [1.14–1.16] | 420 → 353 | -68 |
| Banda | warm | 698.8 → 623.2 | 1.13× [1.12–1.13] | 443 → 272 | -171 |
| Banda | hot | 76.3 → 16.8 | 4.51× [4.09–4.84] | 441 → 280 | -163 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Peak RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7392.5 → 5403.8 | 1.38× [1.37–1.41] | 432 → 386 | -49 |
| Banda | warm | 445.0 → 360.3 | 1.24× [1.23–1.28] | 451 → 203 | -248 |
| Banda | hot | 71.7 → 15.2 | 4.63× [4.38–4.72] | 460 → 212 | -248 |
