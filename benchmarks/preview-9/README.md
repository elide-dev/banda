# Banda Preview 9 benchmarks

[All trials, methodology and instruction counts](fixtures.md) · [Release checksums](../../releases/v9.4.0-trufflestar.9/SHA256SUMS) · [Run upstream builds](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/tools/upstream)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="build-dark.svg">
  <img src="build-light.svg" width="1104" alt="Small C++ build on macOS. Banda used 162 MiB after GC versus 387 MiB for stock. First build times were 4,490 and 5,721 ms.">
</picture>

The C++ program also appears in the PGO training set. On a local Apple M5 Max, the median BUILD edit in the held-out TruffleCEL probe took **19.46 ms with Preview 9**, 19.40 ms with Preview 8 and 45.54 ms with stock Bazel across 30 cycles.

To reproduce the charts, check out [TruffleData v0.31.0](https://github.com/elide-dev/truffledata/tree/v0.31.0) and run `uv run render.py /path/to/truffledata --check` in this directory. The script verifies the renderer and the release checksums before drawing the charts.
