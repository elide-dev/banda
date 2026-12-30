# Banda Preview 9 benchmarks

[Ten targets and native compiler comparisons](ci) · [Small builds, edits and instruction counts](fixtures.md) · [Release checksums](../../releases/v9.4.0-trufflestar.9/SHA256SUMS) · [Run upstream builds](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/tools/upstream)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="overview-dark.svg">
  <img src="overview-light.svg" width="960" alt="Small C++ build with Banda Preview 9 and stock Bazel 9.4.0. Hot RSS was 162 MiB against 387 MiB on an Apple M5 Max and 155 MiB against 357 MiB on Linux x86-64. First builds took 4,490 against 5,721 ms and 520 against 2,311 ms.">
</picture>

**Hot RSS** is the Bazel server’s resident memory 12 seconds after a confirmed garbage collection. Both servers get the same request. Neither runs with a heap cap, so peak RSS shows how much room a collector took and hot RSS shows what it kept.

| Samples | Report | Host |
| --- | --- | --- |
| [macos-arm64-build.json](macos-arm64-build.json) | [Small C++ build](macos-arm64-build.md) | Apple M5 Max, development machine, eight trials |
| [macos-arm64-edits.json](macos-arm64-edits.json) | [TruffleCEL edit loop](macos-arm64-edits.md) | Apple M5 Max, development machine, 30 cycles |
| [linux-amd64-glibc-build.json](linux-amd64-glibc-build.json) | [Small C++ build, glibc](linux-amd64-glibc-build.md) | Threadripper PRO 9965WX, dedicated host, nine trials |
| [linux-amd64-musl-build.json](linux-amd64-musl-build.json) | [Small C++ build, static musl](linux-amd64-musl-build.md) | Threadripper PRO 9965WX, dedicated host, nine trials |

The Linux samples come from the release replay runs [52188461837](https://github.com/elide-dev/trufflestar/actions/runs/52188461837) and [52188465050](https://github.com/elide-dev/trufflestar/actions/runs/52188465050). Each measured the published Preview 9 binary, and its recorded SHA-256 matches the release checksums.

## Every trial

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="trials-dark.svg">
  <img src="trials-light.svg" width="960" alt="Every trial of the small C++ build. First build, CPU instructions and unchanged build on macOS and Linux, with Banda lower in all six comparisons.">
</picture>

Stock Bazel’s unchanged build on Linux ranged from 78 to 480 ms in the glibc run. The static musl run had one Banda trial at 672 ms against a median of 20.9 ms. The chart and the reports keep every trial.

## Edit loop

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="edits-dark.svg">
  <img src="edits-light.svg" width="960" alt="Thirty edit and rebuild cycles on TruffleCEL. The median rebuild after a BUILD file edit took 19.5 ms with Banda and 45.5 ms with stock Bazel.">
</picture>

The C++ program also appears in the PGO training set. TruffleCEL does not. On a local Apple M5 Max, its median BUILD edit took **19.46 ms with Preview 9**, 19.40 ms with Preview 8 and 45.54 ms with stock Bazel across 30 cycles.

## Ten open-source builds

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="projects-dark.svg">
  <img src="projects-light.svg" width="960" alt="Hot RSS across ten open-source builds on Linux x86-64. The median fell from 521.5 MiB with stock Bazel to 197.5 MiB with Banda, and was lower on all ten.">
</picture>

The [Preview 9 Linux study](ci) compares ten targets with identical compilers and matching class or object bytes. Hot RSS was lower on all ten and peak RSS was higher on seven. A third configuration adds native Elide compiler workers for the six Java and Kotlin targets. The [raw samples](ci/linux-amd64-upstream.json) include all 78 trials.

## Redraw the charts

```sh
uv run benchmarks/preview-9/charts.py           # write the eight SVG files
uv run benchmarks/preview-9/charts.py --check   # fail if a committed chart is stale
```

The [renderer](../evidence.py) needs no other checkout. It verifies each sample against the release checksums and the garbage collection protocol before it draws, and it embeds only the glyphs each chart uses. Colors, type and layout follow the [Elide design guidance for evidence views](https://github.com/elide-dev/components/blob/main/docs/design-guidance.md). The [fonts](../fonts) are licensed under the SIL Open Font License 1.1.
