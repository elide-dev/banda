## Upstream builds on darwin-arm64 · Apple M4 Max

2026-12-27 UTC · `c23f721143d9` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.7 · JDK 25.0.2+10-69 · rules_elide `b597d600ccdc` · Elide 1.7.0-rc.3

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler. Banda + Elide uses the tuned workers. Routes show the requested target / all observed dispatches, including fallbacks.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### guice · `//core/src/com/google/inject:inject`

[google/guice @ c818bde03b](https://github.com/google/guice/tree/c818bde03b14b803871777a3b176db3ac2c6184e) · edit `Guice.java`

Banda · 473 classes · matching class bytes

Banda + Elide · 473 classes · matching class bytes · routes stock / mixed

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9419.4 → 7569.6 | 1.24× [1.24–1.27] | 711 → 969 | +280 |
| Banda | warm | 1224.3 → 1121.9 | 1.09× [1.08–1.15] | 758 → 970 | +237 |
| Banda | hot | 105.7 → 45.4 | 2.26× [2.26–2.33] | 775 → 970 | +213 |
| Banda + Elide | cold | 9419.4 → 9482.3 | 0.99× [0.97–1.03] | 711 → 1411 | +700 |
| Banda + Elide | warm | 1224.3 → 1209.8 | 0.99× [0.99–1.11] | 758 → 1412 | +653 |
| Banda + Elide | hot | 105.7 → 48.9 | 2.10× [1.91–2.25] | 775 → 1412 | +637 |

### flogger · `//google:flogger`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `GoogleLogger.java`

Banda · 8 classes · matching class bytes

Banda + Elide · 8 classes · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 8522.2 → 6701.2 | 1.27× [1.26–1.31] | 909 → 1171 | +262 |
| Banda | warm | 283.1 → 211.1 | 1.31× [1.26–1.36] | 980 → 1173 | +193 |
| Banda | hot | 121.0 → 50.3 | 2.41× [2.25–18.35] | 990 → 1173 | +183 |
| Banda + Elide | cold | 8522.2 → 7479.4 | 1.16× [1.14–1.18] | 909 → 1657 | +727 |
| Banda + Elide | warm | 283.1 → 196.2 | 1.44× [1.37–1.64] | 980 → 1658 | +636 |
| Banda + Elide | hot | 121.0 → 47.3 | 2.59× [2.45–18.16] | 990 → 1658 | +641 |

### trufflecel · `//:trufflecel`

[elide-dev/trufflecel @ a40ead8204](https://github.com/elide-dev/trufflecel/tree/a40ead8204c7b8643097d007c91174b165dbb1c5) · edit `Parser.java`

Banda · 193 classes · matching class bytes

Banda + Elide · 193 classes · matching class bytes · routes stock / mixed

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 12119.5 → 10428.1 | 1.17× [1.08–1.19] | 1080 → 1305 | +204 |
| Banda | warm | 1103.0 → 1033.7 | 1.06× [1.06–1.10] | 1092 → 1306 | +202 |
| Banda | hot | 115.1 → 45.2 | 2.56× [2.43–2.58] | 1085 → 1306 | +206 |
| Banda + Elide | cold | 12119.5 → 12907.6 | 0.95× [0.93–0.96] | 1080 → 1532 | +474 |
| Banda + Elide | warm | 1103.0 → 1066.3 | 1.03× [1.00–1.09] | 1092 → 1533 | +468 |
| Banda + Elide | hot | 115.1 → 49.7 | 2.32× [2.08–2.37] | 1085 → 1532 | +479 |

### closure-compiler · `//:compiler_lib_no_runtime_libs`

[google/closure-compiler @ 0c5173d5f3](https://github.com/google/closure-compiler/tree/0c5173d5f3b7bbdb2213e8fb0cbd7fa19a43ed11) · edit `Compiler.java`

Banda · 2,172 classes · matching class bytes

Banda + Elide · 2,172 classes · matching class bytes · routes stock / mixed

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 16735.8 → 14779.6 | 1.14× [1.11–1.14] | 1029 → 1038 | -19 |
| Banda | warm | 5814.0 → 5715.9 | 1.02× [1.01–1.02] | 1047 → 1040 | -37 |
| Banda | hot | 125.2 → 54.3 | 2.03× [2.03–2.37] | 1049 → 1040 | -32 |
| Banda + Elide | cold | 16735.8 → 15036.9 | 1.12× [1.07–1.13] | 1029 → 1475 | +445 |
| Banda + Elide | warm | 5814.0 → 5731.2 | 1.01× [1.01–1.01] | 1047 → 1476 | +429 |
| Banda + Elide | hot | 125.2 → 64.1 | 1.93× [1.88–2.02] | 1049 → 1476 | +427 |

### dagger · `//hilt-compiler/main/java/dagger/hilt/processor/internal/root/ir:ir`

[google/dagger @ 6d328d76a9](https://github.com/google/dagger/tree/6d328d76a9a01a08dd4b95ec75871b0f54a0596e) · edit `AggregatedRootIrValidator.kt`

Banda · 26 classes · matching class bytes

Banda + Elide · 26 classes · same names, different class bytes, matching public JVM signatures · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9906.2 → 8213.6 | 1.22× [1.20–1.23] | 708 → 1030 | +225 |
| Banda | warm | 832.1 → 733.6 | 1.13× [1.11–1.16] | 748 → 1031 | +191 |
| Banda | hot | 109.6 → 45.2 | 2.34× [2.29–2.60] | 775 → 1032 | +176 |
| Banda + Elide | cold | 9906.2 → 6985.7 | 1.43× [1.42–1.44] | 708 → 1597 | +769 |
| Banda + Elide | warm | 832.1 → 376.1 | 2.20× [2.17–2.30] | 748 → 1597 | +730 |
| Banda + Elide | hot | 109.6 → 49.2 | 2.10× [1.42–2.31] | 775 → 1597 | +715 |

### flogger-checks · `//api:checks`

[google/flogger @ 1861ca553a](https://github.com/google/flogger/tree/1861ca553a7e4a595143f6daf93eb906771ad20c) · edit `Checks.java`

Banda · 1 class · matching class bytes

Banda + Elide · 1 class · matching class bytes · routes elide / elide

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7044.2 → 5250.2 | 1.34× [1.25–1.40] | 797 → 1000 | +209 |
| Banda | warm | 185.9 → 101.1 | 1.82× [1.82–1.99] | 831 → 1001 | +175 |
| Banda | hot | 116.4 → 44.2 | 2.67× [2.62–2.92] | 851 → 1001 | +133 |
| Banda + Elide | cold | 7044.2 → 5992.0 | 1.19× [1.16–1.21] | 797 → 1166 | +421 |
| Banda + Elide | warm | 185.9 → 60.2 | 3.09× [3.09–3.39] | 831 → 1166 | +387 |
| Banda + Elide | hot | 116.4 → 50.1 | 2.32× [0.12–2.53] | 851 → 1166 | +356 |
