## Upstream builds on linux-x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

2026-12-27 UTC · `8612e324fa4a` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.7 · JDK 25.0.2+10-69 · rules_elide `b597d600ccdc` · Elide 1.7.0-rc.3

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS is sampled peak MiB. The tree sums the server and its descendants at each sample. Δ tree is the median paired difference.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

Banda + Elide · 473 classes · matching class bytes · routes stock / mixed

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Tree RSS | Δ tree |
|---|---|---:|---:|---:|---:|---:|
| Banda | cold | 10324.1 → 8652.6 | 1.20× [1.19–1.24] | 546 → 1122 | 1661 → 2272 | +602 |
| Banda | warm | 1418.4 → 1327.9 | 1.08× [1.04–1.11] | 566 → 1122 | 1239 → 1806 | +567 |
| Banda | hot | 100.7 → 30.8 | 3.48× [2.91–4.40] | 572 → 1122 | 1258 → 1809 | +553 |
| Banda + Elide | cold | 10324.1 → 11843.5 | 0.90× [0.83–0.91] | 546 → 1631 | 1661 → 3183 | +1472 |
| Banda + Elide | warm | 1418.4 → 1473.6 | 0.96× [0.93–1.07] | 566 → 1632 | 1239 → 3257 | +2018 |
| Banda + Elide | hot | 100.7 → 43.5 | 2.32× [1.68–3.19] | 572 → 1634 | 1258 → 3260 | +2005 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Tree RSS | Δ tree |
|---|---|---:|---:|---:|---:|---:|
| Banda | cold | 9576.9 → 7953.4 | 1.20× [1.09–1.22] | 600 → 1254 | 1500 → 2017 | +425 |
| Banda | warm | 264.3 → 179.7 | 1.58× [1.45–1.59] | 621 → 1256 | 1258 → 1862 | +596 |
| Banda | hot | 106.9 → 50.7 | 2.60× [0.11–2.94] | 620 → 1256 | 1253 → 1831 | +585 |
| Banda + Elide | cold | 9576.9 → 8884.4 | 1.09× [1.08–1.10] | 600 → 1749 | 1500 → 3048 | +1452 |
| Banda + Elide | warm | 264.3 → 166.7 | 1.55× [1.50–2.06] | 621 → 1749 | 1258 → 2758 | +1486 |
| Banda + Elide | hot | 106.9 → 32.3 | 3.31× [3.21–3.43] | 620 → 1749 | 1253 → 2758 | +1489 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes stock / mixed

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Tree RSS | Δ tree |
|---|---|---:|---:|---:|---:|---:|
| Banda | cold | 12147.0 → 10723.7 | 1.14× [1.13–1.18] | 552 → 1278 | 1723 → 2458 | +740 |
| Banda | warm | 1236.2 → 1223.3 | 1.01× [1.01–1.18] | 577 → 1279 | 1084 → 1781 | +697 |
| Banda | hot | 109.1 → 35.9 | 3.09× [1.36–3.65] | 579 → 1279 | 1089 → 1774 | +684 |
| Banda + Elide | cold | 12147.0 → 14282.8 | 0.85× [0.84–0.88] | 552 → 1704 | 1723 → 3122 | +1415 |
| Banda + Elide | warm | 1236.2 → 1266.3 | 1.01× [0.98–1.01] | 577 → 1705 | 1084 → 3228 | +2157 |
| Banda + Elide | hot | 109.1 → 38.4 | 2.89× [2.21–3.67] | 579 → 1704 | 1089 → 3228 | +2144 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes stock / mixed

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Tree RSS | Δ tree |
|---|---|---:|---:|---:|---:|---:|
| Banda | cold | 18485.1 → 17157.1 | 1.09× [1.03–1.10] | 532 → 1238 | 1844 → 2576 | +732 |
| Banda | warm | 5671.4 → 5528.8 | 1.02× [1.02–1.03] | 554 → 1239 | 1947 → 2759 | +811 |
| Banda | hot | 164.3 → 75.1 | 2.19× [1.67–4.18] | 568 → 1239 | 1956 → 2759 | +804 |
| Banda + Elide | cold | 18485.1 → 18818.9 | 0.98× [0.91–1.01] | 532 → 1770 | 1844 → 4276 | +2431 |
| Banda + Elide | warm | 5671.4 → 5893.6 | 0.96× [0.93–0.97] | 554 → 1772 | 1947 → 4191 | +2215 |
| Banda + Elide | hot | 164.3 → 117.8 | 1.39× [1.39–1.44] | 568 → 1775 | 1956 → 4153 | +2083 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Tree RSS | Δ tree |
|---|---|---:|---:|---:|---:|---:|
| Banda | cold | 10503.9 → 8756.3 | 1.20× [1.10–1.21] | 506 → 1127 | 1227 → 1877 | +653 |
| Banda | warm | 1036.1 → 946.2 | 1.07× [1.06–1.14] | 522 → 1127 | 1306 → 1950 | +641 |
| Banda | hot | 138.7 → 30.2 | 4.60× [3.72–4.98] | 521 → 1128 | 1313 → 1952 | +632 |
| Banda + Elide | cold | 10503.9 → 7584.6 | 1.39× [1.35–1.40] | 506 → 1666 | 1227 → 2877 | +1652 |
| Banda + Elide | warm | 1036.1 → 364.7 | 2.90× [1.71–2.92] | 522 → 1667 | 1306 → 2896 | +1549 |
| Banda + Elide | hot | 138.7 → 30.3 | 3.30× [2.68–5.66] | 521 → 1669 | 1313 → 2898 | +1539 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Tree RSS | Δ tree |
|---|---|---:|---:|---:|---:|---:|
| Banda | cold | 7698.7 → 5891.0 | 1.32× [1.30–1.33] | 518 → 1141 | 1628 → 2308 | +644 |
| Banda | warm | 212.1 → 94.2 | 2.19× [2.13–2.39] | 558 → 1142 | 828 → 1414 | +608 |
| Banda | hot | 152.9 → 30.0 | 5.29× [5.10–5.61] | 555 → 1142 | 839 → 1414 | +590 |
| Banda + Elide | cold | 7698.7 → 7392.5 | 1.05× [0.93–1.06] | 518 → 1611 | 1628 → 2772 | +1144 |
| Banda + Elide | warm | 212.1 → 43.3 | 4.71× [0.25–5.04] | 558 → 1612 | 828 → 2520 | +1691 |
| Banda + Elide | hot | 152.9 → 26.6 | 5.74× [2.18–6.94] | 555 → 1611 | 839 → 2521 | +1682 |
