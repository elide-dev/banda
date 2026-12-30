# Banda Preview 10 benchmarks

[Upstream builds](ci) · [C++ and TruffleCEL fixtures](fixtures.md) · [Release checksums](../../releases/v9.4.0-trufflestar.10/SHA256SUMS)

## TruffleCEL with a 512 MiB heap limit

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="heap-512/heap-512-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="heap-512/heap-512-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="heap-512/heap-512-dark.svg">
  <img src="heap-512/heap-512-light.svg" width="960" alt="With both servers limited to a 512 MiB heap, median hot RSS was 123.0 MiB with Banda and 431.7 MiB with Bazel 9.4.0, 71.5% lower, across three paired runs of the TruffleCEL edit loop on macOS ARM64.">
</picture>

[Three paired runs](heap-512) on Apple silicon measured server RSS 12 seconds after a confirmed collection. The heap limit applies to the Java heap. RSS covers the entire server process.

## Small C++ build

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="overview-dark.svg">
  <img src="overview-light.svg" width="960" alt="Small C++ build with Banda Preview 10 and Bazel 9.4.0. Hot RSS was 146.7 MiB against 386.0 MiB on an Apple M5 Max and 144.5 MiB against 349.3 MiB on Linux x86-64. First builds took 4,612 against 5,904 ms and 494 against 1,929 ms.">
</picture>

The C++ sample is also a profile training workload. The Mac ran eight trials per configuration with a Preview 9 baseline. The Linux host ran nine trials each for [glibc](https://github.com/elide-dev/trufflestar/actions/runs/52725495500) and [static musl](https://github.com/elide-dev/trufflestar/actions/runs/52725496996). The charts use glibc for Linux. See the [fixture comparisons](fixtures.md) for peak memory and outliers.

| Host and workload | Raw samples | Report |
| --- | --- | --- |
| Apple M5 Max, C++ | [JSON](macos-arm64-build.json) | [Report](macos-arm64-build.md) |
| Apple M5 Max, TruffleCEL | [JSON](macos-arm64-edits.json) | [Report](macos-arm64-edits.md) |
| Linux x86-64, glibc | [JSON](linux-amd64-glibc-build.json) | [Report](linux-amd64-glibc-build.md) |
| Linux x86-64, musl | [JSON](linux-amd64-musl-build.json) | [Report](linux-amd64-musl-build.md) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="trials-dark.svg">
  <img src="trials-light.svg" width="960" alt="Every C++ trial on Apple silicon and glibc Linux with the stock and Banda servers.">
</picture>

## Edit loop

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="edits-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="edits-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="edits-dark.svg">
  <img src="edits-light.svg" width="960" alt="Thirty edit and rebuild cycles on TruffleCEL on an Apple M5 Max. The median rebuild after a BUILD file edit took 19.3 ms with Banda and 48.2 ms with Bazel 9.4.0, 60% lower.">
</picture>

The uncapped [TruffleCEL run](fixtures.md) timed 30 cycles. A BUILD edit took 19.31 ms at the median with Preview 10 and 20.62 ms with Preview 9. The 95th percentile increased from 24.77 to 32.11 ms.

## Ten upstream targets

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="projects-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="projects-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="projects-dark.svg">
  <img src="projects-light.svg" width="960" alt="Hot RSS across ten open-source builds on Linux x86-64. The median fell from 513.5 MiB with Bazel 9.4.0 to 183.1 MiB with Banda, 64% lower, and was lower on all ten.">
</picture>

[Full reports and samples](ci) cover both hosts, including compiler routes, phase timings and output checks.

## Redraw the charts

From the Banda repository root, run `uv run benchmarks/preview-10/charts.py`. Add `--check` to verify all sixteen committed SVGs. The [renderer](../evidence.py) uses the [bundled fonts](../fonts) and checks the measurements against the release manifests.
