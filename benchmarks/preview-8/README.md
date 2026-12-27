# Banda Preview 8 benchmarks

[All measurements and raw samples](fixtures.md) · [Release checksums](../../releases/v9.4.0-trufflestar.8/SHA256SUMS) · [Run the upstream suite](https://github.com/elide-dev/trufflestar/tree/main/tools/upstream)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="build-dark.svg">
  <img src="build-light.svg" width="1104" alt="Small C++ fixture. Post-GC server RSS for Banda versus stock was 155 versus 355 MiB on Linux, and 163 versus 385 MiB on macOS.">
</picture>

The Linux glibc series and the first Mac series use the published defaults. The C++ fixture is part of PGO training. See [the separate TruffleCEL edit tests, static musl results and Mac confirmation](fixtures.md) for other workloads and every observed range.

To reproduce these charts, check out [TruffleData v0.31.0](https://github.com/elide-dev/truffledata/tree/v0.31.0) and run `uv run render.py /path/to/truffledata --check` here. Omit `--check` to regenerate both themes.
