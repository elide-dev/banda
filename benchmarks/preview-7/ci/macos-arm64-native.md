## Upstream builds on darwin-arm64 · Apple M4 Max

2026-12-27 UTC · `5f9dce06ba6e` · 3 paired rounds · 4 jobs · CodSpeed 5.8.3 with profiling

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
| Banda | cold | 9981.5 → 8423.0 | 1.19× [1.19–1.25] | 400 → 578 | +179 |
| Banda | warm | 252.6 → 185.5 | 1.36× [1.36–1.37] | 423 → 580 | +158 |
| Banda | hot | 88.8 → 39.1 | 2.24× [2.23–2.31] | 437 → 580 | +144 |

### snappy · `//:snappy`

[google/snappy @ 9466064593](https://github.com/google/snappy/tree/946606459314e55d029c85f9a8c46f8809467f0f) · edit `snappy.cc`

Banda · 2 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 9633.1 → 8137.0 | 1.18× [1.12–1.18] | 388 → 567 | +179 |
| Banda | warm | 454.5 → 388.9 | 1.17× [1.17–1.18] | 406 → 568 | +169 |
| Banda | hot | 86.6 → 38.0 | 2.23× [2.23–2.40] | 416 → 568 | +155 |

### re2 · `//:re2`

[google/re2 @ f8d59480c6](https://github.com/google/re2/tree/f8d59480c652c6ced3de7de5a54f43769c6feb1a) · edit `re2.cc`

Banda · 22 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 33570.1 → 31749.9 | 1.06× [1.06–1.06] | 698 → 1100 | +393 |
| Banda | warm | 651.9 → 569.7 | 1.11× [1.11–1.15] | 735 → 1101 | +365 |
| Banda | hot | 95.1 → 41.1 | 2.31× [2.28–2.39] | 753 → 1101 | +345 |

### abseil-cpp · `//absl/strings:strings`

[abseil/abseil-cpp @ c8713eceb8](https://github.com/abseil/abseil-cpp/tree/c8713eceb8a95713b52c067c735ef4dd8cdba460) · edit `str_cat.cc`

Banda · 14 objects · matching object bytes

| Candidate | Phase | Time (ms) | Speedup | Server RSS | Δ RSS |
|---|---|---:|---:|---:|---:|
| Banda | cold | 15924.7 → 14339.9 | 1.11× [1.11–1.14] | 625 → 750 | +126 |
| Banda | warm | 879.2 → 788.3 | 1.11× [1.11–1.12] | 647 → 752 | +104 |
| Banda | hot | 92.5 → 39.6 | 2.33× [2.31–2.36] | 666 → 752 | +86 |
