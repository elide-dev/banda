## Upstream builds on linux-x86_64 · AMD Ryzen Threadripper PRO 9965WX 24-Cores

2026-12-27 UTC · `630682e435f3` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

bazel 9.4.0 vs bazel 9.4.0-trufflestar.7

Cold starts a new server after fetching dependencies. Warm edits one source and recompiles it. Hot rebuilds unchanged on the same server.

Each pair shows stock → candidate medians. Speedup is the median of baseline time divided by candidate time. Above 1× favors the candidate. RSS measures the Bazel server alone, in MiB. Δ RSS is the median paired difference in sampled peaks.

Banda uses the stock compiler.

Brackets give the lowest and highest paired speedups. A range spanning 1× means the advantage was inconsistent.

### Targets ahead of the control

Each count uses the paired median for one target and phase. Ties do not count. Check the ranges below for variation between rounds.

| Candidate | Phase | Faster | Lower server RSS | Both |
|---|---|---:|---:|---:|
| Banda | cold | 4/4 | 0/4 | 0/4 |
| Banda | warm | 4/4 | 0/4 | 0/4 |
| Banda | hot | 4/4 | 0/4 | 0/4 |

### brotli · `//:brotlienc`

[google/brotli @ eb91887887](https://github.com/google/brotli/tree/eb91887887564007363be8e098a1809bae3967b0) · edit `encode.c`

Banda · 23 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4817.0 → 3266.6 | 1.49× [1.45–1.50] | 363 → 543 | +163 |
| Banda | warm | 383.7 → 329.2 | 1.19× [1.16–1.20] | 385 → 547 | +140 |
| Banda | hot | 68.6 → 18.2 | 3.52× [3.24–5.23] | 393 → 547 | +138 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 4280.0 → 2578.0 | 1.64× [1.63–1.69] | 378 → 543 | +165 |
| Banda | warm | 387.2 → 333.4 | 1.17× [1.15–3.09] | 399 → 545 | +146 |
| Banda | hot | 66.3 → 15.3 | 4.10× [4.01–4.35] | 405 → 544 | +136 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 14341.7 → 12967.5 | 1.10× [1.10–1.12] | 396 → 734 | +338 |
| Banda | warm | 703.8 → 635.9 | 1.11× [1.10–1.13] | 414 → 735 | +321 |
| Banda | hot | 80.0 → 24.4 | 3.16× [0.07–3.90] | 427 → 735 | +320 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 7252.4 → 5632.6 | 1.30× [1.26–1.34] | 444 → 800 | +362 |
| Banda | warm | 442.1 → 390.2 | 1.13× [1.12–1.13] | 463 → 802 | +338 |
| Banda | hot | 72.7 → 15.0 | 4.50× [3.63–5.45] | 473 → 801 | +338 |
